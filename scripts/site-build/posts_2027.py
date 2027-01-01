NEW = [
dict(slug='how-to-set-up-spf-dkim-dmarc', date='2027-01-01',
 title='How to Set Up SPF, DKIM and DMARC for a Small Business (Plain English Guide)',
 h1='How to Set Up SPF, DKIM and DMARC for a Small Business',
 desc='A plain English guide to SPF, DKIM and DMARC for small businesses on Microsoft 365 or Google Workspace, with example records and a free checker.',
 summary='What SPF, DKIM and DMARC actually do, example records for Microsoft 365 and Google Workspace, and the safe order to turn them on.',
 body='''
If your invoices land in junk, or someone has sent fake emails that look like they came from your domain, the fix is almost always three DNS records: SPF, DKIM and DMARC. They sound technical, but each one is a single line of text you add where your domain's DNS is managed.

> **Check your domain first.** Our free [email security checker](/tools/email-security-checker) looks up all three records, plus your mail provider, and gives you a grade from A to F in a few seconds. No sign-up needed.

## Why this matters now
Gmail and Yahoo started requiring authentication from bulk senders in February 2024, and Microsoft followed for Outlook.com, Hotmail and Live addresses in May 2025. Their rules target senders of more than 5,000 messages a day, but the filters treat everyone better when these records are in place. A small business with no DMARC record is also much easier to impersonate.

## SPF: who is allowed to send as you
SPF is a TXT record on your domain that lists the services allowed to send email using your address. Receiving servers check it and get suspicious when mail comes from somewhere not on the list.

- **Microsoft 365:** `v=spf1 include:spf.protection.outlook.com -all`
- **Google Workspace:** `v=spf1 include:_spf.google.com ~all`

If other services send as you (a newsletter tool, your accounting software, a website contact form), add their `include:` too. Two rules trip people up:

1. **Only one SPF record per domain.** Two records starting with `v=spf1` break both. Merge them into one.
2. **No more than 10 DNS lookups.** Every `include:` counts, and so do the includes inside it. Go over 10 and SPF fails. The checker counts this for you.

End the record with `-all` (reject anything not listed) or `~all` (mark it as suspicious). Never use `+all`, which allows anyone.

## DKIM: a signature on every email
DKIM adds a hidden signature to each message, and publishes the key to check it in your DNS. If the message is changed on the way, or was never sent by you, the signature does not match.

- **Microsoft 365:** in the Defender portal, go to Email authentication settings, choose DKIM, pick your domain and follow the steps. Microsoft gives you two CNAME records (`selector1._domainkey` and `selector2._domainkey`) to add, then you switch signing on.
- **Google Workspace:** in the Admin console, go to Apps, Google Workspace, Gmail, Authenticate email. Generate a key, add the TXT record it shows you (usually `google._domainkey`), then click Start authentication.

Newsletter and marketing tools have their own DKIM records too. Add those as well.

## DMARC: what to do when checks fail
DMARC ties SPF and DKIM to the address people actually see in the From line, tells receivers what to do when a message fails, and sends you reports. It is a TXT record at `_dmarc.yourdomain.ca`.

Start in monitoring mode:

`v=DMARC1; p=none; rua=mailto:dmarc@yourdomain.ca`

`p=none` changes nothing about delivery. It just starts the reports flowing to the address in `rua`, so you can see who is sending as you. After two to four weeks, once every real service shows as passing, move up:

1. `p=quarantine` sends failing mail to junk.
2. `p=reject` blocks it completely. This is the goal, and it is what stops people impersonating your domain.

The reports arrive as zipped XML files that are hard to read. A free DMARC report service will turn them into something readable.

## The safe order
1. List every service that sends email as your domain.
2. Set up one SPF record that includes all of them.
3. Turn on DKIM for your main mail provider and each other service.
4. Add DMARC with `p=none` and watch the reports.
5. Move to `quarantine`, then `reject`.
6. Run the [checker](/tools/email-security-checker) again to confirm an A.

## Don't forget the domain itself
All of this sits on your domain, so none of it matters if the domain lapses. Check your renewal date with the free [domain expiry checker](/tools/domain-expiry-checker), or add the domain to [RenewalWatch](/) and we'll email you 30 and 7 days before it expires. The free plan includes up to 3 domains or SSL certificates.
'''),

dict(slug='ssl-certificate-validity-200-days', date='2027-01-01',
 title='SSL Certificates Now Last 200 Days, and 100 Days From March 2027: What to Do',
 h1='SSL Certificates Now Last 200 Days. Here Is What Changes Next',
 desc='Public SSL/TLS certificates dropped to 200 days in March 2026, fall to 100 days on March 15, 2027 and 47 days in 2029. What it means for small businesses.',
 summary='The 398 day certificate is gone. The schedule for 200, 100 and 47 day certificates, what it means if you renew by hand, and how to keep up.',
 body='''
If you renew an SSL certificate once a year and forget about it, that habit no longer works. Public certificates are getting shorter in steps, and the next step is close.

## The schedule
The CA/Browser Forum, the group of certificate authorities and browser makers that sets the rules, approved ballot SC-081 in 2025. It shortens the maximum life of a public TLS certificate:

- **Before March 15, 2026:** up to 398 days
- **From March 15, 2026:** up to 200 days
- **From March 15, 2027:** up to 100 days
- **From March 15, 2029:** up to 47 days

Some authorities issue a day or two shorter than the limit to stay safely inside it, so you may see 199 or 198 day certificates. Certificates issued before each date keep working until they expire.

## "But I paid for a year"
You can still buy a one year or multi year plan. What changes is that the certificate itself has to be reissued during the plan. A one year plan bought today means at least two certificates; after March 2027 it means four. Each reissue has to be installed on the server, firewall or appliance that uses it, and each one is a chance to miss a date.

## What this means in practice
- **Websites on a modern host** (Shopify, Squarespace, Wix, most WordPress hosts, Vercel, Netlify and similar) renew automatically. You probably don't need to do anything, but it is worth confirming.
- **Anything installed by hand** is the risk: an on-premises Exchange or web server, a firewall or VPN portal, a NAS, a remote desktop gateway, a printer or phone system admin page. These are exactly the ones that expire at 7am on a Monday.
- **Automation is the long term answer.** The ACME protocol (used by Let's Encrypt and now supported by most commercial authorities) can renew and install certificates automatically. If a device can't do ACME, put a reminder on it.

## What to do this month
1. Make a list of every public certificate you have. Don't forget the ones on firewalls, VPNs and appliances.
2. Check each one's real expiry date with our free [SSL certificate checker](/tools/ssl-certificate-checker).
3. Mark which renew automatically and which are done by hand.
4. For anything renewed by hand, set up a reminder well before expiry, and plan to check it twice as often after March 2027.

## Let something else watch the dates
[RenewalWatch](/) checks your certificates every day, reads the real expiry date straight from the server, and emails you 30 and 7 days before one expires. When you install a new certificate, it notices and updates the date on its own. The free plan covers 3 domains or certificates; Pro ($12/month) covers unlimited.
'''),

dict(slug='windows-server-2016-end-of-support', date='2027-01-01',
 title='Windows Server 2016 End of Support: January 12, 2027. What Small Businesses Should Do',
 h1='Windows Server 2016 End of Support: January 12, 2027',
 desc='Windows Server 2016 reaches end of extended support on January 12, 2027. What stops, your options (upgrade, migrate or pay for ESU) and a checklist.',
 summary='The last regular security update for Windows Server 2016 is January 2027. What that means, the three real options, and how to find every affected server.',
 body='''
Windows Server 2016 reaches the end of extended support on **January 12, 2027**. The January 2027 security update is the last one it gets under normal support. After that, there are no more security fixes, bug fixes or support unless you pay for Extended Security Updates.

Mainstream support already ended in January 2022, so this has been coming for a while. It applies to every edition: Standard, Datacenter, Essentials and the others. Hyper-V Server 2016, Windows Storage Server 2016 and WSUS for Server 2016 hit the same date, and several System Center 2016 products end the day before.

## What actually happens on the day
Nothing visible. The servers keep running. What changes is that every new vulnerability found after that date stays open, forever. For a server that is reachable from the internet, or that holds files and logins for the whole office, that risk grows every month. Cyber insurance forms and security audits also ask about unsupported systems, and "yes" is the wrong answer.

## Your three options
1. **Upgrade or replace.** Move to Windows Server 2025 (supported until November 2034) or 2022. If the hardware is from 2016 or 2017, replacing the server often makes more sense than upgrading it in place.
2. **Move the job somewhere else.** Many small business servers only do file sharing, printing or logins. Those can often move to Microsoft 365 (SharePoint, OneDrive and Entra ID) and the server can be retired.
3. **Buy Extended Security Updates.** Microsoft sells ESU for up to three years after end of support, through volume licensing or through Azure. It costs more each year and is meant as a bridge, not a plan.

## Checklist
[ ] List every server, physical and virtual, and the Windows version it runs
[ ] Note what each one does and which applications depend on it
[ ] Check whether those applications support Windows Server 2022 or 2025
[ ] Check the hardware warranty and age; replace rather than upgrade if it's near the end
[ ] Decide per server: upgrade, migrate, retire or ESU
[ ] Budget for the Server licence and any client access licences you need
[ ] Set a date, and put a reminder on any server you are keeping on ESU

## Track end of support dates with everything else
The hard part is not knowing the date; it's remembering which machines it applies to. In [RenewalWatch](/) every device and server has an OS end of support date next to its warranty, so the reminder arrives 30 and 7 days before, in the same email as your other renewals, and the health check flags anything within a year of the date. Laptops and desktops are free for up to 25 items; servers and software are part of Pro ($12/month).

For the rest of the year, see our list of [Microsoft end of support dates in 2027](/blog/microsoft-end-of-support-dates-2027).
'''),

dict(slug='microsoft-end-of-support-dates-2027', date='2027-01-01',
 title='Microsoft End of Support Dates in 2027: The List for Small IT Teams',
 h1='Microsoft End of Support Dates in 2027',
 desc='Every Microsoft end of support date small businesses should know for 2027: Windows Server 2016, Windows 10 ESU, SQL Server 2017, Visual Studio 2017 and more.',
 summary='The Microsoft products that lose support in 2027, grouped by date, with a note on what each one means for a small business.',
 body='''
Here are the Microsoft end of support dates in 2027 that matter most to small and mid sized businesses. After each date, the product stops getting security updates unless you are paying for Extended Security Updates (ESU).

Dates come from Microsoft's lifecycle pages. Always confirm the exact edition you run on Microsoft's site before making a decision.

## January 11, 2027
- **System Center 2016** (Data Protection Manager, Operations Manager, Orchestrator, Service Manager, Virtual Machine Manager)
- BizTalk Server 2016, Dynamics NAV 2017, Team Foundation Server 2017

## January 12, 2027
- **Windows Server 2016**, all editions. This is the big one. See our [Windows Server 2016 end of support guide](/blog/windows-server-2016-end-of-support).
- Hyper-V Server 2016, Windows Storage Server 2016, WSUS for Windows Server 2016, Windows Defender for Windows Server 2016

## April 13, 2027
- **Visual Studio 2017**

## July 12, 2027
- **SQL Server 2014 ESU Year 3 ends.** This is the final year of paid updates for SQL Server 2014. After this there is nothing left.

## October 12, 2027
- **SQL Server 2017** reaches end of extended support. Check line of business applications, accounting and ERP systems, which often run on SQL Server quietly in the background.
- **Windows 10 ESU.** Windows 10 itself ended support in October 2025. Microsoft extended the consumer ESU programme to October 12, 2027. For businesses, commercial ESU Year 2 also runs to October 12, 2027, with a more expensive Year 3 available after that. Commercial ESU pricing started at $61 USD per device for Year 1 and doubles each year.

## What to do with this list
1. Check your inventory for anything on the list. It's easy to forget a SQL Server instance that came bundled with an application.
2. For each one, decide: upgrade, replace, retire, or pay for ESU as a short bridge.
3. Put each date somewhere that will remind you in advance, not just in a spreadsheet you might not open.

## Let the reminders come to you
In [RenewalWatch](/) you can record an OS end of support date on any device or server. You'll get an email 30 and 7 days before it, alongside your warranty, licence, domain and SSL renewals, and you can subscribe to the same dates in Outlook or Google Calendar. [Start free](/app?signup=1).
'''),

dict(slug='what-happens-when-a-domain-expires', date='2027-01-01',
 title='What Happens When a Domain Expires? Grace Periods for .ca and .com Explained',
 h1='What Happens When a Domain Name Expires?',
 desc='What happens day by day when a .ca or .com domain expires: auto-renew grace, redemption fees, and when someone else can register it. How to get it back.',
 summary='The day by day timeline after a domain expires, how .ca differs from .com, what redemption costs, and how to make sure it never happens.',
 body='''
An expired domain is one of the fastest ways to take a business offline. Your website goes down, and so does every email address on that domain. The good news is that you usually have some time to get it back. The bad news is that it gets more expensive the longer you wait.

> **Check your date now.** Our free [domain expiry checker](/tools/domain-expiry-checker) shows the exact expiry date, the registrar and the days left for any domain.

## The timeline for .ca domains
The .ca registry, CIRA, automatically renews .ca domains on the expiry date and bills the registrar. What happens next depends on your registrar:

1. **Auto-renew grace period, up to 45 days.** The exact length is set by your registrar, and it can be much shorter. During this time your website and email may stop working, but you can usually renew at the normal price.
2. **Redemption grace period, about 30 days.** The domain no longer works at all. You can still get it back through your registrar, but most charge a redemption fee on top of the renewal, often well over $100.
3. **To Be Released (TBR).** If nobody redeems it, the domain goes onto CIRA's To Be Released list and is released to the public in a weekly session on Wednesdays. At that point anyone can register it, including domain investors who watch the list.

## The timeline for .com and most other domains
The details vary by registrar and extension, but a typical pattern is:

1. **Renewal grace period, often around 30 days.** The registrar usually points the domain at a parking page, so your site and email stop. You can renew at the normal price.
2. **Redemption period, about 30 days.** Recovery is still possible, with a redemption fee.
3. **Pending delete, about 5 days.** It can't be recovered any more. After this it's released for anyone to register.

## Why domains expire by accident
It's rarely because someone decided not to pay. The usual causes are:

- The renewal notices go to an ex-employee or a web designer who is long gone.
- Auto-renew was on, but the credit card on file expired.
- The domain was registered years ago at a registrar nobody remembers logging into.
- There are several domains (a .ca, a .com and some old brand names), and one gets missed.

## How to make sure it never happens
1. **Know where every domain is registered** and who has the login.
2. **Update the contact email** to a shared mailbox, like it@ or admin@, not a person.
3. **Turn on auto-renew** and check the card on file. Renew for several years at a time if your registrar allows it.
4. **Lock the domain** at your registrar so it can't be transferred without you.
5. **Get your own reminder** that doesn't depend on the registrar's emails reaching the right person.

## A reminder that doesn't rely on the registrar
[RenewalWatch](/) looks up each domain's real expiry date every day and emails you 30 and 7 days before it expires, even if the registrar's notices go somewhere else. If you renew early, it picks up the new date on its own. Free for up to 3 domains or certificates.
'''),

dict(slug='microsoft-365-licence-audit', date='2027-01-01',
 title='How to Audit Microsoft 365 Licences Before Your Renewal (and Stop Paying for Empty Seats)',
 h1='How to Audit Your Microsoft 365 Licences Before Renewal',
 desc='A step by step Microsoft 365 licence audit for small businesses: find unused seats, departed staff and the wrong plans before your renewal, after the July 2026 price increase.',
 summary='Most small businesses pay for a few licences nobody uses. How to find them in the admin centre, what to check, and when to do it.',
 body='''
Microsoft raised the list price of most commercial Microsoft 365 plans on July 1, 2026. In US dollars, Business Basic went from $6 to $7 per user per month and Business Standard from $12.50 to $14, while Business Premium stayed at $22. Existing subscribers kept their old rate until their next renewal, so many businesses will see the new price for the first time when their annual term comes up this year. Local prices vary by country and currency.

That makes this year a good one to stop paying for licences nobody uses. In most small businesses, a few are hiding somewhere.

## When to do it
About 30 to 60 days before your renewal date. Annual commitments generally can't be reduced mid term, so the renewal is when it counts. If you don't know your renewal date, it's in the Microsoft 365 admin centre under Billing, then Your products.

## Step 1: compare paid seats to people
In the admin centre, go to Billing, then Licenses. For each product you'll see how many licences you have and how many are assigned. Any unassigned licences are money you are spending for nothing.

## Step 2: find licences on people who have left
Go to Users, then Active users, and sort by licence. Look for former employees, shared mailboxes with a full licence, and test accounts. A shared mailbox under 50 GB does not need a licence at all. Convert departed users' mailboxes to shared mailboxes before removing their licence if you need to keep their email.

## Step 3: check who actually uses what
Under Reports, then Usage, look at activity for the last 90 days. Someone who has never opened the desktop Office apps might not need Business Standard; Business Basic could be enough. Someone who only needs email might not need either.

## Step 4: check the plan mix
- Do you have a mix of plans that could be simplified?
- Are you paying for add-ons (extra storage, Teams Phone, Copilot) that were trialled and forgotten?
- Would Business Premium replace separate security products you're already paying for?

## Step 5: write it down
Record the renewal date, the number of seats, the price per seat, and who owns the decision. Then set a reminder for next year's audit, so this isn't a scramble again.

## Track the renewal and the seat count in one place
In [RenewalWatch](/) you can record each subscription with its renewal date, seat count and cost, and get an email 30 and 7 days before it renews. Software tracking is part of Pro ($12/month); see our guide on [tracking software licence renewals](/blog/how-to-track-software-license-renewals).
'''),

dict(slug='annual-it-checklist-small-business', date='2027-01-01',
 title='The 2027 Annual IT Checklist for Small Businesses',
 h1='The Annual IT Checklist for Small Businesses (2027)',
 desc='A once a year IT checklist for small businesses: renewals, backups, security, accounts, hardware and end of support dates. Printable and free.',
 summary='Thirty things to check once a year, grouped so you can split them across a few afternoons. Renewals, backups, accounts, security and hardware.',
 body='''
Most IT problems in small businesses aren't dramatic. They're a warranty that ran out last spring, a backup that stopped working in August, or an ex-employee who still has a login. An hour or two once a year catches most of them.

Print this, or copy it into whatever you use, and work through it in January.

## Renewals and contracts
[ ] List every domain and check its expiry date with the [domain expiry checker](/tools/domain-expiry-checker)
[ ] Check every public SSL certificate with the [SSL certificate checker](/tools/ssl-certificate-checker). They now last 200 days, and from March 15, 2027, 100 days
[ ] List every software subscription with its renewal date, seat count and cost
[ ] Check contracts for auto-renew and cancellation notice periods (internet, phones, copiers, managed services)
[ ] Confirm the cyber insurance renewal date and what the insurer will ask about

## Backups
[ ] Confirm backups are running for servers, Microsoft 365 or Google Workspace, and key laptops
[ ] Do a real test restore of at least one file and one full system
[ ] Check at least one copy is offsite or offline, out of reach of ransomware

## Accounts and access
[ ] Remove or disable accounts for anyone who has left
[ ] Check multi-factor authentication is on for every user, especially admins
[ ] Review who has admin rights, and remove any that aren't needed
[ ] Change shared passwords that former staff knew (Wi-Fi, alarm system, shared accounts)
[ ] Check the contact email on domains, Microsoft and vendor accounts goes to a shared mailbox

## Security
[ ] Run the [email security checker](/tools/email-security-checker) and fix SPF, DKIM and DMARC
[ ] Check firewall firmware is current and the support subscription is active
[ ] Confirm antivirus or endpoint protection is installed and reporting on every device
[ ] Check Windows and Mac updates are installing automatically
[ ] Run a short phishing awareness refresher for staff

## Hardware and software
[ ] Update the asset list: every laptop, desktop, server, printer and network device
[ ] Check warranty end dates and plan replacements for anything out of warranty and over 4 to 5 years old
[ ] Check for end of support software. In 2027 that includes [Windows Server 2016 and SQL Server 2017](/blog/microsoft-end-of-support-dates-2027)
[ ] Check that Windows 10 machines are upgraded or covered by ESU
[ ] Collect and wipe old equipment, and record what was disposed of

## Documentation
[ ] Update the network diagram and the list of important logins (kept in a password manager)
[ ] Write down who to call for internet, phones, printers and software support
[ ] Put next year's checklist date in the calendar

## Make most of this automatic
A lot of this list is dates. [RenewalWatch](/) keeps your domains, certificates, warranties, licences, contracts and end of support dates in one place, emails you before each one, and checks domain and SSL dates automatically every day. Free for small teams. You can also start from our [free IT asset spreadsheet template](/blog/it-asset-inventory-spreadsheet-template).
'''),
]
