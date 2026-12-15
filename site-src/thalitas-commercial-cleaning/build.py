#!/usr/bin/env python3
"""Builds thalitas-commercial-cleaning/ (green and gold brand, V6 logo kit).

Service texts live in content.py, blog articles in posts/*.md, everything else here. Then run:
    python3 site-src/thalitas-commercial-cleaning/build.py
Never edit the generated HTML by hand. assets/css/site.css and assets/js/hero.js are hand-written.
Contact data, icons and site.js come from the residential site, so they live in one place.
Standard library only (Python 3.11+).
"""
import html
import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SITE = ROOT / "thalitas-commercial-cleaning"
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


res = load("residential", ROOT / "site-src/thalitas-cleaning/build.py")
from content import ALT, FAQ, SECTORS, SERVICES, WORK  # noqa: E402  (same folder as this script)

BIZ, icon, esc = res.BIZ, res.icon, html.escape
res._I.update({
    "cart": '<circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/><path d="M2.5 4h3l2.4 11.2h10L20.5 8H6.4"/>',
    "utensils": '<path d="M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21v-7M17 14c-2 0-3-2-3-5.5S15.500 3 17 3z"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5zM3 12.500l9 5 9-5M3 17l9 5 9-5"/>',
    "drop": '<path d="M12 3s6.500 7 6.500 11.500a6.500 6.500 0 0 1-13 0C5.500 10 12 3 12 3z"/>',
})

# To launch: put the final address in BASE (with the last slash) and set LIVE = True. Canonicals, sitemap, robots.txt,
# structured data and .htaccess all follow. While LIVE is False every page carries noindex, so the preview stays out of Google.
BASE = "https://danmarques127-sys.github.io/thalitas-cleaning/thalitas-commercial-cleaning/"
LIVE = False
VERSION = "1.0.0"
NAME = "Thalita's Commercial Cleaning"
TEL = f'tel:{BIZ["phone_tel"]}'
NAV = [("Home", "index.html"), ("About", "about.html"), ("Services", None), ("Our Work", "our-work.html"), ("Blog", "blog/index.html"), ("Contact", "contact.html")]
PAIRS = [("vent", "Wall vent"), ("light", "Emergency light")]
TOWNS = {
    "Middlesex": "Marlborough, Hudson, Framingham, Natick, Sudbury, Wayland, Ashland, Hopkinton, Holliston, Maynard, Stow, Acton, Concord, Lexington, Bedford, Burlington, Waltham, Newton, Watertown, Belmont, Arlington, Cambridge, Somerville, Lowell",
    "Norfolk": "Wellesley, Needham, Dedham, Norwood, Walpole, Canton, Milton, Brookline, Quincy, Braintree, Medfield, Medway, Franklin",
    "Suffolk": "Boston, Chelsea, Revere, Winthrop",
}
HERO = ["retail-sales-floor", "kitchen-floor-scrub", "office-floor-machine", "restroom-vanity"]


# ---------- pieces ----------
def img(key, sizes, alt=None, eager=False):
    load_ = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="assets/img/{key}.webp" srcset="assets/img/{key}-540.webp 540w, assets/img/{key}.webp 1080w" sizes="{sizes}" '
            f'alt="{esc(ALT[key] if alt is None else alt)}" width="1080" height="1440" {load_} decoding="async">')


def wide(key, eager=False):
    """Full-width background photo: landscape crop on larger screens, portrait on phones. Decorative."""
    load_ = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture><source media="(min-width: 700px)" srcset="assets/img/{key}-wide.webp">'
            f'<img src="assets/img/{key}.webp" alt="" width="1080" height="1440" {load_} decoding="async"></picture>')


def eyebrow(t):
    return f'<p class="eyebrow">{t}</p>'


def head(label, title, text="", link=""):
    side = f'<div class="head-side"><p>{text}</p>{link}</div>' if text or link else ""
    return f'<div class="section-head"><div>{eyebrow(label)}<h2>{title}</h2></div>{side}</div>'


def more(href, text):
    return f'<a class="text-link" href="{href}">{text} {icon("arrow")}</a>'


# The tapered gold and green curve of the approved proposal folder and business cards.
def swoosh(fill="cream"):
    return (f'<svg class="swoosh" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            f'<path fill="var(--forest)" d="M0 44C420 150 980 120 1440 0V120H0Z"/>'
            f'<path fill="var(--gold)" d="M0 66C430 158 1000 128 1440 12V120H0Z"/>'
            f'<path fill="var(--{fill})" d="M0 72C430 160 1000 140 1440 34V121H0Z"/></svg>')


def cards(skip=None):
    out = "".join(
        f'<a class="service-card" href="{s["slug"]}.html">{img(s["photo"], "(min-width: 1180px) 33vw, (min-width: 600px) 50vw, 100vw")}'
        f'<span class="card-top"><b>{n:02d}</b>{icon(s["icon"])}</span>'
        f'<div><h3>{s["name"]}</h3><p>{s["short"]}</p><span class="card-link">Explore service {icon("arrow")}</span></div></a>'
        for n, s in enumerate(SERVICES, 1) if s["slug"] != skip)
    return f'<div class="service-grid">{out}</div>'


def gallery(keys):
    return '<div class="gallery">' + "".join(
        f'<figure>{img(k, "(min-width: 1180px) 25vw, (min-width: 600px) 50vw, 100vw")}<figcaption>{ALT[k]}</figcaption></figure>' for k in keys) + "</div>"


