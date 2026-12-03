"""Builds the Neatcom site: real HTML files, one per page, no runtime.

Why a generator rather than a page builder. The site this replaces needed
46 stylesheets and 46 scripts to show text and pictures, and its 29
products were invisible to Google. Here every page is written to disk as
finished HTML with its own title, description, canonical and structured
data. A crawler gets the content in the first response; a browser gets
one cached stylesheet and the images actually on screen.

    python build.py            -> dist/
    python -m http.server -d dist 8080   (to look at it)

Nothing here needs installing. Standard library only.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

from content import (ADAS_EVENTS, CATEGORY_BLURB, DMS_EVENTS, FAQS, MEDIA, NAV,
                     PRODUCTS, SITE)

OUT = Path(__file__).parent / "dist"
ASSETS = Path(__file__).parent / "assets"
SCENE = Path(__file__).parent / "scene3d"
TODAY = date.today().isoformat()

pages: list[tuple[str, str]] = []        # (url path, change frequency) for the sitemap


BASE = SITE.get("base", "").rstrip("/")


def u(path: str) -> str:
    """An internal URL, prefixed when the site is served from a subpath.

    GitHub Pages serves a project repo from /<repo>/, so a bare "/assets/"
    would resolve against the user domain and 404. Everything internal goes
    through here so there is one place that knows.
    """
    return BASE + path if path.startswith("/") else path


def slug(text: str) -> str:
    text = text.lower().replace("&", " and ").replace("°", " degree ")
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text)).strip("-")


def e(text: str) -> str:
    return html.escape(str(text), quote=True)


# ----------------------------------------------------------------------
# Shared furniture
# ----------------------------------------------------------------------

def head(title: str, desc: str, path: str, extra_ld: list | None = None,
         og_image: str | None = None) -> str:
    """Everything above the fold of the HTML itself.

    Each page gets its own title and description. The old site repeated
    one of them across the lot and duplicated a word in another, which is
    why its contact page read "Wireless Wireless Vehicle Solutions".
    """
    canonical = (SITE["origin"] + path) if not SITE.get("staging") else (
        SITE.get("preview_origin", SITE["origin"]) + u(path))
    robots = ("\n<meta name=\"robots\" content=\"noindex,nofollow\">"
              if SITE.get("staging") else "")
    blocks = "".join(
        f'\n<script type="application/ld+json">{json.dumps(b, separators=(",", ":"))}</script>'
        for b in (extra_ld or []))
    return f"""<!doctype html>
<html lang="en-GB">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">{robots}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_image or SITE['logo'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2733">
<link rel="icon" href="{e(SITE['logo'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://www.neatcom.co.uk">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700;800&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=IBM+Plex+Mono:wght@500&amp;display=swap">
<link rel="stylesheet" href="{u('/assets/site.css')}">{blocks}
"""


def header(path: str) -> str:
    def links(cls: str) -> str:
        return "".join(
            f'<a href="{u(link)}"{" aria-current=\"page\"" if path.startswith(link) and link != "/" else ""}>{t}</a>'
            for link, t in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header>
  <div class="wrap bar">
    <a class="logo" href="{u('/')}" aria-label="{e(SITE['name'])} home">
      <img src="{e(SITE['logo'])}" alt="{e(SITE['name'])}" width="140" height="34" fetchpriority="high">
    </a>
    <nav class="main" aria-label="Main">{links('main')}</nav>
    <button class="themer" id="themer" type="button" aria-label="Switch between light and dark">&#9680;</button>
    <a class="callbtn" href="tel:{SITE['tel_link']}">{SITE['tel_display']}</a>
  </div>
  <div class="mobnav"><div class="wrap">{links('mob')}</div></div>
</header>
<div class="strip"><div class="wrap">
  <span><b>Every clip, reviewed by the camera first.</b> Phone use, fatigue and tailgating
    flagged in the cab, not found weeks later in a folder.</span>
  <a href="{u('/ai-cameras/')}">See what it catches &rarr;</a>
</div></div>
"""


def crumbs(trail: list[tuple[str, str]]) -> str:
    parts, items = [], []
    for i, (url, label) in enumerate(trail):
        last = i == len(trail) - 1
        parts.append(e(label) if last else f'<a href="{u(url)}">{e(label)}</a>')
        items.append({"@type": "ListItem", "position": i + 1, "name": label,
                      "item": SITE["origin"] + url})
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                     "itemListElement": items}, separators=(",", ":"))
    return (f'<div class="wrap crumbs">{"<span>/</span>".join(parts)}</div>'
            f'<script type="application/ld+json">{ld}</script>')


def quote_band(context: str = "") -> str:
    """The same next step on every page: quote, call or message."""
    pre = (f'<textarea id="f-msg" name="message" placeholder="Vehicle types, registrations, '
           f'deadlines you are working to&hellip;">{e(context)}</textarea>' if context else
           '<textarea id="f-msg" name="message" placeholder="Vehicle types, registrations, '
           'deadlines you are working to&hellip;"></textarea>')
    return f"""
<section class="quoteband" id="quote">
  <div class="wrap qgrid">
    <div>
      <p class="eyebrow" style="color:#ffc46b">Get a quote</p>
      <h2>Tell us about the fleet.</h2>
      <p>We come back with a fitted price, not a list price. If you would rather talk it
         through, someone who knows the regulations will answer the phone.</p>
      <div class="contact-list">
        <a href="tel:{SITE['tel_link']}">&#128222; <span>{SITE['tel_display']}
          <small>Monday to Friday, trade enquiries welcome</small></span></a>
        <a href="https://wa.me/{SITE['whatsapp']}" rel="noopener">&#128172; <span>WhatsApp
          <small>Send a photo of the vehicle and we will spec it</small></span></a>
        <a href="mailto:{SITE['email']}">&#9993; <span>{SITE['email']}
          <small>We reply the same working day</small></span></a>
      </div>
    </div>
    <div>
      <form id="leadform" novalidate>
        <div class="row2">
          <div><label for="f-name">Your name *</label>
            <input id="f-name" name="name" autocomplete="name" required></div>
          <div><label for="f-co">Company *</label>
            <input id="f-co" name="company" autocomplete="organization" required></div>
        </div>
        <div class="row2">
          <div><label for="f-email">Email *</label>
            <input id="f-email" name="email" type="email" autocomplete="email" required></div>
          <div><label for="f-tel">Phone</label>
            <input id="f-tel" name="phone" type="tel" autocomplete="tel"></div>
        </div>
        <div class="row2">
          <div><label for="f-size">Fleet size</label>
            <select id="f-size" name="fleet_size">
              <option value="">Select&hellip;</option><option>1&ndash;5 vehicles</option>
              <option>6&ndash;20 vehicles</option><option>21&ndash;50 vehicles</option>
              <option>51&ndash;200 vehicles</option><option>200+ vehicles</option>
            </select></div>
          <div><label for="f-need">What do you need? *</label>
            <select id="f-need" name="requirement" required>
              <option value="">Select&hellip;</option>
              <option>DVS / Progressive Safe System</option><option>FORS package</option>
              <option>Cameras &amp; recorders</option><option>Tracking</option>
              <option>Tachograph downloads &amp; analysis</option><option>TPMS</option>
              <option>Something else</option>
            </select></div>
        </div>
        <div><label for="f-msg">Anything else we should know?</label>{pre}</div>
        <div class="hp" aria-hidden="true">
          <label for="f-web">Leave this empty</label><input id="f-web" name="website" tabindex="-1" autocomplete="off">
        </div>
        <label class="consent"><input type="checkbox" id="f-ok" name="consent" required>
          <span>I am happy for {e(SITE['name'])} to contact me about this enquiry.</span></label>
        <button class="btn btn-primary" type="submit" style="justify-content:center">Send enquiry</button>
        <p class="formnote" id="formnote">We use this only to answer your enquiry. No lists, no sharing.</p>
      </form>
      <div id="done" class="ok" hidden></div>
    </div>
  </div>
</section>
"""


