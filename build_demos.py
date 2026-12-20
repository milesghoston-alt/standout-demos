#!/usr/bin/env python3
"""The Standout demo builder.

Turns each lead in leads.csv into a one-page mobile-friendly website:
    <out>/<slug>/index.html
    <out>/<slug>/styles.css
and a directory page at <out>/index.html.

Rules baked in:
- Only facts from the lead's public listing (leads.csv) are shown.
- Anything we do not know is marked "[PLACEHOLDER]" in plain sight.
- No external images, fonts, scripts or trackers. CSS art only.
Usage: python3 build_demos.py [--out DIR]
"""
import argparse
import csv
import html
import pathlib
import sys
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent

THEMES = {
    "beauty":   {"a": "#b45309", "b": "#1c1917", "c": "#fef3c7", "icon": "scissors", "word": "Fresh cuts"},
    "nails":    {"a": "#be185d", "b": "#1f2937", "c": "#fce7f3", "icon": "sparkle",  "word": "Nails & beauty"},
    "food":     {"a": "#c2410c", "b": "#1c1917", "c": "#ffedd5", "icon": "taco",     "word": "Made fresh"},
    "bakery":   {"a": "#a16207", "b": "#292524", "c": "#fef9c3", "icon": "bread",    "word": "Baked daily"},
    "auto":     {"a": "#1d4ed8", "b": "#0f172a", "c": "#dbeafe", "icon": "car",      "word": "Clean & shiny"},
    "cleaning": {"a": "#0f766e", "b": "#134e4a", "c": "#ccfbf1", "icon": "spray",    "word": "Spotless home"},
    "pet":      {"a": "#c2410c", "b": "#292524", "c": "#ffedd5", "icon": "paw",      "word": "Happy pets"},
    "landscape": {"a": "#15803d", "b": "#14532d", "c": "#dcfce7", "icon": "leaf",    "word": "Great outdoors"},
    "handyman": {"a": "#1e40af", "b": "#1e293b", "c": "#e0e7ff", "icon": "hammer",   "word": "Fixed right"},
    "painting": {"a": "#7c3aed", "b": "#2e1065", "c": "#ede9fe", "icon": "brush",    "word": "Fresh coat"},
    "tattoo":   {"a": "#6d28d9", "b": "#18181b", "c": "#ede9fe", "icon": "ink",      "word": "Ink & art"},
}

ICONS = {
    "scissors": '<path d="M6 4l12 16M18 4L6 20"/><circle cx="6" cy="20" r="2.4"/><circle cx="6" cy="4" r="2.4"/>',
    "sparkle":  '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    "taco":     '<path d="M3 16a9 9 0 0118 0z"/><path d="M6 16c1.5-2 3-2 4.5 0M12 16c1.5-2 3-2 4.5 0"/><path d="M3 19h18"/>',
    "bread":    '<path d="M4 12a4 4 0 014-4h8a4 4 0 014 4v5a2 2 0 01-2 2H6a2 2 0 01-2-2z"/><path d="M8 10l-1 3M12 10l-1 3M16 10l-1 3"/>',
    "car":      '<path d="M3 15l1.6-4.5A2 2 0 016.5 9h11a2 2 0 011.9 1.5L21 15v3h-3v-1H6v1H3z"/><circle cx="7" cy="15" r="1.1"/><circle cx="17" cy="15" r="1.1"/><path d="M8 9l1-3h6l1 3"/>',
    "spray":    '<path d="M9 8h6v12H9zM10 8V5h4v3M16 5h3M16 8h3M16 11h2"/>',
    "paw":      '<circle cx="7" cy="9" r="2"/><circle cx="11" cy="6" r="2"/><circle cx="15" cy="6" r="2"/><circle cx="18" cy="10" r="2"/><path d="M8 15c0-2.5 2-4 4.5-4s4.5 1.5 4.5 4-2 4-4.5 4S8 17.5 8 15z"/>',
    "leaf":     '<path d="M5 19c0-8 5-13 14-13 0 9-5 13-11 13H5z"/><path d="M5 19c3-4 6-6 10-8"/>',
    "hammer":   '<path d="M14 5l5 5-2 2-5-5zM4 20l9-9 2 2-9 9z"/>',
    "brush":    '<path d="M14 4l6 6-8 8-6-6zM6 12l-2 8 8-2"/><path d="M14 4l2-2 6 6-2 2"/>',
    "ink":      '<path d="M12 3c3 4 5 7 5 10a5 5 0 01-10 0c0-3 2-6 5-10z"/><path d="M9 21h6"/>',
}