def before_after():
    return '<div class="ba-grid">' + "".join(
        '<figure class="ba"><div class="ba-pair">' + "".join(
            f'<div>{img(f"{k}-{w}", "(min-width: 600px) 25vw, 50vw", f"{what} {w} cleaning")}<span class="ba-tag">{w.title()}</span></div>' for w in ("before", "after"))
        + f"</div><figcaption>{what}</figcaption></figure>" for k, what in PAIRS) + "</div>"


def faq(items):
    return '<div class="faq">' + "".join(
        f'<details{" open" if n == 0 else ""}><summary>{q}{icon("plus")}</summary><div><p>{a}</p></div></details>' for n, (q, a) in enumerate(items)) + "</div>"


def trust():
    data = [("shield", "Insured &amp; bonded", "Protection on every visit"), ("user-check", "Background-checked", "Trained, vetted crew"),
            ("check-circle", "OSHA-trained team", "And proud ISSA members"), ("clock", "After-hours schedules", "Your operation keeps running")]
    return ('<section class="trust" aria-label="What you can count on"><div class="container"><ul>'
            + "".join(f"<li><span>{icon(i)}</span><div><strong>{t}</strong><small>{d}</small></div></li>" for i, t, d in data) + "</ul></div></section>")


def form(selected=""):
    def field(name, label, rule="", typ="text", auto="off", extra=""):
        r = f' required data-validate="{rule}" aria-describedby="q-{name}-error"' if rule else ""
        star = ' <span aria-hidden="true">*</span>' if rule else ""
        err = f'<span class="field-error" id="q-{name}-error"></span>' if rule else ""
        return f'<div class="field"><label for="q-{name}">{label}{star}</label><input id="q-{name}" name="{name}" type="{typ}" autocomplete="{auto}"{r}{extra}>{err}</div>'

    opts = "".join(f'<option{" selected" if s["slug"] == selected else ""}>{s["name"]}</option>' for s in SERVICES) + "<option>More than one / not sure</option>"
    freq = "".join(f"<option>{f}</option>" for f in ["Not sure yet", "One-time", "Daily", "A few times a week", "Weekly", "Every two weeks", "Monthly"])
    return f"""<div class="form-card"><h2>Request a walkthrough</h2><p>Tell us about your space. We reply within one business day.</p>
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
<div class="field"><label for="q-service">Service <span aria-hidden="true">*</span></label><select id="q-service" name="service" required data-validate="service" aria-describedby="q-service-error"><option value="">Choose a service</option>{opts}</select><span class="field-error" id="q-service-error"></span></div>
<div class="field"><label for="q-frequency">How often?</label><select id="q-frequency" name="frequency">{freq}</select></div>
<div class="field field--full"><label for="q-message">Anything we should know?</label><textarea id="q-message" name="message" maxlength="1500" placeholder="Number of restrooms, preferred hours, access, deadline"></textarea></div>
</div>
<button class="btn btn--block" type="submit">Send my request {icon("arrow")}</button>
<p class="form-legal">Fields marked * are required. By submitting, you agree that we may contact you by phone, text or email about this request. See our <a href="{res.BASE}policy.html">Privacy Policy</a>.</p>
<div class="form-status" role="status" aria-live="polite"></div>
</form></div>"""


def quote(selected=""):
    nxt = [("You send the details", "Through this form, a call, a text or WhatsApp."), ("We walk through the space", "A short visit to see surfaces, traffic and access."),
           ("You get a written proposal", "Scope, frequency and a fixed price. You decide.")]
    return f"""<section class="section section--white" id="quote"><div class="container quote-grid"><div>
{eyebrow("Free proposal")}<h2>A cleaning plan built around <em>your business</em>.</h2>
<p class="lead">Every space works differently. We look at yours first, then write down exactly what gets cleaned, how often and for how much.</p>
<ul class="check-list">{"".join(f"<li>{icon('check')}{t}</li>" for t in ["One-time projects or a recurring schedule", "Evening and early-morning visits available", "Fixed price for the scope, no hourly surprises"])}</ul>
<div class="next"><h3>What happens next</h3><ol>{"".join(f"<li><div><strong>{t}</strong><span>{d}</span></div></li>" for t, d in nxt)}</ol></div></div>
{form(selected)}</div></section>"""


def cta(photo="retail-aisle", title="Ready when your doors open."):
    return f"""<section class="cta">{wide(photo)}<div class="container"><div><h2>{title}</h2>
<p class="lead">Show us the space. You get a written scope and a fixed price, and you decide from there.</p></div>
<div class="cta-actions"><a class="btn" href="contact.html">Request a walkthrough {icon("arrow")}</a><a class="btn btn--line" href="{TEL}">{icon("phone")} {BIZ["phone_display"]}</a></div></div></section>"""


def page_hero(photo, title, lead, crumb, btn=True, fill="white"):
    b = f'<div class="btn-row"><a class="btn" href="#quote">Get a proposal {icon("arrow")}</a><a class="btn btn--line" href="{TEL}">{icon("phone")} {BIZ["phone_display"]}</a></div>' if btn else ""
    return f"""<section class="page-hero">{wide(photo, True)}<div class="container">
<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
<h1>{title}</h1><p class="lead">{lead}</p>{b}</div>{swoosh(fill)}</section>"""