def footer() -> str:
    cats = sorted({c for c, *_ in PRODUCTS})
    cat_links = "".join(
        f'<a href="{u("/products/" + slug(c) + "/")}">{e(c)}</a>' for c in cats[:5])
    return f"""
<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <img src="{e(SITE['logo'])}" alt="{e(SITE['name'])}" width="130" height="32" loading="lazy" style="margin-bottom:12px">
        <p style="max-width:34ch">Fleet compliance, vehicle safety systems and telematics,
          supplied and fitted across the UK.</p>
      </div>
      <div><h4>Compliance</h4>
        <a href="/progressive-safe-system/">DVS &amp; PSS</a><a href="/fors/">FORS packages</a>
        <a href="/tachograph/">Tachograph</a><a href="/faqs/">FAQs</a></div>
      <div><h4>Products</h4>{cat_links}<a href="/products/">All products</a></div>
      <div><h4>Contact</h4>
        <a href="tel:{SITE['tel_link']}">{SITE['tel_display']}</a>
        <a href="mailto:{SITE['email']}">{SITE['email']}</a>
        <a href="https://wa.me/{SITE['whatsapp']}" rel="noopener">WhatsApp</a>
        <a href="/contact/">Contact page</a></div>
    </div>
    <div class="legal">
      <span>&copy; {date.today().year} {e(SITE['legal'])}</span><span>&middot;</span>
      <span>Registered in England</span><span>&middot;</span>
      <a href="{u('/sitemap.xml')}" style="display:inline">Sitemap</a>
    </div>
  </div>
</footer>
<script src="{u('/assets/site.js')}" defer></script>
"""


def write(path: str, title: str, desc: str, body: str, *, ld: list | None = None,
          og_image: str | None = None, freq: str = "monthly") -> None:
    doc = head(title, desc, path, ld, og_image) + header(path) + body + footer()
    if BASE:
        # One chokepoint for the subpath. Catching it here rather than at every
        # href means a link added later cannot quietly miss the prefix and 404
        # on GitHub Pages. Absolute URLs and anchors are left alone.
        doc = re.sub(r'(href|src)="/(?!' + BASE.lstrip('/') + r'/)',
                     lambda m: f'{m.group(1)}="{BASE}/', doc)
    target = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")
    pages.append((path, freq))


# ----------------------------------------------------------------------
# Reusable blocks
# ----------------------------------------------------------------------

def product_card(cat: str, name: str, img: str) -> str:
    return f"""<a class="card" href="{u("/products/" + slug(name) + "/")}">
  <div class="ph"><img loading="lazy" decoding="async" width="300" height="300"
    src="{MEDIA}{img}" alt="{e(name)}"></div>
  <div class="meta"><span class="cat">{e(cat)}</span><h3>{e(name)}</h3>
    <span class="go">View &amp; price &rarr;</span></div></a>"""


def scene_embed(poster: str, alt: str, query: str, heading: str, blurb: str,
                label: str = "Open the 3D view") -> str:
    """The interactive vehicle, behind a poster frame.

    The scene is a real WebGL page under /blind-spot/, which means three.js:
    1.4 MB that would otherwise land on every visitor who never clicks it.
    So the page ships a 50 KB still and swaps in the iframe on click. Without
    JavaScript, and for a crawler, the still stays and the link below it goes
    to the same scene as a page of its own. Nothing is hidden from either.
    """
    return f"""<section class="panel"><div class="wrap">
  <div class="section-head"><p class="eyebrow">See it, rather than read it</p>
    <h2>{e(heading)}</h2><p>{e(blurb)}</p></div>
  <figure class="scene" data-src="{e(u('/blind-spot/') + '?embed=1&' + query)}">
    <img src="{u('/assets/' + poster)}" alt="{e(alt)}" width="1600" height="900"
         loading="lazy" decoding="async">
    <button type="button" class="scene-go">{e(label)}</button>
  </figure>
  <p class="scene-fallback"><a href="{u('/blind-spot/')}">Open the vehicle on its own page
    &rarr;</a> Drag to turn it, and switch each camera on to see what it covers.</p>
</div></section>"""


def faq_block(items: list[tuple[str, str]]) -> tuple[str, dict]:
    markup = "".join(
        f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary>'
        f'<div class="ans"><p>{e(a)}</p></div></details>'
        for i, (q, a) in enumerate(items))
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    return markup, ld


ORG_LD = {
    "@context": "https://schema.org", "@type": "Organization",
    "name": SITE["legal"], "alternateName": SITE["name"], "url": SITE["origin"] + "/",
    "logo": SITE["logo"], "email": SITE["email"], "telephone": "+" + SITE["tel_link"].lstrip("+"),
    "areaServed": "GB",
    "description": "Fleet compliance, vehicle safety systems and telematics, supplied and "
                   "fitted across the UK.",
}


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------

