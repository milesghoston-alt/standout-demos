#!/usr/bin/env python3
"""Writes call-sheet.md: one row per lead with a phone, for Buffy's calls."""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://milesghoston-alt.github.io"
SENT = {"taqueria-zapotlanejo": "2026-12-20", "roseville-tattoo-co": "2026-12-20"}

HOOKS = {
    "beauty": "Say you made a free one-page site for the shop with its cuts and hours; ask if you can text the link.",
    "nails": "Say you made a free one-page site for the salon with its services and hours; ask if you can text the link.",
    "food": "Say you made a free one-page site for the spot with its menu favorites and hours; ask if you can text the link.",
    "bakery": "Say you made a free one-page site for the shop with its items and hours; ask if you can text the link.",
    "auto": "Say you made a free one-page site for the shop with its services and hours; ask if you can text the link.",
    "cleaning": "Say you made a free one-page site for the company with its cleaning services and hours; ask if you can text the link.",
    "pet": "Say you made a free one-page site for the groomer with its grooming services and hours; ask if you can text the link.",
    "landscape": "Say you made a free one-page site for the company with its services and hours; ask if you can text the link.",
    "handyman": "Say you made a free one-page site for the business with its services and hours; ask if you can text the link.",
    "painting": "Say you made a free one-page site for the painter with its services and hours; ask if you can text the link.",
    "tattoo": "Say you made a free one-page site for the shop with its style and hours; ask if you can text the link.",
}


def main():
    leads = list(csv.DictReader(open(HERE / "leads.csv", newline="", encoding="utf-8")))
    callable_leads = sorted([l for l in leads if l["phone"]],
                            key=lambda l: (int(l["priority"] or 999), l["name"].lower()))
    out = []
    out.append("# The Standout - Call Sheet\n")
    out.append("Buffy makes the calls. This chat sends nothing and calls nobody.\n")
    out.append("How to use it:")
    out.append("- Work down the list in order. Priority 1 is first.")
    out.append("- Best time to call comes from the hours on the public listing. If the listing has no hours, try mid-morning on a weekday.")
    out.append("- Read the opening line, then use the phone script in outreach.md if they ask questions.")
    out.append("- Contact each business at most once a week. If they say stop, mark them opt out and do not call again.\n")
    out.append(f"- Demo link for every lead: `{BASE}/<slug>/` (the exact link is in each line below).")
    out.append("- If a lead already has an email, the email is the first touch. Call only if there is no reply after the follow-up.\n")
    out.append("| # | Business | Phone | Best time to call | Demo link | Email status | One line to say |")
    out.append("|---|----------|-------|-------------------|-----------|--------------|-----------------|")
    for i, l in enumerate(callable_leads, 1):
        hours = (l["hours"] or "").strip()
        if not hours or hours.lower().startswith("hours not listed"):
            when = "Hours not listed - try a weekday, 10 AM to 12 PM"
        elif "24 hours" in hours.lower() or "open 24" in hours.lower():
            when = "Listing says open 24 hours - call mid-morning"
        else:
            when = f"During listed hours: {hours}"
        link = f"{BASE}/{l['slug']}/"
        if l["slug"] in SENT:
            email_status = f"Emailed {SENT[l['slug']]} - follow up 2026-12-22, call only if no reply"
        elif l["email"]:
            email_status = f"Has email ({l['email']}) - email first, call if no reply"
        else:
            email_status = "No email - call first"
        rating_txt = ""
        if l["rating"] and l["rating"] not in ("0", "0.0") and l["reviews"] not in ("", "0"):
            rating_txt = f" ({l['rating']} stars, {l['reviews']} reviews on Yelp)"
        hook = f"{l['category']} in {l['area']}{rating_txt}. " + HOOKS.get(l["category_key"], HOOKS["beauty"])
        out.append(f"| {i} | {l['name']} | {l['phone']} | {when} | {link} | {email_status} | {hook} |")
    out.append("\n## Leads with no phone number on the listing\n")
    nophone = [l for l in leads if not l["phone"]]
    if nophone:
        for l in nophone:
            out.append(f"- {l['name']} ({l['category']}, {l['area']}) - no phone on Yelp; demo: {BASE}/{l['slug']}/. "
                       f"Find a contact through its Yelp or social page before outreach.")
    else:
        out.append("- None.")
    out.append("\nMoon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out.\n")
    (HERE / "call-sheet.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote call-sheet.md for", len(callable_leads), "leads with a phone")


if __name__ == "__main__":
    main()