def inline(s):
    """Bold, italic and links. Everything else in an article is shown as plain text, never as HTML."""
    s = esc(re.sub(r"\\([\\`*_{}\[\]()#+.!|-])", r"\1", s), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])|(?<!\w)_([^_]+)_(?!\w)", lambda m: f"<em>{m[1] or m[2]}</em>", s)

    def link(m):
        to = m[2].replace('"', "%22")
        if not re.match(r"https?://|mailto:|tel:|[\w./-]+(#[\w-]+)?$", to):
            return m[1]
        return f'<a href="{to}"' + (' target="_blank" rel="noopener"' if to.startswith("http") else "") + f">{m[1]}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def markdown(text):
    """The part of Markdown an article needs: headings, paragraphs, lists and tables.
    shortcut: no nested lists or pictures inside the text, switch to a Markdown library if articles need them."""
    out, kind, buf = [], None, []

    def flush():
        nonlocal kind
        if kind == "p":
            out.append(f"<p>{inline(' '.join(buf))}</p>")
        elif kind in ("ul", "ol"):
            start = f' start="{buf[0][0]}"' if kind == "ol" and buf[0][0] != "1" else ""
            out.append(f"<{kind}{start}>" + "".join(f"<li>{inline(x)}</li>" for _, x in buf) + f"</{kind}>")
        elif kind == "table":
            rows = [[inline(c.strip()) for c in r.strip("|").split("|")] for r in buf if not re.fullmatch(r"[|:\s-]+", r)]
            cells = lambda r, tag: "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>"
            out.append(f'<div class="table-wrap"><table><thead>{cells(rows[0], "th")}</thead><tbody>{"".join(cells(r, "td") for r in rows[1:])}</tbody></table></div>')
        kind = None
        buf.clear()

    for line in text.splitlines():
        line = line.strip()
        if m := re.match(r"(#{1,4})\s+(.+)", line):
            flush()
            out.append(f"<h{max(2, len(m[1]))}>{inline(m[2])}</h{max(2, len(m[1]))}>")
        elif m := re.match(r"(?:[-*+]|(\d+)[.)])\s+(.+)", line):
            new = "ol" if m[1] else "ul"
            if kind != new:
                flush()
            kind = new
            buf.append((m[1], m[2]))
        elif line.startswith("|"):
            if kind != "table":
                flush()
            kind = "table"
            buf.append(line)
        elif not line:
            if kind not in ("ul", "ol"):  # a blank line between items does not end a list
                flush()
        else:
            if kind != "p":
                flush()
            kind = "p"
            buf.append(line)
    flush()
    return "\n".join(out)


def load_posts():
    posts = []
    for f in sorted((HERE / "posts").glob("*.md")):
        _, meta, body = f.read_text(encoding="utf-8").split("+++", 2)
        p = tomllib.loads(meta)
        lost = [k for k in ("title", "summary", "date", "image") if not p.get(k)]
        assert not lost and body.strip(), f"{f.name}: fill in {', '.join(lost) or 'the text'}"
        if p.get("draft"):
            continue
        p |= {"slug": f.stem, "date": str(p["date"])[:10], "image": p["image"].lstrip("/"), "body": markdown(body)}
        # Photos of ours have small versions and a share image; an uploaded photo is used as it is.
        key = Path(p["image"]).name.removesuffix("-wide.webp")
        own = (SITE / f"assets/img/og/{key}.jpg").exists()
        p["photo"] = key if own else None
        p["share"] = f"assets/img/og/{key}.jpg" if own else p["image"]
        p["alt"] = p.get("image_alt") or (ALT[key] if own else p["title"])
        posts.append(p)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


POSTS = load_posts()


def read_time(p):
    return max(2, round(len(re.sub("<[^>]+>", " ", p["body"]).split()) / 200))


def nice_date(iso):
    y, m, d = iso.split("-")
    return f'{"January February March April May June July August September October November December".split()[int(m) - 1]} {int(d)}, {y}'


def post_cards(posts, row=False):
    """row: a carousel on phones and tablets, like the other card rows. The blog page itself shows the full list."""
    def pic(p):
        if p["photo"]:
            return img(p["photo"], "(min-width: 1024px) 33vw, (min-width: 600px) 50vw, 100vw", "")
        return f'<img src="{esc(p["image"])}" alt="" loading="lazy" decoding="async">'
    return f'<div class="post-grid{" gallery" if row else ""}">' + "".join(
        f'<article class="post-card"><a class="post-image" href="blog/{p["slug"]}.html" tabindex="-1" aria-hidden="true">{pic(p)}</a>'
        f'<div><h3><a href="blog/{p["slug"]}.html">{esc(p["title"], quote=False)}</a></h3><p>{esc(p["summary"], quote=False)}</p>'
        f'<a class="read-more" href="blog/{p["slug"]}.html" aria-label="Read article: {esc(p["title"])}">Read article {icon("arrow")}</a></div></article>' for p in posts) + "</div>"