def build_home() -> None:
    recorders = [p for p in PRODUCTS if p[0] == "Vehicle video recorders"][:4]
    featured = "".join(product_card(c, n, i) for c, n, i, _ in recorders)
    body = f"""<main id="main">
<section class="hero"><div class="wrap">
  <div class="hero-grid">
    <div>
      <p class="eyebrow">AI cameras &middot; driver monitoring &middot; telematics</p>
      <h1>The camera that tells you before the insurer does.</h1>
      <p class="lede">AI cameras that spot phone use, fatigue and tailgating as they happen,
        warn the driver in the cab, and send you the clip. Fitted with the tracking and
        tachograph the same vehicle already needs.</p>
      <div class="cta-row">
        <a class="btn btn-primary" href="#quote">Book a demo on one vehicle</a>
        <a class="btn btn-ghost" href="/ai-cameras/">See what it detects</a>
      </div>
      <div class="trustline">
        <span><i class="tick">&#10003;</i> Nationwide mobile fitting</span>
        <span><i class="tick">&#10003;</i> One supplier, one install visit</span>
        <span><i class="tick">&#10003;</i> 3,000+ vehicles supported</span>
      </div>
    </div>
    <div class="checker">
      <p class="eyebrow">What the camera flags</p>
      <h3>In the cab, in real time.</h3>
      <p class="sub" style="margin:6px 0 12px">A warning the driver hears, and a clip you can
        open. Not a folder somebody has to trawl through afterwards.</p>
      <div class="kit one">
        {"".join(f'<div><i class="tick">&#10003;</i> <span><strong>{e(n)}.</strong> {e(d)}</span></div>' for n, d in DMS_EVENTS[:5])}
      </div>
      <a class="btn btn-primary" href="#quote" style="margin-top:14px;width:100%;justify-content:center">
        See it on your own vehicle</a>
    </div>
  </div>
  <div class="facts">
    <div class="fact"><b>Live</b><span>Events reach you over 4G as they happen</span>
      <small>Not on a card somebody collects later</small></div>
    <div class="fact"><b>In-cab</b><span>The driver is warned first, before anyone else sees it</span>
      <small>Coaching, rather than catching people out</small></div>
    <div class="fact"><b>8ch</b><span>Cameras on one recorder, road and cab together</span>
      <small>Front, nearside, rear, interior</small></div>
    <div class="fact"><b>One fit</b><span>Cameras, tracking and tachograph in a single visit</span>
      <small>One supplier, one vehicle off the road</small></div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="section-head"><p class="eyebrow">Start where you are</p>
    <h2>Three reasons fleets call us.</h2>
    <p>Most people arrive with one of these. Pick the one that sounds like yours.</p></div>
  <div class="paths">
    <a class="path" href="/driver-monitoring/"><span class="k">Risk &amp; insurance</span>
      <h3>My premium keeps going up and I can't prove anything</h3>
      <p>Driver monitoring and dash cam footage that exonerates your driver in a disputed
         claim, and shows an underwriter the risk is being managed rather than argued about.</p>
      <span class="go">See driver monitoring &rarr;</span></a>
    <a class="path" href="/adas/"><span class="k">Prevention</span>
      <h3>I want the incident not to happen at all</h3>
      <p>Forward collision, headway and lane departure warnings that act in the second before
         a shunt, rather than recording it neatly for the claim.</p>
      <span class="go">See ADAS &rarr;</span></a>
    <a class="path" href="/tachograph/"><span class="k">Admin</span>
      <h3>I'm drowning in tachograph and compliance paperwork</h3>
      <p>Remote download, infringement reporting and analysis, so cards and vehicle units are
         pulled on time without anyone walking to the yard.</p>
      <span class="go">See the tacho service &rarr;</span></a>
  </div>
</div></section>

<section class="panel"><div class="wrap">
  <div class="section-head"><p class="eyebrow">The recorder behind it</p>
    <h2>One box, road and cab together.</h2>
    <p>The AI runs on the recorder in the vehicle, so detection does not depend on a signal.
       The clip is what travels, not the whole day's footage.</p></div>
  <div class="grid">{featured}</div>
  <p style="margin-top:22px"><a class="btn btn-ghost btn-sm" href="/products/">
    See all {len(PRODUCTS)} products &rarr;</a></p>
</div></section>

{scene_embed(
    "blind-spot-poster.jpg",
    "A cyclist at the kerb alongside the cab of a rigid lorry, standing in the red "
    "wedge a seated driver cannot see",
    "view=corner",
    "The red wedge is the reason any of this exists.",
    "That is the nearside blind spot on a 26 tonne rigid, with a cyclist standing in it. "
    "Turn the nearside camera on and watch it disappear.",
    "Show me the blind spot")}

<section><div class="wrap">
  <div class="section-head"><p class="eyebrow">Proof</p>
    <h2>What customers say, once we start asking them.</h2>
    <p>Neatcom has no findable reviews online today and no published case studies. These slots
       are built and waiting for real, named customers with fleet sizes and results.
       Nothing here is invented.</p></div>
  <div class="proof">
    <div class="quote"><span class="slot">Case study slot 1</span>
      <p>A DVS retrofit across a mixed tipper fleet. Vehicle count, turnaround, and the penalty
         charges avoided.</p></div>
    <div class="quote"><span class="slot">Case study slot 2</span>
      <p>A camera rollout used to defend an insurance claim. What the footage showed and what
         it saved.</p></div>
    <div class="quote"><span class="slot">Case study slot 3</span>
      <p>Tachograph analysis for an operator with a licence undertaking. Infringements before
         and after.</p></div>
  </div>
</div></section>
{quote_band()}
</main>"""
    write("/", "Neatcom | DVS, FORS & Fleet Safety Systems Fitted Nationwide",
          "Progressive Safe System and DVS kits, vehicle cameras, tracking and tachograph "
          "services for UK fleets. Surveyed, supplied and fitted nationwide.",
          body, ld=[ORG_LD], freq="weekly")


def build_service(path: str, title: str, h1: str, desc: str, eyebrow: str,
                  intro: str, prose: str, image: tuple[str, str] | None,
                  faqs: list[tuple[str, str]] | None = None,
                  related: list[str] | None = None, embed: str = "") -> None:
    fig = ""
    if image:
        src, cap = image
        fig = f"""<figure class="media"><img loading="lazy" decoding="async" width="760" height="475"
          src="{MEDIA}{src}" alt="{e(cap)}"><figcaption>{e(cap)}</figcaption></figure>"""
    faq_html, faq_ld = faq_block(faqs) if faqs else ("", None)
    rel = ""
    if related:
        cards = "".join(product_card(c, n, i) for c, n, i, _ in PRODUCTS if n in related)
        rel = f"""<section class="panel"><div class="wrap">
          <div class="section-head"><h2>Equipment for this</h2></div>
          <div class="grid">{cards}</div></div></section>"""
    service_ld = {"@context": "https://schema.org", "@type": "Service", "name": h1,
                  "serviceType": title, "provider": {"@type": "Organization", "name": SITE["legal"]},
                  "areaServed": "GB", "description": desc}
    body = f"""<main id="main">
{crumbs([("/", "Home"), (path, h1)])}
<section class="page-head"><div class="wrap">
  <p class="eyebrow">{eyebrow}</p><h1>{h1}</h1>
  <p class="lede" style="margin-top:14px">{intro}</p>
  <div class="cta-row"><a class="btn btn-primary" href="#quote">Get a fitted quote</a>
    <a class="btn btn-ghost" href="tel:{SITE['tel_link']}">Call {SITE['tel_display']}</a></div>
</div></section>
<section style="padding-top:28px"><div class="wrap two">
  <div class="prose">{prose}</div><div>{fig}</div>
</div></section>
{embed}
{rel}
{f'<section class="panel"><div class="wrap narrow"><div class="section-head"><h2>Questions</h2></div>{faq_html}</div></section>' if faq_html else ''}
{quote_band()}
</main>"""
    write(path, title, desc, body,
          ld=[service_ld] + ([faq_ld] if faq_ld else []))


