"""Rebuilds the C11 pack artwork: Textwall, descriptor woven into the wall, inverted dark colourway.

Fronts and backs are drawn as HTML and shot with Playwright at the texture size the Blender
pipeline expects. The window is NOT drawn here: the nut photo is composited through the
original window-mask afterwards, so the aperture keeps the exact oval of the logo.
"""
import asyncio, base64, io, os, random
import numpy as np
from PIL import Image, ImageFilter
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = '/home/claude/regencyfoods/packaging/blender/scene-assets/tex'   # masks + original sides
OUT  = '/home/claude/blend/tex'
FONT = '/home/claude/fonts/LibreFranklin.ttf'

# The wall's height must land on a line boundary. At 172px on 1.08 leading a line is 185.76px,
# so a height that is not a whole number of lines slices the last row of letters in half and
# leaves them stranded above the footer rule. 2062 is eleven whole lines plus their descenders.
LOGO = '/mnt/user-data/outputs/regency-redesign-images/logo-horizontal.png'
NUTS = {
    'pecan':     '/mnt/user-data/uploads/796467be-u5661419176_wide_overhead_view_of_a_continuous_field_of_pecan_11f62bc1-d280-4d9f-b2dc-3f260b57ced3_0.png',
    'almond':    '/mnt/user-data/uploads/9dfcdc6e-u5661419176_wide_overhead_view_of_a_continuous_field_of_raw_w_fe2a97d8-87eb-40f3-bd39-c393d5476a8a_0.png',
    'pistachio': '/mnt/user-data/uploads/d67c2660-u5661419176_wide_overhead_view_of_a_continuous_field_of_roast_dcb9c76e-bb4c-449d-a924-3b7406d978f5_0.png',
}
os.makedirs(OUT, exist_ok=True)

# C11: each pack is its own pale tint printed on its own dark ground.
C11 = {
    'almond':    dict(bg='#4A2A14', fg='#F4C7A1', name='Almond',    desc='100% RAW ORGANIC'),
    'pecan':     dict(bg='#5A1F2A', fg='#E9A8A0', name='Pecan',     desc='MILDLY ROASTED'),
    'pistachio': dict(bg='#1E2F55', fg='#BFD3E8', name='Pistachio', desc='ROASTED IN THE SHELL'),
}
COPY = {
    'almond': dict(
        about='Whole, raw organic almonds with a clean, sweet crunch. For baking, granola, salads and snacking.',
        ing='<b>Almonds</b> (100%).',
        nut=[('Energy', '2534 kJ / 612 kcal'), ('Fat', '55.8 g'), ('&nbsp;&nbsp;&nbsp;of which saturates', '4.3 g'),
             ('Carbohydrate', '6.9 g'), ('&nbsp;&nbsp;&nbsp;of which sugars', '4.2 g'),
             ('Fibre', '7.4 g'), ('Protein', '21.1 g'), ('Salt', '0.01 g')],
        allerg='<b>almonds</b>'),
    'pecan': dict(
        about='Hand-selected pecan halves, mildly roasted for a rich, buttery crunch. For baking, salads and snacking.',
        ing='<b>Pecan nuts</b> (100%).',
        nut=[('Energy', '2895 kJ / 702 kcal'), ('Fat', '70.1 g'), ('&nbsp;&nbsp;&nbsp;of which saturates', '5.7 g'),
             ('Carbohydrate', '5.8 g'), ('&nbsp;&nbsp;&nbsp;of which sugars', '4.3 g'),
             ('Fibre', '4.7 g'), ('Protein', '9.2 g'), ('Salt', '0.01 g')],
        allerg='<b>pecans</b>'),
    'pistachio': dict(
        about='Premium pistachios, roasted in the shell for a rich, savoury crunch. For the snack bowl, salads, pastry and desserts.',
        ing='<b>Pistachio nuts</b> (100%).',
        nut=[('Energy', '2459 kJ / 594 kcal'), ('Fat', '48.5 g'), ('&nbsp;&nbsp;&nbsp;of which saturates', '5.9 g'),
             ('Carbohydrate', '17.6 g'), ('&nbsp;&nbsp;&nbsp;of which sugars', '7.7 g'),
             ('Fibre', '10.3 g'), ('Protein', '20.6 g'), ('Salt', '0.01 g')],
        allerg='<b>pistachios</b>'),
}


def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()


def rgba(hexcol, a):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return f'rgba({r},{g},{b},{a})'


