# PriceBlock
The trade price first: the ex. VAT price large, the inc. VAT price small underneath.

- Product page: 42px weight 800 (`price-pd`); rows: 23px weight 800 (`t3`).
- The second line reads "£X.XX inc. VAT" in `t0`, `ink-3`. Don't prefix the big price with "ex. VAT". Show the inc. VAT line on every product, even when the store's figure is the same (zero-rated food).
- A sale shows the old ex. VAT price struck through above, in `ink-3`.
- Prices come only from BigCommerce. Never type or round a price by hand.
