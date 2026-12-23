Regency Foods is a London food wholesaler, trading since 1995 from 2 Streakes Field Road, NW2 7GD, and delivering next day to professional kitchens and home cooks across the UK. The brand reads like a well-kept trade price list: square, plain, exact, with one confident red for the action and Prussian ink for everything else.

## Voice and copy

Write the way a good account manager talks on the phone: short, specific, helpful, never salesy.

- Lead with what the customer gets. The homepage line is "Premium quality goods, at your door tomorrow." and the supporting line is "From everyday essentials to premium ingredients, we supply professional kitchens and home cooks across the UK, next day from our North London hub."
- Use British English and pounds: "colour", "£14.17", "24 x 500ml".
- Headings and labels in sentence case: "Your order", "Bought with this", "You may also like", "Featured lines", "Best sellers". Buttons keep the store's title case: "Add to Cart", "Check out", "Keep shopping".
- Say exactly what's true and stop. Stock: "In stock", "Out of stock", "Only 2 left in stock — that's all we have right now." Bulk prices: "Order 50 or more — £7.99 each. The bulk price is applied automatically in your basket once you reach that quantity."
- Never invent figures, reviews, delivery promises or product facts. Every product name, price, SKU, description and nutrition table comes from BigCommerce exactly as stored. If the live store doesn't have it, the site doesn't show it.
- No emoji, no exclamation marks in interface copy, no "Uh oh".

## Logo

Use the Regency Foods wordmark: "REGENCY FOODS" with the two Os joined into one long pill, and "EST. 1995" beneath. It comes in two lockups (assets › Logos):

- **Wordmark** (`regency-wordmark-ink.png`) for headers, documents and anything wide.
- **Stacked** (`regency-stacked-ink.png`) for square spaces: social avatars, packaging panels, the footer on narrow screens.

Set it in `ink` on `paper` or `cream`, or in white (`-white` files) on the `band`. Never recolour it red, gold or green, never outline, stretch or add effects, and keep clear space of at least the height of the pill on every side.

## Colour

Prussian ink and Regency red on warm white. Colour does a job; it is never decoration.

- Page ground is `cream`; everything you read or buy from sits on a `paper` surface on top of it (product lists, the buy panel, the basket, cards). This white-on-cream layering is the site's main structure.
- Text is `ink`, with `ink-2` for secondary copy and `ink-3` for meta (SKU, brand, inc. VAT, breadcrumbs).
- `add` (Regency red) is the only action colour: Add to Cart, Check out, All categories, the basket count. Text on it is always `on-act` white. Hover is `add-d`.
- `band` (ink) carries the category rail and the footer, with `on-ink-2` text and `hi` gold for Promotions and link hover.
- `stock` green appears only as the "In stock" text. Nothing hovers green, nothing is filled green, no green links, prices or totals.
- `cut` red marks low or no stock; `cut-bg` behind it when it needs a label.

## Typography

One family: Libre Franklin (Google Fonts, weights 400, 600, 700, 800), falling back to Franklin Gothic, Helvetica Neue, Arial.

- Heavy and tight at the top: `hero` and `page-title` at weight 800 with negative tracking; `t4` for section headings.
- Product names in `t3` weight 700; row prices in `t3` weight 800; the product-page price in `price-pd`.
- Body in `t1` (15/24); meta and small print in `t0` (13/18).
- Uppercase only for short group labels in the `label` style with 0.08em tracking (menu groups, "Bulk buy", "Size").
- Use tabular figures for prices and totals.

## Layout and surfaces

- Content width up to `max` (1320px) with a `gut` (24px) gutter, 16px on phones. Nothing scrolls sideways at phone width.
- Surfaces are flat: `paper` on `cream`, separated by space, not shadows. The only shadow is the category menu dropping over the page (`menu`). Outlined controls use the 1px ink `outline`.
- Corners are square: `radius` (2px) on everything, `pill` only for the basket count.
- Rows, not tiles, for buying: the product row (photo, name, meta, price, stepper, button) is the core unit of category, search and related lists. Lists keep loading as the shopper scrolls.
- On the product page, the photo is left and a single white buy panel is right: title, price, bulk buy, options, stepper + Add to Cart, then description and nutrition inside the same panel.

## Product photography

- Photos are the supplier's pack shots on white. Always on a `paper` box, contained (never cropped), with an inner margin so the product never touches the box's top, bottom or sides.
- Image boxes are square: 104px in rows (72 on phones), 64px in the basket, 110px in the added-to-basket popup.
- Don't add badges, starbursts or price stickers over photos.
- The nut packaging renders are not part of this system; don't use them.

## Prices, stock and quantities

- Ex. VAT price large, "£X.XX inc. VAT" small beneath, on every product (see PriceBlock).
- Every product, wherever it appears, has a − / + stepper beside Add to Cart. The stepper stops at the quantity in stock and says so inline; out-of-stock products show a grey "Out of stock" button instead of Add to Cart.
- Delivery thresholds and free-delivery progress are not shown in the header or on product pages.

## Iconography

A small set of 1.7px line icons on a 24px grid with round caps and joins (assets › Icons): search, basket, account, phone, mail, chevrons, arrow, minus, plus, close, plus a filled gold star for review ratings. Draw them in `currentColor` inline so they take the text colour; the SVG files are exported in `ink`. Use 16px in buttons and the header, 14px beside text links. No emoji, no filled or two-tone icon styles.

## States

- Hover: links go `add` red; outlined controls fill `tint`; red buttons darken to `add-d`. No green, no colour swaps on menu links beyond what CategoryRail specifies.
- Focus: a solid 2px outline in `ink` (on red fills) or `add` (on inputs), offset 2px.
- Disabled / unavailable: `tint` fill with `ink-2` text, no hover.
- Messages appear inline as plain text where the problem is, never as pop-up alerts or boxed banners.
