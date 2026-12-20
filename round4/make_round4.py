#!/usr/bin/env python3
"""Round 4: builds leads4.csv, tracker.csv, outreach4.md and the demos.

Reads selected.json (verified round-4 leads), or data_*.b64 when selected.json is absent, and uses build_demos.py for
the page layout. sent.json marks which leads were emailed (status SENT + time). Writes:
    round4/leads4.csv        (the 8 asked columns + demo facts)
    round4/tracker.csv       (send tracker built from leads + sent.json)
    round4/outreach4.md      (one first email per business)
    round4/demos4/<slug>/    (index.html + styles.css)
Usage: python3 make_round4.py [--out DIR]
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
PAY = "https://buy.stripe.com/14A4gy0JrgGjbspexJ8ww0c"
PAY_PAGE = BASE + "/pay.html"
TODAY = "2026-12-20"
FOOT = "Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out."
SIGN = 'Miles "Ghost" Ghoston\nThe Standout, a Moon Buff business\n' + FOOT

FIRST = """Subject: I made a free website for {name}

Hi {greet},

I'm Miles with The Standout, a small business here in Sacramento. I saw {name}'s public listing and noticed you don't have a website linked. So I built a free preview for you, using only the facts from your public listing:

{link}

Take a look. It has your services, hours, a click-to-call button, and a map link. It's yours to keep if you like it. If you want it live on your own address, the whole site is $397 one time. You can pay and get started here:

{pay}

Want me to host it and look after it for you? The care plan is $25 a month, cancel anytime. You can see both offers on one page here: {paypage}

There is no catch and no obligation. Do you want it? Just reply "yes" and I'll send the next steps.

{sign}"""

CAT_KEY = [
    ("nail", "nails"), ("lash", "beauty"), ("brow", "beauty"), ("beauty", "beauty"),
    ("salon", "beauty"), ("barber", "beauty"), ("hair", "beauty"), ("spa", "beauty"),
    ("donut", "food"), ("bakery", "food"), ("coffee", "food"), ("cafe", "food"),
    ("deli", "food"), ("restaurant", "food"), ("food", "food"), ("bar", "food"),
    ("pizza", "food"), ("catering", "food"), ("barbecue", "food"),
    ("auto", "auto"), ("tire", "auto"), ("tint", "auto"), ("detail", "auto"), ("wrap", "auto"),
    ("clean", "cleaning"), ("maid", "cleaning"), ("window", "cleaning"),
    ("janitor", "cleaning"), ("carpet", "cleaning"), ("tile", "cleaning"),
    ("pet", "pet"), ("groom", "pet"), ("dog", "pet"),
    ("landscap", "landscape"), ("lawn", "landscape"), ("garden", "landscape"),
    ("tree", "landscape"), ("paint", "painting"), ("tattoo", "tattoo"),
    ("handyman", "handyman"), ("home improvement", "handyman"), ("construction", "handyman"),
    ("hvac", "handyman"), ("heating", "handyman"), ("mechanical", "handyman"),
    ("fence", "handyman"), ("gutter", "handyman"), ("repair", "handyman"), ("sign", "handyman"),
    ("furniture", "handyman"),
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
    ap.add_argument("--out", default=str(HERE / "demos4"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)

    sel_path = HERE / "selected.json"
    if sel_path.exists():
        raw = json.load(open(sel_path, encoding="utf-8"))
    else:
        import base64, lzma
        parts = sorted(HERE.glob("data_*.b64")) or [HERE / "data.b64"]
        blob = "".join("".join(p.read_text().split()) for p in parts)
        raw = json.loads(lzma.decompress(base64.b64decode(blob)).decode("utf-8"))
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
    with open(HERE / "leads4.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    sent_path = HERE / "sent.json"
    sent = {}
    follow_up = ""
    if sent_path.exists():
        sdata = json.load(open(sent_path, encoding="utf-8"))
        follow_up = sdata.get("follow_up_due", "")
        for e in sdata.get("sent", []):
            sent[e["slug"]] = e
    with open(HERE / "tracker.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["#", "slug", "name", "area", "email", "demo_link", "email_source_url", "status", "date_sent", "follow_up_due", "reply", "notes"])
        for r in rows:
            e = sent.get(r["slug"])
            if e:
                w.writerow([r["priority"], r["slug"], r["name"], r["area"], r["email"], r["demo_link"],
                            r["email_source_url"], "SENT", e.get("sent_utc", ""), follow_up, "", e.get("notes", "")])
            else:
                w.writerow([r["priority"], r["slug"], r["name"], r["area"], r["email"], r["demo_link"],
                            r["email_source_url"], "READY - to send", "", "", "", ""])

    out_md = []
    out_md.append("# The Standout - Round 4 Emails (53 Email-Only Leads)")
    out_md.append("")
    out_md.append("Status: SENT 2026-12-20 (11:13-11:16 PT) from milesghoston@gmail.com by Buffy. Round 4 of 2026-12-20.")
    out_md.append("")
    out_md.append("- 53 new Sacramento-area small businesses in Elk Grove, Roseville, Citrus Heights, Folsom, Rancho Cordova, Davis, Woodland and Galt. Each has no website and a public email (source URL below every email).")
    out_md.append("- Each email includes the $397 Stripe link and the $25/month care plan.")
    out_md.append("- Rows 33-53: the secondary offers-page link in the sent email has a typo. The $397 Stripe link is correct in all 53.")
    out_md.append("- Each business is contacted at most once a week. Reply STOP means opt out: do not email again.")
    out_md.append("- Track replies in tracker.csv. Follow-up is due 2 days later if no reply.")
    out_md.append("")
    out_md.append("| # | Business | Area | Public email | Demo link | Status |")
    out_md.append("|---|----------|------|--------------|-----------|--------|")
    for r in rows:
        st = "SENT 2026-12-20" if r["slug"] in sent else "READY - to send"
        out_md.append(f"| {r['priority']} | {r['name']} | {r['area']} | {r['email']} | {r['demo_link']} | {st} |")
    out_md.append("")
    out_md.append("---")
    out_md.append("")
    for r in rows:
        greet = r["first_name"] if r["first_name"] else "there"
        out_md.append(f"## {r['priority']}. {r['name']} ({r['category']}, {r['area']})")
        out_md.append("")
        out_md.append(f"**To:** {r['email']}  ")
        out_md.append("**From:** milesghoston@gmail.com  ")
        out_md.append(f"**Phone on listing:** {r['phone'] or 'not listed'}  ")
        out_md.append(f"**Demo:** {r['demo_link']}  ")
        out_md.append(f"**Email source (public):** {r['email_source_url']}  ")
        out_md.append(f"**Listing checked:** {r['listing_url']}")
        out_md.append("")
        out_md.append("### First email")
        out_md.append("")
        out_md.append("```text")
        out_md.append(FIRST.format(name=r["name"], greet=greet, link=r["demo_link"], pay=PAY, paypage=PAY_PAGE, sign=SIGN))
        out_md.append("```")
        out_md.append("")
        out_md.append("---")
        out_md.append("")
    (HERE / "outreach4.md").write_text("\n".join(out_md), encoding="utf-8")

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
