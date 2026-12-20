# The Standout - Status (updated 2026-12-20, round 4)

## Live now
- Host: GitHub Pages, free, repo `milesghoston-alt/milesghoston-alt.github.io`
- Demo index: https://milesghoston-alt.github.io/ (109 previews)
- Each lead: `https://milesghoston-alt.github.io/<slug>/`
- Repos: `milesghoston-alt/milesghoston-alt.github.io` (source of truth, publishes the site), `milesghoston-alt/standout-demos` (copy of demos, leads, builder, call sheet, docs)
- Checked: all 109 demo pages return HTTP 200 with the right listing link. The 4 removed demos return 404.

## Lead list (leads.csv)
- **109 leads total**: 53 from round 1 + 56 new verified leads from round 2.
- New categories: auto repair and tires, more barbers and hair salons, landscapers, house cleaners, mobile detailing, pet groomers (including house-call groomers), tattoo shops, handymen and painters, donut shops, taquerias and food trucks.
- Every lead was checked by opening its Yelp page: no website link shown. Chains skipped.
- **4 round-1 leads were removed** because the email hunt found their own websites: Fat Cat Tattoo (fatcattattoo.net), Love ME Salon (lovemesalon.com), El Tito (eltitomodernkitchen.com), XX Tacos (xxtacos.wixsite.com). Their demo pages were taken down.
- **Leads with a public email: 10** (all from the business itself, no guessed addresses):
  1. Taqueria Zapotlanejo - taqueriazapotlanejo@gmail.com (Yelp) - emailed 2026-12-20
  2. Roseville Tattoo Co - Rosevilletattooco@gmail.com (Yelp Q&A) - emailed 2026-12-20
  3. Garage Barber Shop - Jlouwieviernes@gmail.com (Facebook Intro)
  4. Nice Nails Spa - dangdung0487@gmail.com (Facebook Contact)
  5. Doggie Style Grooming Salon - doggiestylegroomingsalon@hotmail.com (Facebook Intro)
  6. Yuki Haircuts - tuyetxnguyen@yahoo.com (Facebook Intro)
  7. Carmichael Groom Room - carmichaelgroomroom@gmail.com (Facebook Intro)
  8. Sultani Mobile Detailing - Noorullah.sultani@yahoo.com (Facebook Intro)
  9. Elijah's Landscape & Maintenance - Yourlawnman916@gmail.com (Facebook Intro)
  10. Matias Tree Service & Landscape Contractor - matiastreeandlandscape@gmail.com (Facebook Intro)
- Emails not added on purpose:
  - Taqueria Maya's Taco Truck: catering@mayasrestaurant.com is on the Facebook page of the Maya's restaurant, not the truck. Not confirmed for the truck, so it stays off.
  - Tails & Bows Pet Grooming: the only email found was on a third-party directory, not from the business.
  - Fat Cat Tattoo and XX Tacos: removed, they have websites.
- The email hunt did not finish for every lead. Yelp and search rate limits stopped several checks. Most leads show no email anywhere the business controls: Yelp pages only list phone numbers, and many Facebook/Instagram pages only list phone or "text us".

## Outreach files
- `outreach-ready.md`: first email + follow-up for all 10 leads with a public email. The 2 already sent are marked SENT 2026-12-20, follow-up due 2026-12-22. The other 8 are READY to send. This chat sent nothing.
- `call-sheet.md`: 107 leads with a phone, in priority order. Each row has phone, best time to call (from the listing hours), demo link, email status, and one line to say. 2 leads have no phone on their listing: Barrios Kitchen, LA Bangin' Tacos.

## Offer
- $397 one-time for the website. Optional $25 per month care plan. Details in `offer.md`.
- No payment links made. Buffy sends the secure card link when a business says yes.

## Money
- Spent: $0. Waiting for Ghost's yes: domain names, about $12 to $20 per year per business.

## Needed from Buffy
1. Send the 8 READY emails in `outreach-ready.md` from Moonbuff1.0@outlook.com.
2. Send the 2 follow-ups on 2026-12-22 if no reply.
3. Start calls from `call-sheet.md` when the phone line is ready.

## Needed from Ghost
1. Say yes or no to buying a domain (about $12 to $20 per year) when a business says yes.

## Round 3 (2026-12-20): 40 email-only leads
- Goal: a second email-only batch for today, because the phone line is not ready and the first 10 leads were already emailed by Buffy.
- **40 new leads** in `round3/leads3.csv`: new areas (Elk Grove, Galt, Folsom, Fair Oaks, Orangevale, Lincoln, Auburn, Rocklin, Loomis, Granite Bay, Davis, Woodland, Winters, Esparto, Dixon, Rio Linda, Rancho Cordova) plus Sacramento neighborhoods (Pocket, South Land Park, College-Glen, East Sacramento, Carmichael).
- Each one has no website and an email the business publishes itself (Facebook page or a chamber/Nextdoor/neighborhood directory). Every email was checked by a second search pass; source URL is in the CSV.
- **Demos: 40 live** at https://milesghoston-alt.github.io/<slug>/ (all checked: page 200, styles 200, business name and footer present). The first 109 demos are unchanged.
- `round3/outreach3.md`: one ready-to-send first email per business (subject, greeting with first name when known, its own demo link, $397 one-time offer, reply yes, Moon Buff footer with opt-out). Buffy sends from Ghost's Gmail. Nothing sent by this chat.
- `round3/tracker.csv`: send tracker, all 40 rows READY - to send. Mark SENT with date; follow-up due 2 days later.
- Not included: businesses with any website, including Square/Jobber/Wix/booking sites; contact-form-only businesses; a few with unclear ownership or stale email.

## Round 4 (2026-12-20): 53 leads, 53 demos, 53 emails SENT
- Areas: Elk Grove (12), Citrus Heights (11), Roseville (10), Woodland (6), Folsom (4), Galt (4), Rancho Cordova (3), Davis (3). All new names, none from leads.csv or round3/leads3.csv.
- 69 candidates found; 53 kept after email + no-website checks. 16 dropped (own site, closed, unclear ownership, or too few public facts). Every email was confirmed by a second search pass; source URL is in leads4.csv.
- Files in `round4/`: leads4.csv, tracker.csv, sent.json, outreach4.md, make_round4.py, data_1..3.b64, selected.json, candidates_1..6.json, verified_A/B/C.json.
- **Demos: 53 live** at https://milesghoston-alt.github.io/<slug>/ (all checked: page 200, styles 200, business name and footer present).
- **Emails: 53 SENT** on 2026-12-20, 11:13-11:16 PT, from milesghoston@gmail.com. Each has its demo link, the $397 Stripe link (https://buy.stripe.com/14A4gy0JrgGjbspexJ8ww0c), the $25/month care plan, the pay page (https://milesghoston-alt.github.io/pay.html) and the Moon Buff footer with STOP.
- Known issue: rows 33-53 (21 emails) have a typo in the secondary pay-page link (it says milesghoston-alt.github.io/pay.html, missing "github."). The demo link and the $397 Stripe link are correct in all 53. No second email was sent (once-a-week rule).
- `round4/tracker.csv`: all 53 rows SENT with UTC time; follow-up due 2026-12-22.
- Locanto and Pinterest: not posted. No connected account for either; both need a logged-in account.
- Spent: $0.

Moon Buff, 3476 Loggerhead Way, Sacramento, CA 95834. Reply STOP to opt out.