def tinted_logo(hexcol, h=120):
    """The wordmark is artwork, never typed. Recoloured, alpha kept."""
    im = Image.open(LOGO).convert('RGBA')
    r, g, b = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    a = im.split()[3]
    out = Image.new('RGBA', im.size, (r, g, b, 0))
    out.putalpha(a)
    buf = io.BytesIO(); out.save(buf, 'PNG')
    return base64.b64encode(buf.getvalue()).decode()


FACE = f"@font-face{{font-family:LF;src:url(data:font/ttf;base64,{b64(FONT)}) format('truetype');font-weight:100 900}}"


DESC = '<em>%s</em>'   # every descriptor, the leading one included, carries the deeper tint


def mix(fg, bg, t):
    """Blend two hex colours; t is how far toward bg."""
    a = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(x * (1 - t) + y * t) for x, y in zip(a, b))


def wall_stream(name, desc, n=420, seed=7):
    """Mostly the nut's name; the descriptor is woven through it at uneven intervals, and set
    a shade deeper. Measured off the approved pack on rows carrying both words - so the
    lighting cancels - the descriptor runs at about 0.90/0.81/0.82 of the name's RGB, which
    is the tint mixed a fifth of the way back into the pack's own ground."""
    rnd = random.Random(seed)
    # the approved pack opens on the descriptor, so the first thing read under the wordmark
    # is what the nut is, not its name again
    toks, since = [DESC % desc], 0
    for _ in range(n - 1):
        if since >= 9 and rnd.random() < 0.30:
            toks.append(DESC % desc); since = 0
        else:
            toks.append(name.upper()); since += 1
    out = ' '.join(toks)
    # Guard: every descriptor in the wall must carry the deeper tint. One slipped through
    # once because the leading token was appended before the wrapper existed.
    bare = out.replace(DESC % desc, '')
    assert desc not in bare, f'{name}: a descriptor is not wrapped in the deeper tint'
    assert bare.count('<em>') == 0 and bare.count('</em>') == 0
    return out


