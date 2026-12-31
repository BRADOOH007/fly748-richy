# Fly748 — mirror build (Richy)

Static mirror of fly748.com with advanced SEO. No build framework: a Python
generator renders all pages with shared header/footer and per-page SEO head.

## Regenerate pages
```
python scripts/build.py
python scripts/make_favicon.py   (only when logo/favicon changes)
```
Edit content in `scripts/build.py` (pages, schedules, fleet specs, FAQs),
then re-run. CSS lives in `css/styles.css`, behavior in `js/main.js`.

## Pages (19)
Home (booking widget → WhatsApp enquiry), Mombasa, Ukunda, Schedule,
About Us, Fleet, CSR, Baggage, Unaccompanied Minors, Expectant Mothers,
Special Assistance & Pets, Firearms, Press Room, Contact, Book,
Terms, Privacy, Group Fares, Rewards.

## SEO
- Unique title/meta/canonical per page; OG/Twitter cards; hreflang en-KE
- JSON-LD: Airline, WebSite, BreadcrumbList everywhere; FAQPage on home;
  Airport schema on destination pages
- `sitemap.xml` (with image entries), `robots.txt`, `_headers`, manifest
- Clean root slugs with `_redirects` from Shopify `/pages/*` paths

## Deploy (Cloudflare Pages)
```
python scripts/build.py
npx wrangler pages deploy . --project-name=fly748-richy --branch=main
```
Canonical domain is set in `scripts/build.py` (`SITE`) — update it to the
production domain before deploying to a custom domain.
