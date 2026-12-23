# QuantityStepper
A − / number / + control that sits immediately left of every Add to Cart, wherever a product appears.

- Rows, cards and the basket use 36px (`.stp`); the product page uses 44px (`.stp--lg`) to match its button.
- Ink 1px outline (`outline` shadow), 2px radius, buttons hover to `tint`, the number in bold.
- **Stock limit**: + stops at the quantity BigCommerce has in stock, and typing a bigger number is clamped. When the limit is hit, show the plain inline note under the row in `cut`: "Only N left in stock — that's all we have right now." Never a pop-up, never a grey alert box, never "maximum purchasable quantity".
- Provide: the product id and the live stock figure; the stepper updates the Add to Cart link's quantity.
