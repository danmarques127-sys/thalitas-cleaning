#!/usr/bin/env python3
"""Static site builder for thalitas-cleaning (v2).

Why a builder: 15 pages + 8 articles must share one header, one footer and a
consistent <head> (SEO, Open Graph, JSON-LD, analytics). The output is plain
static HTML committed in ../../thalitas-cleaning/ — the server needs no build
step, and the site keeps working on Apache/cPanel and GitHub Pages.

Edit content in pages/*.html and posts/*.html, then run:
    python3 site-src/thalitas-cleaning/build.py
Never edit the generated HTML by hand: it is overwritten on the next build.

Standard library only (Python 3.10+).
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SITE = ROOT / "thalitas-cleaning"
IMAGES = json.loads((HERE / "image-manifest.json").read_text(encoding="utf-8"))
COVERAGE = json.loads((HERE / "coverage.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- settings
BUILD_DATE = "2026-12-15"          # sitemap lastmod / dateModified of pages
BASE = "https://www.thalitascleaning.com/"
GA_ID = "G-VG5LYYPR54"
COMMERCIAL_URL = "contact-us.html"  # target of the big button on commercial.html; swap for the commercial site's https:// address when it exists
GTM_ID = None                      # v1 had GTM-PZG4CD8X on the home only; see ARCHITECTURE.md
FORM_ACTION = "https://formspree.io/f/xldoogpg"
YOUTUBE_ID = "cY2G3dhW8qc"

BIZ = {
    "name": "Thalita's Cleaning LLC",
    "short": "Thalita's Cleaning",
    "phone_display": "(774) 581-8037",
    "phone_tel": "+17745818037",
    "phone_ld": "+1-774-581-8037",
    "whatsapp": "https://wa.me/17745818037",
    "email": "cleaningthalitas@gmail.com",
    "street": "229 Hudson St",
    "city": "Marlborough",
    "region": "MA",
    "zip": "01752",
    "maps": "https://www.google.com/maps/search/?api=1&query=229+Hudson+St%2C+Marlborough%2C+MA+01752",
    "hours_display": "Mon–Fri, 8 am – 6 pm",
    "area_display": "Greater Boston & MetroWest — Middlesex, Norfolk and Suffolk Counties, MA",
}
SOCIAL = [
    ("Facebook", "https://www.facebook.com/profile.php?id=61583193510755", "facebook"),
    ("Instagram", "https://www.instagram.com/cleaningthalitas", "instagram"),
    ("YouTube", "https://www.youtube.com/@ThalitasCleaningLLC", "youtube"),
    ("X", "https://x.com/cleanthalitas", "x"),
    ("Thumbtack", "https://www.thumbtack.com/profile/services/562867959339302929", "thumbtack"),
]
GOOGLE_PLACE_ID = "ChIJu-Jv1CBBEkgRWT2qPus4lLc"   # Google Business Profile "Thalita's Cleaning LLC", verified 2026-12-15
# Maps URLs API (documented): opens the exact Business Profile, where the reviews are
GOOGLE_REVIEWS = f"https://www.google.com/maps/search/?api=1&query=Thalita%27s+Cleaning+LLC&query_place_id={GOOGLE_PLACE_ID}"
GOOGLE_WRITE_REVIEW = f"https://search.google.com/local/writereview?placeid={GOOGLE_PLACE_ID}"

NAV = [
    ("Home", "index.html", None),
    ("About", None, [("Who We Are", "who-we-are.html"), ("Our Guarantees", "our-guarantees.html")]),
    ("Services", None, [
        ("Residential Cleaning", "residential.html"),
        ("Deep Cleaning", "deep-cleaning.html"),
        ("Move-In / Move-Out", "move-in-move-out.html"),
        ("Post-Construction", "post-construction-cleaning.html"),
        ("Commercial Cleaning", "commercial.html"),
    ]),
    ("Service Areas", "service-areas.html", None),
    ("Blog", "blog/index.html", None),
    ("Contact", "contact-us.html", None),
]

# ------------------------------------------------------------------- icons
_I = {
    "phone": '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.4 7.5 9.5 4.3-1.1 7.5-4.9 7.5-9.5V6z"/><path d="m9 12 2 2 4-4"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "play": '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
    "leaf": '<path d="M5 19c0-8 5-13 15-14-1 10-6 15-14 15"/><path d="M5 19c3-4 6-6 9-8"/>',
    "sparkle": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>',
    "home": '<path d="M4 11 12 4l8 7"/><path d="M6 10v10h12V10"/><path d="M10 20v-6h4v6"/>',
    "building": '<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2"/>',
    "box": '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="m3 7.5 9 4.5 9-4.5M12 12v9"/>',
    "hammer": '<path d="M14 6 9 11l4 4 5-5"/><path d="m11 13-7 7"/><path d="M13 4l7 7"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "user-check": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6"/><path d="m16 11 2 2 4-4"/>',
    "heart": '<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z"/>',
    "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4h6v3H9zM9 12h6M9 16h4"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    "map": '<path d="m9 4-6 2v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "facebook": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z" fill="currentColor" stroke="none"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="m10 9 5 3-5 3z" fill="currentColor"/>',
    "x": '<path d="M4 4l16 16M20 4 4 20"/>',
    "thumbtack": '<path d="M9 3h6l-1 6 3 3H7l3-3zM12 12v9"/>',
    "whatsapp": '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.8z"/><path d="M9 9.5c.5 2.5 2.5 4.5 5 5l1.2-1.2-2-1-1 .8a4 4 0 0 1-2-2l.8-1-1-2z" fill="currentColor" stroke="none"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{_I[name]}</svg>')


esc = lambda s: html.escape(s, quote=True)


# ------------------------------------------------------------------- paths
class Ctx:
    def __init__(self, path, root_relative=False):
        self.path = path
        self.depth = path.count("/")
        # 404.html is served by Apache at any URL depth, so it uses "/"-rooted paths.
        self.prefix = "/" if root_relative else "../" * self.depth

    def href(self, target):
        if target.startswith(("http", "mailto:", "tel:", "#")):
            return target
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            anchor = "#" + anchor
        if target == "index.html":
            return (self.prefix or "./") + anchor
        if target.endswith("/index.html"):
            return self.prefix + target[: -len("index.html")] + anchor
        return self.prefix + target + anchor


def url_for(path):
    if path == "index.html":
        return BASE
    if path.endswith("/index.html"):
        return BASE + path[: -len("index.html")]
    return BASE + path


# ------------------------------------------------------------------ images
def img(ctx, key, alt, sizes="100vw", cls="", eager=False, width_hint=None):
    entry = IMAGES[key]
    vs = sorted(entry["variants"].values(), key=lambda v: v["width"])
    largest = vs[-1]
    srcset = ", ".join(f'{ctx.href(v["src"])} {v["width"]}w' for v in vs)
    src = vs[0]["src"] if len(vs) > 1 else largest["src"]
    first = vs[0]
    attrs = [
        f'src="{ctx.href(src)}"',
        f'srcset="{srcset}"' if len(vs) > 1 else "",
        f'sizes="{sizes}"' if len(vs) > 1 else "",
        f'width="{first["width"]}" height="{first["height"]}"',
        f'alt="{esc(alt)}"',
        f'class="{cls}"' if cls else "",
        'fetchpriority="high"' if eager else 'loading="lazy"',
        'decoding="async"',
    ]
    return "<img " + " ".join(a for a in attrs if a) + ">"


def logo_img(ctx, key, alt, cls=""):
    v = IMAGES[key]["variants"]["x"]
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{ctx.href(v["src"])}" width="{v["width"]}" height="{v["height"]}" alt="{esc(alt)}">'


def og_image(key):
    return BASE + IMAGES[key]["og"]


# --------------------------------------------------------------- galleries
GALLERIES = {
    "home": [
        ("team/fridge-detail", "Thalita's Cleaning team member in a pink branded shirt detailing the inside of a refrigerator"),
        ("homes/open-kitchen", "Open kitchen and breakfast area after a recurring cleaning"),
        ("moveout/white-island-kitchen", "White kitchen with quartz island and shining hardwood floor"),
        ("homes/living-room", "Living room dusted, vacuumed and tidied"),
        ("work/glass-shower-cleaned", "Glass shower enclosure cleaned streak-free"),
        ("homes/primary-bathroom", "Primary bathroom with patterned tile floor after cleaning"),
        ("moveout/sunlit-great-room", "Empty great room with sunlight reflecting on clean hardwood floors"),
        ("homes/primary-bedroom", "Primary bedroom with made bed and vacuumed carpet"),
        ("newbuild/walk-in-shower", "Modern bathroom with black-framed walk-in shower, cleaned"),
    ],
    "residential": [
        ("homes/open-kitchen", "Open kitchen and breakfast area with freshly mopped floors"),
        ("homes/living-room", "Living room with vacuumed rug, dusted mantel and tidy sofas"),
        ("homes/primary-bathroom", "Primary bathroom with patterned tile floor and clean double-wide vanity"),
        ("homes/primary-bedroom", "Primary bedroom with made bed and vacuumed carpet"),
        ("homes/dining-room", "Dining room with polished table and clean hardwood floor"),
        ("homes/wood-kitchen", "Wood-cabinet kitchen with clear counters and clean range"),
        ("homes/sitting-room", "Sunny sitting room with clean windows and hardwood floor"),
        ("homes/vaulted-bedroom", "Vaulted bedroom with dusted ceiling fan and clean wood floor"),
        ("homes/guest-bedroom", "Guest bedroom with made bed and vacuumed area rug"),
        ("work/kitchen-after-cleaning", "Kitchen with clean counters and mopped floor after a recurring cleaning"),
        ("work/kitchen-floor-mopped", "Freshly mopped kitchen floor in an open-plan home"),
        ("work/bathroom-vanity-cleaned", "Bathroom vanity, mirror and floor cleaned"),
        ("work/hardwood-dining-room", "Hardwood dining room floor vacuumed and mopped"),
        ("work/granite-counter-kitchen", "Granite kitchen counter wiped and cleared"),
        ("work/living-room-refreshed", "Living room dusted and vacuumed"),
        ("work/marble-vanity-detail", "Marble vanity top and sink detailed"),
    ],
    "deep": [
        ("work/gas-stovetop-degreased", "Gas stovetop grates and burners degreased during a deep clean"),
        ("work/glass-shower-cleaned", "Glass shower and tile detailed during a deep clean"),
        ("work/microwave-interior-cleaned", "Microwave interior cleaned during a deep clean"),
        ("work/marble-vanity-bathroom", "Bathroom vanity detailed during a deep clean"),
        ("work/sink-grid-detail", "Kitchen sink and grid scrubbed"),
        ("work/stainless-sink-cleaned", "Stainless sink polished"),
        ("work/bathroom-deep-cleaned", "Bathroom after a top-to-bottom deep clean"),
        ("work/dishwasher-front-polished", "Appliance front polished streak-free"),
    ],
    "moveout": [
        ("moveout/white-island-kitchen", "Empty white kitchen with quartz island cleaned for move-in"),
        ("moveout/vaulted-living-room", "Vaulted living room with clean hardwood floors after a move-out"),
        ("moveout/sunlit-great-room", "Empty great room with clean windows and floors"),
        ("moveout/apartment-kitchen", "Apartment kitchen with clean range, microwave and cabinets"),
        ("moveout/living-room-hardwood", "Empty living room with clean hardwood floors after a move-out clean"),
        ("moveout/open-living-area", "Open living area cleaned for the next tenant"),
        ("moveout/galley-kitchen", "Kitchen counters and cabinets cleaned during a move-out"),
        ("moveout/kitchen-sink-wall", "Kitchen sink, counters and refrigerator cleaned"),
        ("moveout/range-and-backsplash", "Range and backsplash degreased"),
        ("moveout/kitchen-and-hallway", "Kitchen and hallway ready for inspection"),
        ("moveout/kitchen-overview", "Kitchen overview after a move-out clean"),
        ("moveout/bathroom-shower", "Bathroom and shower cleaned for move-in"),
        ("moveout/hallway-hardwood", "Hallway floors cleaned"),
        ("moveout/empty-bedroom", "Empty bedroom cleaned and ready"),
        ("moveout/bedroom-move-in-ready", "Bedroom cleaned before move-in"),
        ("moveout/living-room-move-in", "Living room cleaned for a move-in"),
    ],
    "postcon": [
        ("newbuild/bedroom", "Newly finished bedroom with large black-framed windows"),
        ("newbuild/bathroom", "Newly finished bathroom with double vanity and glass shower"),
        ("newbuild/walk-in-shower", "New bathroom with wood-look tile and walk-in shower"),
        ("newbuild/lower-level", "Newly finished lower level with clean floors and staircase"),
        ("moveout/renovated-kitchen", "Renovated kitchen after final cleaning"),
        ("moveout/renovated-kitchen-range", "New kitchen range and cabinets cleaned"),
        ("moveout/farmhouse-sink-kitchen", "New farmhouse sink and counters cleaned"),
        ("moveout/white-range-kitchen", "Kitchen with new range wiped down"),
        ("moveout/modern-vanity", "Modern bathroom vanity cleaned"),
        ("moveout/hex-tile-bathroom", "Bathroom with new tile cleaned"),
        ("moveout/empty-room-hardwood", "Refinished floors cleaned"),
        ("moveout/wall-oven-kitchen", "Kitchen with wall ovens cleaned"),
    ],
}


def gallery(ctx, name, feature=False, captions=False):
    items = GALLERIES[name]
    cls = "gallery gallery--feature" if feature else "gallery"
    out = [f'<div class="{cls}">']
    for i, (key, alt) in enumerate(items):
        sizes = "(min-width: 1180px) 50vw, (min-width: 600px) 50vw, 100vw" if (feature and i == 0) else "(min-width: 1180px) 25vw, (min-width: 600px) 50vw, 100vw"
        cap = f"<figcaption>{esc(alt)}</figcaption>" if captions else ""
        out.append(f"<figure>{img(ctx, key, alt, sizes)}{cap}</figure>")
    out.append("</div>")
    return "\n".join(out)


# before/after pairs: (image base name without -before/-after, what was cleaned)
BEFORE_AFTER = [
    ("ba/cooktop", "Gas cooktop"),
    ("ba/sink", "Kitchen sink"),
    ("ba/fan", "Ceiling fan"),
    ("ba/tub", "Bathtub"),
    ("ba/fridge", "Refrigerator"),
    ("ba/lamp", "Pendant lamp"),
]


def before_after(ctx, count=None):
    sizes = "(min-width: 1180px) 190px, (min-width: 600px) 25vw, 50vw"
    out = ['<div class="ba-grid">']
    for key, what in BEFORE_AFTER[:count]:
        pair = "".join(
            f'<div>{img(ctx, f"{key}-{when}", f"{what} {when} cleaning", sizes)}<span class="ba-tag ba-tag--{when}" aria-hidden="true">{when.title()}</span></div>'
            for when in ("before", "after"))
        out.append(f'<figure class="ba"><div class="ba-pair">{pair}</div><figcaption>{what}</figcaption></figure>')
    out.append("</div>")
    return "\n".join(out)


# -------------------------------------------------------------- components
SERVICES = [
    ("residential.html", "Residential Cleaning", "Recurring weekly, biweekly or monthly cleaning that keeps your home consistently fresh.", "work/kitchen-after-cleaning", "Clean kitchen after a recurring residential cleaning"),
    ("deep-cleaning.html", "Deep Cleaning", "A detailed top-to-bottom reset: baseboards, build-up, appliances and the spots routine cleans miss.", "work/glass-shower-cleaned", "Glass shower detailed during a deep cleaning"),
    ("move-in-move-out.html", "Move-In / Move-Out", "Empty-home cleaning built to pass walkthroughs — inside cabinets, appliances and every edge.", "moveout/living-room-hardwood", "Empty living room after a move-out cleaning"),
    ("post-construction-cleaning.html", "Post-Construction", "Multi-pass removal of fine dust and job-site residue after remodels and renovations.", "moveout/renovated-kitchen", "Renovated kitchen after post-construction cleaning"),
    ("commercial.html", "Commercial Cleaning", "Offices, studios and small common areas cleaned on a schedule that fits your business.", "stock/office-floor-cleaning", "Office floor being mopped"),
]


def services_grid(ctx, exclude=None):
    out = ['<div class="service-grid service-grid--4">' if exclude else '<div class="service-grid">']
    n = 0
    for href, title, text, key, alt in SERVICES:
        if href == exclude:
            continue
        n += 1
        out.append(
            f'<a class="service-card reveal" href="{ctx.href(href)}">'
            f'{img(ctx, key, alt, "(min-width: 1024px) 33vw, (min-width: 600px) 50vw, 100vw")}'
            f'<span class="num">0{n}</span>'
            f'<div class="service-card-body"><h3>{title}</h3><p>{text}</p>'
            f'<span class="more">Explore service {icon("arrow")}</span></div></a>'
        )
    if exclude is None:
        out.append(
            f'<a class="service-card service-card--cta reveal" href="{ctx.href("service-areas.html")}">'
            f'<div class="service-card-body"><h3>Not sure what you need?</h3>'
            f'<p>Tell us about your home and we will recommend the right service and frequency — the quote is free.</p>'
            f'<span class="text-link">See where we clean {icon("arrow")}</span></div></a>'
        )
    out.append("</div>")
    return "\n".join(out)


def quote_form(ctx, form_id, heading_level="h2", title="Get your free quote", page="Home"):
    services = ["Recurring home cleaning", "Deep cleaning", "Move-in / move-out", "Post-construction", "Commercial cleaning / office", "Not sure yet"]
    freqs = ["One-time", "Weekly", "Every two weeks", "Monthly", "Not sure yet"]
    f = form_id

    def field(name, label, typ, rule, auto, required=True, full=False, extra=""):
        req = ' <span class="req" aria-hidden="true">*</span>' if required else ""
        r = " required" if required else ""
        cls = "field field--full" if full else "field"
        v = f' data-validate="{rule}"' if rule else ""
        desc = f' aria-describedby="{f}-{name}-error"' if rule else ""
        err = f'<span class="field-error" id="{f}-{name}-error"></span>' if rule else ""
        return (f'<div class="{cls}"><label for="{f}-{name}">{label}{req}</label>'
                f'<input id="{f}-{name}" name="{name}" type="{typ}" autocomplete="{auto}"{r}{v}{desc}{extra}>{err}</div>')

    opts = "".join(f"<option>{esc(s)}</option>" for s in services)
    fopts = "".join(f"<option>{esc(s)}</option>" for s in freqs)
    return f"""<div class="form-card">