# ---------- pages ----------
def home():
    slides = "".join(f'<div class="slide{" is-on" if n == 0 else ""}">{wide(k, n == 0)}</div>' for n, k in enumerate(HERO))
    why = [("01", "A scope in writing", "You approve what gets cleaned and how often before the first visit."),
           ("02", "The right equipment", "Floor machines, auto scrubbers and HEPA-filter vacuums, operated by trained people."),
           ("03", "Hours that suit you", "We work after closing or before opening, so customers never step around us."),
           ("04", "If we miss it, we fix it", "Tell us within 24–48 hours and we come back to the area at no extra cost.")]
    process = [("Discover", "We learn about your space.", "Type of business, size, restrooms, traffic and the hours that work for you."),
               ("Walkthrough", "We see it in person.", "A short visit tells us more than a form: surfaces, build-up, access and priorities."),
               ("Proposal", "You approve the plan.", "Scope, frequency and a fixed price in writing. Nothing starts without your yes."),
               ("Service", "We keep the standard.", "The crew follows your checklist on every visit, and adjusts when your needs change.")]
    reviews = (f'<div class="reviews"><p>See what clients say about us on</p><a href="{esc(res.GOOGLE_REVIEWS)}" target="_blank" rel="noopener">{icon("star")} Google</a>'
               f'<a href="{res.SOCIAL[4][1]}" target="_blank" rel="noopener">{icon("thumbtack")} Thumbtack</a></div>')
    return f"""<section class="hero" aria-label="Introduction"><div class="slides" aria-hidden="true">{slides}</div>
<div class="container"><div class="hero-copy">{eyebrow("MetroWest &amp; Greater Boston")}
<h1>Your business, ready&nbsp;for <em>business</em>.</h1>
<p class="lead">Commercial cleaning for offices, stores, kitchens and shared buildings, done by an insured crew that works around your hours.</p>
<div class="btn-row"><a class="btn" href="#quote">Request a walkthrough {icon("arrow")}</a><a class="btn btn--line" href="our-work.html">See our work</a></div></div>
<div class="hero-dots" hidden></div></div>{swoosh()}</section>
{trust()}
{quote()}
<section class="section section--dark"><div class="container">{head("Our services", "From the sales floor to the back kitchen.", "One crew for daily upkeep, floor care and the big one-time jobs.", more("services.html", "All services"))}
{cards()}</div></section>
<section class="section"><div class="container why"><div class="why-photo">{img("retail-shelving", "(min-width: 1024px) 45vw, 100vw")}<img class="why-seal" src="assets/brand/logo-emblem-dark.webp" width="526" height="480" alt="" loading="lazy" decoding="async"></div>
<div>{eyebrow("Why Thalita's")}<h2>Standards you can see from the front door.</h2><p class="lead">Family-owned, hands-on and based in Marlborough. The people who plan the work are the people you talk to.</p>
<ul class="why-list">{"".join(f"<li><b>{n}</b><div><h3>{t}</h3><p>{d}</p></div></li>" for n, t, d in why)}</ul></div></div></section>
<section class="section section--white"><div class="container">{head("On the job", "Real jobs. Our own crew.", "No stock photos here. Our team took these while working.", more("our-work.html", "See all our work"))}
{gallery(["kitchen-floor-scrub", "retail-case-detail", "office-floor-machine", "kitchen-autoscrubber"])}</div></section>
<section class="section section--dark sectors-band"><div class="container">{head("Where we work", "Spaces that can't afford to look tired.", "Don't see yours? Tell us about it. If we can clean it properly, we'll say so.")}
<ul class="sectors">{"".join(f"<li>{icon(i)}<h3>{t}</h3><p>{d}</p></li>" for i, t, d in SECTORS)}</ul></div></section>
<section class="section"><div class="container process"><div>{eyebrow("How we work")}<h2>A clear process, start to finish.</h2><p class="lead">You always know what is being cleaned, when and at what price.</p><a class="btn btn--dark" href="#quote">Start with a walkthrough {icon("arrow")}</a></div>
<ol>{"".join(f"<li><div><span>{k}</span><h3>{t}</h3><p>{d}</p></div></li>" for k, t, d in process)}</ol></div></section>
<section class="section section--white"><div class="container">{head("Before &amp; after", "The details people stop noticing.", "Until they are clean again.")}{before_after()}</div></section>
<section class="section"><div class="container faq-grid"><div>{eyebrow("FAQ")}<h2>Good questions, straight answers.</h2><p class="lead">Need something more specific? Call <a href="{TEL}">{BIZ["phone_display"]}</a>.</p>{reviews}</div>{faq(FAQ)}</div></section>
<section class="section section--white"><div class="container">{head("Blog", "Useful reading for whoever runs the building.", link=more("blog/index.html", "All articles"))}{post_cards(POSTS[:3], True)}</div></section>
{cta()}"""


def services():
    return (page_hero("retail-aisle", "Commercial cleaning services", "Choose one service or combine them. The scope is written around your space, your traffic and your hours.", "Services")
            + f'<section class="section section--white"><div class="container">{head("What we clean", "Pick one service, or combine them.")}{cards()}</div></section>' + trust() + quote().replace("section--white", "section--cream") + cta("office-floor-machine"))


def service(s):
    groups = "".join(f'<div class="scope"><h3>{t}</h3><ul>{"".join(f"<li>{icon('check')}{x}</li>" for x in items)}</ul></div>' for t, items in s["scope"])
    return (page_hero(s["hero"], s["title"], s["lead"], s["name"])
            + f"""<section class="section section--white"><div class="container split"><div>{eyebrow("What we do")}<h2>{s["h2"]}</h2>{"".join(f"<p>{p}</p>" for p in s["text"])}</div>
<div class="photo">{img(s["photo"], "(min-width: 1024px) 45vw, 100vw")}</div></div></section>
<section class="section section--dark"><div class="container">{head("Typical scope", "What's included.", "A starting point. Your written proposal lists exactly what applies to your space.")}<div class="scopes">{groups}</div></div></section>
<section class="section"><div class="container">{head("On the job", "Our crew at work.", link=more("our-work.html", "See all our work"))}{gallery(s["gallery"])}</div></section>"""
            + quote(s["slug"])
            + f'<section class="section"><div class="container faq-grid"><div>{eyebrow("FAQ")}<h2>Before you book.</h2></div>{faq(s["faq"])}</div></section>'
            + f'<section class="section section--dark"><div class="container">{head("More services", "Often combined with this one.", link=more("services.html", "All services"))}{cards(s["slug"])}</div></section>' + cta())