def build_products() -> None:
    cats = sorted({c for c, *_ in PRODUCTS})
    nav = ('<div class="catnav"><a href="/products/" aria-current="page">All</a>'
           + "".join(f'<a href="/products/{slug(c)}/">{e(c)}</a>' for c in cats) + "</div>")
    cards = "".join(product_card(c, n, i) for c, n, i, _ in PRODUCTS)
    ld = {"@context": "https://schema.org", "@type": "ItemList",
          "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "url": f"{SITE['origin']}/products/{slug(n)}/",
               "name": n} for i, (_, n, _, _) in enumerate(PRODUCTS)]}
    body = f"""<main id="main">
{crumbs([("/", "Home"), ("/products/", "Products")])}
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Hardware</p><h1>Everything we supply and fit.</h1>
  <p class="lede" style="margin-top:14px">Cameras, recorders, monitors, trackers, alarms and
    complete compliance packages. Price depends on vehicle type and quantity, so each one is
    quoted fitted rather than listed.</p>
</div></section>
<section style="padding-top:26px"><div class="wrap">{nav}<div class="grid">{cards}</div>
  <p class="sub" style="margin-top:20px">{len(PRODUCTS)} products. Every one supplied and
    fitted, nationwide.</p></div></section>
{quote_band()}
</main>"""
    write("/products/", f"Products | {len(PRODUCTS)} Fleet Safety & Telematics Products | Neatcom",
          "Vehicle cameras, video recorders, monitors, trackers, warning alarms and DVS and "
          "FORS compliance packages, supplied and fitted across the UK.", body, ld=[ld],
          freq="weekly")

    # one page per category
    for c in cats:
        rows = [p for p in PRODUCTS if p[0] == c]
        cnav = ('<div class="catnav"><a href="/products/">All</a>'
                + "".join(f'<a href="/products/{slug(x)}/"'
                          f'{" aria-current=\"page\"" if x == c else ""}>{e(x)}</a>' for x in cats)
                + "</div>")
        blurb = CATEGORY_BLURB.get(c, "")
        cards = "".join(product_card(a, n, i) for a, n, i, _ in rows)
        cld = {"@context": "https://schema.org", "@type": "ItemList",
               "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                    "url": f"{SITE['origin']}/products/{slug(n)}/", "name": n}
                                   for i, (_, n, _, _) in enumerate(rows)]}
        body = f"""<main id="main">
{crumbs([("/", "Home"), ("/products/", "Products"), (f"/products/{slug(c)}/", c)])}
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Products</p><h1>{e(c)}</h1>
  <p class="lede" style="margin-top:14px">{e(blurb)}</p></div></section>
<section style="padding-top:26px"><div class="wrap">{cnav}<div class="grid">{cards}</div>
  <p class="sub" style="margin-top:20px">{len(rows)} product{"s" if len(rows) != 1 else ""} in
    this category.</p></div></section>
{quote_band()}
</main>"""
        write(f"/products/{slug(c)}/", f"{c} | Neatcom",
              blurb or f"{c} supplied and fitted by Neatcom across the UK.", body, ld=[cld])

    # one page per product
    for cat, name, img, line in PRODUCTS:
        others = [p for p in PRODUCTS if p[0] == cat and p[1] != name][:4]
        rel = "".join(product_card(a, n, i) for a, n, i, _ in others)
        pld = {"@context": "https://schema.org", "@type": "Product", "name": name,
               "image": MEDIA + img, "description": line, "category": cat,
               "brand": {"@type": "Brand", "name": SITE["name"]},
               "offers": {"@type": "Offer", "priceCurrency": "GBP",
                          "availability": "https://schema.org/InStock",
                          "itemCondition": "https://schema.org/NewCondition",
                          "url": f"{SITE['origin']}/products/{slug(name)}/",
                          "seller": {"@type": "Organization", "name": SITE["legal"]}}}
        body = f"""<main id="main">
{crumbs([("/", "Home"), ("/products/", "Products"),
         (f"/products/{slug(cat)}/", cat), (f"/products/{slug(name)}/", name)])}
<section class="page-head"><div class="wrap product-top">
  <div class="product-img"><img src="{MEDIA}{img}" alt="{e(name)}" width="520" height="520"
    fetchpriority="high" decoding="async"></div>
  <div>
    <p class="eyebrow">{e(cat)}</p><h1 style="font-size:clamp(1.7rem,3.4vw,2.5rem)">{e(name)}</h1>
    <p class="lede" style="margin-top:14px">{e(line)}</p>
    <table class="spec">
      <tr><th scope="row">Category</th><td><a href="/products/{slug(cat)}/">{e(cat)}</a></td></tr>
      <tr><th scope="row">Supplied</th><td>New, with warranty</td></tr>
      <tr><th scope="row">Installation</th><td>Fitted at your premises, nationwide</td></tr>
      <tr><th scope="row">Price</th><td>Quoted fitted &mdash; depends on vehicle and quantity</td></tr>
    </table>
    <div class="cta-row"><a class="btn btn-primary" href="#quote">Ask for a price</a>
      <a class="btn btn-ghost" href="tel:{SITE['tel_link']}">Call {SITE['tel_display']}</a></div>
  </div>
</div></section>
{f'<section class="panel"><div class="wrap"><div class="section-head"><h2>Others in {e(cat)}</h2></div><div class="grid">{rel}</div></div></section>' if rel else ''}
{quote_band(f"Please quote for: {name}")}
</main>"""
        write(f"/products/{slug(name)}/", f"{name} | {cat} | Neatcom",
              line, body, ld=[pld], og_image=MEDIA + img)


