#!/usr/bin/env python3
"""Builds thalitas-commercial-cleaning/ (green and gold brand).

Edit the text here, then run:  python3 site-src/thalitas-commercial-cleaning/build.py
Never edit the generated HTML by hand. The stylesheet (assets/css/site.css) is hand-written.
Contact data, icons and site.js come from the residential site, so they live in one place.
Standard library only (Python 3.10+).
"""
import html
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "thalitas-commercial-cleaning"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("residential", ROOT / "site-src/thalitas-cleaning/build.py")
res = importlib.util.module_from_spec(spec)
spec.loader.exec_module(res)
BIZ, icon, esc = res.BIZ, res.icon, html.escape

BASE = None  # final address, e.g. "https://www.example.com/". While None, every page tells search engines not to index it.
NAME = "Thalita's Commercial Cleaning"
TEL = f'tel:{BIZ["phone_tel"]}'
NAV = [("Home", "index.html"), ("Services", "services.html"), ("Our Work", "our-work.html"), ("Contact", "contact.html")]

# id, name, short text, long text, checklist, photo, alt
SERVICES = [
    ("offices", "Offices &amp; professional suites", "Reception, workstations, meeting rooms and kitchenettes, ready before your team arrives.",
     "A consistent routine for offices, studios and professional suites. We follow a written checklist, so every visit covers the same ground.",
     ["Reception, desks and meeting rooms", "Kitchenettes and break areas", "High-touch points and interior glass", "Trash removal, vacuuming and mopping"],
     "office-hallway", "Clean office hallway with a shining floor"),
    ("retail", "Retail &amp; grocery", "Sales floors, shelving and display cases for stores that are opening, resetting or open every day.",
     "From a full pre-opening clean to regular upkeep. Our crews work through large sales floors section by section, including shelving and refrigerated cases.",
     ["Sales floors and checkout areas", "Shelving and displays", "Refrigerated cases", "Entrances, glass and back hallways"],
     "retail-case-detail", "Team member wiping down a refrigerated display case in a grocery store"),
    ("kitchens", "Commercial kitchens", "Grease and residue removed from floors, stainless steel and prep areas.",
     "Kitchens need more than a mop. We scrub tile floors by machine and detail the stainless steel around your line, prep and dish areas.",
     ["Machine-scrubbed tile floors", "Stainless steel walls, tables and shelves", "Sinks and dish stations", "Corners and edges"],
     "kitchen-floor-scrub", "Crew member machine-scrubbing the tile floor of a commercial kitchen"),
    ("floors", "Floor care", "Machine scrubbing and buffing that brings hard floors back.",
     "Daily traffic dulls a floor long before it wears out. We use professional scrubbers and floor machines to lift built-in soil and leave an even finish.",
     ["Machine scrubbing", "Buffing", "Tile and other hard floors", "Carpet vacuuming"],
     "office-floor-machine", "Team member running a floor machine in a large office"),
    ("restrooms", "Restrooms", "Cleaned, disinfected and restocked, because people judge a business by this room.",
     "We clean first and then disinfect every fixture and high-touch point, and we restock supplies as part of the visit.",
     ["Toilets, urinals, sinks and partitions", "Mirrors, counters and dispensers", "Floors and grout lines", "Supply restocking"],
     "restroom-stalls", "Commercial restroom with clean stalls and floor"),
    ("turnover", "Post-construction &amp; turnover", "Dust, stickers and residue gone, so the space is ready to open, lease or inspect.",
     "For build-outs, renovations and tenant changes. We clean from the top down, from vents and light fixtures to the last pass on the floor.",
     ["Vents, ledges and light fixtures", "Fine dust on walls and surfaces", "Sticker and residue removal", "Final floor clean before handover"],
     "backpack-vacuum", "Team member vacuuming a utility room with a backpack vacuum"),
]
WORK = [
    ("Retail &amp; grocery", [("retail-sales-floor", "Grocery store sales floor"), ("retail-aisle", "Aisle beside refrigerated cases"),
                              ("retail-case-detail", "Wiping down a display case"), ("retail-shelving", "Cleaning tall store shelving")]),
    ("Kitchens &amp; dining", [("kitchen-floor-scrub", "Machine-scrubbing a kitchen floor"), ("kitchen-autoscrubber", "Automatic scrubber on tile"),
                               ("kitchen-line-clean", "Commercial kitchen floor"), ("dining-floor-scrub", "Scrubbing a dining area floor")]),
    ("Offices &amp; floors", [("office-floor-machine", "Floor machine in a large office"), ("office-polished-floor", "Office floor with an even shine"),
                              ("office-kitchenette", "Office kitchenette and floor"), ("office-carpet", "Carpet in an empty suite")]),
]
PAIRS = [("vent", "Wall vent"), ("light", "Emergency light")]


