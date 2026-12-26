# Comparison pages: /compare, /compare/renewalwatch-vs-snipe-it, /compare/renewalwatch-vs-spreadsheets
from rwsite import page, md, esc, CTA, SITE

FREE = "Free for up to 25 items, including 3 domains or SSL certificates. Pro is $12/month."
TABLE_CSS = '''<style>
.cmp{width:100%;border-collapse:collapse;margin:18px 0 8px;font-size:15px;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.cmp th,.cmp td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;line-height:1.5}
.cmp thead th{background:var(--gray-soft);font-weight:700}
.cmp td:first-child{font-weight:600;width:34%}
.cmp tr:last-child td{border-bottom:0}
.table-wrap{overflow-x:auto}
@media (max-width:640px){.cmp{font-size:13px;table-layout:fixed;min-width:0 !important}.cmp th,.cmp td{padding:8px 6px;word-wrap:break-word}.cmp td:first-child{width:28%}.cmp thead th{font-size:11px}}
.faq details{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:8px 0}
.faq summary{font-weight:600;cursor:pointer}.faq p{margin:8px 0 0;line-height:1.6}
</style>'''

def table(headers, rows):
    h = ''.join(f'<th>{esc(x)}</th>' for x in headers)
    b = ''.join('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="table-wrap"><table class="cmp"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def faq_html(faq):
    return '<h2 style="margin-top:1.8em">Questions</h2><div class="faq">' + ''.join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq) + '</div>'