def front_html(nut, over_only=False):
    c = C11[nut]
    logo = tinted_logo('#FFFFFF')
    stream = wall_stream(c['name'], c['desc'])
    circle = f'''
    <div class="kg">
      <div class="kg-n">1 kg</div>
      <div class="kg-s">NET WT &middot; 2.2 lb</div>
    </div>'''
    body = circle if over_only else f'''
    <img class="logo" src="data:image/png;base64,{logo}">
    <div class="wall">{stream}</div>
    <div class="foot"><span>{c['desc']}</span><span>RESEALABLE PACK</span></div>'''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    {FACE}
    *{{margin:0;padding:0;box-sizing:border-box}}
    html,body{{width:1800px;height:2750px;overflow:hidden}}
    body{{background:{'transparent' if over_only else c['bg']};font-family:LF,Arial,sans-serif;
         color:{c['fg']};position:relative;-webkit-font-smoothing:antialiased}}
    .logo{{position:absolute;top:142px;left:50%;transform:translateX(-50%);width:646px}}
    .est{{position:absolute;top:296px;left:50%;transform:translateX(-50%);
         font-size:34px;font-weight:600;letter-spacing:.34em;color:#FFFFFF;opacity:.92}}
    .wall{{position:absolute;top:430px;left:-66px;width:5200px;height:2062px;overflow:hidden;
          font-size:172px;line-height:1.08;font-weight:800;letter-spacing:-.022em;
          word-spacing:.11em;text-transform:uppercase}}
    .wall em{{font-style:normal;color:{mix(c['fg'], c['bg'], 0.20)}}}
    .foot{{position:absolute;left:92px;right:92px;bottom:104px;display:flex;
          justify-content:space-between;font-size:38px;font-weight:700;letter-spacing:.2em}}
    /* The aperture's top edge is flat at y=1497 from x=600 to x=1300, then steps up to
       1402 at the right end - that notch is part of the logo's oval. The badge straddles
       the FLAT run, so the window edge crosses it as a straight line rather than a tight
       curve; sitting it over the notch is what made the arc through the middle. */
    .kg{{position:absolute;right:119px;top:1405px;width:340px;height:340px;border-radius:50%;
        background:{mix(c['fg'], '#FFFFFF', 0.08)};color:{c['bg']};display:flex;flex-direction:column;
        align-items:center;justify-content:center;gap:2px}}
    .kg-n{{font-size:90px;font-weight:800;letter-spacing:-.03em;line-height:1}}
    .kg-s{{font-size:23px;font-weight:600;letter-spacing:.11em}}
    </style></head><body>{body}</body></html>'''


def back_html(nut):
    c, k = C11[nut], COPY[nut]
    logo = tinted_logo('#FFFFFF')
    rows = ''.join(
        f'<tr><td>{a}</td><td class="n">{b}</td></tr>' for a, b in k['nut'])
    fg = c['fg']
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    {FACE}
    *{{margin:0;padding:0;box-sizing:border-box}}
    html,body{{width:1800px;height:2757px;overflow:hidden}}
    body{{background:{c['bg']};font-family:LF,Arial,sans-serif;color:{fg};position:relative}}
    .logo{{position:absolute;top:118px;left:50%;transform:translateX(-50%);width:520px}}
    .est{{position:absolute;top:238px;left:50%;transform:translateX(-50%);
         font-size:27px;font-weight:600;letter-spacing:.34em;color:#FFFFFF;opacity:.9}}
    .name{{position:absolute;top:400px;left:92px;font-size:170px;font-weight:800;
          letter-spacing:-.03em;line-height:1}}
    .desc{{position:absolute;top:580px;left:96px;font-size:44px;font-weight:700;letter-spacing:.17em}}
    .about{{position:absolute;top:690px;left:92px;right:150px;font-size:48px;line-height:1.3;
           font-weight:400;opacity:.95}}
    .card{{position:absolute;top:910px;left:92px;right:92px;height:1020px;border-radius:26px;
          background:rgba(255,255,255,.07);padding:56px 60px;display:flex;gap:60px}}
    .col{{flex:1}}
    h4{{font-size:28px;font-weight:800;letter-spacing:.14em;margin-bottom:14px;opacity:.72}}
    .col p{{font-size:34px;line-height:1.34;margin-bottom:34px;font-weight:400}}
    .col b{{font-weight:800}}
    table{{width:100%;border-collapse:collapse;font-size:33px}}
    th{{text-align:left;font-size:30px;font-weight:800;padding-bottom:10px;
       border-bottom:2px solid {fg}66}}
    th.n,td.n{{text-align:right}}
    td{{padding:13px 0;border-bottom:1px solid {fg}33;font-weight:400}}
    .typ{{font-size:25px;opacity:.6;padding-top:12px}}
    .addr{{position:absolute;top:2232px;left:92px;font-size:34px;font-weight:400;opacity:.9}}
    .rec{{position:absolute;top:2222px;right:92px;border:2px solid {fg};border-radius:40px;
         padding:16px 34px;font-size:26px;font-weight:700;letter-spacing:.1em}}
    .bar{{position:absolute;left:92px;bottom:92px;background:#fff;padding:18px 20px 10px;border-radius:6px}}
    .bar img{{display:block;height:116px}}
    .bar span{{display:block;text-align:center;font-size:23px;color:#111;letter-spacing:.18em;padding-top:8px}}
    .kge{{position:absolute;right:92px;bottom:104px;font-size:96px;font-weight:800;letter-spacing:-.03em}}
    .kge i{{font-style:normal;font-size:52px;font-weight:400;padding-left:10px}}
    </style></head><body>
    <img class="logo" src="data:image/png;base64,{logo}">
    <div class="name">{c['name']}</div>
    <div class="desc">{c['desc']}</div>
    <div class="about">{k['about']}</div>
    <div class="card">
      <div class="col">
        <h4>INGREDIENTS</h4><p>{k['ing']}</p>
        <h4>ALLERGY ADVICE</h4><p>For allergens, see ingredients in <b>bold</b>. Packed in a facility that also handles other tree nuts and peanuts.</p>
        <h4>STORAGE</h4><p>Store in a cool, dry place away from direct sunlight. Once opened, reseal and use within 4 weeks.</p>
        <h4>BEST BEFORE</h4><p>See top of pack.</p>
      </div>
      <div class="col">
        <table><tr><th>Nutrition</th><th class="n">Per 100 g</th></tr>{rows}</table>
        <div class="typ">Typical values.</div>
      </div>
    </div>
    <div class="addr">regencyfoods.com</div>
    <div class="rec">RECYCLE WITH BAGS AT LARGE SUPERMARKETS</div>
    <div class="bar"><img src="data:image/png;base64,{BARCODE}"><span>5 012345 678900</span></div>
    <div class="kge">1 kg<i>e</i></div>
    </body></html>'''


def make_barcode():
    """A plain EAN-13-looking bar field. Decorative, as on the approved back."""
    rnd = random.Random(11)
    w, h, x = 760, 150, 0
    im = Image.new('L', (w, h), 255)
    px = im.load()
    while x < w - 6:
        bw = rnd.choice([3, 3, 4, 6, 8])
        for xx in range(x, min(x + bw, w)):
            for yy in range(h):
                px[xx, yy] = 0
        x += bw + rnd.choice([3, 4, 6, 8])
    buf = io.BytesIO(); im.convert('RGB').save(buf, 'PNG')
    return base64.b64encode(buf.getvalue()).decode()


BARCODE = make_barcode()


# ---------------------------------------------------------------- compositing

def fit_cover(im, size):
    tw, th = size
    s = max(tw / im.width, th / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return im.crop(((im.width - tw) // 2, (im.height - th) // 2,
                    (im.width - tw) // 2 + tw, (im.height - th) // 2 + th))


def compose_front(nut, base_png, over_png):
    c = C11[nut]
    mask = Image.open(f'{SRC}/window-mask-{nut}.png').convert('L')
    base = Image.open(base_png).convert('RGB').resize(mask.size, Image.LANCZOS)
    nutsim = Image.open(NUTS[nut]).convert('RGB')

    m = np.array(mask)
    hard = Image.fromarray((m > 128).astype(np.uint8) * 255)
    # Fit the photo to the APERTURE, not to the whole panel: covering the panel upscales the
    # source ~1.9x and leaves six giant nuts in the window instead of a full field of them.
    ys, xs = np.where(m > 128)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    field = Image.new('RGB', mask.size, c['bg'])
    field.paste(fit_cover(nutsim, (x1 - x0, y1 - y0)), (int(x0), int(y0)))
    base.paste(field, (0, 0), hard)

    over = Image.open(over_png).convert('RGBA').resize(mask.size, Image.LANCZOS)
    base.paste(over, (0, 0), over)
    base.save(f'{OUT}/pouch-{nut}-front.png')
    return base.size


def recolour_side(nut):
    """Plain gusset: the original's fold shading, recoloured. No text on the sides."""
    im = np.array(Image.open(f'{SRC}/pouch-{nut}-side.png').convert('RGB')).astype(np.float64)
    lum = im @ np.array([0.2126, 0.7152, 0.0722])
    keep = lum > 8                       # the black silhouette stays black
    base = np.percentile(lum[keep], 90)  # the lit face lands ON the ground colour
    gain = np.clip(lum / base, 0.0, 1.15)[..., None]
    rgb = np.array([int(C11[nut]['bg'][i:i + 2], 16) for i in (1, 3, 5)], float)
    out = np.clip(gain * rgb, 0, 255)
    out[~keep] = 0
    Image.fromarray(out.astype(np.uint8)).save(f'{OUT}/pouch-{nut}-side.png')


def carry_edges(nut, kind, w, h):
    """The Blender UV expects the black bleed border the original textures carry."""
    old = np.array(Image.open(f'{SRC}/pouch-{nut}-{kind}.png').convert('RGB'))
    new = np.array(Image.open(f'{OUT}/pouch-{nut}-{kind}.png').convert('RGB').resize((old.shape[1], old.shape[0])))
    blk = old.sum(axis=2) == 0
    e = np.zeros_like(blk); k = 160
    e[:k, :] = 1; e[-k:, :] = 1; e[:, :k] = 1; e[:, -k:] = 1
    new[blk & (e == 1)] = 0
    Image.fromarray(new).save(f'{OUT}/pouch-{nut}-{kind}.png')


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for nut in C11:
            fw, fh = Image.open(f'{SRC}/pouch-{nut}-front.png').size
            bw, bh = Image.open(f'{SRC}/pouch-{nut}-back.png').size
            for tag, html, size in (('front-base', front_html(nut), (fw, fh)),
                                    ('front-over', front_html(nut, True), (fw, fh)),
                                    ('back', back_html(nut), (bw, bh))):
                pg = await br.new_page(viewport={'width': size[0], 'height': size[1]},
                                       device_scale_factor=1)
                await pg.set_content(html)
                await pg.wait_for_timeout(350)
                await pg.screenshot(path=f'/tmp/{nut}-{tag}.png',
                                    omit_background=(tag == 'front-over'))
                await pg.close()
            compose_front(nut, f'/tmp/{nut}-front-base.png', f'/tmp/{nut}-front-over.png')
            Image.open(f'/tmp/{nut}-back.png').convert('RGB').save(f'{OUT}/pouch-{nut}-back.png')
            recolour_side(nut)
            carry_edges(nut, 'back', bw, bh)
            for f in ('window-mask', 'window-shade'):
                Image.open(f'{SRC}/{f}-{nut}.png').save(f'{OUT}/{f}-{nut}.png')
            print('built', nut)
        await br.close()

asyncio.run(main())
print('done ->', OUT)