def img(key, alt, sizes, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="assets/img/{key}.webp" srcset="assets/img/{key}-540.webp 540w, assets/img/{key}.webp 1080w" sizes="{sizes}" '
            f'alt="{esc(alt)}" width="1080" height="1440" {load} decoding="async">')


def service_cards():
    cards = "".join(
        f'<a class="service-card" href="services.html#{i}">{img(k, alt, "(min-width: 1180px) 33vw, (min-width: 600px) 50vw, 100vw")}'
        f'<div><h3>{n}</h3><p>{short}</p></div></a>' for i, n, short, _, _, k, alt in SERVICES)
    return f'<div class="service-grid">{cards}</div>'


def gallery(items):
    return '<div class="gallery">' + "".join(
        f'<figure>{img(k, alt, "(min-width: 1180px) 25vw, (min-width: 600px) 50vw, 100vw")}<figcaption>{alt}</figcaption></figure>' for k, alt in items) + "</div>"


def before_after():
    return '<div class="ba-grid">' + "".join(
        '<figure class="ba"><div class="ba-pair">' + "".join(
            f'<div>{img(f"{k}-{w}", f"{what} {w} cleaning", "(min-width: 600px) 25vw, 50vw")}<span class="ba-tag">{w.title()}</span></div>' for w in ("before", "after"))
        + f"</div><figcaption>{what}</figcaption></figure>" for k, what in PAIRS) + "</div>"


def steps():
    data = [("Tell us about the space", "Type of business, approximate size, restrooms and the schedule you have in mind."),
            ("We walk through it", "A short visit, so we see the surfaces, the traffic and what matters to you."),
            ("You get a written proposal", "Scope, frequency and a fixed price, in writing, before we start."),
            ("We clean around your hours", "After-hours schedules are available, so your operation keeps running.")]
    return '<ol class="steps">' + "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in data) + "</ol>"


def cta():
    return f"""<section class="cta"><div class="container"><h2>Let's walk through your space.</h2>
<p class="lead">You get a written scope and a fixed price. We reply within one business day.</p>
<div class="btn-row"><a class="btn" href="contact.html">Request a walkthrough {icon("arrow")}</a><a class="btn btn--line" href="{TEL}">{icon("phone")} {BIZ["phone_display"]}</a></div></div></section>"""


def page_head(title, lead):
    return f'<section class="page-head"><div class="container"><h1>{title}</h1><p class="lead">{lead}</p></div></section>'