<{heading_level}>{title}</{heading_level}>
<p>Tell us a little about your home. Thalita or a team member will reply within one business day with a clear, fixed-price proposal.</p>
<form class="quote-form" id="{f}" action="{FORM_ACTION}" method="POST" novalidate>
<input type="hidden" name="_subject" value="New quote request — thalitascleaning.com">
<input type="hidden" name="page" value="{esc(page)}">
<div class="hp-field" aria-hidden="true"><label for="{f}-gotcha">Leave this field empty</label><input type="text" id="{f}-gotcha" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<div class="form-grid">
{field("name", "Full name", "text", "name", "name", extra=' maxlength="80"')}
{field("phone", "Phone", "tel", "phone", "tel", extra=' maxlength="20" inputmode="tel"')}
{field("email", "Email", "email", "email", "email", extra=' maxlength="120"')}
{field("location", "City or ZIP code", "text", "location", "postal-code", extra=' maxlength="60"')}
<div class="field"><label for="{f}-service">Service <span class="req" aria-hidden="true">*</span></label>
<select id="{f}-service" name="service" required data-validate="service" aria-describedby="{f}-service-error"><option value="">Choose a service</option>{opts}</select>
<span class="field-error" id="{f}-service-error"></span></div>
<div class="field"><label for="{f}-frequency">How often?</label>
<select id="{f}-frequency" name="frequency">{fopts}</select></div>
<div class="field field--full"><label for="{f}-message">Anything we should know?</label>
<textarea id="{f}-message" name="message" maxlength="1500" placeholder="Bedrooms and bathrooms, pets, preferred days, access notes…"></textarea></div>
</div>
<div class="form-actions"><button class="btn btn--block" type="submit">Request my free quote {icon("arrow")}</button></div>
<p class="form-legal">Fields marked * are required. By submitting, you agree that Thalita's Cleaning may contact you by phone, text or email about this request. See our <a href="{ctx.href("policy.html")}">Privacy Policy</a>.</p>
<div class="form-status" role="status" aria-live="polite"></div>
</form>
</div>"""


def trust_strip(ctx):
    items = [
        ("shield", "Insured &amp; Bonded", "Protection on every visit"),
        ("user-check", "Background-Checked", "Trained, vetted team"),
        ("leaf", "Eco-Friendly Options", "Green and unscented on request"),
        ("check-circle", "24–48h Re-Clean Promise", "If we miss it, we fix it"),
    ]
    lis = "".join(f'<li><span class="trust-badge">{icon(i)}</span><div><strong>{t}</strong><span>{s}</span></div></li>' for i, t, s in items)
    return f'<section class="trust-strip" aria-label="Why homeowners trust us"><div class="container"><ul>{lis}</ul></div></section>'


FAQ = [
    ("What services do you offer?",
     """<p>We provide residential and commercial cleaning across Greater Boston and MetroWest. Core services include:</p>
