#!/usr/bin/env python3
"""Writes outreach-ready.md: personalized emails for the top 15 leads."""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://milesghoston-alt.github.io"
FOOT = "Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out."
SIGN = 'Miles "Ghost" Ghoston\nThe Standout, a Moon Buff business\n' + FOOT

FIRST = """Subject: I made a free website for {name}

Hi {greet},

I'm Miles with The Standout, a small business in Sacramento. I saw {name} on Yelp and noticed you don't have a website listed. So I built a free preview for you, using only the facts from your public listing:

{link}

Take a look. It has your services, hours, a click-to-call button, and a map link. It's yours to keep if you like it. If you want it live on your own address, the whole site is $397 one time. There is no catch and no obligation.

Do you want it? Just reply "yes" and I'll send the next steps.

{sign}"""

FOLLOW = """Subject: Re: I made a free website for {name}

Hi {greet},

Just checking in on the free website preview I built for {name}:

{link}

If you want it, it's $397 one time, and I'll make any edits you need before it goes live. If it's not for you, no problem. Tell me and I won't email again about it.

{sign}"""


def main():
    leads = list(csv.DictReader(open(HERE / "leads.csv", newline="", encoding="utf-8")))
    top = sorted([l for l in leads if l["priority"] and int(l["priority"]) <= 15],
                 key=lambda l: int(l["priority"]))
    out = []
    out.append("# The Standout - Ready-to-Send Emails (Top 15 Leads)\n")
    out.append("Status: NOT SENT. This chat has no tool to log in to Moonbuff1.0@outlook.com, "
               "so no email left the outbox. The 15 first emails and 15 follow-up emails below are final "
               "and ready to paste into Outlook from Moonbuff1.0@outlook.com.\n")
    out.append("- Send first email on day 0. Send follow-up on day 2 only if there is no reply.")
    out.append("- Contact each business at most once a week.")
    out.append("- Only 2 of the 15 leads have a public email address. The other 13 have no public email: "
               "for them, use the phone script in outreach.md, or send the email if they give an address on a call.")
    out.append("- The greeting uses the owner first name from the listing when known, else `there`.")
    out.append("- Demo link base: https://milesghoston-alt.github.io/<slug>/\n")
    out.append("| # | Business | Public email | Demo link | Send first | Follow-up |")
    out.append("|---|----------|--------------|-----------|-----------|-----------|")
    for i, l in enumerate(top, 1):
        out.append(f"| {i} | {l['name']} | {l['email'] or 'NONE - call first'} | "
                   f"https://milesghoston-alt.github.io/{l['slug']}/ | 2026-12-20 | 2026-12-22 |")
    out.append("\n---\n")
    for i, l in enumerate(top, 1):
        link = f"https://milesghoston-alt.github.io/{l['slug']}/"
        greet = l["owner"].split()[0] if l["owner"] else "there"
        to = l["email"] or "[No public email on file - use phone script or ask on the call]"
        out.append(f"## {i}. {l['name']} ({l['category']}, {l['area']})\n")
        out.append(f"**To:** {to}  \n**From:** Moonbuff1.0@outlook.com  \n**Phone on listing:** {l['phone'] or 'not listed'}  \n"
                   f"**Demo:** {link}  \n**Yelp source:** {l['yelp_url']}\n")
        out.append("### First email (day 0)\n")
        out.append("```text\n" + FIRST.format(name=l["name"], greet=greet, link=link, sign=SIGN) + "\n```\n")
        out.append("### Follow-up email (day 2, if no reply)\n")
        out.append("```text\n" + FOLLOW.format(name=l["name"], greet=greet, link=link, sign=SIGN) + "\n```\n")
        out.append("---\n")
    (HERE / "outreach-ready.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote outreach-ready.md for", len(top), "leads")


if __name__ == "__main__":
    main()