def form():
    def field(name, label, rule="", typ="text", auto="off", extra=""):
        r = f' required data-validate="{rule}" aria-describedby="q-{name}-error"' if rule else ""
        star = ' <span aria-hidden="true">*</span>' if rule else ""
        err = f'<span class="field-error" id="q-{name}-error"></span>' if rule else ""
        return f'<div class="field"><label for="q-{name}">{label}{star}</label><input id="q-{name}" name="{name}" type="{typ}" autocomplete="{auto}"{r}{extra}>{err}</div>'

    opts = "".join(f"<option>{n}</option>" for _, n, *_ in SERVICES) + "<option>More than one / not sure</option>"
    freq = "".join(f"<option>{f}</option>" for f in ["Not sure yet", "One-time", "Daily", "A few times a week", "Weekly", "Every two weeks", "Monthly"])
    return f"""<div class="form-card"><h2>Request a walkthrough</h2>
<form class="quote-form" id="commercial-quote" action="{res.FORM_ACTION}" method="POST" novalidate>
<input type="hidden" name="_subject" value="New COMMERCIAL quote request">
<input type="hidden" name="page" value="Commercial site">
<div class="hp-field" aria-hidden="true"><label for="q-gotcha">Leave this field empty</label><input type="text" id="q-gotcha" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<div class="form-grid">
{field("name", "Your name", "name", auto="name", extra=' maxlength="80"')}
{field("business", "Business name", auto="organization", extra=' maxlength="120"')}
{field("phone", "Phone", "phone", "tel", "tel", ' maxlength="20"')}
{field("email", "Email", "email", "email", "email", ' maxlength="120"')}
{field("location", "City or ZIP code", "location", auto="postal-code", extra=' maxlength="60"')}
{field("size", "Approximate square feet", extra=' maxlength="40"')}
<div class="field"><label for="q-service">What needs cleaning? <span aria-hidden="true">*</span></label><select id="q-service" name="service" required data-validate="service" aria-describedby="q-service-error"><option value="">Choose one</option>{opts}</select><span class="field-error" id="q-service-error"></span></div>
<div class="field"><label for="q-frequency">How often?</label><select id="q-frequency" name="frequency">{freq}</select></div>
<div class="field field--full"><label for="q-message">Anything we should know?</label><textarea id="q-message" name="message" maxlength="1500" placeholder="Number of restrooms, preferred hours, access, deadline"></textarea></div>
</div>
<button class="btn btn--block" type="submit">Send request {icon("arrow")}</button>
<p class="form-legal">Fields marked * are required. By submitting, you agree that we may contact you by phone, text or email about this request.</p>
<div class="form-status" role="status" aria-live="polite"></div>
</form></div>"""


def home():
    facts = [("shield", "Insured &amp; bonded"), ("user-check", "Background-checked crews"), ("clipboard", "Written scope, fixed price"), ("clock", "After-hours schedules")]
    return f"""<section class="hero"><div class="container hero-grid"><div>
<h1>Your business, ready&nbsp;for <span>business</span>.</h1>
<p class="lead">Commercial cleaning for offices, stores, kitchens and shared buildings in Marlborough, MetroWest and Greater Boston.</p>
<div class="btn-row"><a class="btn" href="contact.html">Request a walkthrough {icon("arrow")}</a><a class="btn btn--line" href="our-work.html">See our work</a></div></div>
<div class="hero-photo">{img("kitchen-autoscrubber", "Crew member cleaning a commercial kitchen floor with an automatic scrubber", "(min-width: 1024px) 40vw, 100vw", True)}</div>
</div></section>
<section class="facts" aria-label="What you can count on"><div class="container"><ul>{"".join(f"<li>{icon(i)}{t}</li>" for i, t in facts)}</ul></div></section>
<section class="section"><div class="container"><div class="section-head"><h2>What we clean</h2><p>One company for daily upkeep, floors and the big one-time jobs.</p></div>
{service_cards()}</div></section>
<section class="section section--white"><div class="container"><div class="section-head"><h2>Real jobs, our own crew</h2><p>These photos were taken by our team on commercial jobs.</p></div>
{gallery([WORK[0][1][0], WORK[1][1][0], WORK[2][1][0], WORK[0][1][3]])}
<p class="after"><a class="text-link" href="our-work.html">See all our work {icon("arrow")}</a></p></div></section>
<section class="section"><div class="container"><div class="section-head"><h2>How it works</h2></div>{steps()}</div></section>
{cta()}"""


def services():
    out = [page_head("Commercial cleaning services", "Choose one service or combine them. The scope is written around your space, your traffic and your hours.")]
    for n, (i, name, _, text, items, k, alt) in enumerate(SERVICES):
        lis = "".join(f"<li>{icon('check')}{x}</li>" for x in items)
        out.append(f"""<section class="section{' section--white' if n % 2 else ''}" id="{i}"><div class="container split{' split--flip' if n % 2 else ''}">
<div class="photo">{img(k, alt, "(min-width: 1024px) 40vw, 100vw")}</div>
<div><h2>{name}</h2><p class="lead">{text}</p><ul class="check-list">{lis}</ul><a class="btn" href="contact.html">Get a proposal {icon("arrow")}</a></div></div></section>""")
    return "\n".join(out) + cta()


def work():
    out = [page_head("Our work", "Stores, kitchens and offices, photographed by our own crew on the job.")]
    for n, (title, items) in enumerate(WORK):
        out.append(f'<section class="section{" section--white" if n % 2 else ""}"><div class="container"><div class="section-head"><h2>{title}</h2></div>{gallery(items)}</div></section>')
    out.append(f'<section class="section section--white"><div class="container"><div class="section-head"><h2>Before &amp; after</h2><p>The details people stop noticing, until they are clean.</p></div>{before_after()}</div></section>')
    return "\n".join(out) + cta()


