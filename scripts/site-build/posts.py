POSTS = [
dict(slug='it-asset-inventory-spreadsheet-template', date='2026-12-05',
 title='Free IT Asset Inventory and Renewal Spreadsheet Template (Excel)',
 h1='Free IT Asset Inventory and Renewal Spreadsheet Template',
 desc='Download a free Excel template for tracking IT assets, warranties, software licenses, domains and contracts, with automatic days-left and status columns.',
 summary='A ready-to-use Excel template with automatic days-left and status columns. What to track, how to set it up, and when a spreadsheet stops being enough.',
 body='''
Most small businesses track IT in a spreadsheet, and for good reason. It is free, everyone knows how to use it, and it beats having nothing. The problem is that most of those spreadsheets are missing the one column that matters: when does this thing need attention?

This template fixes that. Every row has a renewal or expiry date, and the sheet works out how many days are left and flags anything coming up.

> **[Download the free template (Excel, .xlsx)](/downloads/it-asset-renewal-tracker.xlsx)** It also opens in Google Sheets, Numbers and LibreOffice.

## What's in the template
The **Inventory** tab has one row per item, with these columns: Item name, Category, Status, Assigned to, Location, Vendor, Serial or reference, Purchase date, Cost, Renewal or expiry date, Days left, Alert, Billing, Notes.

**Days left** and **Alert** are formulas. Alert shows EXPIRED, DUE IN 30 DAYS, DUE IN 90 DAYS or OK, and the row colour changes to match. Sort or filter by Days left to see what is next.

The **Categories** tab lists suggested categories and the date that matters for each one, so everyone on the team fills it in the same way. The **How to use** tab explains each column.

## What to put in it
Start with the things that cost money or cause an outage when they lapse:

- **Hardware warranties** for laptops, desktops, servers, firewalls and switches. The date is the warranty end date, which you can get from the manufacturer's warranty lookup with the serial number.
- **Software subscriptions and licenses** such as Microsoft 365, Adobe, antivirus and accounting software. Record the seat count in Notes so you can spot unused seats before renewal.
- **Domains and SSL certificates.** These are the classic "everything stopped working" renewals. You can look up the real dates with our free [domain expiry checker](/tools/domain-expiry-checker) and [SSL certificate checker](/tools/ssl-certificate-checker).
- **Contracts** such as internet service, phone system, copier and printer leases, managed services and support agreements. Note the cancellation notice period; many auto-renew if you miss it.
- **Compliance items** such as cyber insurance renewal, PCI scans and policy reviews.

## Tips that make it actually work
1. **One owner.** Pick one person who reviews it on the first Monday of every month. A tracker nobody opens is just a list.
2. **Use the notice date, not the end date, for contracts.** If a contract needs 60 days' notice to cancel, put the date 60 days before it ends. Otherwise the alert arrives too late to do anything.
3. **Keep secrets out.** Never put passwords or license keys in a shared spreadsheet. Use a password manager and reference it.
4. **Keep it to one file.** Copies on desktops drift out of date fast. Store it in SharePoint, OneDrive or Google Drive and share the link.

## When a spreadsheet stops being enough
A spreadsheet only works when someone opens it. The most common way renewals get missed is not a bad spreadsheet; it is a busy month where nobody looked.

That is why we built [RenewalWatch](/). It holds the same information, but emails you 30 and 7 days before anything expires, checks domain and SSL dates automatically every day, and puts renewals on your calendar. The free plan covers up to 25 hardware items plus 3 domains or certificates. Pro ($12/month) adds software, contracts and spreadsheet import, so you can bring this sheet straight in.
'''),

dict(slug='how-to-track-software-license-renewals', date='2026-12-04',
 title='How to Track Software License Renewals (Without Getting Surprised)',
 h1='How to Track Software License Renewals Without Getting Surprised',
 desc='A practical system for tracking software subscriptions and license renewals in a small business: what to record, where renewals hide, and how to avoid surprise auto-renewals.',
 summary='Where software renewals hide, what to record for each one, and a simple monthly routine that stops surprise charges and lapsed licenses.',
 body='''
Software used to be bought once. Now almost everything is a subscription, and a typical small business is paying for 15 to 40 of them. Some renew monthly on a credit card, some yearly on an invoice, and a few are buried inside other contracts. Losing track of them costs money in two ways: paying for things nobody uses, and losing access to things everybody needs.

Here is a simple system that works whether you have five employees or two hundred.

## Step 1: Find everything you pay for
You cannot track what you don't know about. Spend an hour on these sources:

- **Credit card and bank statements** for the last 12 months. Search for recurring charges. This is where the forgotten ones live.
- **Accounts payable** or your accounting software's vendor list.
- **Email search** for words like "renewal", "subscription", "invoice" and "your plan".
- **Admin portals** such as Microsoft 365, Google Workspace and your antivirus console, which show licence counts and renewal dates.
- **Ask department heads** what tools their teams use. Marketing and sales often sign up for things IT never hears about.

## Step 2: Record the same details for each one
For every subscription, write down:

- Product and vendor
- **Renewal date**, and whether it auto-renews
- **Notice period** to cancel or change, if there is one
- Billing cycle and cost
- **Seats purchased and seats actually used**
- Who owns it in the business, and which account or card pays for it
- Where the admin login lives (the password manager entry, not the password)

The notice period is the one people skip, and it is the one that costs the most. Many annual contracts require 30, 60 or 90 days' written notice. Miss it and you are locked in for another year.

## Step 3: Get reminded early enough to act
A reminder on the renewal date is useless. You want two:

1. **60 to 90 days before** for anything annual or with a notice period. That is your window to review usage, get competing quotes or negotiate.
2. **7 days before** as a final check that payment details are current and nothing will lapse.

You can do this with calendar entries, a spreadsheet ([free template here](/blog/it-asset-inventory-spreadsheet-template)) or a tool like RenewalWatch that emails you automatically.

## Step 4: Review seats before every renewal
Before renewing, compare seats purchased with seats in use. Former employees who still hold a licence are the most common waste. If you run Microsoft 365, the admin centre's licence page shows unassigned licences in a few clicks. Our [offboarding checklist](/blog/it-offboarding-checklist) helps stop this at the source.

## Step 5: Make it a monthly habit
Put a 15-minute recurring meeting with yourself on the first Monday of each month. Look at everything renewing in the next 90 days and decide: renew, reduce, renegotiate or cancel. That one habit prevents most surprises.

## Doing it the easy way
If you would rather not maintain spreadsheets and calendar entries by hand, [RenewalWatch](/) was built for exactly this. Add each subscription with its renewal date, seats and cost, and it emails you before each renewal, shows total annual spend and flags unused seats. Software tracking is part of Pro ($12/month); you can start with a free account.
'''),

dict(slug='what-happens-when-ssl-certificate-expires', date='2026-12-03',
 title='What Happens When an SSL Certificate Expires (and How to Prevent It)',
 h1='What Happens When an SSL Certificate Expires?',
 desc='What visitors see when your SSL certificate expires, what else breaks, why it keeps happening even with auto-renewal, and how shorter certificate lifetimes change things.',
 summary='What visitors see, what quietly breaks behind the scenes, why auto-renewal still fails, and why shrinking certificate lifetimes make tracking more important.',
 body='''
An SSL certificate (technically a TLS certificate) is what puts the padlock in the browser and lets your website use https. Every certificate has a hard expiry date. When that date passes, browsers stop trusting it immediately; there is no grace period.

> Want to know when yours expires? Use our free [SSL certificate expiry checker](/tools/ssl-certificate-checker).

## What visitors see
Chrome, Edge, Safari and Firefox show a full-page warning along the lines of "Your connection is not private" with an error like NET::ERR_CERT_DATE_INVALID. Most visitors will leave. Those who click through see a "Not secure" label, which is not a great look for a business.

## What else breaks
The website warning is the visible part. Behind it, other things can fail at the same time:

- **Online forms, logins and checkouts** stop working, because browsers and payment providers refuse insecure connections.
- **APIs and integrations** that talk to your site start returning errors. Apps, websites and other systems calling it will often fail without anyone noticing for a while.
- **Email** can be affected if the same certificate is used for your mail server.
- **VPN, remote desktop gateways and firewalls** that use their own certificates produce scary warnings or refuse to connect, often on a Monday morning.
- **Search rankings** can suffer if the problem lasts.

## Why it keeps happening, even with auto-renewal
Free certificates from Let's Encrypt and certificates managed by hosting providers or Cloudflare renew automatically, and most of the time that works. When it doesn't, it is usually because:

- A **DNS change** or a move to a new host broke the validation step.
- A **firewall rule** blocks the renewal check.
- The certificate was renewed, but the **new one was never installed** on a second server, load balancer or appliance.
- A paid certificate was tied to a **credit card that expired** or an employee who left.
- Nobody knew a certificate existed on a particular device in the first place.

Automation failures are silent. That is why a second, independent check is worth having.

## Certificates are getting shorter
In 2025 the CA/Browser Forum, the group of browser makers and certificate authorities that sets the rules, approved a phased reduction of maximum certificate lifetimes:

- **200 days** from March 15, 2026
- **100 days** from March 15, 2027
- **47 days** from March 15, 2029

A certificate that used to be renewed once a year will soon need renewing roughly eight times a year. Anything still renewed by hand will need a better process, and anything automated will need monitoring.

## How to prevent it
1. **List every certificate** you depend on: public websites, mail server, VPN, firewall admin pages, remote desktop gateway, NAS and any internal apps.
2. **Automate renewal** wherever your platform supports it.
3. **Monitor independently.** Check expiry dates from outside, not just in the tool that does the renewing.
4. **Send alerts to a shared mailbox**, not to one person's inbox.

[RenewalWatch](/) does steps 3 and 4 for you. Add each public site as an SSL item with automatic checking on, and it checks the live certificate every day and emails you 30 and 7 days before expiry. Internal certificates can be added with their date for reminders too. Every free account can monitor 3 domains or certificates; Pro ($12/month) covers unlimited.
'''),

dict(slug='laptop-replacement-cycle-small-business', date='2026-12-02',
 title='How Often Should a Small Business Replace Laptops?',
 h1='How Often Should a Small Business Replace Laptops?',
 desc='A practical guide to laptop replacement cycles for small businesses: typical lifespans, signs it is time, warranty timing, and how to plan and budget replacements.',
 summary='Typical lifespans, the signs a laptop is costing more than it saves, how warranty timing fits in, and how to budget so replacements are not a surprise.',
 body='''
There is no single right answer, but most small businesses land on a cycle of **three to five years** for business laptops. Three years matches the standard warranty on most business models; five is about as far as a laptop can usually be pushed before it costs more in lost time than a replacement would.

## What decides where you land
**How the laptop is used.** A laptop used for email and documents can last five years. One used for design, engineering software, large spreadsheets or constant travel will wear out or feel slow sooner.

**Warranty coverage.** Business laptops from Dell, HP and Lenovo usually come with one to three years of warranty, often extendable. Once the warranty ends, a failed motherboard or screen can cost a large share of the price of a new machine. Many businesses simply replace at warranty end.

**Operating system support.** When a laptop cannot run a supported version of Windows or macOS, it stops receiving security updates. That is a hard deadline, not a judgement call.

**Battery and build.** Batteries lose capacity every year. Hinges, keyboards and ports wear out on machines that travel.

## Signs it is time
- It takes several minutes to start up or open everyday apps.
- The battery no longer lasts a meeting.
- It cannot run the current version of the operating system or a key business application.
- Repairs are adding up, or the warranty has ended and something important has failed.
- The person using it is visibly waiting on it every day.

That last one matters more than it sounds. Ten minutes of waiting a day adds up to roughly 40 hours a year per employee.

## Plan it, don't react to it
The worst way to replace laptops is all at once, after several fail in the same month. A simple plan avoids that:

1. **Record purchase date and warranty end** for every laptop. (Our [free spreadsheet template](/blog/it-asset-inventory-spreadsheet-template) has columns for both.)
2. **Stagger replacements.** On a four-year cycle, plan to replace about a quarter of your laptops each year. That smooths out the cost and the setup work.
3. **Budget in advance.** Multiply your fleet size by the cost of a typical machine and divide by your cycle length. That is your yearly laptop budget.
4. **Get a reminder before warranty ends**, so you can decide whether to extend it or replace the laptop while it is still covered.

## A note on accounting
For tax and bookkeeping, computers are depreciated over a set period according to tax rules, which is not the same as how long you actually keep them. Check with your accountant on how purchases should be recorded.

## Keeping track of it all
[RenewalWatch](/) tracks each laptop with its assignee, serial number, purchase date and warranty end, and emails you before warranties expire. That part is free for up to 25 items. Pro ($12/month) adds estimated book value using straight-line depreciation and printable QR labels for quick audits.
'''),

dict(slug='it-offboarding-checklist', date='2026-12-01',
 title='IT Offboarding Checklist for Small Businesses (Printable)',
 h1='IT Offboarding Checklist: When an Employee Leaves',
 desc='A printable IT offboarding checklist for small businesses: disable accounts, recover devices, transfer data, remove access and reclaim software licenses when an employee leaves.',
 summary='Everything IT should do when someone leaves: accounts, email, devices, shared passwords, licences and physical access, in a checklist you can print or tick off on screen.',
 body='''
When someone leaves, IT access is the thing most likely to be half-done. Accounts stay active for months, licences keep billing, and laptops end up in a drawer. This checklist covers the usual steps for a small business. Tick items off on screen, or print the page.

> Tip: agree the last day and time with HR or the manager in advance, and do the account steps at that exact time, especially for a departure that is not on good terms.

## Before the last day
[ ] Confirm the last working day and time with HR or the manager
[ ] List every system this person has access to (use your asset and licence tracker)
[ ] Identify who will take over their email, files and responsibilities
[ ] Ask them to move work files from their laptop's desktop and downloads to shared storage
[ ] Note any devices they have: laptop, phone, tablet, monitors, dock, headset, keys, access card, tokens

## On the last day
[ ] Disable their main account (Microsoft 365, Google Workspace or Active Directory); do not delete it yet
[ ] Reset the password and sign them out of all sessions
[ ] Remove multi-factor authentication methods registered to their personal phone
[ ] Disable VPN, remote access and remote desktop accounts
[ ] Collect the laptop, phone and all other equipment, and check them off against your list
[ ] Collect building keys, access cards and alarm codes, or deactivate them
[ ] Remove them from shared mailboxes, distribution lists and Teams or Slack channels

## Email and files
[ ] Set an automatic reply or forward to the person taking over
[ ] Convert the mailbox to a shared mailbox, or grant the manager access, as your policy allows
[ ] Transfer ownership of their OneDrive or Google Drive files
[ ] Check calendars for recurring meetings they organized, and reassign them

## Other systems and shared access
[ ] Remove access to accounting, CRM, payroll, banking and line-of-business apps
[ ] Change any shared passwords they knew (Wi-Fi, social media, vendor portals, admin accounts)
[ ] Remove them from your password manager and transfer any items only they held
[ ] Update the contact on vendor accounts, domain registrations and support contracts if they were listed
[ ] Remove them from phone system extensions and voicemail, or reassign the number

## Licences and devices
[ ] Unassign software licences (Microsoft 365, Adobe and others) and reduce seat counts at renewal
[ ] Cancel any subscriptions billed to their company card
[ ] Wipe and reimage the laptop and phone before reissuing them
[ ] Update your asset tracker: who has each device now, or that it is in storage
[ ] Remove the device from mobile device management, or reassign it

## Thirty to ninety days later
[ ] Confirm nothing still needs their old mailbox or files
[ ] Delete or archive the account as your retention policy allows
[ ] Confirm the licence is no longer being billed

## Keeping it simple next time
Offboarding is fast when you already know what someone has. [RenewalWatch](/) keeps every device and licence assigned to a person, so you can open the People tab, see exactly what they hold, and reassign it in a few clicks, with a history of who had what. The People tab is part of Pro ($12/month); you can start with a free account.
'''),
]

from posts_2027 import NEW as _NEW
POSTS = _NEW + POSTS
