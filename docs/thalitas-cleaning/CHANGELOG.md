<!--
  CHANGELOG — Thalita’s Cleaning
  Author: Dangelo Marques (GitHub: danmarques127-sys)
-->

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:FFFFFF,35:FFE2F0,70:FF5AA5,100:FFFFFF&height=240&section=header&text=Thalita%E2%80%99s%20Cleaning&fontSize=54&fontColor=111827&animation=fadeIn&fontAlignY=38&desc=Production%20static%20website%20%E2%80%A2%20SEO-first%20%E2%80%A2%20Performance-focused%20%E2%80%A2%20Accessibility-aware&descAlignY=64&descSize=18" />
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&pause=900&color=FF5AA5&center=true&vCenter=true&width=980&lines=Client-grade+static+site+for+a+real+cleaning+business;Engineered+for+SEO%2C+speed%2C+and+reliability+on+Apache%2FcPanel;Pink+%26+White+theme+with+floral+presentation+for+GitHub;No+frameworks.+No+build+step.+Just+clean+delivery." />
</p>

<p align="center">
  <a href="https://thalitascleaning.com"><img src="https://img.shields.io/badge/Production-Live-FF5AA5?style=for-the-badge&logo=vercel&logoColor=white" /></a>
  <a href="https://danmarques127-sys.github.io/thalitas-cleaning/"><img src="https://img.shields.io/badge/GitHub%20Pages-Preview-111827?style=for-the-badge&logo=github&logoColor=white" /></a>
  <a href="https://github.com/danmarques127-sys"><img src="https://img.shields.io/badge/Author-DaNgelo%20Marques-FFFFFF?style=for-the-badge&logo=github&logoColor=FF5AA5" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Theme-Pink%20%26%20White-FFE2F0?style=for-the-badge&labelColor=FF5AA5&color=FFE2F0" />
  <img src="https://img.shields.io/badge/Brand-Floral%20Identity-FFFFFF?style=for-the-badge&labelColor=FF5AA5&color=FFFFFF" />
  <img src="https://img.shields.io/badge/Hosting-Apache%20%2F%20cPanel-111827?style=for-the-badge&logo=apache&logoColor=white" />
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:FFFFFF,50:FF5AA5,100:FFFFFF&height=2&section=header" />
</p>

---

## [v2.1.0] — Client photo library and before/after
**Release date:** 2026-12-15 · **Status:** not deployed to production

### Added
- 30 photos from the client's Google Drive folder ("01 Material bruto"), resized and stripped of metadata. The "Comercial" subfolder was not used.
- Before/after pairs (`[[before_after]]`, data in `BEFORE_AFTER`): 3 on the home page, 6 on Deep Cleaning.
- Photo galleries and before/after pairs are swipe carousels with arrows below 1180 px; desktop keeps the grid.
- Commercial page: band introducing Thalita's Commercial Cleaning (green and gold). Its button opens the contact page (`COMMERCIAL_URL`).
- Four blog articles: ceiling fans and lights, soap scum, post-construction checklist, office cleaning checklist.
- New photos in the home, Residential, Move-In/Move-Out and Post-Construction galleries.

### Changed
- Phones and tablets: sections are centred, service cards are a carousel, and carousels show whole items only (1 on phones, 2 on tablets).
- "Light commercial" is now "commercial cleaning" across the site.

### Fixed
- Blog page: card titles were oversized and underlined; they now match the cards on the other pages.
- Mobile menu was cut to the height of the header; it now opens full height and slides in from the right.
- Desktop sub-menus no longer close while the pointer moves from the button to the options.
- `build.py` and `optimize_images.py` now write UTF-8 with LF on Windows too, so a local build no longer alters unrelated files. `build.py` now needs Python 3.10+.

---

## [v2.0.0] — Full rebuild of the residential site
**Release date:** 2026-12-15 · **Status:** committed to GitHub `main`; **not deployed** to production (cPanel upload pending owner approval)