<ul><li>Recurring maintenance (weekly, biweekly, monthly)</li><li>Deep cleaning (detailed top-to-bottom reset)</li><li>Move-in / move-out (empty homes and apartments)</li><li>Post-construction (fine dust removal, multi-pass)</li><li>One-time or seasonal cleanings</li><li>Office and common areas (restrooms, kitchens, floors)</li></ul>
<p>Add-ons on request: inside ovens and fridges, inside cabinets (emptied), blinds and detailing, baseboard detailing, light fixtures. We can also offer upholstery and rug extraction where appropriate.</p>
<p>Not included by default: exterior windows beyond safe reach, paint removal, mold remediation, biohazards, pest waste, high-risk ladder work, and tasks requiring specialized trade licensing.</p>"""),
    ("How do quotes and pricing work?",
     """<p>Quotes are free. You can send photos and a description, schedule a video walk-through, or request an on-site visit. We provide a transparent proposal with:</p>
<ul><li>Defined scope (what's included and suggested add-ons)</li><li>Fixed price for the scope (no surprise hourly spikes)</li><li>Frequency discounts for recurring plans</li></ul>
<p>Pricing considers square footage, rooms and baths, soil level (maintenance vs. deep), access and parking, add-ons, and frequency. We have a minimum visit charge to cover crew and travel. Addresses on the fringe of our service area may include a small travel fee, disclosed upfront.</p>
<p>Payments: we accept major cards and standard U.S. methods; payment is due at completion for one-time jobs, and on the service day for recurring clients (unless otherwise agreed). Tips are appreciated but never required.</p>"""),
    ("What's included in a standard vs. a deep clean?",
     """<p><strong>Standard (maintenance) clean</strong> focuses on high-touch areas to keep your home consistently fresh:</p>
<ul><li>Kitchen surfaces and appliance exteriors, sink, microwave interior</li><li>Bathroom sinks, counters, toilets, tubs and showers (soap scum maintained)</li><li>Dusting reachable surfaces, mirrors, light spot-cleaning</li><li>Floors vacuumed and mopped</li></ul>
<p><strong>Deep clean</strong> adds detail work to reset the space:</p>
<ul><li>Baseboards, door frames, switch plates, vents (reachable)</li><li>Detail dusting (high-touch and less-frequent areas)</li><li>Heavy soap scum, grease and build-up removal</li><li>Optional add-ons: inside oven and fridge, inside cabinets (emptied), blinds, interior windows</li></ul>
<p>Move-in/out follows a deep-clean style in an empty, powered unit; post-construction often requires 2–3 passes due to settling dust.</p>"""),
    ("Do you bring supplies and equipment?",
     """<p>Yes. We use professional-grade tools and solutions, including HEPA-filter vacuums and microfiber systems. If you prefer green, hypoallergenic or unscented products, just tell us — we can use yours or bring suitable options.</p>
<p>Please let us know about any material sensitivities (for example natural stone or specialty finishes) so we select appropriate products.</p>"""),
    ("What areas do you serve?",
     """<p>We primarily serve <strong>Middlesex, Norfolk and Suffolk Counties, MA</strong> (Greater Boston and MetroWest). Use the <a href="{coverage}">coverage checker</a> to look up your city or ZIP code. We may accept nearby addresses case by case with a disclosed travel fee.</p>"""),
    ("How do scheduling, access, rescheduling and cancellations work?",
     """<p>We schedule by phone or email and provide a time window to account for Massachusetts traffic and weather. Common access options are door codes, lockboxes, a concierge, or meeting you on site.</p>
<ul><li><strong>Rescheduling:</strong> based on availability; please give as much notice as possible.</li><li><strong>Cancellations:</strong> appointments canceled within 24 hours may incur a fee due to the reserved crew time.</li><li><strong>First visit:</strong> please tidy personal items and secure valuables and pets so we can focus on cleaning.</li><li><strong>Winter plan:</strong> during storms, we coordinate safe access and timing (snow and parking rules in MA neighborhoods).</li></ul>"""),
    ("What about safety, pets, allergies, insurance and guarantees?",
     """<p>We are insured and bonded, and our team is background-checked and trained. For pets, we recommend a safe room so doors aren't accidentally left open. We can work with hypoallergenic or unscented products on request.</p>
<p><strong>Breakage or damage:</strong> if something happens, please contact us within 24–48 hours with photos; we'll review and make it right per our policy.</p>
<p><strong>Satisfaction guarantee:</strong> if an agreed-upon area was missed, notify us within 24–48 hours and we'll return to address it.</p>"""),
    ("What should I know about move-in/out and post-construction cleaning?",
     """<p><strong>Move-in/out</strong> works best when the home is empty and powered (lights, water and a clear path). We detail kitchens and baths, fixtures, baseboards, inside cabinets and drawers (emptied), and appliance interiors if requested.</p>
<p><strong>Post-construction:</strong> fine dust settles for days; we usually recommend 2–3 passes (initial removal, follow-up dusting and final polish). Please make sure the site is debris-free and safe for our crew before we begin.</p>"""),
]


