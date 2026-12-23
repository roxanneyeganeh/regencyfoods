# C11 — Textwall (inverted dark colourway)

**Approved 21 December 2026.** That exact state is on the branch `approved/packaging-c11`
(commit `655f01f`). `main` moves on; that branch does not.


The chosen packaging direction. Everything needed to rebuild the artwork and the
renders lives here, so nothing depends on a working directory surviving.

## Colourway
Each pack is its own pale tint printed on its own dark ground.

| pack | ground | tint |
|---|---|---|
| Almond | `#4A2A14` | `#F4C7A1` |
| Pecan | `#5A1F2A` | `#E9A8A0` |
| Pistachio | `#1E2F55` | `#BFD3E8` |

## Rules this artwork obeys
- The wordmark is **artwork**, never typed. "Regency" / "Regency Foods" is never set as text.
- The window keeps the **original oval** — the shape of the logo's O. It is composited
  through `window-mask-*.png`, which is unchanged from the original pack, so it cannot drift.
- The descriptor text is the original wording, unchanged, and appears on every pack.
- **No rule / horizontal line** anywhere on the pack.
- Gussets carry no text.
- "1 kg" appears once, in the circle — not repeated in the footer.
- No green anywhere.
- The descriptor woven into the wall is set a shade DEEPER than the nut name — the tint
  mixed 20% back toward the pack's own ground. It is never the same colour as the name.
- `est. 1995` comes from the logo artwork and is never set as type as well.
- The aperture has NO keyline. It is a clean cut; a hairline round it crosses the 1 kg badge.
- The 1 kg badge is 320px across with its centre at 82% of the width and 56% of the height,
  measured off the approved pack front-on against the window's known texture coordinates.
- The wall's text box wraps far wider than the pack (5200px on an 1800px panel) so no line
  can end inside the visible width and leave a bare strip down the right edge.
- The 1 kg badge is OPAQUE. Measured on the approved pack it reads the same over the dark
  wall as over the nuts, to within 1/255 - nothing shows through it. Its fill is the pack's
  tint lifted 8% toward white, which is the ~5% it sits brighter than the wall text beside it.
- The badge sits INSIDE the aperture, tucked into its top right: 340px across, centred at
  (1450, 1570) in texture space, crossing the aperture's top edge at its right end. It does
  sit mostly in the nuts, with its top on the wall.

## scripts/
- `c11.py` — builds all nine pack textures. Fronts and backs are drawn as HTML and shot with
  Playwright; the nut photo is composited through the original window mask afterwards; the
  gussets are the original artwork recoloured, so the fold shading survives.
- `scene.py` — the Blender pipeline (pack geometry, window material, rig helpers).
- `art.py` — the art-direction stills: five background treatments across eight compositions.
- `LibreFranklin.ttf` — the face the artwork is set in, vendored so a rebuild needs no network.

Rebuild: `python3 scripts/c11.py`, then `blender-python scripts/art.py` (add `FINAL=True`
for full resolution).

## tex/
The nine pack textures plus the window mask and shade maps, at the sizes `scene.py` expects.

## stills/
Art-direction previews. See the table in `art.py` for the backdrop values.

## Art direction

`C11-ten-directions.png` is the contact sheet: ten approaches, one hero still each.
`stills/` holds all eighteen renders at preview resolution.

| # | direction | still |
|---|---|---|
| 01 | Studio bone | A1-trio-bone |
| 02 | Hard sun | B2-almond-colonnade |
| 03 | Graphite | A2-pecan-graphite |
| 04 | Ink, rim-lit | A5-pistachio-ink |
| 05 | Tonal monochrome | A8-pistachio-tonal |
| 06 | Warm stone | A7-row-stone |
| 07 | Overhead flat lay | B3-shingles-stone |
| 08 | Retail repetition | B1-pecan-wall |
| 09 | Architectural crop | B8-almond-monolith |
| 10 | Poster, negative space | B9-horizon-bone |

The other eight stills are second examples within those directions: A3 and B6 (flat lay),
A4 (tonal macro), A6 (bone pair), B4 (stack), B5 (bank), B7 (cascade into the dark),
B10 (tonal pairs).

Backdrop values: bone `#EDE7DD`, graphite `#2B2B2E`, stone `#B3AC9E`, ink `#101012`,
tonal almond `#6E4228`, tonal pecan `#7A2E3B`, tonal pistachio `#2C4473`.

These are previews at half resolution, for choosing a direction. Final renders come after.

## Art direction, second pass

The first ten were ten lighting setups on a seamless sweep. `C11-ten-directions-v2.png` is
the replacement: ten pictures built on an idea each, several using no sweep at all.

| # | direction | still |
|---|---|---|
| 01 | Type overspill — backdrop printed with the pack's own wall | C1-type-overspill |
| 02 | Colour field — flat pale over flat dark, hard horizon | C2-colour-field |
| 03 | Shadow rake — sun 16° up, shadows 3.5× pack height | C3-shadow-pattern |
| 04 | Skyline — five stacks of different heights, floor level | C4-skyline-ink |
| 05 | Mirror — polished floor, pack and reflection | C5-mirror-ink |
| 06 | Colour chart — nine on a grid, orthographic, flat lit | C6-colour-chart |
| 07 | Macro: seal — crimp, shoulder, film | C7-macro-seal |
| 08 | Scale — one pack small under a large field of its own colour | C8-scale-tonal |
| 09 | Tumble — eight dropped in a heap, from above | C9-tumble-bone |
| 10 | Split light — split wall, one warm side and one cool | C10-split-light |