### Added
- Generated static site: `site-src/thalitas-cleaning/build.py` (Python standard library only) renders 23 pages with one shared header, footer and head. The output is committed in `thalitas-cleaning/`.
- New pages: Deep Cleaning, Post-Construction Cleaning, Service Areas, a static Blog index (`blog/`), and a 404 page.
- Blog: 8 articles migrated to `blog/<slug>.html` as static HTML, each with BlogPosting JSON-LD and its original publish date. The v1 pages built them with JavaScript.
- Home: hero with Thalita's photo, quote form near the top, trust strip, service cards, numbered "why us", founder video (privacy-friendly YouTube facade), process timeline, real-work gallery, offline town/ZIP coverage checker, review links, FAQ (8 questions, FAQPage JSON-LD) and a final CTA.
- SEO: unique title and description per page, canonical `https://www.thalitascleaning.com/…`, Open Graph and Twitter cards with 1200×630 images, JSON-LD (HouseCleaningService, WebSite, WebPage, BreadcrumbList, Service, FAQPage, Blog, BlogPosting), `sitemap.xml` with lastmod, `robots.txt`.
- Favicon set (`favicon.ico` 16/32/48, PNG 16/32/180/192/512, maskable 512) and `site.webmanifest`.
- Self-hosted variable fonts (Fraunces, Manrope; OFL). Google Fonts is no longer used.
- Image pipeline (`tools/optimize_images.py`): EXIF orientation fix, WebP 800/1600 with `srcset`, explicit width and height, lazy loading. Image weight went from about 53 MB to about 9 MB.
- Contact form via Formspree (`xldoogpg`), with a honeypot, a minimum fill time, client-side validation and a `generate_lead` GA4 event.
- `.htaccess`: HTTPS + `www` canonical host, 301s from every v1 URL (posts, listings, `/seo/*`, `/icons/*`, logos), 10-minute HTML cache, 1-year immutable cache for assets, Brotli/Deflate compression, nosniff, Referrer-Policy, Permissions-Policy, X-Frame-Options, HSTS (no preload), and dotfile and source blocking.
- GA4 contact-intent events: `click_to_call`, `whatsapp_click`, `email_click`, `directions_click`, `review_link_click`, `coverage_check`, in addition to `generate_lead`.
- Google reviews now open the verified Business Profile (Place ID `ChIJu-Jv1CBBEkgRWT2qPus4lLc`), and a "Leave us a Google review" link was added.
- Credentials shown as text: "ISSA Member" and "OSHA-Trained Team" (no third-party logos); `memberOf` ISSA in the JSON-LD.
- All photos used on the site, including the two that look like stock, belong to the business (confirmed by the owner on 2026-12-15).
- CI: build-sync check, blocking offline internal-link check (lychee), and a non-blocking external-link report.

### Fixed
- Wrong phone number (774) 520-7848 removed everywhere. The only number is now (774) 581-8037.
- Broken asset paths on Contact Us. The hCaptcha with a placeholder sitekey that blocked submissions was removed.
- Missing title/description on two posts. Missing H1 on Residential and Move-In/Move-Out.
- GA4 `G-VG5LYYPR54` now loads on every page. In v1 it was missing on some pages.
- Removed `bath-hero.png`, which is another company's logo ("Eternal Trust").

### Changed
- Testimonials that looked like sample text (Sarah Johnson, Michael Rivera and others) are **no longer published**. They were replaced by links to the real Google, Thumbtack and Facebook reviews.
- The Google Tag Manager container (GTM-PZG4CD8X, home page only in v1) was removed to avoid double-counting GA4. Decision (2026-12-15): it stays out until tags beyond GA4 are needed; see ARCHITECTURE.md › Analytics.
- Commercial-brand photos moved to `archive/commercial-photos/`. Unused v1 images and icons moved to `archive/v1-original-assets/`.

### Removed
- `assets/css/style.css`, `assets/js/script.js`, `seo/` folder, v1 post and listing pages. All of them are covered by 301 redirects.

### Not validated (see ARCHITECTURE.md › Open items)
- The claims "Licensed", "OSHA", "ISSA/GBAC" and "Workers' Comp" are kept from v1. The owner confirmed them on 2026-12-15; the developer did not see the documents.
- Six post dates (2025-11-01) are inferred from the v1 sitemap.

---

## [v1.0.0] — Initial Production Release  
**Release date:** 2025-01-XX

### ✨ Added
- Full multi-page static website structure
- SEO-first HTML (semantic markup, metadata, sitemap, robots)
- Responsive layout with mobile-first approach
- Pink & white brand identity aligned with business visuals
- GitHub Pages preview environment

### ⚡ Performance
- Optimized asset organization under `/assets`
- Apache cache policy via `.htaccess`
- Reduced JavaScript footprint (vanilla only)

### 🗂️ Architecture
- Predictable static routing (`index.html`, `services.html`, etc.)
- Flat asset structure (no nested `images/` or `icons/`)
- Documentation added under `/docs` (architecture + repo hygiene)

### 🧹 Repository Hygiene
- `.gitignore` hardened for production use
- Clear README with live links, stack, and deployment notes
- CHANGELOG introduced to track meaningful releases

---

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:FFFFFF,60:FF5AA5,100:FFFFFF&height=120&section=footer" />
</p>