def esc(s):
    return html.escape((s or "").strip(), quote=True)


def svg_icon(name, cls="ico"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS.get(name, ICONS["sparkle"])}</svg>')


def phone_digits(phone):
    return "".join(ch for ch in phone if ch.isdigit() or ch == "+")


def parse_hours(raw):
    raw = (raw or "").strip()
    if not raw or raw.lower().startswith("hours not listed"):
        return []
    rows = []
    for chunk in raw.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        bits = chunk.split(" ", 1)
        if len(bits) == 2 and bits[1] and bits[1][0].isdigit():
            rows.append((bits[0], bits[1]))
        else:
            rows.append(("", chunk))
    return rows


def services_list(raw):
    return [s.strip() for s in (raw or "").split(";") if s.strip()]


def build_lead(lead):
    theme = THEMES.get(lead["category_key"], THEMES["beauty"])
    name = esc(lead["name"])
    category = esc(lead["category"])
    area = esc(lead["area"])
    address = esc(lead["address"])
    phone = esc(lead["phone"])
    rating = (lead["rating"] or "").strip()
    reviews = (lead["reviews"] or "").strip()
    about = esc(lead["about"])
    owner = esc(lead["owner"])
    yelp = esc(lead["yelp_url"])
    verified = esc(lead["verified_on"])
    has_rating = bool(rating) and rating not in ("0", "0.0") and reviews not in ("", "0")

    svcs = services_list(lead["services"])
    if svcs:
        svc_cards = "\n".join(
            f'<li class="card"><span class="dot"></span><span>{esc(s)}</span></li>' for s in svcs)
        svc_note = ""
    else:
        svc_cards = (
            '<li class="card placeholder"><span class="dot"></span><span>Service 1 [PLACEHOLDER]</span></li>'
            '<li class="card placeholder"><span class="dot"></span><span>Service 2 [PLACEHOLDER]</span></li>'
            '<li class="card placeholder"><span class="dot"></span><span>Service 3 [PLACEHOLDER]</span></li>')
        svc_note = ('<p class="hint">[PLACEHOLDER] The public listing did not list services. '
                    'Replace these three cards with your real services.</p>')

    about_bits = []
    if about:
        about_bits.append(f"<p>{about}</p>")
    if owner:
        about_bits.append(f"<p><strong>Owner:</strong> {owner}</p>")
    if about_bits:
        about_html = "\n".join(about_bits)
    else:
        about_html = ('<p class="placeholder-text">[PLACEHOLDER] Tell customers your story here: '
                      'how long you have been open, what you love about the work, and what makes '
                      'your shop different. This text is not from your listing, so it must be written or approved by you.</p>')

    hours_rows = parse_hours(lead["hours"])
    if hours_rows:
        hours_html = "\n".join(
            f'<tr><th>{esc(d)}</th><td>{esc(v)}</td></tr>' if d else f'<tr><th>Hours</th><td>{esc(v)}</td></tr>'
            for d, v in hours_rows)
        hours_note = ""
    else:
        hours_html = ('<tr><th>Hours</th><td>Call or message for current hours '
                      '<span class="tag">[PLACEHOLDER]</span></td></tr>')
        hours_note = ('<p class="hint">[PLACEHOLDER] The public listing did not show hours. '
                      'Confirm your real hours before this site goes live.</p>')

    tel = phone_digits(lead["phone"])
    if tel:
        call_block = f'<a class="btn primary" href="tel:{tel}">Call {phone}</a>'
        phone_line = f'<a class="link" href="tel:{tel}">{phone}</a>'
    else:
        call_block = '<span class="btn primary disabled">Phone number coming soon [PLACEHOLDER]</span>'
        phone_line = '<span class="muted">Phone not listed publicly [PLACEHOLDER]</span>'
    maps_url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(
        f"{lead['name']}, {lead['address']}")
    map_block = f'<a class="btn ghost" href="{esc(maps_url)}" target="_blank" rel="noopener">Open in Google Maps</a>'

    if has_rating:
        rating_badge = f'<div class="badge"><strong>{esc(rating)}</strong> <span class="stars">&#9733;</span> on Yelp &middot; {esc(reviews)} reviews</div>'
        strip_rating = f"{rating}&#9733; &middot; {reviews} Yelp reviews"
    else:
        rating_badge = '<div class="badge subtle">New listing &middot; no Yelp rating yet</div>'
        strip_rating = "Locally owned"

    tiles = [
        (theme["icon"], esc(lead["category"])),
        ("sparkle", esc(lead["area"])),
        (theme["icon"], theme["word"]),
        ("paw" if lead["category_key"] == "pet" else theme["icon"], strip_rating),
    ]
    strip_html = "\n".join(
        f'<figure class="tile t{i}"><div class="tile-art">{svg_icon(ic, "tile-ico")}</div>'
        f'<figcaption>{cap}</figcaption></figure>' for i, (ic, cap) in enumerate(tiles))

    css_vars = f"--accent:{theme['a']};--dark:{theme['b']};--soft:{theme['c']};"

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} | {category} in {area}, Sacramento CA</title>
<meta name="description" content="{name} - {category} in {area}, Sacramento. Call {phone}.">
<link rel="stylesheet" href="styles.css">
</head>
<body style="{css_vars}">
<div class="preview-bar">Free preview site made for {name} by The Standout. Facts are from the public Yelp listing ({verified}). Items marked [PLACEHOLDER] are not real yet.</div>