def faq_html(ctx):
    items = []
    for i, (q, a) in enumerate(FAQ):
        a = a.replace("{coverage}", ctx.href("index.html#coverage") if ctx.path == "index.html" else ctx.href("service-areas.html#coverage"))
        if ctx.path == "index.html":
            a = a.replace('href="./#coverage"', 'href="#coverage"')
        items.append(f'<details class="faq-item"{" open" if i == 0 else ""}><summary>{esc(q)}<span class="plus">{icon("plus")}</span></summary><div class="faq-answer">{a}</div></details>')
    return '<div class="faq-list">' + "\n".join(items) + "</div>"


def faq_ld():
    def text(a):
        a = re.sub(r"<li>", " • ", a)
        a = re.sub(r"<[^>]+>", " ", a).replace("{coverage}", "")
        return re.sub(r"\s+", " ", html.unescape(a)).strip()
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in FAQ]}


def process(ctx):
    steps = [
        ("Request a free quote", "Use the form, call or text. Share photos or book a quick walk-through — whatever is easiest for you."),
        ("Get a fixed-price plan", "We define the scope, add-ons and frequency in writing, so you know exactly what you're paying for."),
        ("We clean by checklist", "A trained, background-checked team follows a room-by-room checklist with the products you prefer."),
        ("Walk-through &amp; follow-up", "Something missed? Tell us within 24–48 hours and we'll come back to make it right."),
    ]
    lis = "".join(f'<li class="reveal"><h3>{t}</h3><p>{d}</p></li>' for t, d in steps)
    return f'<ol class="timeline">{lis}</ol>'


def coverage_checker(ctx, heading="h2"):
    chips = "".join(f"<li>{c} County</li>" for c in COVERAGE["counties"])
    return f"""<div class="coverage-card">
<form class="coverage-form" id="coverage-form" action="{ctx.href("service-areas.html")}" method="get" data-quote="{ctx.href("contact-us.html")}" role="search" aria-label="Check service coverage">
<div class="field"><label for="coverage-input">Your city or ZIP code</label>
<input id="coverage-input" name="q" type="text" inputmode="text" autocomplete="postal-code" placeholder="e.g. 01752 or Natick" maxlength="40"></div>
<button class="btn" type="submit">{icon("search")} Check coverage</button>
</form>
<p class="coverage-result" id="coverage-result" role="status" aria-live="polite">Enter a Massachusetts city or 5-digit ZIP code.</p>
<ul class="county-chips" aria-label="Primary service counties">{chips}</ul>
</div>"""


def review_links(ctx):
    return f"""<div class="review-links">
<a class="review-link" href="{GOOGLE_REVIEWS}" target="_blank" rel="noopener"><span class="platform">Google</span><strong>Read our Google reviews</strong><span>See what neighbors say about us on Google.</span><span class="text-link">Open Google reviews {icon("arrow")}</span></a>
<a class="review-link" href="{SOCIAL[4][1]}" target="_blank" rel="noopener"><span class="platform">Thumbtack</span><strong>Reviews on Thumbtack</strong><span>Client feedback and ratings on our Thumbtack profile.</span><span class="text-link">Open Thumbtack {icon("arrow")}</span></a>
<a class="review-link" href="{SOCIAL[0][1]}" target="_blank" rel="noopener"><span class="platform">Facebook</span><strong>Follow our work</strong><span>Recent jobs, tips and updates from the team on Facebook.</span><span class="text-link">Open Facebook {icon("arrow")}</span></a>
</div>
<p class="review-cta">Already a client? <a href="{GOOGLE_WRITE_REVIEW}" target="_blank" rel="noopener">Leave us a Google review</a> — it helps other families find us.</p>"""


