# BigCommerce theme — live backup

`theme/live/` is a complete copy of every file in the theme that is live on regencyfoods.com,
pulled from BigCommerce's own file store (store 0evtp, theme version 911e1ad0-c7d0-013f-5699-766b71d193ac).

## Emergency revert (fastest)

BigCommerce admin → Storefront → Themes → theme library → **"LIVE BACKUP 2026-12-07 pre-SEO (do not edit)"** → Apply theme.
That copy was made in BigCommerce at the same time as this commit and matches the branch `backup/live-2026-12-07-pre-seo` (commit 5cc7e1d).

## Revert a single file

Open the file in `theme/live/`, copy its contents into the same path in
Storefront → Themes → Edit theme files, and Save & apply.

## Re-upload the whole theme

Zip the contents of `theme/live/` (so `config.json` is at the top level of the zip) and use
Storefront → Themes → Upload theme, then Apply.

## History

| Branch | Date | What |
| --- | --- | --- |
| `backup/live-2026-12-07-pre-seo` | 2026-12-07 | Live theme before any SEO changes. Includes stock, basket, coupon, checkout and out-of-stock fixes made 5–7 Dec 2026. |
| `main` after commit "SEO batch 1" | 2026-12-07 | Structured data (Organization/WholesaleStore, WebSite, CollectionPage, Product+Offer, BreadcrumbList), Open Graph/Twitter tags, noindex on search + basket, logo H1→div, menu links straight to pages, Product availability synced from live stock. Files: templates/layout/base.html, pages/product.html, pages/search.html, pages/cart.html, components/common/header.html. |
