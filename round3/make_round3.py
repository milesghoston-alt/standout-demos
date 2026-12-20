#!/usr/bin/env python3
"""Round 3: builds leads3.csv, tracker.csv, outreach3.md and the 40 demos.

Reads selected.json (verified round-3 leads), or data.b64 when selected.json is absent.
Uses build_demos.py for the page layout. Writes:
    round3/leads3.csv        (the 8 asked columns + demo facts)
    round3/tracker.csv       (send tracker, all READY)
    round3/outreach3.md      (one ready-to-send first email per business)
    round3/demos3/<slug>/    (index.html + styles.css)
Usage: python3 make_round3.py [--out DIR]
"""
import argparse
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_demos as bd  # noqa: E402

BASE = "https://milesghoston-alt.github.io"
TODAY = "2026-12-20"
FOOT = "Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out."
SIGN = 'Miles "Ghost" Ghoston\nThe Standout, a Moon Buff business\n' + FOOT

FIRST = """Subject: I made a free website for {name}

Hi {greet},

I'm Miles with The Standout, a small business here in Sacramento. I saw {name}'s public listing and noticed you don't have a website linked. So I built a free preview for you, using only the facts from your public listing:

{link}

Take a look. It has your services, hours, a click-to-call button, and a map link. It's yours to keep if you like it. If you want it live on your own address, the whole site is $397 one time. There is no catch and no obligation.

Do you want it? Just reply "yes" and I'll send the next steps.

{sign}"""

CAT_KEY = [
    ("nail", "nails"), ("lash", "beauty"), ("brow", "beauty"), ("beauty", "beauty"),
    ("salon", "beauty"), ("barber", "beauty"), ("hair", "beauty"), ("spa", "beauty"),
    ("donut", "food"), ("bakery", "food"), ("coffee", "food"), ("cafe", "food"),
    ("deli", "food"), ("restaurant", "food"), ("food", "food"), ("bar", "food"),
    ("auto", "auto"), ("tire", "auto"), ("tint", "auto"), ("detail", "auto"),
    ("clean", "cleaning"), ("maid", "cleaning"), ("window", "cleaning"),
    ("janitor", "cleaning"), ("pet", "pet"), ("groom", "pet"), ("dog", "pet"),
    ("landscap", "landscape"), ("lawn", "landscape"), ("garden", "landscape"),
    ("tree", "landscape"), ("paint", "painting"), ("tattoo", "tattoo"),
    ("handyman", "handyman"), ("home improvement", "handyman"), ("construction", "handyman"),
    ("hvac", "handyman"), ("heating", "handyman"), ("mechanical", "handyman"),
    ("repair", "handyman"), ("sign", "handyman"), ("braid", "beauty"),
]


def category_key(cat):
    c = (cat or "").lower()
    for word, key in CAT_KEY:
        if word in c:
            return key
    return "handyman"