def cta_band(ctx, title="Ready for a home that feels cared for?", text="Get a clear, fixed-price quote within one business day. No pressure, no surprise fees."):
    floral = IMAGES["brand/floral"]["variants"]["1600"]
    return f"""<section class="section section--tight" aria-labelledby="cta-title"><div class="container"><div class="cta-band">
<img class="floral" src="{ctx.href(floral["src"])}" width="{floral["width"]}" height="{floral["height"]}" alt="" loading="lazy" decoding="async">
<p class="eyebrow">Free quote · Same-day reply on business days</p>
<h2 id="cta-title">{title}</h2>
<p>{text}</p>
<div class="btn-row"><a class="btn btn--light" href="{ctx.href("contact-us.html")}">Get a Free Quote {icon("arrow")}</a><a class="btn btn--ghost-light" href="tel:{BIZ["phone_tel"]}">{icon("phone")} Call {BIZ["phone_display"]}</a></div>
</div></div></section>"""


def commercial_band(ctx):
    href = COMMERCIAL_URL if COMMERCIAL_URL.startswith("https://") else ctx.href(COMMERCIAL_URL)
    return f"""<section class="commercial-band" aria-labelledby="division-title"><div class="container">
<p class="eyebrow">Our commercial division</p>
<h2 id="division-title">Meet Thalita's <em>Commercial</em> Cleaning.</h2>
<p class="lead">The same family-owned care our residential clients know, organized for business. Thalita's Commercial Cleaning is our team dedicated to offices, studios, professional suites, salons and shared common areas across Marlborough, MetroWest and Greater Boston.</p>
<ul>
<li>{icon("building")}<div><h3>Built around your business</h3><p>Routine, one-time and after-hours cleaning that never interrupts your operation.</p></div></li>
<li>{icon("clipboard")}<div><h3>A clear scope of work</h3><p>A short walkthrough, a written scope and a fixed price before we start.</p></div></li>
<li>{icon("shield")}<div><h3>People you can trust</h3><p>Insured, background-checked crews trained in safe cleaning practices.</p></div></li>
</ul>
<a class="commercial-btn" href="{esc(href)}">Meet Our Commercial Division {icon("arrow")}</a>
</div></section>"""


def video(ctx):
    return (f'<button class="video-facade" type="button" data-video="{YOUTUBE_ID}" data-title="Thalita\'s Cleaning — hear about us from our customers" aria-label="Play video: hear about Thalita\'s Cleaning from our customers">'
            f'{img(ctx, "team/thalita-founder-duster", "Video cover: Thalita holding a duster, introducing Thalita's Cleaning", "(min-width: 1024px) 50vw, 100vw")}'
            f'<span class="play"><span>{icon("play")}</span></span><span class="cap">Hear about us from our customers</span></button>')


# --------------------------------------------------------------- posts data
POSTS = []  # filled by load_posts()


def post_cards(ctx, limit=None, featured=False, exclude=None):
    posts = [p for p in POSTS if p["slug"] != exclude][: limit or None]
    out = ['<div class="post-grid">']
    for i, p in enumerate(posts):
        feat = featured and i == 0
        cls = "post-card post-card--featured reveal" if feat else "post-card reveal"
        sizes = "(min-width: 1024px) 60vw, 100vw" if feat else "(min-width: 1024px) 33vw, (min-width: 768px) 50vw, 100vw"
        h = "h2" if (featured and ctx.path == "blog/index.html") else "h3"
        out.append(
            f'<article class="{cls}"><div class="thumb">{img(ctx, p["cover"], p["cover_alt"], sizes)}</div>'
            f'<div class="post-card-body"><p class="post-meta"><span>{esc(p["category"])}</span><time datetime="{p["date_published"]}">{human_date(p["date_published"])}</time></p>'
            f'<{h}><a href="{ctx.href("blog/" + p["slug"] + ".html")}">{esc(p["title"])}</a></{h}>'
            f'<p>{esc(p["description"])}</p></div></article>'
        )
    out.append("</div>")
    return "\n".join(out)


def human_date(iso):
    y, m, d = iso.split("-")
    months = "January February March April May June July August September October November December".split()
    return f"{months[int(m) - 1]} {int(d)}, {y}"


def town_lists(ctx):
    out = []
    for county, towns in COVERAGE["counties"].items():
        lis = "".join(f"<li>{esc(t)}</li>" for t in sorted(towns))
        out.append(f'<section class="county reveal" aria-labelledby="county-{county.lower()}"><p class="eyebrow">{len(towns)} cities &amp; towns</p>'
                   f'<h2 id="county-{county.lower()}">{county} County</h2><ul class="town-cols">{lis}</ul></section>')
    return "\n".join(out)


def social_list(ctx):
    lis = "".join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n} (opens in a new tab)">{icon(i)}</a></li>' for n, u, i in SOCIAL)
    return f'<ul class="social">{lis}</ul>'


def link_stack(ctx):
    items = [
        ("primary", ctx.href("contact-us.html"), "clipboard", "Get a free quote", ""),
        ("", f"tel:{BIZ['phone_tel']}", "phone", f"Call {BIZ['phone_display']}", ""),
        ("", BIZ["whatsapp"], "whatsapp", "WhatsApp", ' target="_blank" rel="noopener"'),
        ("", f"mailto:{BIZ['email']}", "mail", "Email us", ""),
        ("", ctx.href("index.html"), "globe", "Website", ""),
        ("", ctx.href("blog/index.html"), "sparkle", "Cleaning tips &amp; blog", ""),
        ("", SOCIAL[1][1], "instagram", "Instagram", ' target="_blank" rel="noopener"'),
        ("", SOCIAL[0][1], "facebook", "Facebook", ' target="_blank" rel="noopener"'),
        ("", SOCIAL[2][1], "youtube", "YouTube", ' target="_blank" rel="noopener"'),
        ("", SOCIAL[3][1], "x", "X (Twitter)", ' target="_blank" rel="noopener"'),
        ("", SOCIAL[4][1], "thumbtack", "Reviews on Thumbtack", ' target="_blank" rel="noopener"'),
        ("", BIZ["maps"], "pin", "Get directions", ' target="_blank" rel="noopener"'),
    ]
    out = ['<nav class="link-stack" aria-label="Quick links">']
    for cls, href, ic, label, extra in items:
        c = f' class="{cls}"' if cls else ""
        out.append(f'<a{c} href="{href}"{extra}><span class="ico">{icon(ic)}</span>{label}</a>')
    out.append("</nav>")
    return "\n".join(out)


COMPONENTS = {
    "quote_form": lambda ctx, a: quote_form(ctx, a[0] if a else "quote", a[1] if len(a) > 1 else "h2", a[2] if len(a) > 2 else "Get your free quote", a[3] if len(a) > 3 else ctx.title),
    "services_grid": lambda ctx, a: services_grid(ctx, a[0] if a else None),
    "trust_strip": lambda ctx, a: trust_strip(ctx),
    "faq": lambda ctx, a: faq_html(ctx),
    "process": lambda ctx, a: process(ctx),
    "gallery": lambda ctx, a: gallery(ctx, a[0], feature=("feature" in a[1:]), captions=("captions" in a[1:])),
    "before_after": lambda ctx, a: before_after(ctx, int(a[0]) if a else None),
    "coverage": lambda ctx, a: coverage_checker(ctx),
    "reviews": lambda ctx, a: review_links(ctx),
    "cta_band": lambda ctx, a: cta_band(ctx, *a),
    "commercial_band": lambda ctx, a: commercial_band(ctx),
    "video": lambda ctx, a: video(ctx),
    "posts": lambda ctx, a: post_cards(ctx, int(a[0]) if a and a[0].isdigit() else None, featured=("featured" in a)),
    "towns": lambda ctx, a: town_lists(ctx),
    "social": lambda ctx, a: social_list(ctx),
    "link_stack": lambda ctx, a: link_stack(ctx),
    "icon": lambda ctx, a: icon(a[0], a[1] if len(a) > 1 else ""),
    "img": lambda ctx, a: img(ctx, a[0], a[1], a[2] if len(a) > 2 else "100vw", a[3] if len(a) > 3 else "", eager=(len(a) > 4 and a[4] == "eager")),
    "emblem": lambda ctx, a: logo_img(ctx, "brand/emblem-320", a[0] if a else "", a[1] if len(a) > 1 else ""),
    "floral": lambda ctx, a: (lambda v: f'<img class="{a[0] if a else ""}" src="{ctx.href(v["src"])}" width="{v["width"]}" height="{v["height"]}" alt="" loading="lazy" decoding="async">')(IMAGES["brand/floral"]["variants"]["1600"]),
    "href": lambda ctx, a: ctx.href(a[0]),
    "phone": lambda ctx, a: f'<a href="tel:{BIZ["phone_tel"]}">{BIZ["phone_display"]}</a>',
    "email": lambda ctx, a: f'<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a>',
    "address": lambda ctx, a: f'{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}',
    "hours": lambda ctx, a: BIZ["hours_display"],
}
TOKEN = re.compile(r"\[\[(\w+)\s*([^\]]*)\]\]")


