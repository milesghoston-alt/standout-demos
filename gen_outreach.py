#!/usr/bin/env python3
"""Writes outreach-ready.md: first + follow-up email for EVERY lead that has a public email."""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://milesghoston-alt.github.io"
FOOT = "Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out."
SIGN = 'Miles "Ghost" Ghoston\nThe Standout, a Moon Buff business\n' + FOOT

SENT = {"taqueria-zapotlanejo": "2026-12-20", "roseville-tattoo-co": "2026-12-20"}

FIRST = """Subject: I made a free website for {name}

Hi {greet},

I'm Miles with The Standout, a small business here in Sacramento. I saw {name} on Yelp and noticed you don't have a website listed. So I built a free preview for you, using only the facts from your public listing:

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
    with_email = sorted([l for l in leads if l["email"]],
                        key=lambda l: (int(l["priority"] or 999), l["name"].lower()))
    out = []
    out.append("# The Standout - Ready-to-Send Emails (Every Lead With a Public Email)\n")
    out.append("Status: NOT SENT by this chat. Buffy sends from Moonbuff1.0@outlook.com and makes the calls. "
               "Each email below is final: personalized with the business name, its own demo link, and the required footer.\n")
    out.append("- The first email and the follow-up for each lead are both below.")
    out.append("- Two leads were already emailed by Buffy on 2026-12-20 (Taqueria Zapotlanejo, Roseville Tattoo Co). "
               "For them, only the follow-up is still open: send it on 2026-12-22 if there is no reply.")
    out.append("- Contact each business at most once a week. Reply STOP means opt out: do not email again.")
    out.append("- Emails come only from addresses the business itself publishes (Yelp, Facebook, Instagram or Google profile). "
               "No address was guessed.\n")
    out.append("| # | Business | Public email | Demo link | First email | Follow-up |")
    out.append("|---|----------|--------------|-----------|-------------|-----------|")
    for i, l in enumerate(with_email, 1):
        if l["slug"] in SENT:
            first = f"SENT {SENT[l['slug']]} by Buffy"
            fu = "Send 2026-12-22 if no reply"
        else:
            first = "READY - to send"
            fu = "Send 2 days after first email, if no reply"
        out.append(f"| {i} | {l['name']} | {l['email']} | {BASE}/{l['slug']}/ | {first} | {fu} |")
    out.append("\n---\n")
    for i, l in enumerate(with_email, 1):
        link = f"{BASE}/{l['slug']}/"
        greet = l["owner"].split()[0] if l["owner"] else "there"
        out.append(f"## {i}. {l['name']} ({l['category']}, {l['area']})\n")
        out.append(f"**To:** {l['email']}  \n**From:** Moonbuff1.0@outlook.com  \n**Phone on listing:** {l['phone'] or 'not listed'}  \n"
                   f"**Demo:** {link}  \n**Yelp source:** {l['yelp_url']}\n")
        if l["slug"] in SENT:
            out.append(f"### First email (already SENT {SENT[l['slug']]} by Buffy - for the record)\n")
        else:
            out.append("### First email (READY - send day 0)\n")
        out.append("```text\n" + FIRST.format(name=l["name"], greet=greet, link=link, sign=SIGN) + "\n```\n")
        if l["slug"] in SENT:
            out.append("### Follow-up email (send 2026-12-22 if no reply)\n")
        else:
            out.append("### Follow-up email (send 2 days after, if no reply)\n")
        out.append("```text\n" + FOLLOW.format(name=l["name"], greet=greet, link=link, sign=SIGN) + "\n```\n")
        out.append("---\n")
    (HERE / "outreach-ready.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote outreach-ready.md for", len(with_email), "leads with email")


if __name__ == "__main__":
    main()
