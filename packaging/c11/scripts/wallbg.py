"""Backdrop artwork: the pack's own Textwall, set huge, for the set behind the pack.

The point of C11 is that the type is a surface, not a label. If the wall carries on past the
pack and onto the wall behind it, the pack stops being an object photographed against a
background and becomes a crop out of one continuous printed thing.
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c11 import C11, FACE, wall_stream, mix, DESC     # same stream, same tints, same face

OUT = '/home/claude/blend/tex'
W, H = 3200, 2000


def html(nut, scale=1.0, ground=None, ink=None):
    c = C11[nut]
    bg = ground or c['bg']
    fg = ink or c['fg']
    stream = wall_stream(c['name'], c['desc'], n=1400, seed=19)
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    {FACE}
    *{{margin:0;padding:0;box-sizing:border-box}}
    html,body{{width:{W}px;height:{H}px;overflow:hidden}}
    body{{background:{bg};font-family:LF,Arial,sans-serif;color:{fg}}}
    .wall{{position:absolute;top:-80px;left:-120px;width:{int(W * 2.4)}px;
          font-size:{int(96 * scale)}px;line-height:1.08;font-weight:800;
          letter-spacing:-.022em;word-spacing:.11em;text-transform:uppercase}}
    .wall em{{font-style:normal;color:{mix(fg, bg, 0.20)}}}
    </style></head><body><div class="wall">{stream}</div></body></html>'''


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for nut in C11:
            for tag, kw in (('wall', {}),
                            ('wallpale', dict(ground=mix(C11[nut]['fg'], '#FFFFFF', 0.55),
                                              ink=C11[nut]['bg']))):
                pg = await br.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
                await pg.set_content(html(nut, **kw))
                await pg.wait_for_timeout(300)
                await pg.screenshot(path=f'{OUT}/bg-{tag}-{nut}.png')
                await pg.close()
            print('backdrop', nut)
        await br.close()

asyncio.run(main())
print('done ->', OUT)