def render_tokens(ctx, body):
    def rep(m):
        name = m.group(1)
        raw = m.group(2).strip()
        if raw.startswith("|"):  # [[name|a|b]] is the same as [[name a|b]]
            raw = raw[1:]
        args = [x.strip() for x in raw.split("|")] if raw else []
        if name not in COMPONENTS:
            raise SystemExit(f"{ctx.path}: unknown component [[{name}]]")
        return COMPONENTS[name](ctx, args)
    return TOKEN.sub(rep, body)


# --------------------------------------------------------------- page shell
def head(ctx, meta, graph):
    title = meta["title"]
    desc = meta["description"]
    url = url_for(ctx.path)
    og = og_image(meta.get("og_image", "og/default"))
    og_alt = meta.get("og_alt", "Thalita's Cleaning — residential cleaning in Greater Boston and MetroWest, Massachusetts")
    og_type = "article" if meta.get("type") == "post" else "website"
    p = ctx.href
    extra = ""
    if meta.get("type") == "post":
        extra = (f'<meta property="article:published_time" content="{meta["date_published"]}">\n'
                 f'<meta property="article:modified_time" content="{meta["date_modified"]}">\n'
                 f'<meta property="article:section" content="{esc(meta["category"])}">\n')
    robots = "noindex,follow" if meta.get("noindex") else "index,follow,max-image-preview:large,max-snippet:-1"
    canonical = "" if meta.get("noindex") else f'<link rel="canonical" href="{url}">\n'
    gtm = ""
    if GTM_ID:
        gtm = (f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});"
               f"var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
               f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>\n")
    return f"""<!DOCTYPE html>
<html lang="en-US" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title, quote=False)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
{canonical}<meta name="theme-color" content="#A15363">
<meta name="format-detection" content="telephone=no">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(BIZ["short"])}">
<meta property="og:title" content="{esc(meta.get("og_title", title))}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(og_alt)}">
{extra}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@cleanthalitas">
<meta name="twitter:title" content="{esc(meta.get("og_title", title))}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="twitter:image:alt" content="{esc(og_alt)}">
<link rel="icon" href="{p("favicon.ico")}" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="{p("assets/icons/favicon-32.png")}">
<link rel="icon" type="image/png" sizes="16x16" href="{p("assets/icons/favicon-16.png")}">
<link rel="apple-touch-icon" href="{p("assets/icons/apple-touch-icon.png")}">
<link rel="manifest" href="{p("site.webmanifest")}">
<link rel="preload" href="{p("assets/fonts/fraunces-latin-wght-normal.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p("assets/fonts/manrope-latin-wght-normal.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p("assets/css/site.css")}?v=2.1.0">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
{gtm}<script type="application/ld+json">
{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)}
</script>
</head>"""


def is_current(ctx, target):
    return ctx.path == target


def header(ctx):
    p = ctx.href
    items = []
    for label, target, children in NAV:
        if children:
            cur = any(is_current(ctx, t) for _, t in children)
            AC = ' aria-current="page"'
            sub = "".join(
                f'<li><a href="{p(t)}"{AC if is_current(ctx, t) else ""}>{l}</a></li>' for l, t in children)
            items.append(f'<li><button class="nav-parent{" is-current" if cur else ""}" type="button" aria-expanded="false">{label}{icon("chevron")}</button><ul class="subnav">{sub}</ul></li>')
        else:
            cur = is_current(ctx, target) or (target == "blog/index.html" and ctx.path.startswith("blog/"))
            ac = ' aria-current="page"' if is_current(ctx, target) else (' aria-current="true"' if cur else "")
            items.append(f'<li><a class="nav-link" href="{p(target)}"{ac}>{label}</a></li>')
    word = IMAGES["brand/wordmark-128"]["variants"]["x"]
    return f"""<body>
<a class="skip-link" href="#main">Skip to main content</a>
<div class="utility-bar"><div class="container">
<ul><li>{icon("pin")}<span>Serving Greater Boston &amp; MetroWest, MA</span></li><li>{icon("clock")}<span>{BIZ["hours_display"]}</span></li></ul>
<ul><li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li><li>{icon("phone")}<a href="tel:{BIZ["phone_tel"]}">{BIZ["phone_display"]}</a></li></ul>
</div></div>
<header class="site-header">
<div class="container header-inner">
<a class="brand" href="{p("index.html")}" aria-label="Thalita's Cleaning — home"><img src="{p(word["src"])}" width="{word["width"]}" height="{word["height"]}" alt="Thalita's Cleaning"></a>
<nav class="site-nav" id="site-nav" aria-label="Main">
<ul class="nav-list">
{chr(10).join(items)}
</ul>
<div class="nav-cta"><a class="btn" href="{p("contact-us.html")}">Get a Free Quote {icon("arrow")}</a><a class="btn btn--outline" href="tel:{BIZ["phone_tel"]}">{icon("phone")} {BIZ["phone_display"]}</a></div>
</nav>
<div class="header-actions">
<a class="header-phone" href="tel:{BIZ["phone_tel"]}">{icon("phone")}{BIZ["phone_display"]}</a>
<a class="btn header-quote" href="{p("contact-us.html")}">Get a Free Quote</a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">{icon("menu", "icon-menu")}{icon("close", "icon-close")}<span class="label">Menu</span></button>
</div>
</div>
</header>"""