def build_rest() -> None:
    faq_html, faq_ld = faq_block(FAQS)
    write("/faqs/", "Fleet Compliance FAQs | DVS, FORS & Tachograph | Neatcom",
          "Answers to the questions UK operators ask about the Direct Vision Standard, "
          "Progressive Safe System, FORS and tachograph downloads.",
          f"""<main id="main">{crumbs([("/", "Home"), ("/faqs/", "FAQs")])}
<section class="page-head"><div class="wrap narrow">
  <p class="eyebrow">Questions</p><h1>The things operators ask us first.</h1>
  <p class="lede" style="margin-top:14px">If yours is not here, ring us. The number goes to
     someone who knows the regulations.</p></div></section>
<section style="padding-top:20px"><div class="wrap narrow">{faq_html}</div></section>
{quote_band()}</main>""", ld=[faq_ld])

    write("/contact/", "Contact Neatcom | Fleet Safety & Compliance",
          "Call 024 7672 6618, message us on WhatsApp or send an enquiry. Nationwide mobile "
          "installation for DVS, FORS, cameras, tracking and tachograph.",
          f"""<main id="main">{crumbs([("/", "Home"), ("/contact/", "Contact")])}
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Contact</p><h1>Talk to someone who knows the regulations.</h1>
  <p class="lede" style="margin-top:14px">Survey, supply, fitting and the evidence pack for
     your permit application. Tell us what you run and we will tell you what it needs.</p>
</div></section>{quote_band()}</main>""", ld=[ORG_LD])

    write("/about/", "About Neatcom | Fleet Safety & Telematics",
          "Neatcom Communications Ltd supplies and fits vehicle safety, compliance and "
          "telematics equipment for fleets across the UK.",
          f"""<main id="main">{crumbs([("/", "Home"), ("/about/", "About")])}
<section class="page-head"><div class="wrap narrow">
  <p class="eyebrow">About</p><h1>Equipment, fitting and the paperwork, from one supplier.</h1>
</div></section>
<section style="padding-top:20px"><div class="wrap narrow prose">
  <p>Neatcom supplies and installs the safety and telematics equipment UK fleets need to stay
     legal and keep working: Direct Vision Standard and Progressive Safe System kits, FORS
     packages, cameras and recorders, proximity sensors, tracking units, tyre pressure
     monitoring and tachograph services.</p>
  <p>The work is done at your premises by mobile fitters, so vehicles are off the road for a
     day rather than a week, and the installation documentation comes in the format a permit
     application expects.</p>
  <h2>How we work</h2>
  <ul>
    <li><strong>Survey first.</strong> Camera counts and sensor positions differ by body type.
        We specify against the vehicle rather than selling one bundle to everyone.</li>
    <li><strong>Fitted price, not a list price.</strong> A quote covers the equipment, the
        installation and the evidence pack.</li>
    <li><strong>Nationwide.</strong> Mobile installation across the UK, worked around your
        shift pattern where we can.</li>
  </ul>
</div></section>{quote_band()}</main>""", ld=[ORG_LD])

    # Not written through write(): it is a single file at the root rather than
    # a directory, and it is not in the sitemap. It still needs the subpath
    # prefix applied, so it borrows the same rewrite.
    not_found = (
        head("Page not found | Neatcom", "That page does not exist.", "/404.html")
        + header("/404.html")
        + f"""<main id="main"><section class="page-head"><div class="wrap narrow">
        <p class="eyebrow">404</p><h1>That page has moved or never existed.</h1>
        <p class="lede" style="margin-top:14px">Try the products, the DVS guide, or ring us.</p>
        <div class="cta-row"><a class="btn btn-primary" href="{u('/products/')}">All products</a>
        <a class="btn btn-ghost" href="{u('/')}">Home</a></div></div></section></main>"""
        + footer())
    if BASE:
        not_found = re.sub(r'(href|src)="/(?!' + BASE.lstrip('/') + r'/)',
                           lambda m: f'{m.group(1)}="{BASE}/', not_found)
    (OUT / "404.html").write_text(not_found, encoding="utf-8")


def build_assets() -> None:
    shutil.copytree(ASSETS, OUT / "assets", dirs_exist_ok=True)
    (OUT / "assets" / "site.js").write_text(SITE_JS, encoding="utf-8")

    # The 3D vehicle, copied as-is. It is a self-contained ES-module page with
    # three.js vendored beside it, so the generator has nothing to template
    # here: leaving it alone is the point. vendor.py is the tool that fetched
    # the library and does not ship.
    #
    # The library is not in version control — it is 1.4 MB of somebody else's
    # code, pinned and refetchable — so say so plainly rather than publishing
    # a page whose imports 404.
    if not (SCENE / "vendor" / "build" / "three.module.js").exists():
        raise SystemExit(
            "scene3d/vendor is missing. Run `python scene3d/vendor.py` once to\n"
            "fetch the pinned three.js files, then build again.")
    shutil.copytree(SCENE, OUT / "blind-spot", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("vendor.py", "node_modules", "*.md"))
    pages.append(("/blind-spot/", "yearly"))


def build_meta() -> None:
    urls = "".join(
        f"<url><loc>{SITE['origin']}{p}</loc><lastmod>{TODAY}</lastmod>"
        f"<changefreq>{f}</changefreq>"
        f"<priority>{'1.0' if p == '/' else '0.8' if p.count('/') <= 2 else '0.6'}</priority></url>"
        for p, f in pages)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + urls + "</urlset>\n", encoding="utf-8")
    # One sitemap, not the three conflicting ones the review found.
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE['origin']}/sitemap.xml\n", encoding="utf-8")