def work():
    out = [page_hero("kitchen-floor-scrub", "Our work", "Stores, kitchens and offices, photographed by our own crew on the job.", "Our Work", False)]
    for n, (label, title, keys) in enumerate(WORK):
        out.append(f'<section class="section{"" if n % 2 else " section--white"}"><div class="container">{head(label, title)}{gallery(keys)}</div></section>')
    out.append(f'<section class="section section--dark"><div class="container">{head("Before &amp; after", "The details people stop noticing.", "Until they are clean again.")}{before_after()}</div></section>')
    return "".join(out) + cta("retail-sales-floor")


def about():
    values = [("shield", "Reliability", "We show up, we communicate and we keep our word."), ("star", "Detail", "A written checklist, so corners and edges get the same attention as the middle of the room."),
              ("user-check", "Safe work", "OSHA-trained crews, safe chemical handling, PPE and slip-and-fall prevention."), ("heart", "Respect", "Your space, your staff and your customers are treated with care.")]
    return page_hero("retail-shelving", "Family values. Professional standards.", "Thalita's Commercial Cleaning is the business side of a family-owned company from Marlborough, Massachusetts.", "About", False) + f"""
<section class="section section--white"><div class="container split"><div>{eyebrow("Our story")}<h2>It started with one hardworking woman.</h2>
<p>Thalita built this company on honesty, discipline and love for detail. What began with one person showing up and doing the job right grew into a trusted cleaning service for families and businesses across Massachusetts.</p>
<p>Our commercial crew brings that same care to larger spaces: sales floors, kitchens, offices and buildings fresh out of construction. The equipment is bigger. The standard is the same.</p>
<a class="btn btn--dark" href="our-work.html">See our work {icon("arrow")}</a></div>
<div class="photo">{img("retail-case-detail", "(min-width: 1024px) 45vw, 100vw")}</div></div></section>
<section class="section section--dark sectors-band"><div class="container">{head("What we stand for", "How we work, every visit.")}<ul class="sectors">{"".join(f"<li>{icon(i)}<h3>{t}</h3><p>{d}</p></li>" for i, t, d in values)}</ul></div></section>
{trust()}{quote()}{cta("office-hallway")}"""


def contact():
    return page_hero("office-hallway", "Tell us about your space", "We reply within one business day to set up a walkthrough.", "Contact", False) + f"""
<section class="section section--white" id="quote"><div class="container quote-grid"><div>{eyebrow("Talk to us")}<h2>Call, text or write.</h2><ul class="contact-list">
<li>{icon("phone")}<a href="{TEL}">{BIZ["phone_display"]}</a></li>
<li>{icon("whatsapp")}<a href="{BIZ["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></li>
<li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li>
<li>{icon("pin")}<a href="{esc(BIZ["maps"])}" target="_blank" rel="noopener">{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}</a></li>
<li>{icon("clock")}<span>{BIZ["hours_display"]} (cleaning can be scheduled after hours)</span></li></ul>
<div class="next"><h3>Service area</h3><p>Middlesex, Norfolk and Suffolk Counties, including MetroWest and Greater Boston. <a href="service-areas.html">See the towns we serve</a>.</p></div></div>
{form()}</div></section>{trust()}
<section class="section"><div class="container faq-grid"><div>{eyebrow("FAQ")}<h2>Good questions, straight answers.</h2></div>{faq(FAQ)}</div></section>"""


def areas():
    for c, names in TOWNS.items():
        wrong = [n for n in names.split(", ") if n.lower() not in res.COVERAGE["aliases"]]
        assert not wrong, f"outside the service area: {wrong}"
    cols = "".join(f'<div class="scope"><h3>{c} County</h3><ul class="towns">{"".join(f"<li>{n}</li>" for n in names.split(", "))}</ul></div>' for c, names in TOWNS.items())
    return page_hero("office-hallway", "Commercial cleaning in MetroWest and Greater Boston", "Based in Marlborough, working in offices, stores and kitchens across three counties.", "Service Areas", fill="pine") + f"""
<section class="section section--dark"><div class="container">{head("Where we go", "Towns we serve.", "We cover all of Middlesex, Norfolk and Suffolk Counties. These are some of the places people ask about most.")}<div class="scopes">{cols}</div></div></section>
<section class="section"><div class="container split"><div>{eyebrow("Not on the list?")}<h2>Ask us anyway.</h2><p>Towns next to our area are considered case by case, depending on the size of the job and the schedule. A travel fee may apply, and you will see it in the proposal before you decide.</p><p>For larger one-time projects, such as a store opening or a post-construction cleaning, tell us the address and the dates.</p><a class="btn btn--dark" href="services.html">See our services {icon("arrow")}</a></div>
<div class="photo">{img("office-polished-floor", "(min-width: 1024px) 45vw, 100vw")}</div></div></section>""" + quote() + cta()


def blog():
    return page_hero("office-floor-machine", "Insights for cleaner, better-run workplaces", "Practical advice on offices, kitchens, stores and restrooms, from people who clean them.", "Blog", False) + f"""
<section class="section posts"><div class="container"><h2>Latest articles</h2><p>Cleaning advice and guidance from Thalita's commercial team.</p>{post_cards(POSTS)}</div></section>""" + cta()