def footer(ctx):
    p = ctx.href
    emblem = IMAGES["brand/emblem-320"]["variants"]["x"]
    svc = "".join(f'<li><a href="{p(t)}">{l}</a></li>' for l, t in NAV[2][2])
    company = "".join(f'<li><a href="{p(t)}">{l}</a></li>' for l, t in [
        ("Who We Are", "who-we-are.html"), ("Our Guarantees", "our-guarantees.html"), ("Service Areas", "service-areas.html"),
        ("Blog &amp; Cleaning Tips", "blog/index.html"), ("Contact &amp; Free Quote", "contact-us.html"), ("Quick Links", "link.html")])
    return f"""<footer class="site-footer on-dark">
<div class="container">
<div class="footer-grid">
<div class="footer-brand">
<img src="{p(emblem["src"])}" width="{emblem["width"]}" height="{emblem["height"]}" alt="Thalita's Cleaning emblem" loading="lazy" decoding="async">
<p>Family-owned residential and commercial cleaning based in Marlborough, serving Greater Boston and MetroWest. A clean you can count on.</p>
{social_list(ctx)}
<ul class="footer-badges"><li>Insured &amp; Bonded</li><li>Background-Checked</li><li>ISSA Member</li><li>OSHA-Trained Team</li></ul>
</div>
<div><h2 class="footer-title">Services</h2><ul class="footer-list">{svc}</ul></div>
<div><h2 class="footer-title">Company</h2><ul class="footer-list">{company}</ul></div>
<div><h2 class="footer-title">Contact</h2>
<ul class="footer-contact">
<li>{icon("phone")}<a href="tel:{BIZ["phone_tel"]}">{BIZ["phone_display"]}</a></li>
<li>{icon("chat")}<a href="{BIZ["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></li>
<li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li>
<li>{icon("pin")}<a href="{BIZ["maps"]}" target="_blank" rel="noopener">{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}</a></li>
<li>{icon("clock")}<span>{BIZ["hours_display"]}</span></li>
</ul>
</div>
</div>
<div class="footer-bottom">
<p class="mb-0">© {BUILD_DATE[:4]} {esc(BIZ["name"])}. All rights reserved.</p>
<ul><li><a href="{p("policy.html")}">Privacy Policy</a></li><li><a href="{p("terms.html")}">Terms of Use</a></li><li><a href="{p("sitemap.xml")}">Sitemap</a></li></ul>
</div>
</div>
</footer>
<div class="mobile-cta"><a class="btn btn--outline" href="tel:{BIZ["phone_tel"]}">{icon("phone")} Call</a><a class="btn" href="{p("contact-us.html")}">Free Quote</a></div>"""


def scripts(ctx, meta):
    s = f'<script src="{ctx.href("assets/js/site.js")}?v=2.1.0" defer></script>\n'
    if meta.get("coverage"):
        s += f'<script src="{ctx.href("assets/js/coverage.js")}?v=2.1.0" defer></script>\n'
    return s + "</body>\n</html>\n"


def breadcrumbs_html(ctx, crumbs):
    if not crumbs:
        return ""
    lis = [f'<li><a href="{ctx.href("index.html")}">Home</a></li>']
    for i, (label, target) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            lis.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
        else:
            lis.append(f'<li><a href="{ctx.href(target)}">{esc(label)}</a></li>')
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


# ------------------------------------------------------------------ JSON-LD
def business_ld():
    area = [{"@type": "AdministrativeArea", "name": f"{c} County, Massachusetts"} for c in COVERAGE["counties"]]
    area += [{"@type": "City", "name": f"{t}, MA"} for t in ["Marlborough", "Framingham", "Hudson", "Natick", "Sudbury", "Newton", "Boston"]]
    return {
        "@type": "HouseCleaningService",
        "@id": BASE + "#business",
        "name": BIZ["name"],
        "alternateName": BIZ["short"],
        "url": BASE,
        "telephone": BIZ["phone_ld"],
        "email": BIZ["email"],
        "logo": BASE + "assets/icons/favicon-512.png",
        "image": [BASE + IMAGES["og/default"]["og"], BASE + IMAGES["team/thalita-founder-portrait"]["og"]],
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"],
                    "addressRegion": BIZ["region"], "postalCode": BIZ["zip"], "addressCountry": "US"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                       "opens": "08:00", "closes": "18:00"}],
        "areaServed": area,
        "hasMap": BIZ["maps"],
        "sameAs": [u for _, u, _ in SOCIAL],
        "founder": {"@type": "Person", "name": "Thalita"},
        "memberOf": {"@type": "Organization", "name": "ISSA, The Worldwide Cleaning Industry Association", "url": "https://www.issa.com/"},
        "knowsLanguage": ["en", "pt"],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t, "url": BASE + h}} for h, t, *_ in SERVICES],
    }


def page_graph(ctx, meta, crumbs):
    url = url_for(ctx.path)
    page_type = meta.get("schema_type", "WebPage")
    page = {"@type": page_type, "@id": url + "#webpage", "url": url, "name": meta["title"],
            "description": meta["description"], "inLanguage": "en-US",
            "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#business"},
            "dateModified": meta.get("date_modified", BUILD_DATE)}
    if meta.get("og_image"):
        page["primaryImageOfPage"] = {"@type": "ImageObject", "url": og_image(meta["og_image"])}
    graph = [business_ld(),
             {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": BIZ["short"],
              "inLanguage": "en-US", "publisher": {"@id": BASE + "#business"}},
             page]
    if crumbs:
        page["breadcrumb"] = {"@id": url + "#breadcrumb"}
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE}]
        for i, (label, target) in enumerate(crumbs, start=2):
            items.append({"@type": "ListItem", "position": i, "name": label, "item": url_for(target)})
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": items})
    if meta.get("service"):
        s = meta["service"]
        graph.append({"@type": "Service", "@id": url + "#service", "name": s["name"], "serviceType": s.get("type", s["name"]),
                      "description": s["description"], "url": url, "provider": {"@id": BASE + "#business"},
                      "areaServed": [{"@type": "AdministrativeArea", "name": f"{c} County, Massachusetts"} for c in COVERAGE["counties"]]})
    if meta.get("faq"):
        graph.append(faq_ld())
    if meta.get("type") == "post":
        graph.append({"@type": "BlogPosting", "@id": url + "#article", "headline": meta["title_h1"],
                      "description": meta["description"], "image": [og_image(meta["cover"])],
                      "datePublished": meta["date_published"], "dateModified": meta["date_modified"],
                      "articleSection": meta["category"], "inLanguage": "en-US",
                      "author": {"@type": "Organization", "name": BIZ["name"], "url": BASE},
                      "publisher": {"@id": BASE + "#business"}, "mainEntityOfPage": {"@id": url + "#webpage"},
                      "isPartOf": {"@id": BASE + "blog/#blog"}})
    if ctx.path == "blog/index.html":
        graph.append({"@type": "Blog", "@id": BASE + "blog/#blog", "url": BASE + "blog/", "name": "Practically Spotless — Cleaning Tips & Blog",
                      "publisher": {"@id": BASE + "#business"},
                      "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": BASE + "blog/" + p["slug"] + ".html",
                                    "datePublished": p["date_published"]} for p in POSTS]})
    return graph


# ------------------------------------------------------------------ loaders
META = re.compile(r"^<!--meta\s*(\{.*?\})\s*-->\s*", re.S)


def read_source(path):
    text = path.read_text(encoding="utf-8")
    m = META.match(text)
    if not m:
        raise SystemExit(f"{path}: missing <!--meta {{...}} --> header")
    return json.loads(m.group(1)), text[m.end():]


def load_posts():
    for f in sorted((HERE / "posts").glob("*.html")):
        meta, body = read_source(f)
        meta["body"] = body
        POSTS.append(meta)
    POSTS.sort(key=lambda p: (p["date_published"], p["slug"]), reverse=True)