<header class="hero">
  <nav class="nav">
    <div class="brand">{svg_icon(theme['icon'])}<span>{name}</span></div>
    <a class="nav-call" href="tel:{tel or '#'}">Call now</a>
  </nav>
  <div class="hero-inner">
    <p class="eyebrow">{category} &middot; {area} &middot; Sacramento</p>
    <h1>{name}</h1>
    <p class="lead">{category} serving {area} and the Sacramento area.</p>
    {rating_badge}
    <div class="cta-row">{call_block}{map_block}</div>
  </div>
  <div class="hero-art" aria-hidden="true"><span></span><span></span><span></span></div>
</header>

<main>
  <section class="strip" aria-label="Highlights">
    {strip_html}
  </section>

  <section class="section" id="services">
    <h2>Services</h2>
    {svc_note}
    <ul class="cards">
      {svc_cards}
    </ul>
  </section>

  <section class="section alt" id="about">
    <h2>About {name}</h2>
    <div class="about">{about_html}</div>
  </section>

  <section class="section split" id="hours">
    <div>
      <h2>Hours</h2>
      {hours_note}
      <table class="hours">{hours_html}</table>
    </div>
    <div class="contact-card" id="contact">
      <h2>Contact</h2>
      <p class="contact-line"><strong>Call:</strong> {phone_line}</p>
      <p class="contact-line"><strong>Visit:</strong> {address}</p>
      <div class="cta-col">{call_block}{map_block}</div>
      <p class="hint">Listing source: <a class="link" href="{yelp}" target="_blank" rel="noopener">Yelp public listing</a> (checked {verified}).</p>
    </div>
  </section>
</main>

<footer class="footer">
  <p><strong>{name}</strong> &middot; {category} &middot; {address}</p>
  <p class="small">Free preview site. Not yet the official website of {name}. Facts above come from the business's public Yelp listing checked {verified}. Placeholders must be confirmed by the owner before launch.</p>
  <p class="small">Preview prepared by The Standout, a Moon Buff business &middot; Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834 &middot; Reply STOP to opt out.</p>