def post(p):
    svc = next((s for s in SERVICES if s["slug"] == p.get("service")), None)
    related = [x for x in POSTS if x is not p][:3]
    return f"""<div class="article-bar"><div class="container"><a href="blog/index.html">{icon("arrow", "back")} All articles</a><a href="contact.html">Request a walkthrough</a></div></div>
<div class="article-shell"><article class="article"><p class="article-kicker">Thalita's Commercial Cleaning <span>/</span> {svc["name"] if svc else "Cleaning insights"}</p>
<h1>{esc(p["title"], quote=False)}</h1><p class="article-meta">By the Thalita's Cleaning team <span>·</span> <time datetime="{p["date"]}">{nice_date(p["date"])}</time> <span>·</span> {read_time(p)} min read</p>
<p class="article-lede">{esc(p["summary"], quote=False)}</p>
<img class="article-cover" src="{esc(p["image"])}" width="1600" height="900" alt="{esc(p["alt"])}" fetchpriority="high" decoding="async">
<div class="prose">{p["body"]}</div>
<div class="article-footer"><h2>Need a cleaner workplace?</h2><p>Show us the space and get a written scope with a fixed price.</p><a class="btn" href="contact.html">Request a walkthrough {icon("arrow")}</a></div></article></div>
<section class="section section--white"><div class="container">{head("Keep reading", "More from the blog.", link=more("blog/index.html", "All articles"))}{post_cards(related, True)}</div></section>"""


def not_found():
    return page_hero("retail-aisle", "This page isn't here", "The address may have changed. Try one of these instead.", "Page not found", False).replace("</div><svg class=\"swoosh\"", '<div class="btn-row"><a class="btn" href="index.html">Home</a><a class="btn btn--line" href="services.html">Services</a><a class="btn btn--line" href="contact.html">Contact</a></div></div><svg class="swoosh"') + f'<section class="section section--white"><div class="container">{head("Services", "What we clean.")}{cards()}</div></section>'


# ---------- shell ----------
def logo(variant, w, h):
    return f'<img src="assets/brand/{variant}.webp" width="{w}" height="{h}" alt="Thalita\'s Cleaning LLC"'


def url(path):
    return BASE + path.removesuffix("index.html")


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def graph(path, title, desc, photo, crumbs, kind, extra):
    """One connected JSON-LD graph per page. Plain text only, so entities are decoded at the end."""
    u, biz = url(path), BASE + "#business"
    counties = [{"@type": "AdministrativeArea", "name": f"{c} County, Massachusetts"} for c in TOWNS]
    business = res.business_ld() | {
        "@type": "LocalBusiness", "@id": biz, "name": NAME, "legalName": BIZ["name"], "url": BASE, "logo": BASE + "assets/brand/icon-512.png",
        "image": [BASE + "assets/img/og/retail-sales-floor.jpg", BASE + "assets/img/og/kitchen-floor-scrub.jpg"],
        "description": "Commercial cleaning for offices, stores, kitchens and shared buildings in MetroWest and Greater Boston.",
        "parentOrganization": {"@type": "Organization", "@id": res.BASE + "#business", "name": BIZ["name"], "url": res.BASE},
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": url(s["slug"] + ".html")}} for s in SERVICES]}
    del business["alternateName"]
    page = {"@type": kind, "@id": u + "#webpage", "url": u, "name": title, "description": desc, "inLanguage": "en-US", "dateModified": res.BUILD_DATE,
            "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": biz}, "primaryImageOfPage": {"@type": "ImageObject", "url": BASE + photo}}
    nodes = [business, {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": NAME, "inLanguage": "en-US", "publisher": {"@id": biz}}, page]
    if crumbs is not None:
        trail = [("Home", "index.html")] + crumbs + [(None, path)]
        page["breadcrumb"] = {"@id": u + "#breadcrumb"}
        nodes.append({"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": l or title.split(" | ")[0], "item": url(h)} for n, (l, h) in enumerate(trail, 1)]})
    if "service" in extra:
        s = extra["service"]
        nodes.append({"@type": "Service", "@id": u + "#service", "name": s["name"], "serviceType": s["name"], "description": s["lead"], "url": u, "provider": {"@id": biz}, "areaServed": counties})
    if "faq" in extra:
        nodes.append({"@type": "FAQPage", "@id": u + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in extra["faq"]]})
    if "post" in extra:
        p = extra["post"]
        page["dateModified"] = p["date"]
        nodes.append({"@type": "BlogPosting", "@id": u + "#article", "headline": p["title"], "description": p["summary"], "image": [BASE + photo], "datePublished": p["date"], "dateModified": p["date"],
                      "author": {"@type": "Organization", "name": BIZ["name"], "url": url("about.html")}, "publisher": {"@id": biz}, "mainEntityOfPage": {"@id": u + "#webpage"}, "inLanguage": "en-US"})
    return json.loads(html.unescape(json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False).replace("&quot;", '\\"')))


def relink(page, path):
    """Links are written from the site root. Articles sit one folder down, and a 404 can be shown at any depth."""
    pre = BASE if path == "404.html" else "../" if path.startswith("blog/") else ""
    if pre:
        page = re.sub(r'((?:href|src)=")(?!https?:|tel:|mailto:|#)', rf"\1{pre}", page)
        page = re.sub(r'(srcset="[^"]+")', lambda m: m[0].replace("assets/img/", pre + "assets/img/"), page)
    return page