SITE_JS = """/* The only script on the site. Everything above it is already HTML. */
(function(){
  /* Theme, remembered. Wrapped because a private window throws on access. */
  try{ var t = localStorage.getItem('nc-theme'); if(t) document.documentElement.dataset.theme = t; }catch(e){}
  var themer = document.getElementById('themer');
  if (themer) themer.addEventListener('click', function(){
    var dark = document.documentElement.dataset.theme === 'dark'
      || (!document.documentElement.dataset.theme
          && matchMedia('(prefers-color-scheme: dark)').matches);
    var next = dark ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try{ localStorage.setItem('nc-theme', next); }catch(e){}
  });

  /* The star-rating check: the first question an operator has, answered
     before they have to ring anyone. */
  var verdict = document.getElementById('verdict');
  Array.prototype.forEach.call(document.querySelectorAll('.star'), function(btn){
    btn.addEventListener('click', function(){
      Array.prototype.forEach.call(document.querySelectorAll('.star'), function(b){
        b.setAttribute('aria-pressed', String(b === btn)); });
      var n = Number(btn.dataset.stars);
      if (n <= 2){
        verdict.dataset.state = 'fail';
        verdict.innerHTML = '<strong>' + n + ' star \\u2014 a Progressive Safe System is required.</strong> '
          + 'The vehicle cannot enter Greater London without one, and the penalty is \\u00a3550 per '
          + 'vehicle per day. We can survey, fit and supply the permit evidence.';
      } else {
        verdict.dataset.state = 'pass';
        verdict.innerHTML = '<strong>' + n + ' star \\u2014 no modification needed.</strong> '
          + 'Vehicles rated three stars and above meet the standard as built. Worth re-checking '
          + 'if the vehicle or its bodywork changes.';
      }
    });
  });

  /* The 3D vehicle. The poster is already on screen; pressing the button
     swaps in the real scene. Nothing loads before that, and a visitor who
     never presses it never downloads three.js. */
  Array.prototype.forEach.call(document.querySelectorAll('.scene'), function(fig){
    var go = fig.querySelector('.scene-go');
    if (!go) return;
    go.addEventListener('click', function(){
      var f = document.createElement('iframe');
      f.src = fig.dataset.src;
      f.title = 'Interactive 3D vehicle showing camera coverage';
      f.loading = 'lazy';
      f.allow = 'fullscreen';
      fig.dataset.live = '1';
      fig.replaceChildren(f);
      f.focus();
    });
  });

  /* Leads. Set LEAD_ENDPOINT in content.py to a URL that accepts a JSON
     POST and every enquiry lands there. Until it is set the form says so
     rather than pretending to have sent something. */
  var LEAD_ENDPOINT = "__LEAD_ENDPOINT__";
  var form = document.getElementById('leadform');
  var done = document.getElementById('done');
  var note = document.getElementById('formnote');
  if (form) form.addEventListener('submit', function(ev){
    ev.preventDefault();
    /* A bot fills every field it can see, including the hidden one. */
    if (form.querySelector('[name=website]').value) { return; }
    var missing = Array.prototype.filter.call(form.querySelectorAll('[required]'), function(f){
      return f.type === 'checkbox' ? !f.checked : !f.value.trim(); });
    if (missing.length){
      missing[0].focus();
      note.textContent = 'Please fill in the starred fields and tick the box so we can reply.';
      return;
    }
    var payload = {};
    new FormData(form).forEach(function(v, k){ payload[k] = v; });
    delete payload.website;
    payload.page = location.pathname;
    payload.sent_at = new Date().toISOString();
    var first = (payload.name || '').split(' ')[0];

    function thanks(extra){
      form.hidden = true; done.hidden = false;
      done.innerHTML = '<strong>Thanks ' + first.replace(/[<>&]/g,'') + '.</strong><br>' + extra;
    }
    if (!LEAD_ENDPOINT){
      thanks('This build has no destination wired up yet, so nothing has left the page. '
           + 'Set the lead endpoint and this same form delivers into your inbox or CRM.');
      return;
    }
    fetch(LEAD_ENDPOINT, {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)}).then(function(r){
        if (!r.ok) throw new Error(r.status);
        thanks('Your enquiry is with us and we will come back the same working day.');
      }).catch(function(){
        note.textContent = 'That did not send. Please ring 024 7672 6618 and we will pick it up.';
      });
  });
})();
"""


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    build_home()

    def bullets(rows):
        return "".join(
            f'<div><i class="tick">&#10003;</i> <span><strong>{e(n)}.</strong> {e(d)}</span></div>'
            for n, d in rows)

    build_service(
        "/ai-cameras/", "AI Cameras for Fleets | In-Cab Detection & Event Upload | Neatcom",
        "AI cameras that review the footage so nobody has to",
        "AI dash cameras that detect phone use, fatigue, tailgating and lane departure in "
        "real time, warn the driver in the cab and upload the clip over 4G.",
        "AI cameras",
        "An ordinary camera records everything and tells you nothing. An AI camera watches "
        "the road and the cab as it drives, warns the driver at the moment it matters, and "
        "sends you the thirty seconds that count.",
        f"""<h2>Why fleets moved on from plain dash cams</h2>
        <p>A recorder that fills a card with footage only earns its keep after something has
        gone wrong, and only if somebody has the hours to go looking. The cost sits in the
        looking. An AI camera inverts that: the vehicle decides what is worth your attention
        and sends only that.</p>
        <h2>What it watches on the road</h2>
        <div class="kit one">{bullets(ADAS_EVENTS)}</div>
        <h2>What it watches in the cab</h2>
        <div class="kit one">{bullets(DMS_EVENTS)}</div>
        <h2>Where the processing happens</h2>
        <p>On the recorder in the vehicle, not in a data centre. Detection carries on through a
        tunnel, a yard with no signal or a dead patch on the motorway, and only the event clip
        travels over 4G rather than the whole day's footage. That is the difference between a
        workable data bill and an unusable one.</p>
        <h2>What it is worth</h2>
        <p>Three things, in the order fleets notice them. The driver corrects a habit the week
        it starts rather than the year it causes a claim. A disputed incident is settled with
        footage instead of argument. And an underwriter sees a fleet managing risk actively,
        which is a different conversation from one managing it on paper.</p>""",
        ("2024/06/13.png", "Four-channel recorder with GPS and 4G, the box the detection runs on"),
        related=["NC-MVR 4CH HDD-GPS-4G-Hybrid", "NC-MVR 8CH-GPS-4G-Hybrid",
                 "NC09 Front Compact Camera", "NC8IRA Metal Dome Audio Camera"],
        embed=scene_embed(
            "coverage-poster.jpg",
            "Overhead view of a rigid lorry with the coverage of its five cameras drawn on "
            "the road: front, nearside, offside, rear and the driver-facing camera",
            "view=plan&show=all",
            "Five cameras, and the road each one actually covers.",
            "Turn them on one at a time. The cones are drawn from the real mounting points "
            "on a 26 tonne rigid, so the overlaps and the gaps are the ones you would get."))

    build_service(
        "/driver-monitoring/", "Driver Monitoring Systems (DMS) for Fleets | Neatcom",
        "Driver monitoring that coaches rather than catches out",
        "Driver facing AI cameras detecting phone use, fatigue, distraction, smoking and "
        "seatbelt use, with an in-cab warning and an event clip for the office.",
        "Driver monitoring",
        "A driver monitoring camera faces the cab and watches for the handful of behaviours "
        "that precede most incidents. The warning goes to the driver first.",
        f"""<h2>What it detects</h2>
        <div class="kit one">{bullets(DMS_EVENTS)}</div>
        <h2>The in-cab warning is the point</h2>
        <p>The audible alert fires in the cab before anything reaches the office. A driver who
        is told the moment their eyes leave the road corrects it themselves, and most never
        generate a second event. Used that way, the system reduces events rather than
        collecting them.</p>
        <h2>Introducing it without a fight</h2>
        <p>A cab camera lands badly if it arrives unannounced. What works: tell drivers what it
        looks for and what it does not, show them the in-cab warning comes first, and make
        clear the footage defends them in a disputed claim as often as it questions them. Run
        it for a fortnight as information only before anything counts.</p>
        <h2>What the office sees</h2>
        <p>An event list with a clip against each one, rather than hours of video. That is what
        makes a weekly debrief a ten-minute job instead of an afternoon.</p>""",
        ("2024/05/9-3.png", "Interior camera with audio, used for cab-facing monitoring"),
        related=["NC8IRA Metal Dome Audio Camera", "NC7IR Metal Dome Camera",
                 "NC-MVR 4CH HDD-GPS-4G-Hybrid"])

    build_service(
        "/adas/", "ADAS for Commercial Vehicles | Collision & Lane Warning | Neatcom",
        "ADAS: the warning that comes before the incident",
        "Advanced driver assistance for HGVs and vans: forward collision warning, headway "
        "monitoring, lane departure and pedestrian detection, fitted to existing vehicles.",
        "ADAS",
        "Advanced driver assistance watches the road ahead and acts in the second before a "
        "shunt, rather than recording it neatly for the claim afterwards.",
        f"""<h2>What it warns on</h2>
        <div class="kit one">{bullets(ADAS_EVENTS)}</div>
        <h2>Retrofitted, not factory fitted</h2>
        <p>Most working fleets are mixed: a few recent vehicles with assistance built in and a
        long tail of older ones without. Retrofit ADAS brings the older vehicles up to the same
        standard without replacing them, which is the only version of this that is affordable.</p>
        <h2>Where it earns its money</h2>
        <p>Rear-end collisions and lane-change incidents are the two most common and most
        expensive claims in commercial fleets, and both are preceded by a measurable second or
        two of warning time. That second is what the system buys.</p>
        <h2>Fitted alongside everything else</h2>
        <p>ADAS, cab monitoring, tracking and tachograph go in during the same visit, on the
        same recorder, with one set of cabling. A vehicle comes off the road once.</p>""",
        ("2024/05/11-4.png", "Forward-facing compact camera, the road-watching half of the system"),
        related=["NC09 Front Compact Camera", "NC-UEH09 Housing for Front Compact Camera",
                 "NC-MVR 8CH HDD-GPS-4G-D1"])

    build_service(
        "/dash-cams/", "Fleet Dash Cams | Road & Cab Recording with 4G Upload | Neatcom",
        "Dash cams, from one camera to eight",
        "Road-facing, nearside, rear and interior cameras recording to a vehicle recorder "
        "with GPS and 4G, so footage can be pulled without going to the vehicle.",
        "Dash cams",
        "The footage is only useful if you can get at it. Every camera we fit records to a "
        "vehicle recorder with GPS and 4G, so the office can pull a clip without finding the "
        "lorry first.",
        """<h2>How many cameras</h2>
        <ul>
          <li><strong>One</strong>, road facing, for a van that mainly needs a witness.</li>
          <li><strong>Two</strong>, road and cab, once driver monitoring is wanted.</li>
          <li><strong>Four</strong>, adding nearside and rear, for rigids working in traffic.</li>
          <li><strong>Eight</strong>, full coverage around an artic, including the trailer.</li>
        </ul>
        <h2>Why a recorder rather than a stick-on camera</h2>
        <p>A consumer dash cam keeps its footage to itself. A vehicle recorder stamps position
        and speed on every frame, survives the vibration and temperature of a working cab, and
        hands a clip to the office over 4G. When a claim lands eight weeks later, that is the
        difference between having the evidence and having had it.</p>
        <h2>Getting the footage out</h2>
        <p>Pull a clip by date and time from the office, or let an event upload itself when the
        camera flags something. Either way nobody drives to a depot with a laptop.</p>""",
        ("2024/05/12-3.png", "Armoured reversing camera, built for a working chassis"),
        related=["NC1C Tough Reverse Camera", "NC906 Rugged Side Camera",
                 "NC908-180 Mini 180 Degree Camera", "NC-MVR 4CH SD-GPS-4G-Hybrid"])

    build_service(
        "/progressive-safe-system/",
        "Progressive Safe System & DVS Compliance | London HGV | Neatcom",
        "Progressive Safe System and the Direct Vision Standard",
        "What the Direct Vision Standard requires, which vehicles need a Progressive Safe "
        "System, and how to get a London HGV permit. Kits supplied and fitted nationwide.",
        "Direct Vision Standard",
        "The Direct Vision Standard rates how much a driver can see directly from the cab. "
        "Goods vehicles over 12 tonnes rated zero, one or two stars need a Progressive Safe "
        "System fitted before they can enter Greater London.",
        """<h2>Who it applies to</h2>
        <p>Every goods vehicle over 12 tonnes gross vehicle weight entering or operating in
        Greater London, at any hour, every day of the year. Vehicles rated three stars and
        above meet the standard as built and need no modification.</p>
        <h2>Getting compliant, in three steps</h2>
        <div class="steps">
          <div class="step"><i></i><div><h4>Check the star rating</h4>
            <p>Look it up by registration through TfL, or send us the fleet list and we will
               check it for you.</p></div></div>
          <div class="step"><i></i><div><h4>Fit the Progressive Safe System</h4>
            <p>Camera monitoring for the nearside blind spot, a moving-off information system,
               blind spot sensors with an in-cab warning, side under-run protection where it
               can be fitted, and external warning signage.</p></div></div>
          <div class="step"><i></i><div><h4>Apply for the permit</h4>
            <p>The application needs photographic evidence of the fitted equipment. We supply
               the installation documentation in the format TfL expects.</p></div></div>
        </div>
        <h2>What the kit consists of</h2>
        <div class="kit">
          <div><i class="tick">&#10003;</i> Nearside &amp; front cameras</div>
          <div><i class="tick">&#10003;</i> In-cab monitor</div>
          <div><i class="tick">&#10003;</i> Blind spot sensors</div>
          <div><i class="tick">&#10003;</i> Moving-off information system</div>
          <div><i class="tick">&#10003;</i> Audible left-turn alarm</div>
          <div><i class="tick">&#10003;</i> Warning signage &amp; markings</div>
        </div>
        <h2>What it costs to get wrong</h2>
        <p>A non-compliant heavy goods vehicle attracts a &pound;550 penalty charge per day,
        levied per vehicle. For a fleet running into London daily, that is the cost of the
        equipment several times over inside a month.</p>""",
        ("2024/05/DVS-KIT.png",
         "The Direct Vision Standard compliance package, supplied and fitted"),
        faqs=FAQS[:6],
        related=["Direct Vision Standard Compliance Package", "NC-LTA Left Turn Alarm",
                 "NC906-180 Rugged Side Camera", "NC-MVR 4CH HDD-GPS-4G-Hybrid"])

    build_service(
        "/tachograph/", "Tachograph Downloads & Analysis | Remote Tacho | Neatcom",
        "Tacho Solution: downloads and analysis without the walk to the yard",
        "Remote tachograph download for driver cards and vehicle units, with infringement "
        "reporting, missing mileage and working time analysis for UK operators.",
        "Tachograph",
        "Driver cards must be downloaded at least every 28 days and vehicle units every 90. "
        "Miss one and the record has a hole in it that a DVSA examiner will find.",
        """<h2>What the service does</h2>
        <div class="kit one">
          <div><i class="tick">&#10003;</i> <span><strong>Remote download</strong> of driver cards
            and vehicle units, on schedule, over the vehicle's own connection</span></div>
          <div><i class="tick">&#10003;</i> <span><strong>Infringement reports</strong> per driver,
            ready for the weekly debrief and signature</span></div>
          <div><i class="tick">&#10003;</i> <span><strong>Missing mileage</strong> flagged where a
            vehicle moved with no card in</span></div>
          <div><i class="tick">&#10003;</i> <span><strong>Working time</strong> tracked against the
            reference period</span></div>
          <div><i class="tick">&#10003;</i> <span><strong>Archive</strong> kept for the full
            retention period and exportable on request</span></div>
        </div>
        <h2>Why remote matters</h2>
        <p>Manual downloads depend on somebody walking to a vehicle with a key before a deadline.
        Vehicles on long runs miss their window, and the gap only surfaces at an audit. Remote
        download removes the person from the loop entirely.</p>
        <h2>What an examiner looks for</h2>
        <p>Complete records, downloads inside the legal intervals, infringements identified and
        debriefed with the driver, and an explanation for any distance the vehicle covered
        without a card. The service produces all four as a matter of routine.</p>""",
        ("2024/05/4.png", "NTB641 professional tacho tracker, the unit behind remote download"),
        faqs=[FAQS[6], FAQS[7], FAQS[8]],
        related=["NTB641 Professional Tacho Tracker", "NTB120 Advanced ID Tracker"])

    build_service(
        "/fors/", "FORS Bronze, Silver & Gold Vehicle Safety Packages | Neatcom",
        "FORS vehicle safety packages",
        "Equipment packages specified against FORS Bronze, Silver and Gold vehicle safety "
        "requirements, supplied and fitted across the UK.",
        "FORS",
        "The Fleet Operator Recognition Scheme sets vehicle safety requirements that rise with "
        "each accreditation level. We supply and fit equipment packages specified against them.",
        """<h2>Choosing a level</h2>
        <p>Bronze covers the baseline vehicle safety equipment. Silver adds requirements around
        vulnerable road user protection. Gold expects the lot, consistently, across the fleet.
        Many contracts in construction and local authority work name a level outright.</p>
        <h2>What we do</h2>
        <ul>
          <li>Specify the package against the level you are going for and the vehicles you run.</li>
          <li>Supply and fit at your premises, nationwide.</li>
          <li>Provide the installation documentation your audit will ask for.</li>
        </ul>
        <p>Where a vehicle also needs to enter Greater London, the FORS package and the
        Progressive Safe System overlap heavily. It is usually cheaper to do both in one visit
        than to fit twice.</p>""",
        ("2024/05/gold.png", "Gold FORS vehicle safety package"),
        related=["Gold FORS Vehicle Safety Package", "Silver FORS Vehicle Safety Package",
                 "Bronze FORS Vehicle Safety Package"])

    build_service(
        "/fleet-tracking/", "Fleet Tracking & Vehicle Telematics | Neatcom",
        "Fleet tracking and telematics",
        "Hard-wired, plug-in and waterproof vehicle trackers with live location, driver "
        "identification and journey history, supplied and fitted across the UK.",
        "Tracking",
        "Live location, journey history and driver behaviour, on units chosen to suit the "
        "vehicle rather than one tracker sold for everything.",
        """<h2>Choosing a unit</h2>
        <ul>
          <li><strong>Plug-in OBD</strong> for vans and cars, fitted in minutes with no wiring.</li>
          <li><strong>Hard-wired</strong> where the install needs to be permanent and discreet,
              with ignition sensing.</li>
          <li><strong>Waterproof</strong> for trailers, plant and anything mounted outside a cab.</li>
          <li><strong>Driver ID</strong> where journeys need attributing to a person as well as
              a vehicle.</li>
        </ul>
        <h2>What it is used for</h2>
        <p>Proving a delivery happened, finding a stolen vehicle, settling a disputed timesheet,
        and keeping an eye on how vehicles are actually driven. Where a tacho tracker is fitted,
        the same unit handles remote tachograph download.</p>""",
        ("2024/05/1.png", "NTB920 compact three-wire tracker"),
        related=["NTB003 OBD Advanced Plug-in Tracker", "NTB920 Compact 3-Wire Tracker",
                 "NTB204 Waterproof Special Tracker", "NTB120 Advanced ID Tracker"])

    build_service(
        "/tpms/", "Tyre Pressure Monitoring Systems (TPMS) for Fleets | Neatcom",
        "Tyre pressure monitoring",
        "Tyre pressure monitoring systems for commercial fleets: in-cab warning of pressure "
        "and temperature faults before they become a blowout or a roadside delay.",
        "TPMS",
        "A slow puncture on an HGV is a fuel cost, a tyre cost and eventually a blowout. "
        "Tyre pressure monitoring tells the driver before any of those happen.",
        """<h2>Why fleets fit it</h2>
        <ul>
          <li><strong>Fuel.</strong> Under-inflated tyres cost fuel on every mile.</li>
          <li><strong>Tyre life.</strong> Running soft wears a casing out early and ends the
              chance of a retread.</li>
          <li><strong>Roadside time.</strong> A blowout on a motorway is hours lost and a
              recovery bill.</li>
          <li><strong>Safety.</strong> Pressure and temperature warnings reach the driver while
              there is still time to act.</li>
        </ul>
        <h2>How it works</h2>
        <p>Sensors read pressure and temperature at each wheel and report to an in-cab display.
        A fault raises a warning immediately rather than waiting for a walkaround check. Systems
        are specified by axle count and wheel configuration, including trailers.</p>""",
        None)

    # The compliance hub. DVS, FORS and TPMS are no longer the pitch, but they
    # are still sold and still earn search traffic, so they keep their pages and
    # their URLs and sit behind one entry in the navigation rather than four.
    write("/compliance/", "Fleet Compliance | DVS, FORS, TPMS & Tachograph | Neatcom",
          "Direct Vision Standard and Progressive Safe System kits, FORS vehicle safety "
          "packages, tyre pressure monitoring and tachograph services for UK operators.",
          f"""<main id="main">
{crumbs([("/", "Home"), ("/compliance/", "Compliance")])}
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Compliance</p><h1>The standards, still covered.</h1>
  <p class="lede" style="margin-top:14px">Safety technology is where most of our work is now,
    but the compliance side has not gone anywhere. If a contract, a client or a local scheme
    sets a standard, we fit to it and supply the evidence.</p>
</div></section>
<section style="padding-top:26px"><div class="wrap"><div class="paths">
  <a class="path" href="{u('/progressive-safe-system/')}"><span class="k">London</span>
    <h3>DVS &amp; Progressive Safe System</h3>
    <p>Star rating checks, PSS kits and the photographic evidence a permit application
       needs.</p><span class="go">See what's required &rarr;</span></a>
  <a class="path" href="{u('/fors/')}"><span class="k">Accreditation</span>
    <h3>FORS Bronze, Silver &amp; Gold</h3>
    <p>Vehicle safety equipment specified against the level you are going for, with the
       install documentation for the audit.</p><span class="go">See the packages &rarr;</span></a>
  <a class="path" href="{u('/tpms/')}"><span class="k">Tyres</span>
    <h3>Tyre pressure monitoring</h3>
    <p>Pressure and temperature warning in the cab, before a slow puncture becomes a blowout
       on a motorway.</p><span class="go">See TPMS &rarr;</span></a>
</div>
<div class="section-head" style="margin-top:44px"><h2>Doing it in one visit</h2>
  <p>Compliance kit and safety technology share cameras, cabling and the same recorder. Fitting
     them together costs one day off the road instead of two, and avoids paying twice to run
     the same loom.</p></div>
</div></section>
{quote_band()}
</main>""", ld=[ORG_LD])

    build_products()
    build_rest()
    build_assets()
    # Fold the endpoint into the one script, after it has been copied.
    js = OUT / "assets" / "site.js"
    js.write_text(js.read_text(encoding="utf-8")
                  .replace("__LEAD_ENDPOINT__", SITE["lead_endpoint"]), encoding="utf-8")
    build_meta()

    total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"{len(pages)} pages written to {OUT}")
    print(f"total weight on disk: {total / 1024:.0f} kB (every page, every asset)")


if __name__ == "__main__":
    main()