def build_page(meta, body):
    ctx = Ctx(meta["path"], root_relative=meta.get("root_relative", False))
    ctx.title = meta.get("short_title", meta["title"].split("|")[0].strip())
    crumbs = [tuple(c) for c in meta.get("breadcrumbs", [])]
    graph = page_graph(ctx, meta, crumbs)
    body = body.replace("[[breadcrumbs]]", breadcrumbs_html(ctx, crumbs))
    main = render_tokens(ctx, body)
    out = head(ctx, meta, graph) + "\n" + header(ctx) + '\n<main id="main" tabindex="-1">\n' + main.strip() + "\n</main>\n" + footer(ctx) + "\n" + scripts(ctx, meta)
    dest = SITE / meta["path"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(finalize(out), encoding="utf-8", newline="\n")
    return meta


def build_post(p):
    ctx = Ctx("blog/" + p["slug"] + ".html")
    meta = dict(p)
    meta["path"] = ctx.path
    meta["type"] = "post"
    meta["og_image"] = p["cover"]
    meta["og_alt"] = p["cover_alt"]
    meta["title_h1"] = p["title"]
    meta["title"] = p.get("seo_title", p["title"] + " | Thalita's Cleaning")
    meta["schema_type"] = "WebPage"
    meta["breadcrumbs"] = [["Blog", "blog/index.html"], [p["short"], ctx.path]]
    related = post_cards(ctx, 3, exclude=p["slug"])
    body = f"""<article>
<header class="page-hero">
<div class="container">
[[breadcrumbs]]
<p class="eyebrow">{esc(p["category"])}</p>
<h1>{esc(p["title"])}</h1>
<p class="lead">{esc(p["dek"])}</p>
<p class="article-meta"><span>By <strong>{esc(BIZ["short"])} team</strong></span><span>Published <time datetime="{p["date_published"]}">{human_date(p["date_published"])}</time></span><span>Updated <time datetime="{p["date_modified"]}">{human_date(p["date_modified"])}</time></span><span>{esc(p["reading_time"])} read</span></p>
</div>
</header>
<div class="section section--white section--tight-top">
<div class="container article-layout">
<div>
<figure class="article-cover">{img(ctx, p["cover"], p["cover_alt"], "(min-width: 1024px) 760px, 100vw", eager=True)}</figure>
<div class="prose">
{render_tokens(ctx, p["body"]).strip()}
</div>
</div>
<aside class="article-aside" aria-label="Book a cleaning">
<div class="aside-card"><h2>Rather leave it to us?</h2><p>Our team handles this as part of every {esc(p.get("service_label", "deep cleaning"))} — with a fixed price agreed upfront.</p>
<div class="btn-row"><a class="btn btn--block" href="{ctx.href("contact-us.html")}">Get a Free Quote</a><a class="btn btn--outline btn--block" href="{ctx.href(p.get("service_url", "deep-cleaning.html"))}">See the service</a></div></div>
<div class="aside-card"><h2>Talk to Thalita</h2><p>Questions about your home? Call or text {BIZ["phone_display"]} — {BIZ["hours_display"]}.</p><a class="text-link" href="tel:{BIZ["phone_tel"]}">Call&nbsp;now {icon("arrow")}</a></div>
</aside>
</div>
</div>
</article>
<section class="section section--blush" aria-labelledby="related-title"><div class="container">
<div class="section-head section-head--split"><div><p class="eyebrow">Keep reading</p><h2 id="related-title">More from the blog</h2></div><p><a class="text-link" href="{ctx.href("blog/index.html")}">All articles {icon("arrow")}</a></p></div>
{related}
</div></section>
[[cta_band]]"""
    return build_page(meta, body)


def coverage_js():
    data = {"zips": COVERAGE["zips"], "aliases": COVERAGE["aliases"]}
    js = """/* Thalita's Cleaning — coverage checker (generated by site-src/thalitas-cleaning/build.py).
   Data: municipalities and ZIP codes of Middlesex, Norfolk and Suffolk Counties, MA
   (see tools/make_coverage_data.py). No external API, no geolocation. */
(function () {
  "use strict";
  var DATA = __DATA__;
  var form = document.getElementById("coverage-form");
  var input = document.getElementById("coverage-input");
  var out = document.getElementById("coverage-result");
  if (!form || !input || !out) return;
  var QUOTE = form.getAttribute("data-quote") || "contact-us.html";
  function norm(s) {
    return s.toLowerCase().replace(/[.,]/g, " ").replace(/\\b(ma|mass|massachusetts|usa|us)\\b/g, " ").replace(/\\s+/g, " ").trim();
  }
  function show(kind, html) { out.className = "coverage-result is-" + kind; out.innerHTML = html; if (typeof window.gtag === "function") window.gtag("event", "coverage_check", { result: kind }); }
  function check(raw) {
    var q = norm(raw || "");
    if (!q) { out.className = "coverage-result"; out.textContent = "Enter a Massachusetts city or 5-digit ZIP code."; return; }
    var zip = (q.match(/\\b\\d{5}\\b/) || [])[0];
    if (zip) {
      var hit = DATA.zips[zip];
      if (hit) return show("yes", "Yes! We serve <strong>" + hit[0] + " (" + zip + ")</strong> in " + hit[1] + " County. <a href=\\"" + QUOTE + "\\">Get your free quote</a>.");
      if (/^0[12]/.test(zip)) return show("maybe", "<strong>" + zip + "</strong> is outside our primary counties, but we may cover it case by case with a travel fee disclosed upfront. <a href=\\"" + QUOTE + "\\">Ask us</a>.");
      return show("no", "Sorry — <strong>" + zip + "</strong> is outside Massachusetts. We only serve Greater Boston and MetroWest.");
    }
    var county = DATA.aliases[q];
    if (!county) {
      var keys = Object.keys(DATA.aliases);
      for (var i = 0; i < keys.length; i++) { if (q.indexOf(keys[i]) === 0 && keys[i].length > 3) { county = DATA.aliases[keys[i]]; q = keys[i]; break; } }
    }
    var name = q.replace(/\\b\\w/g, function (c) { return c.toUpperCase(); });
    if (county) return show("yes", "Yes! We serve <strong>" + name + "</strong> in " + county + " County. <a href=\\"" + QUOTE + "\\">Get your free quote</a>.");
    return show("maybe", "We couldn't confirm <strong>" + name.replace(/</g, "") + "</strong>. Nearby towns are accepted case by case — <a href=\\"" + QUOTE + "\\">send us your address</a> or call <a href=\\"tel:+17745818037\\">(774) 581-8037</a>.");
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); check(input.value); });
  var params = new URLSearchParams(window.location.search);
  if (params.get("q")) { input.value = params.get("q"); check(params.get("q")); }
})();
"""
    return js.replace("__DATA__", json.dumps(data, separators=(",", ":"), sort_keys=True))


def finalize(out):
    """Keep the display phone on one line (non-breaking space/hyphen) in visible body text only."""
    head_part, sep, body_part = out.partition("</head>")
    body_part = body_part.replace(BIZ["phone_display"], "(774)&nbsp;581&#8209;8037").replace("Call (774)", "Call&nbsp;(774)")
    return head_part + sep + body_part


def write_static(pages):
    # sitemap.xml — every indexable page with lastmod
    urls = []
    for m in pages:
        if m.get("noindex") or m.get("sitemap") is False:
            continue
        lastmod = m.get("date_modified", BUILD_DATE)
        prio = m.get("priority", "0.7")
        urls.append(f"  <url>\n    <loc>{url_for(m['path'])}</loc>\n    <lastmod>{lastmod}</lastmod>\n    <priority>{prio}</priority>\n  </url>")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8", newline="\n")
    (SITE / "robots.txt").write_text(f"# Thalita's Cleaning — robots.txt (v2, {BUILD_DATE})\nUser-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")
    manifest = {
        "name": BIZ["short"], "short_name": "Thalita's", "description": "Residential cleaning in Greater Boston & MetroWest, MA.",
        "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#FFF8F5", "theme_color": "#A15363", "lang": "en-US",
        "icons": [
            {"src": "assets/icons/favicon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icons/favicon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "assets/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (SITE / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    (SITE / "assets/js/coverage.js").write_text(coverage_js(), encoding="utf-8", newline="\n")


def main():
    load_posts()
    built = []
    for f in sorted((HERE / "pages").glob("*.html")):
        meta, body = read_source(f)
        built.append(build_page(meta, body))
    for p in POSTS:
        built.append(build_post(p))
    write_static(built)
    print(f"built {len(built)} pages into {SITE.relative_to(ROOT)}/")


if __name__ == "__main__":
    sys.exit(main())