def clean_page(page):
    page = page.replace("Facts are from the public Yelp listing", "Facts are from the public listing")
    page = page.replace("New listing &middot; no Yelp rating yet", "Locally owned &middot; new preview")
    page = page.replace(">Yelp public listing</a>", ">Public listing source</a>")
    page = page.replace("come from the business's public Yelp listing checked", "come from the business's public listing checked")
    return page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "demos3"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)

    sel_path = HERE / "selected.json"
    if sel_path.exists():
        raw = json.load(open(sel_path, encoding="utf-8"))
    else:
        import base64, lzma
        raw = json.loads(lzma.decompress(base64.b64decode("".join((HERE / "data.b64").read_text().split()))).decode("utf-8"))
    rows = []
    for i, c in enumerate(raw, 1):
        slug = c["slug"].strip()
        cat = (c.get("category") or "").strip()
        area = (c.get("area") or "").strip()
        first = (c.get("first_name") or "").strip()
        rows.append({
            "slug": slug, "name": c["name"].strip(), "category": cat, "area": area,
            "email": c["email"].strip(), "email_source_url": c["email_source_url"].strip(),
            "demo_link": f"{BASE}/{slug}/", "first_name": first,
            "phone": (c.get("phone") or "").strip(), "address": (c.get("address") or "").strip(),
            "hours": (c.get("hours") or "").strip(), "services": (c.get("services") or "").strip(),
            "about": (c.get("about") or "").strip(), "owner": (c.get("owner") or "").strip(),
            "listing_url": (c.get("listing_url") or "").strip(),
            "category_key": category_key(cat), "verified_on": TODAY, "priority": i,
        })

    cols = ["slug", "name", "category", "area", "email", "email_source_url", "demo_link", "first_name",
            "phone", "address", "hours", "services", "about", "owner", "listing_url",
            "category_key", "verified_on", "priority"]
    with open(HERE / "leads3.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    with open(HERE / "tracker.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["#", "slug", "name", "area", "email", "demo_link", "email_source_url", "status", "date_sent", "follow_up_due", "reply", "notes"])
        for r in rows:
            w.writerow([r["priority"], r["slug"], r["name"], r["area"], r["email"], r["demo_link"],
                        r["email_source_url"], "READY - to send", "", "", "", ""])

    out_md = []
    out_md.append("# The Standout - Round 3 Ready-to-Send Emails (40 Email-Only Leads)")
    out_md.append("")
    out_md.append("Status: NOT SENT by this chat. Buffy sends each email from Ghost's Gmail. Round 3 of 2026-12-20.")
    out_md.append("")
    out_md.append("- 40 new Sacramento-area small businesses. Each has no website and a public email (source URL below every email).")
    out_md.append("- Send each email as written. Subject line is included. Replace nothing except adding your name/signature if you want.")
    out_md.append("- Each business is contacted at most once a week. Reply STOP means opt out: do not email again.")
    out_md.append("- After sending, mark the row in tracker.csv as SENT with the date. Follow-up is due 2 days later if no reply.")
    out_md.append("")
    out_md.append("| # | Business | Area | Public email | Demo link | Status |")
    out_md.append("|---|----------|------|--------------|-----------|--------|")
    for r in rows:
        out_md.append(f"| {r['priority']} | {r['name']} | {r['area']} | {r['email']} | {r['demo_link']} | READY - to send |")
    out_md.append("")
    out_md.append("---")
    out_md.append("")
    for r in rows:
        greet = r["first_name"] if r["first_name"] else "there"
        out_md.append(f"## {r['priority']}. {r['name']} ({r['category']}, {r['area']})")
        out_md.append("")
        out_md.append(f"**To:** {r['email']}  ")
        out_md.append("**From:** Ghost's Gmail (Buffy sends)  ")
        out_md.append(f"**Phone on listing:** {r['phone'] or 'not listed'}  ")
        out_md.append(f"**Demo:** {r['demo_link']}  ")
        out_md.append(f"**Email source (public):** {r['email_source_url']}  ")
        out_md.append(f"**Listing checked:** {r['listing_url']}")
        out_md.append("")
        out_md.append("### First email (READY - send today)")
        out_md.append("")
        out_md.append("```text")
        out_md.append(FIRST.format(name=r["name"], greet=greet, link=r["demo_link"], sign=SIGN))
        out_md.append("```")
        out_md.append("")
        out_md.append("---")
        out_md.append("")
    (HERE / "outreach3.md").write_text("\n".join(out_md), encoding="utf-8")

    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        lead = dict(r)
        lead["rating"] = ""
        lead["reviews"] = ""
        lead["yelp_url"] = r["listing_url"] or r["email_source_url"]
        lead["email"] = r["email"]
        page, css = bd.build_lead(lead)
        page = clean_page(page)
        d = out / r["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page, encoding="utf-8")
        (d / "styles.css").write_text(css, encoding="utf-8")
    print(f"rows={len(rows)} demos={len(rows)} out={out}")


if __name__ == "__main__":
    main()