def contact():
    return page_head("Tell us about your space", "We reply within one business day to set up a walkthrough.") + f"""
<section class="section"><div class="container contact-grid"><div><h2>Talk to us</h2><ul class="contact-list">
<li>{icon("phone")}<a href="{TEL}">{BIZ["phone_display"]}</a></li>
<li>{icon("chat")}<a href="{BIZ["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></li>
<li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li>
<li>{icon("pin")}<a href="{BIZ["maps"]}" target="_blank" rel="noopener">{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}</a></li>
<li>{icon("clock")}<span>Office hours: {BIZ["hours_display"]}</span></li></ul>
<p>We serve Middlesex, Norfolk and Suffolk Counties. Nearby towns are considered case by case.</p></div>
{form()}</div></section>"""


def shell(path, title, desc, body):
    links = "".join(f'<li><a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == path else ""}>{n}</a></li>' for n, h in NAV)
    svc = "".join(f'<li><a href="services.html#{i}">{n}</a></li>' for i, n, *_ in SERVICES)
    # Plain text on purpose: the approved V6 logo file is not in the repository and may not be redrawn.
    brand = f'<a class="brand" href="index.html" aria-label="{NAME}, home"><strong>Thalita\'s</strong><span>Commercial Cleaning</span></a>'
    index = f'<link rel="canonical" href="{BASE}{"" if path == "index.html" else path}">' if BASE else '<meta name="robots" content="noindex">'
    return f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{index}
<meta name="theme-color" content="#082E25">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="data:,">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&amp;family=Montserrat:wght@600;700;800&amp;display=swap">
<link rel="stylesheet" href="assets/css/site.css?v=0.1.0">
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="container header-inner">{brand}
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span class="label">Menu</span></button>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul>{links}</ul><a class="btn" href="contact.html">Request a walkthrough</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="container footer-grid">
<div>{brand}<p>The commercial division of {esc(BIZ["name"])}, family-owned in Marlborough, Massachusetts.</p></div>
<div><h2>Services</h2><ul>{svc}</ul></div>
<div><h2>Contact</h2><ul><li><a href="{TEL}">{BIZ["phone_display"]}</a></li><li><a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li><li>{BIZ["hours_display"]}</li></ul></div>
</div><div class="container footer-bottom"><p>© {res.BUILD_DATE[:4]} {esc(BIZ["name"])}. All rights reserved.</p><a href="{res.BASE}">Looking for home cleaning?</a></div></footer>
<div class="mobile-cta"><a class="btn btn--line" href="{TEL}">{icon("phone")} Call</a><a class="btn" href="contact.html">Walkthrough</a></div>
<script src="assets/js/site.js?v=0.1.0" defer></script>
</body>
</html>
"""


PAGES = [
    ("index.html", f"Commercial Cleaning in MetroWest &amp; Boston | {NAME}", "Insured commercial cleaning for offices, retail, kitchens and shared buildings in Marlborough, MetroWest and Greater Boston. Written scope, fixed price.", home),
    ("services.html", f"Services | {NAME}", "Office, retail, commercial kitchen, floor care, restroom and post-construction cleaning for businesses in MetroWest and Greater Boston.", services),
    ("our-work.html", f"Our Work | {NAME}", "Photos from real commercial cleaning jobs: grocery stores, commercial kitchens, offices and floor care.", work),
    ("contact.html", f"Request a Walkthrough | {NAME}", "Tell us about your space and get a written scope with a fixed price. We reply within one business day.", contact),
]

if __name__ == "__main__":
    for path, title, desc, fn in PAGES:
        (SITE / path).write_text(shell(path, title, desc, fn()), encoding="utf-8", newline="\n")
    js = (ROOT / "thalitas-cleaning/assets/js/site.js").read_text(encoding="utf-8")
    (SITE / "assets/js").mkdir(parents=True, exist_ok=True)
    (SITE / "assets/js/site.js").write_text(js, encoding="utf-8", newline="\n")
    print(f"built {len(PAGES)} pages into {SITE.name}/")