def compare_page(slug, title, h1, desc, intro, tbl, body_md, faq, updated='2026-12-21'):
    url = f'{SITE}/compare/{slug}'
    body = f'''<main class="page">
  <div class="breadcrumb"><a href="/compare">Compare</a></div>
  <article class="article">
    <h1>{esc(h1)}</h1>
    <p class="meta">Updated December 21, 2026</p>
    <p class="lead">{esc(intro)}</p>
    {tbl}
    {md(body_md)}
  </article>
  {faq_html(faq)}
  {CTA.format(h="Try RenewalWatch free", p="Add your first item in a minute. " + FREE)}
</main>'''
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
           "datePublished": updated, "dateModified": updated, "mainEntityOfPage": url,
           "image": f"{SITE}/assets/og-image.png?v=2",
           "author": {"@type": "Organization", "name": "RenewalWatch", "url": SITE},
           "publisher": {"@type": "Organization", "name": "RenewalWatch", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/icon-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    page(f'/compare/{slug}', title, desc, body, extra_head=TABLE_CSS, og_type='article', jsonld=ld)

# ---------- vs Snipe-IT ----------
compare_page('renewalwatch-vs-snipe-it',
  'RenewalWatch vs Snipe-IT: Which IT Asset Tracker Fits a Small Business? | RenewalWatch',
  'RenewalWatch vs Snipe-IT',
  'An honest comparison of RenewalWatch and Snipe-IT for small business IT: hosting, setup, price, renewal reminders, domain and SSL checks, and when to choose each.',
  'Snipe-IT is a powerful, open-source asset management system built around checking equipment in and out. RenewalWatch is a hosted tracker built around one job: making sure nothing expires without warning. Here is how they compare, and when each one is the better fit.',
  table(['', 'RenewalWatch', 'Snipe-IT'], [
    ['Where it runs', 'Hosted for you. Nothing to install.', 'Self-host on your own server for free, or pay for hosting.'],
    ['Price', 'Free for 25 items. Pro: $12 CAD/month or $120 CAD/year.', 'Self-hosted: free. Hosted: from $39.99 USD/month or $399.99 USD/year.'],
    ['Setup time', 'Sign up and add an item in about a minute.', 'Self-hosting needs a server, a database and ongoing updates. Hosted plans skip that.'],
    ['Renewal and expiry reminders', 'Built around them: email 30 and 7 days before, or your own schedule on Pro.', 'Expiring warranty and licence alerts are included.'],
    ['Automatic domain and SSL checks', 'Yes. Looks up the real expiry date every day.', 'Not built in.'],
    ['Contracts, ISP circuits, compliance dates', 'Dedicated categories on Pro.', 'Mainly focused on assets, licences, accessories and consumables.'],
    ['Check-in / check-out workflows', 'Simple assignment with a history of who had each item.', 'Full check-in and check-out, with acceptance and audits. A core strength.'],
    ['Active Directory / LDAP sync and API', 'Not available.', 'Yes.'],
    ['Teams and Slack alerts', 'Yes, on Pro.', 'Yes.'],
    ['Calendar feed of renewal dates', 'Yes, for Outlook, Google and iPhone, on Pro.', 'Not a core feature.'],
    ['Best for', 'Small businesses and one-person IT departments that mainly need renewal reminders.', 'IT teams managing hundreds or thousands of assets with check-out workflows.'],
  ]) + f'<p class="small muted">Snipe-IT prices from <a href="https://snipeitapp.com/pricing" rel="nofollow">snipeitapp.com/pricing</a> as of December 2026, in US dollars. Check their site for current details.</p>',
  '''
## Choose Snipe-IT if
- You manage hundreds or thousands of devices and need full check-in and check-out with user acceptance
- You want to sync users from Active Directory or LDAP, or connect other systems through an API
- You have someone comfortable running and updating a web server, or the budget for hosted plans
- You want open-source software you can modify

## Choose RenewalWatch if
- You are a small business, or the one person who handles IT, and you mostly need to know what is expiring
- You want domains and SSL certificates checked automatically, not typed in by hand
- You track more than hardware: software subscriptions, support contracts, internet circuits, insurance and compliance dates
- You do not want to run a server, and $12 a month (or the free plan) fits the budget better than hosted Snipe-IT

## Can you use both?
Yes. Some teams keep Snipe-IT for the hardware check-out process and use RenewalWatch for renewals that Snipe-IT doesn't cover, like domains, certificates and contracts. The free plan is enough to try that.
''',
  [("Is Snipe-IT free?", "The self-hosted version of Snipe-IT is free and open source, but you need your own server and someone to maintain it. Hosted Snipe-IT starts at $39.99 USD per month."),
   ("Does RenewalWatch replace Snipe-IT?", "For a small business that mainly needs renewal reminders, often yes. For large fleets that rely on check-out workflows, LDAP sync or an API, Snipe-IT is the stronger choice."),
   ("Can I import my Snipe-IT data into RenewalWatch?", "Yes, on Pro. Export your assets from Snipe-IT as CSV, match the column names to RenewalWatch's import template, and import them from Settings."),
   ("Does RenewalWatch have a free plan?", "Yes. The free plan covers up to 25 items, including 3 domains or SSL certificates with automatic daily checks.")])

# ---------- vs spreadsheets ----------
compare_page('renewalwatch-vs-spreadsheets',
  'RenewalWatch vs Spreadsheets for Tracking IT Assets and Renewals | RenewalWatch',
  'RenewalWatch vs a Spreadsheet',
  'Should you track IT assets and renewals in Excel or Google Sheets, or use a tool? The real differences: reminders, automatic domain and SSL checks, history and team access.',
  'Most small businesses start with a spreadsheet, and that is a reasonable place to start. The trouble is that a spreadsheet only helps when someone opens it. Here is what changes when you move to a tracker that reminds you.',
  table(['', 'RenewalWatch', 'Excel or Google Sheets'], [
    ['Cost', 'Free for 25 items. Pro: $12 CAD/month.', 'Free, or included with Microsoft 365 or Google Workspace.'],
    ['Reminders before something expires', 'Automatic emails 30 and 7 days before, plus Teams or Slack on Pro.', 'Only if someone opens the file, or you build your own alerts.'],
    ['Domain and SSL expiry dates', 'Looked up and rechecked every day.', 'Typed in by hand and easy to get wrong.'],
    ['Who has which device', 'Assignment with a history of past owners, and a people view on Pro.', 'Whatever was last typed in the cell.'],
    ['Attachments (invoices, warranties, contracts)', 'Stored with the item on Pro.', 'Usually saved somewhere else and linked, if at all.'],
    ['Calendar of renewals', 'A feed that updates by itself in Outlook, Google or iPhone, on Pro.', 'Manual calendar entries.'],
    ['Flexibility', 'Set categories and fields designed for IT.', 'Completely flexible: any column you like.'],
    ['Getting your data out', 'CSV export any time.', 'It is already a file.'],
  ]),
  '''
## When a spreadsheet is enough
If you have a handful of laptops, one domain and two software subscriptions, and you really do review the sheet every month, a spreadsheet works. Our [free IT asset and renewal spreadsheet template](/blog/it-asset-inventory-spreadsheet-template) has days-left and status columns that update by themselves, so it is a good place to start.

## When it stops working
Spreadsheets fail quietly. The usual signs:
- A renewal was missed because nobody opened the file that month
- Two or three copies exist, and nobody knows which one is current
- The person who built it left, and the dates stopped being updated
- Domains and certificates were typed in once and never checked again

## Moving from a spreadsheet to RenewalWatch
The free plan takes 25 items, so you can try it next to your spreadsheet without committing. On Pro you can import your existing sheet: save it as CSV and use Import CSV in Settings. Our template's columns import directly.
''',
  [("Can I import my Excel spreadsheet into RenewalWatch?", "Yes, on Pro. Save the sheet as CSV and use Import CSV in Settings. RenewalWatch's free spreadsheet template imports without changes."),
   ("Is Google Sheets good enough for IT asset tracking?", "For a few items reviewed every month, yes. The main gap is reminders: a spreadsheet can't warn you about an expiry date unless someone opens it or builds custom alerts."),
   ("Is RenewalWatch free?", "Yes for up to 25 items, including 3 domains or SSL certificates. Pro is $12 CAD per month or $120 CAD per year for unlimited items and extra features.")])

# ---------- index ----------
page('/compare', 'Compare RenewalWatch: Snipe-IT, Spreadsheets and More | RenewalWatch',
  'How RenewalWatch compares with Snipe-IT and with tracking IT assets and renewals in a spreadsheet.',
  '''<main class="page">
  <h1>Compare RenewalWatch</h1>
  <p class="lead">Honest comparisons to help you pick the right way to track IT assets and renewals.</p>
  <div class="post-list">
    <a class="post-card" href="/compare/renewalwatch-vs-snipe-it"><h2>RenewalWatch vs Snipe-IT</h2><p>Hosted renewal tracker vs open-source asset management: price, setup, features and who each one suits.</p></a>
    <a class="post-card" href="/compare/renewalwatch-vs-spreadsheets"><h2>RenewalWatch vs a spreadsheet</h2><p>When Excel or Google Sheets is enough, and the signs it has stopped working.</p></a>
  </div>
''' + CTA.format(h="Try RenewalWatch free", p=FREE) + '</main>')
print('compare done')
