# Thalita's Cleaning: websites monorepo

This repository holds the websites of **Thalita's Cleaning LLC**, a family-owned residential and commercial cleaning company in Marlborough, MA, serving Greater Boston and MetroWest.

| Folder | What it is | Status |
|---|---|---|
| `thalitas-cleaning/` | **Public site** for www.thalitascleaning.com: static HTML, CSS and JS, ready to upload to Apache/cPanel | v2.1.0 (2026-12-15) |
| `site-src/thalitas-cleaning/` | Sources of that site: page and post templates, the builder (`build.py`), original photos, coverage data | v2.1.0 |
| `tools/` | Maintenance scripts: image pipeline and coverage-data generator | v2.1.0 |
| `docs/thalitas-cleaning/` | `ARCHITECTURE.md`, `CHANGELOG.md`, `README-v1.md` (historical notes) | |
| `docs/branding/` | Brand assets. **Do not edit.** | |
| `archive/` | Retired files kept for reference only (commercial photos, v1 images and icons). Never deployed. | |
| `thalitas-commercial-cleaning/` | Planned second site (commercial brand, green and gold). **Not started.** | planned |

The residential site uses the rosé identity (`#C16E7A`, `#A15363`, gold `#C9A14A`, background `#FDEBE7`, ink `#1E1E24`). The Commercial brand (green and gold) appears only in the "Meet Thalita's Commercial Cleaning" band on `commercial.html`.

## Official contact data (single source: `BIZ` in `build.py`)

- Phone and text: (774) 581-8037. WhatsApp: https://wa.me/17745818037
- Email: cleaningthalitas@gmail.com
- Address: 229 Hudson St, Marlborough, MA 01752
- Hours: Monday to Friday, 8am to 6pm
- Area: Greater Boston and MetroWest: Middlesex, Norfolk and Suffolk Counties. Nearby towns are accepted case by case, with a travel fee.

## Building

The generated HTML is committed, so the server needs no build step. After you edit sources:

```bash
# 1) only if you add or replace photos in site-src/thalitas-cleaning/images/  (needs Pillow)
pip install Pillow
python3 tools/optimize_images.py          # WebP 800/1600, OG images, favicons -> thalitas-cleaning/assets

# 2) only if the service-area town list changes  (needs the "zipcodes" package)
pip install zipcodes
python3 tools/make_coverage_data.py       # -> site-src/thalitas-cleaning/coverage.json

# 3) always: rebuild the pages (Python standard library only)
python3 site-src/thalitas-cleaning/build.py   # -> thalitas-cleaning/*.html, blog/, sitemap.xml, robots.txt, site.webmanifest

# preview locally
cd thalitas-cleaning && python3 -m http.server 8000
```

CI (`.github/workflows/link-check.yml`) rebuilds the site and fails if the committed output is stale. It also fails on any broken internal link or anchor. External links are reported but do not block the build.

## Deploying

Upload the **contents** of `thalitas-cleaning/` to the web root (`public_html`), including the hidden `.htaccess`. Do not upload `site-src/`, `tools/`, `docs/` or `archive/`. The `.htaccess` forces HTTPS and `www`, sends 301 redirects from every v1 URL, and sets cache and security headers. See `docs/thalitas-cleaning/ARCHITECTURE.md`.

## License

Code: see `LICENSE`. Photos, logos and brand assets belong to Thalita's Cleaning LLC. Fonts (Fraunces, Manrope) are under the SIL Open Font License; the licence texts are in `thalitas-cleaning/assets/fonts/`.