def shell(path, title, desc, photo, crumbs, kind, body, extra):
    cur = ' aria-current="page"'
    sub = [("All services", "services.html")] + [(s["name"], s["slug"] + ".html") for s in SERVICES]
    items = []
    for n, h in NAV:
        if h:
            items.append(f'<li><a class="nav-link" href="{h}"{cur if h == path or (n == "Blog" and path.startswith("blog/")) else ""}>{n}</a></li>')
        else:
            on = any(t == path for _, t in sub)
            lis = "".join(f'<li><a href="{t}"{cur if t == path else ""}>{l}</a></li>' for l, t in sub)
            items.append(f'<li><button class="nav-parent{" is-current" if on else ""}" type="button" aria-expanded="false">{n}{icon("chevron")}</button><ul class="subnav">{lis}</ul></li>')
    found = path != "404.html"
    meta = [f'<meta name="robots" content="{"index,follow,max-image-preview:large,max-snippet:-1" if LIVE and found else "noindex"}">']
    if found:
        alt = extra["post"]["alt"] if "post" in extra else ALT[photo]
        photo = extra["post"]["share"] if "post" in extra else f"assets/img/og/{photo}.jpg"
        size = ['<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">'] if "/og/" in photo else []
        meta += [f'<link rel="canonical" href="{url(path)}">', f'<meta property="og:url" content="{url(path)}">', f'<meta property="og:image" content="{BASE}{photo}">',
                 *size, f'<meta property="og:image:alt" content="{esc(alt)}">',
                 '<meta name="twitter:card" content="summary_large_image">', '<meta name="twitter:site" content="@cleanthalitas">', ld(graph(path, title, desc, photo, crumbs, kind, extra))]
        if "post" in extra:
            meta.append(f'<meta property="article:published_time" content="{extra["post"]["date"]}">')
    social = "".join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{icon(i)}</a></li>' for n, u, i in res.SOCIAL)
    lst = lambda xs: "".join(f'<li><a href="{t}">{l}</a></li>' for l, t in xs)
    hero_js = f'<script src="assets/js/hero.js?v={VERSION}" defer></script>' if path == "index.html" else ""
    return relink(f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{chr(10).join(meta)}
<meta name="theme-color" content="#082E25">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="{"article" if "post" in extra else "website"}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="assets/brand/icon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="assets/brand/icon-192.png">
<link rel="apple-touch-icon" href="assets/brand/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Montserrat:wght@500;600;700&amp;display=swap">
<link rel="stylesheet" href="assets/css/site.css?v={VERSION}">
</head>
<body{' class="solid-header"' if "post" in extra else ""}>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
<div class="utility"><div class="container"><ul><li>{icon("pin")}Serving Greater Boston &amp; MetroWest, MA</li><li>{icon("clock")}{BIZ["hours_display"]}</li></ul><ul><li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li><li>{icon("phone")}<a href="{TEL}"><strong>{BIZ["phone_display"]}</strong></a></li></ul></div></div>
<div class="container header-inner">
<a class="brand" href="index.html" aria-label="{NAME}, home">{logo("logo-horizontal-dark", 377, 160)}><span>Commercial<br>Cleaning</span></a>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul class="nav-list">{"".join(items)}</ul><div class="nav-cta"><a class="btn" href="contact.html">Request a walkthrough {icon("arrow")}</a><a class="btn btn--line" href="{TEL}">{icon("phone")} {BIZ["phone_display"]}</a></div></nav>
<div class="header-actions"><a class="btn" href="contact.html">Request a walkthrough</a></div>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">{icon("menu", "icon-menu")}{icon("close", "icon-close")}<span class="label">Menu</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="container">
<div class="footer-grid">
<div class="footer-brand">{logo("logo-emblem-dark", 526, 480)} loading="lazy" decoding="async"><p>Commercial cleaning by a family-owned company from Marlborough, serving MetroWest and Greater Boston.</p><ul class="social">{social}</ul></div>
<div><h2>Services</h2><ul>{lst(sub[1:])}</ul></div>
<div><h2>Company</h2><ul>{lst([("About", "about.html"), ("Our Work", "our-work.html"), ("Service Areas", "service-areas.html"), ("Blog", "blog/index.html"), ("Contact", "contact.html"), ("Home cleaning", res.BASE)])}</ul></div>
<div><h2>Contact</h2><ul class="footer-contact"><li>{icon("phone")}<a href="{TEL}">{BIZ["phone_display"]}</a></li><li>{icon("whatsapp")}<a href="{BIZ["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></li><li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li><li>{icon("pin")}<a href="{esc(BIZ["maps"])}" target="_blank" rel="noopener">{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}</a></li></ul></div>
</div>
<ul class="badges"><li>Insured &amp; Bonded</li><li>Background-Checked</li><li>ISSA Member</li><li>OSHA-Trained Team</li></ul>
<div class="footer-bottom"><p>© {res.BUILD_DATE[:4]} {esc(BIZ["name"])}. All rights reserved.</p><ul><li><a href="{res.BASE}policy.html">Privacy Policy</a></li><li><a href="{res.BASE}terms.html">Terms of Use</a></li></ul></div>
</div></footer>
<div class="mobile-cta"><a class="btn btn--line" href="{TEL}">{icon("phone")} Call</a><a class="btn" href="contact.html">Walkthrough</a></div>
<script src="assets/js/site.js?v={VERSION}" defer></script>{hero_js}
</body>
</html>
""", path)


TAIL = "Thalita's Commercial"
SVC = [("Services", "services.html")]
# path, title, description, share photo, breadcrumb parents (None: no breadcrumb), schema page type, content, extra structured data
PAGES = [
    ("index.html", f"Commercial Cleaning in MetroWest &amp; Boston | {TAIL}", "Insured commercial cleaning for offices, retail, kitchens and shared buildings in Marlborough, MetroWest and Greater Boston. Written scope, fixed price.", "retail-sales-floor", None, "WebPage", home, {"faq": FAQ}),
    ("services.html", f"Commercial Cleaning Services | {TAIL}", "Office, retail, commercial kitchen, floor care, restroom and post-construction cleaning for businesses in MetroWest and Greater Boston.", "retail-aisle", [], "CollectionPage", services, {}),
    ("our-work.html", f"Our Work: Real Commercial Cleaning Jobs | {TAIL}", "Photos from real commercial cleaning jobs in Massachusetts: grocery stores, commercial kitchens, offices, restrooms and floor care.", "kitchen-floor-scrub", [], "CollectionPage", work, {}),
    ("about.html", f"About Our Commercial Cleaning Team | {TAIL}", "A family-owned commercial cleaning company from Marlborough, MA. Insured, bonded, background-checked and OSHA-trained.", "retail-shelving", [], "AboutPage", about, {}),
    ("service-areas.html", f"Service Areas: MetroWest &amp; Greater Boston | {TAIL}", "Commercial cleaning in Marlborough, Framingham, Natick, Newton, Waltham, Boston and towns across Middlesex, Norfolk and Suffolk Counties.", "office-hallway", [], "WebPage", areas, {}),
    ("contact.html", f"Request a Cleaning Walkthrough | {TAIL}", "Tell us about your space and get a written scope with a fixed price. We reply within one business day.", "office-hallway", [], "ContactPage", contact, {}),
    ("blog/index.html", f"Commercial Cleaning Blog | {TAIL}", "Practical advice on office schedules, kitchen floors, restrooms, store openings and cleaning costs from a Massachusetts commercial cleaning team.", "office-floor-machine", [], "CollectionPage", blog, {}),
    ("404.html", f"Page Not Found | {TAIL}", "This page could not be found.", "retail-aisle", [], "WebPage", not_found, {}),
] + [(s["slug"] + ".html", f'{s.get("seo", s["name"])} in MetroWest &amp; Boston, MA', s["desc"], s["hero"], SVC, "WebPage", lambda s=s: service(s), {"service": s, "faq": s["faq"]}) for s in SERVICES
] + [(f'blog/{p["slug"]}.html', esc(p["title"], quote=False) + (" | Thalita's" if len(p["title"]) < 52 else ""), esc(p["summary"]), p["photo"], [("Blog", "blog/index.html")], "WebPage", lambda p=p: post(p), {"post": p}) for p in POSTS]


def htaccess():
    """Caching, security headers and compression are the same as on the residential site (its sections 3 to 6)."""
    common = (ROOT / "thalitas-cleaning/.htaccess").read_text(encoding="utf-8")
    common = common[common.index("# 3. Security headers") - 72:].lstrip("-# \n")
    host = BASE.split("/")[2]
    canonical = f"""  RewriteCond %{{HTTPS}} !=on [OR]
  RewriteCond %{{HTTP_HOST}} !^{re.escape(host)}$ [NC]
  RewriteRule ^ https://{host}%{{REQUEST_URI}} [R=301,L,NE]
""" if LIVE else "  # The HTTPS and host redirect is written here by build.py once LIVE is True.\n"
    return f"""# {NAME}: Apache / cPanel. Generated by site-src/thalitas-commercial-cleaning/build.py, do not edit.
DirectoryIndex index.html
Options -Indexes
ErrorDocument 404 /404.html

<IfModule mod_rewrite.c>
  RewriteEngine On
{canonical}  # One address per page: /index.html -> /
  RewriteCond %{{THE_REQUEST}} \\s/+(blog/)?index\\.html[\\s?] [NC]
  RewriteRule ^(blog/)?index\\.html$ /$1 [R=301,L]
</IfModule>

# ---------------------------------------------------------------------
# {common}"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    assert markdown("# A\n\n1. x\n\n2. **y** <b>\n\nz [a](b.html) [c](javascript:1)") == '<h2>A</h2>\n<ol><li>x</li><li><strong>y</strong> &lt;b&gt;</li></ol>\n<p>z <a href="b.html">a</a> c</p>'
    for path, title, desc, photo, crumbs, kind, fn, extra in PAGES:
        write(SITE / path, shell(path, title, desc, photo, crumbs, kind, fn(), extra))
    for old in (SITE / "blog").glob("*.html"):  # an article that was deleted or turned back into a draft
        if f"blog/{old.name}" not in {p[0] for p in PAGES}:
            old.unlink()
    listed = sorted((path, extra["post"]["date"] if "post" in extra else res.BUILD_DATE) for path, *_, extra in PAGES if path != "404.html")
    write(SITE / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{url(p)}</loc><lastmod>{d}</lastmod></url>\n" for p, d in listed) + "</urlset>\n")
    write(SITE / "robots.txt", f"# {NAME}\nUser-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    write(SITE / ".htaccess", htaccess())
    write(SITE / "assets/js/site.js", (ROOT / "thalitas-cleaning/assets/js/site.js").read_text(encoding="utf-8"))
    write(SITE / "site.webmanifest", json.dumps({
        "name": NAME, "short_name": "Thalita's", "start_url": "./", "display": "browser", "background_color": "#082E25", "theme_color": "#082E25",
        "icons": [{"src": f"assets/brand/icon-{z}.png", "sizes": f"{z}x{z}", "type": "image/png"} for z in (192, 512)]}, indent=2) + "\n")
    missing = sorted({str(q) for path, *_ in PAGES for ref in re.findall(r"assets/[\w./-]+", (SITE / path).read_text(encoding="utf-8")) if not (q := SITE / ref).exists()})
    assert not missing, f"missing files: {missing}"
    print(f"built {len(PAGES)} pages into {SITE.name}/")