</footer>
</body>
</html>
"""

    css = f"""/* {lead['name']} - one-page site. CSS art only, no external assets. */
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
color:#111827;background:#fff;line-height:1.55;-webkit-font-smoothing:antialiased}}
.ico{{width:22px;height:22px;flex:0 0 auto}}
a{{color:inherit}}
.preview-bar{{background:#111827;color:#f9fafb;font-size:12.5px;text-align:center;padding:8px 14px;line-height:1.4}}
.hero{{position:relative;overflow:hidden;background:
radial-gradient(900px 500px at 85% -10%, color-mix(in srgb,var(--accent) 55%, transparent), transparent 60%),
linear-gradient(160deg,var(--dark) 0%, var(--dark) 55%, color-mix(in srgb,var(--accent) 70%, #000 30%) 100%);
color:#fff;padding:18px 20px 56px}}
.nav{{max-width:1080px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:12px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.2px}}
.brand .ico{{color:#fff}}
.nav-call{{text-decoration:none;background:#fff;color:var(--dark);font-weight:700;padding:9px 16px;border-radius:999px;font-size:14px}}
.hero-inner{{max-width:1080px;margin:46px auto 0;position:relative;z-index:2;max-width:760px}}
.eyebrow{{text-transform:uppercase;letter-spacing:.14em;font-size:12.5px;font-weight:700;opacity:.9;margin:0 0 10px}}
h1{{font-size:clamp(2.1rem,6vw,3.6rem);line-height:1.05;margin:0 0 14px;letter-spacing:-.02em}}
.lead{{font-size:clamp(1.05rem,2.4vw,1.25rem);opacity:.92;margin:0 0 18px;max-width:560px}}
.badge{{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);
padding:7px 14px;border-radius:999px;font-size:14px;margin-bottom:22px;backdrop-filter:blur(4px)}}
.badge.subtle{{opacity:.9}}
.stars{{color:#fbbf24}}
.cta-row{{display:flex;flex-wrap:wrap;gap:12px}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:14px 22px;border-radius:12px;
font-weight:700;text-decoration:none;font-size:16px;transition:transform .15s ease, box-shadow .15s ease}}
.btn:hover{{transform:translateY(-1px)}}
.btn.primary{{background:var(--accent);color:#fff;box-shadow:0 10px 24px -10px color-mix(in srgb,var(--accent) 80%, #000)}}
.btn.ghost{{background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.35)}}
.btn.disabled{{background:rgba(255,255,255,.18);color:#fff;cursor:default}}
.hero-art{{position:absolute;inset:auto 0 -40px 0;height:140px;pointer-events:none;z-index:1;
background:repeating-linear-gradient(115deg, transparent 0 28px, rgba(255,255,255,.05) 28px 30px)}}
.hero-art span{{position:absolute;border-radius:50%;background:rgba(255,255,255,.08)}}
.hero-art span:nth-child(1){{width:220px;height:220px;right:6%;top:-90px}}
.hero-art span:nth-child(2){{width:120px;height:120px;right:22%;top:40px}}
.hero-art span:nth-child(3){{width:60px;height:60px;right:4%;top:110px;background:color-mix(in srgb,var(--accent) 60%, #fff 20%)}}
main{{max-width:1080px;margin:0 auto;padding:0 20px}}
.strip{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:-32px 0 8px;position:relative;z-index:3}}
.tile{{margin:0;border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 14px 34px -18px rgba(15,23,42,.45);border:1px solid #e5e7eb}}
.tile-art{{height:112px;display:flex;align-items:center;justify-content:center;color:#fff}}
.tile-ico{{width:46px;height:46px;stroke-width:1.5;opacity:.95}}
.tile.t0 .tile-art{{background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 55%, #000))}}
.tile.t1 .tile-art{{background:linear-gradient(135deg,var(--dark),color-mix(in srgb,var(--accent) 65%, #000))}}
.tile.t2 .tile-art{{background:linear-gradient(135deg,color-mix(in srgb,var(--accent) 80%, #fff),var(--accent))}}
.tile.t3 .tile-art{{background:linear-gradient(135deg,var(--dark),#334155)}}
.tile figcaption{{padding:10px 12px;font-size:13.5px;font-weight:700;color:#1f2937;text-align:center}}
.section{{padding:56px 0 8px}}
.section.alt{{background:var(--soft);margin:44px -20px 0;padding:48px 20px 40px;border-radius:24px}}
h2{{font-size:clamp(1.5rem,3.6vw,2rem);margin:0 0 18px;letter-spacing:-.01em}}
.cards{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}
.card{{display:flex;align-items:center;gap:12px;background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:16px 18px;
font-weight:600;box-shadow:0 6px 18px -14px rgba(15,23,42,.35)}}
.card .dot{{width:10px;height:10px;border-radius:50%;background:var(--accent);flex:0 0 auto}}
.card.placeholder{{border-style:dashed;color:#6b7280;font-weight:500}}
.hint{{color:#6b7280;font-size:13.5px;margin:10px 0 0}}
.about p{{margin:0 0 12px;font-size:17px;max-width:760px}}
.placeholder-text{{border:2px dashed #94a3b8;border-radius:14px;padding:16px 18px;background:#fff;color:#475569}}
.about strong{{color:#111827}}
.split{{display:grid;grid-template-columns:1.05fr .95fr;gap:28px;padding-bottom:40px;align-items:start}}
.hours{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e5e7eb;border-radius:14px;overflow:hidden}}
.hours th{{text-align:left;padding:12px 16px;font-weight:700;width:38%;color:#111827;background:#f8fafc;border-bottom:1px solid #eef2f7}}
.hours td{{padding:12px 16px;border-bottom:1px solid #eef2f7;color:#374151}}
.hours tr:last-child th,.hours tr:last-child td{{border-bottom:0}}
.tag{{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.04em;background:var(--soft);color:var(--dark);
border-radius:6px;padding:2px 6px;margin-left:4px}}
.contact-card{{background:#fff;border:1px solid #e5e7eb;border-radius:18px;padding:24px;box-shadow:0 18px 40px -28px rgba(15,23,42,.5)}}
.contact-line{{margin:0 0 10px}}
.link{{color:var(--accent);font-weight:700;text-decoration:none}}
.link:hover{{text-decoration:underline}}
.cta-col{{display:flex;flex-direction:column;gap:10px;margin:16px 0 12px}}
.cta-col .btn.ghost{{background:#fff;color:var(--dark);border:1px solid #d1d5db}}
.cta-col .btn.primary{{width:100%}}
.muted{{color:#6b7280}}
.footer{{background:var(--dark);color:#e5e7eb;padding:34px 20px 44px;margin-top:10px;text-align:center}}
.footer p{{margin:0 auto 8px;max-width:820px}}
.footer .small{{font-size:12.5px;color:#9ca3af}}
@media (max-width:820px){{
  .split{{grid-template-columns:1fr}}
  .strip{{grid-template-columns:repeat(2,1fr)}}
}}
@media (max-width:520px){{
  .hero{{padding:16px 16px 48px}}
  .hero-inner{{margin-top:34px}}
  .nav-call{{padding:8px 13px;font-size:13px}}
  .cta-row .btn{{flex:1 1 100%}}
  .section{{padding-top:44px}}
  .tile figcaption{{font-size:12.5px;padding:8px 10px}}
}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
"""
    return page, css


def build_index(leads):
    items = []
    for l in sorted(leads, key=lambda x: (int(x["priority"] or 999), x["name"].lower())):
        rating = ""
        if l["rating"] and l["rating"] not in ("0", "0.0"):
            rating = f'<span class="r">{esc(l["rating"])} &#9733; &middot; {esc(l["reviews"])} reviews</span>'
        items.append(
            f'<li><a href="{esc(l["slug"])}/index.html"><strong>{esc(l["name"])}</strong>'
            f'<span class="m">{esc(l["category"])} &middot; {esc(l["area"])}</span>{rating}</a></li>')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Standout - Free website previews for Sacramento small businesses</title>
<style>
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:#0f172a;color:#e2e8f0}}
header{{padding:44px 22px 18px;max-width:900px;margin:0 auto}}
h1{{margin:0 0 8px;font-size:clamp(1.7rem,5vw,2.4rem);color:#fff}}
p{{margin:0 0 6px;color:#94a3b8;max-width:640px}}
main{{max-width:900px;margin:0 auto;padding:8px 22px 50px}}
ul{{list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
a{{display:flex;flex-direction:column;gap:3px;text-decoration:none;color:#e2e8f0;background:#1e293b;border:1px solid #334155;border-radius:14px;padding:14px 16px}}
a:hover{{border-color:#a78bfa}}
.m{{color:#94a3b8;font-size:13px}}
.r{{color:#fbbf24;font-size:12.5px}}
footer{{max-width:900px;margin:0 auto;padding:0 22px 44px;color:#64748b;font-size:12.5px}}
</style></head><body>
<header><h1>The Standout</h1>
<p>Free one-page website previews for small Sacramento-area businesses. A Moon Buff business.</p>
<p>{len(leads)} previews. Each page uses only facts from the business's public listing.</p></header>
<main><ul>
{chr(10).join(items)}
</ul></main>
<footer>Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834 &middot; Reply STOP to opt out.</footer>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "demos"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    with open(HERE / "leads.csv", newline="", encoding="utf-8") as f:
        leads = [r for r in csv.DictReader(f) if r.get("slug")]
    if not leads:
        sys.exit("no leads")
    out.mkdir(parents=True, exist_ok=True)
    for lead in leads:
        d = out / lead["slug"]
        d.mkdir(parents=True, exist_ok=True)
        page, css = build_lead(lead)
        (d / "index.html").write_text(page, encoding="utf-8")
        (d / "styles.css").write_text(css, encoding="utf-8")
    (out / "index.html").write_text(build_index(leads), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(leads)} demos into {out}")


if __name__ == "__main__":
    main()