`wallbg.py` builds the type-overspill backdrops (`tex/bg-wall-*.png`) from the same stream,
tints and typeface as the pack, so the wall behind and the wall on the pack cannot drift
apart.

## Art direction, third pass — the one to build on

`C11-flat-fields.png`. Narrowed to the family that worked (08, 09, 10 of the second pass):
flat colour fields, hard blocking, no sweep.

Two craft changes sit behind all ten and should carry into any future render:

- **The film is matte.** It was roughness 0.30 with a clearcoat, which under any light turns
  the face into a soft mirror, flattens the typography and washes the ground colour. It now
  runs at 0.66 with the coat off. The window pane stays glossy at 0.09, because that part
  really is a plastic sheet. `art4.matte()` does this; call it on every pack.
- **Backgrounds are emissive**, at strength `2 ** -exposure`, so a field renders as exactly
  its own hex value edge to edge instead of carrying a lighting gradient and a vignette.
  `art4.flat_mat()`. Floors stay lit, so the pack still casts a real contact shadow.

D1 horizon · D2 split · D3 triptych · D4 tone on tone · D5 off-centre · D6 low horizon ·
D7 stand and lie · D8 heap · D9 row and shadow · D10 diagonal

## Art direction, fourth pass — staged

`C11-staged.png`, from `scripts/art5.py`. Plinths, props, coloured gels and gobos, after the
flat-field set was judged too safe. Matte film and flat fields carry over; everything else
here is set building.

F1 gels on stone · F2 slat light · F3 halo · F4 stepped plinths · F5 lit glass ·
F6 steel disc · F7 sphere still life · F8 drape · F9 neon strip · F10 column

Staging kit in `art5.py`, reusable: `box`, `cylinder`, `sphere`, `torus`, `glassmat`,
`emit`, `slats`. Two things worth knowing before reusing them:

- A gobo must be invisible to camera rays or it simply stands in front of the lens.
  `slats()` sets `visible_camera`, `visible_diffuse` and `visible_glossy` to False.
- A strong key straight onto the window pane blows it to white, because the pane is the one
  glossy part of the pack. Keep keys under about 200W where the pane faces the light, or
  move the light off axis.

An arch built from box segments stair-steps at any segment count; it was dropped for the
steel disc rather than patched further.

## Art direction, fifth pass — from reference

`scripts/art6.py`. Built after the user supplied reference (tolp, GUT, SNACK/BANANA by Con
Papers, SNUG, CURAME, HVERDAG, residue). What those all share, and what the first forty
renders did not:

- Saturated colour, two or three in one frame, meeting at hard corners — not one tasteful
  ground. `corner()` builds the two-wall-plus-floor set that does this.
- Packs tilted, leaning, stacked off-axis, tumbling. Rarely standing straight.
- Props: paper ovals (the logo's shape), scalloped die-cut discs, wavy ceramic blobs, in
  accent colours. `pill()`, `scallop()`, `blob()`.
- Overlapping sheets of coloured paper as the ground rather than a seamless. `paper_sheets()`.
- Repetition to the frame edge so the pack becomes a pattern.

Accent grounds, chosen to be nothing like the pack colours, and no green anywhere:
pink `#FF4D8D`, coral `#FF7A66`, tangerine `#FF6B2C`, lilac `#B79BE8`, blue `#2B4DE8`,
butter `#FFD24A`, cream `#F6EFE2`, sky `#9FC6F0`, plum `#6B2B5A`.

G1 corner tumble · G2 stack tower · G3 flat lay with props · G4 wall of packs ·
G5 scallop plinth · G6 falling · G7 pile crop · G8 pill forest · G9 diagonal grid ·
G10 lean pair

## The spin film

`scripts/spin_c11.py` renders it: 102 frames, one unbroken linear 360 in 3.4s at 30fps, six
cuts locked to the rotation, 1920x1080. It reads the textures in `blend/tex`, which are what
`scripts/c11.py` writes, so the film always carries whatever the artwork currently is.

Two things it does NOT inherit from the old spin rig in `scene.py`:

* **No green.** The old rig stood the pecan pack on `#44AF5D`. There is no green anywhere in
  this brand. Each pack now stands on a ground from the range's own palette: almond on
  pistachio navy, pistachio on almond's peach, pecan on pistachio's pale blue.
* 1920x1080, not 1280x720.

`C11-spin-SUPERSEDED-old-artwork.mp4` is kept only so nobody mistakes it for the real thing.
It predates the artwork being fixed: it has type running up the side gussets and the old
back. **The gussets carry no type.** The approved front and back are `C11-APPROVAL-flat.png`
in this folder - check any film against that file, not against memory.
