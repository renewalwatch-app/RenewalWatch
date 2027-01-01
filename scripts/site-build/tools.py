import rwsite as s
from rwsite import page, md, esc, CTA, SITE

TOOL_JS = '''<script>
(function(){
  var TYPE = '%(type)s';
  var f = document.getElementById('check-form'), box = document.getElementById('result'), btn = f.querySelector('button');
  var q = new URLSearchParams(location.search).get('host');
  if (q) { f.host.value = q; setTimeout(function(){ f.requestSubmit ? f.requestSubmit() : f.dispatchEvent(new Event('submit')); }, 0); }
  function show(cls, html){ box.className = 'result show ' + cls; box.innerHTML = html; }
  function fmt(d){ var p = d.split('-'); return new Date(+p[0], +p[1]-1, +p[2]).toLocaleDateString('en-CA', { year:'numeric', month:'long', day:'numeric' }); }
  function e(t){ var d = document.createElement('div'); d.textContent = t; return d.innerHTML; }
  f.addEventListener('submit', function(ev){
    ev.preventDefault();
    var host = f.host.value.trim(); if (!host) return;
    btn.disabled = true; btn.textContent = 'Checking...';
    show('', '<p class="muted">Looking that up...</p>');
    fetch('/api/public-check?type=' + TYPE + '&host=' + encodeURIComponent(host))
      .then(function(r){ return r.json().then(function(j){ return { ok: r.ok, j: j }; }); })
      .then(function(res){
        var j = res.j;
        if (!res.ok) { if (window.rwBeacon) window.rwBeacon('tool', TYPE + ':err'); show('err', '<strong>Could not check that.</strong><p>' + e(j.error || 'Please try again.') + '</p>'); return; }
        var d = j.daysLeft, cls = d < 0 ? 'bad' : d <= 30 ? 'warn' : 'ok';
        var head = d < 0 ? 'Expired ' + Math.abs(d) + ' day' + (Math.abs(d) === 1 ? '' : 's') + ' ago' : d === 0 ? 'Expires today' : d + ' day' + (d === 1 ? '' : 's') + ' left';
        var html = '<div class="muted small">' + e(j.host) + '</div><div class="big">' + head + '</div>' +
          '<p style="margin:4px 0 0">%(label)s <strong>' + fmt(j.date) + '</strong>' + (j.issuer ? ' &middot; Issued by ' + e(j.issuer) : '') + '</p>' +
          '<p style="margin:14px 0 0"><a class="btn primary" href="/app?signup=1">Get alerts before it expires</a></p>' +
          '<p class="small muted" style="margin:8px 0 0">Free account: RenewalWatch rechecks up to 3 domains or certificates every day and emails you 30 and 7 days before. Pro covers unlimited.</p>';
        show(cls, html);
        if (window.rwTrack) window.rwTrack('tool_check', { tool: TYPE, result: cls });
        if (window.rwBeacon) window.rwBeacon('tool', TYPE + ':' + cls);
        history.replaceState(null, '', location.pathname + '?host=' + encodeURIComponent(j.host));
      })
      .catch(function(){ show('err', '<strong>Network error.</strong><p>Please try again in a moment.</p>'); })
      .finally(function(){ btn.disabled = false; btn.textContent = 'Check'; });
  });
})();
</script>'''

def tool_page(slug, type_, h1, title, desc, placeholder, label, intro, body_md, faq):
    faq_html = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    body = f'''<main class="page">
  <div class="breadcrumb"><a href="/tools">Free tools</a> / {esc(h1)}</div>
  <h1>{esc(h1)}</h1>
  <p class="lead">{esc(intro)}</p>
  <div class="tool-box">
    <form id="check-form" class="tool-row" autocomplete="off">
      <input name="host" type="text" inputmode="url" placeholder="{esc(placeholder)}" aria-label="Domain name" required maxlength="253" autocapitalize="off" spellcheck="false">
      <button class="btn primary" type="submit">Check</button>
    </form>
    <div id="result" class="result" aria-live="polite"></div>
  </div>
  <article class="article">{md(body_md)}</article>
  <h2 style="margin-top:1.8em">Questions</h2>
  <div class="faq">{faq_html}</div>
  {CTA.format(h="Stop checking by hand", p="Add your domains and certificates to RenewalWatch. It checks them every day and emails you before anything expires. 3 are free on every account; Pro covers unlimited.")}
</main>'''
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "url": f"{SITE}/tools/{slug}",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
           "description": desc},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    extra = '<style>.faq details{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:8px 0}.faq summary{font-weight:600;cursor:pointer}.faq p{margin:8px 0 0;line-height:1.6}</style>'
    return page(f'/tools/{slug}', title, desc, body + TOOL_JS % {"type": type_, "label": label}, extra_head=extra, jsonld=ld)

tool_page('ssl-certificate-checker', 'ssl', 'SSL Certificate Expiry Checker',
  'Free SSL Certificate Expiry Checker | RenewalWatch',
  'Check when any website\'s SSL/TLS certificate expires. Enter a domain to see the expiry date, days left and issuer. Free, no sign-up.',
  'example.com', 'Certificate expires',
  'Enter a website to see exactly when its SSL certificate expires, how many days are left and who issued it.',
  '''
## What this checks
We connect to the site on port 443, read the certificate it presents and report the expiry date (the "not after" date) and the issuing authority. It is the same certificate a visitor's browser sees.

## Why it matters more every year
Certificate lifetimes are shrinking. Under rules adopted by the CA/Browser Forum, the maximum lifetime for public certificates dropped to 200 days in March 2026, and is scheduled to fall to 100 days in March 2027 and 47 days in March 2029. Certificates that used to be renewed once a year now need attention several times a year.

If a renewal is missed, visitors get a full-page browser warning, online forms and payments stop working, and email or VPN services that use the same certificate can fail too. See [what happens when an SSL certificate expires](/blog/what-happens-when-ssl-certificate-expires).

## Tips
- Check the exact name people use, for example www.example.com as well as example.com, since they can have different certificates.
- Auto-renewal (Let's Encrypt, cPanel, Cloudflare) usually works, until a DNS change or a firewall rule quietly breaks it. A second, independent check costs nothing.
- Internal certificates on firewalls, printers, NAS boxes and remote desktop gateways are just as likely to expire. Track those too.
''',
  [("Is this free?", "Yes. You can check as many sites as you like, within a small per-minute limit to prevent abuse."),
   ("Do you store the sites I check?", "No. Results are cached for a short time so repeat checks are fast, and nothing is tied to you."),
   ("Can it check internal or private servers?", "No. It can only reach public websites on port 443. For internal certificates, add them to RenewalWatch with their expiry date and you will get reminders."),
   ("Can I get alerts instead of checking manually?", "Yes. Create a free RenewalWatch account and add the site as an SSL certificate item with automatic checking turned on. It is checked every day and you are emailed 30 and 7 days before it expires. Free accounts can monitor 3 domains or certificates; Pro ($12/month) covers unlimited.")])

tool_page('domain-expiry-checker', 'domain', 'Domain Expiry Checker',
  'Free Domain Expiry Checker (.ca, .com and more) | RenewalWatch',
  'Find out when a domain name expires. Works for .ca, .com, .net, .org and most other extensions using official registry RDAP data. Free, no sign-up.',
  'example.ca', 'Registration expires',
  'Enter a domain to see when its registration expires and how many days are left. Works for .ca, .com and most other extensions.',
  '''
## Where the date comes from
We ask the official registry for the domain using RDAP, the modern replacement for WHOIS. For .ca that is CIRA, for .com and .net it is Verisign, and so on. That is the authoritative expiry date, not an estimate.

## Why domains lapse
Most expired domains are not abandoned on purpose. The usual causes are a credit card on file that expired, renewal emails going to a former employee or an old address, or a domain registered years ago by an outside web designer under their own account.

When a domain expires, the website and email that depend on it stop working, often within days. After a grace period the domain can be released and registered by someone else, sometimes a squatter who will ask you to buy it back.

## Tips
- Turn on auto-renew at your registrar and make sure the card on file is current.
- Make sure the registrant and admin contact email is a shared mailbox you will still read in five years, such as it@ or admin@ at your company.
- Know which registrar account each domain lives in. Many businesses find they have domains scattered across three or four accounts.
''',
  [("Does it work for .ca domains?", "Yes. .ca domains are looked up directly with CIRA's registry data."),
   ("Why can't some domains be checked?", "A few country-code extensions do not publish RDAP data yet. In that case, check with your registrar and add the date to RenewalWatch manually."),
   ("Is the registrar shown?", "No. Registries often show the accredited wholesale registrar rather than the company you actually pay, which is confusing, so we only show the expiry date."),
   ("Can I get alerts instead of checking manually?", "Yes. Create a free RenewalWatch account and add the domain with automatic checking turned on. It is rechecked every day and you are emailed 30 and 7 days before it expires. Free accounts can monitor 3 domains or certificates; Pro ($12/month) covers unlimited.")])


EMAIL_JS = """<script>
(function(){
  var f = document.getElementById('check-form'), box = document.getElementById('result'), btn = f.querySelector('button');
  function e(t){ var d = document.createElement('div'); d.textContent = t == null ? '' : String(t); return d.innerHTML; }
  var ICON = { ok: '✅', warn: '⚠️', bad: '❌' }, WORD = { ok: 'Good', warn: 'Needs attention', bad: 'Problem' };
  function section(title, part, extra){
    return '<div class="ec-part ec-' + part.status + '"><div class="ec-head"><span>' + ICON[part.status] + '</span><strong>' + title + '</strong><span class="ec-word">' + WORD[part.status] + '</span></div>' +
      (part.record ? '<code class="ec-rec">' + e(part.record) + '</code>' : '') +
      '<ul>' + part.notes.map(function(n){ return '<li>' + e(n) + '</li>'; }).join('') + '</ul>' + (extra || '') + '</div>';
  }
  function run(domain){
    btn.disabled = true; btn.textContent = 'Checking...';
    box.className = 'result show'; box.innerHTML = '<p class="muted">Looking up DNS records...</p>';
    fetch('/api/public-check?type=email&domain=' + encodeURIComponent(domain))
      .then(function(r){ return r.json().then(function(j){ return { ok: r.ok, j: j }; }); })
      .then(function(res){
        var j = res.j;
        if (!res.ok) { box.className = 'result show err'; box.innerHTML = '<strong>Could not check that.</strong><p>' + e(j.error || 'Please try again.') + '</p>'; if (window.rwBeacon) window.rwBeacon('tool', 'email:err'); return; }
        var cls = { A: 'ok', B: 'ok', C: 'warn', D: 'bad', F: 'bad' }[j.grade];
        box.className = 'result show ' + cls;
        box.innerHTML = '<div class="ec-top"><div class="ec-grade">' + j.grade + '</div><div><div class="muted small">' + e(j.domain) + (j.mx.provider ? ' · ' + e(j.mx.provider) : '') + '</div>' +
          '<div class="big" style="font-size:1.3rem">' + ({ A: 'Well protected', B: 'Mostly protected', C: 'Partly protected', D: 'Poorly protected', F: 'Not protected' }[j.grade]) + '</div></div></div>' +
          section('SPF', j.spf, j.spf.lookups != null ? '<p class="small muted">DNS lookups used: ' + j.spf.lookups + ' of 10</p>' : '') +
          section('DMARC', j.dmarc) + section('DKIM', j.dkim) + section('Mail servers (MX)', j.mx) +
          '<p style="margin:16px 0 0"><a class="btn primary" href="/app?signup=1">Track your domains and certificates free</a></p>' +
          '<p class="small muted" style="margin:8px 0 0">RenewalWatch emails you before domains, SSL certificates, licences and warranties expire. Free for up to 25 items.</p>';
        if (window.rwTrack) window.rwTrack('tool_check', { tool: 'email', result: j.grade });
        if (window.rwBeacon) window.rwBeacon('tool', 'email:' + cls);
        history.replaceState(null, '', location.pathname + '?domain=' + encodeURIComponent(j.domain));
      })
      .catch(function(){ box.className = 'result show err'; box.innerHTML = '<strong>Network error.</strong><p>Please try again in a moment.</p>'; })
      .finally(function(){ btn.disabled = false; btn.textContent = 'Check'; });
  }
  f.addEventListener('submit', function(ev){ ev.preventDefault(); var d = f.host.value.trim(); if (d) run(d); });
  var q = new URLSearchParams(location.search).get('domain'); if (q) { f.host.value = q; run(q); }
})();
</script>"""

EC_CSS = '<style>.faq details{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:8px 0}.faq summary{font-weight:600;cursor:pointer}.faq p{margin:8px 0 0;line-height:1.6}' \
  '.ec-top{display:flex;gap:14px;align-items:center;margin-bottom:8px}.ec-grade{width:56px;height:56px;border-radius:14px;background:#0f172a;color:#fff;font-size:30px;font-weight:800;display:grid;place-items:center;flex:none}' \
  '.ec-part{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin-top:10px}.ec-head{display:flex;gap:8px;align-items:center}.ec-word{margin-left:auto;font-size:13px;color:var(--muted)}' \
  '.ec-part ul{margin:8px 0 0;padding-left:20px}.ec-part li{margin:4px 0;line-height:1.5;font-size:15px}.ec-rec{display:block;margin-top:8px;padding:8px 10px;background:#f1f5f9;border-radius:6px;font-size:12px;word-break:break-all;white-space:pre-wrap}</style>'

def email_page():
    faq = [("Is this free?", "Yes. Check as many domains as you like, within a small per-minute limit to prevent abuse. No sign-up needed."),
           ("Do you store the domains I check?", "No. The lookup reads public DNS records and nothing about the domain or you is saved."),
           ("Why does it say no DKIM key was found when I have DKIM?", "DKIM keys live under a selector name that each email provider chooses. We check the most common ones, including Google Workspace (google) and Microsoft 365 (selector1 and selector2). If yours uses a custom selector, confirm DKIM signing is turned on in your email provider's admin settings."),
           ("What is a good DMARC policy?", "Start with p=none and a rua= address so you receive reports. Once the reports show only your real mail services passing, move to p=quarantine, then p=reject."),
           ("Which email providers does it work with?", "Any. It reads the DNS records for the domain, so it works for Microsoft 365, Google Workspace, Zoho, GoDaddy, Namecheap and self-hosted mail.")]
    body_md = """
## What this checks
**SPF** lists the servers allowed to send email for your domain. We check that there is exactly one SPF record, how it ends (-all, ~all or the unsafe +all) and whether it stays under the 10 DNS lookup limit.

**DMARC** tells receiving servers what to do with email that fails SPF and DKIM: nothing, send it to spam, or reject it. We show your policy and whether you get reports.

**DKIM** adds a digital signature to each email. We look for DKIM keys under the selectors used by Google Workspace, Microsoft 365 and other common providers.

**MX records** show who handles incoming mail for the domain.

## Why it matters
Without SPF, DKIM and DMARC, anyone can send email that looks like it came from your domain, which is how most invoice and gift card scams start. Major mailbox providers now expect all three, especially from anyone sending a lot of email, so missing records also push your own mail into spam.

## Typical fixes
- **No SPF:** add one TXT record for your email provider, for example `v=spf1 include:spf.protection.outlook.com -all` for Microsoft 365 or `v=spf1 include:_spf.google.com ~all` for Google Workspace.
- **Too many SPF lookups:** remove include: entries for services you no longer use.
- **No DMARC:** add a TXT record at _dmarc with `v=DMARC1; p=none; rua=mailto:you@yourdomain.com`, then tighten the policy over a few weeks.
- **No DKIM:** turn on DKIM signing in your email provider's admin centre and publish the records it gives you.

Records take anywhere from a few minutes to a few hours to update after you change them at your DNS host.
"""
    body = f"""<main class="page">
  <div class="breadcrumb"><a href="/tools">Free tools</a> / Email Security Checker</div>
  <h1>Email Security Checker: SPF, DKIM and DMARC</h1>
  <p class="lead">Enter a domain to see whether its SPF, DKIM and DMARC records protect it from spoofing, with a grade and plain-English fixes.</p>
  <div class="tool-box">
    <form id="check-form" class="tool-row" autocomplete="off">
      <input name="host" type="text" inputmode="url" placeholder="yourcompany.com" aria-label="Domain name" required maxlength="253" autocapitalize="off" spellcheck="false">
      <button class="btn primary" type="submit">Check</button>
    </form>
    <div id="result" class="result" aria-live="polite"></div>
  </div>
  <article class="article">{md(body_md)}</article>
  <h2 style="margin-top:1.8em">Questions</h2>
  <div class="faq">{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)}</div>
  {CTA.format(h="Keep an eye on everything that expires", p="Domains, SSL certificates, licences, warranties and contracts, with email reminders before each one. Free for up to 25 items, including 3 domains or SSL certificates.")}
</main>"""
    desc = 'Free SPF, DKIM and DMARC checker. Enter a domain to see if its email is protected from spoofing, with a grade and plain-English fixes. No sign-up.'
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "Email Security Checker", "url": f"{SITE}/tools/email-security-checker",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"}, "description": desc},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    page('/tools/email-security-checker', 'Free SPF, DKIM & DMARC Checker | RenewalWatch', desc, body + EMAIL_JS, extra_head=EC_CSS, jsonld=ld)

email_page()

page('/tools', 'Free IT Tools: SSL, Domain Expiry and Email Security Checkers | RenewalWatch',
  'Free tools for IT admins and small businesses: check SSL certificate expiry, domain expiry dates and SPF, DKIM and DMARC email security.',
  '''<main class="page">
  <h1>Free IT tools</h1>
  <p class="lead">Quick checks for the things that expire and take your business offline. No sign-up needed.</p>
  <div class="tools-grid">
    <a class="post-card" href="/tools/ssl-certificate-checker"><h2>SSL Certificate Expiry Checker</h2><p>See when a website's certificate expires, how many days are left and who issued it.</p></a>
    <a class="post-card" href="/tools/email-security-checker"><h2>Email Security Checker</h2><p>Check a domain's SPF, DKIM and DMARC records, with a grade and plain-English fixes.</p></a>
    <a class="post-card" href="/tools/domain-expiry-checker"><h2>Domain Expiry Checker</h2><p>Look up the registration expiry date for .ca, .com and most other domains.</p></a>
    <a class="post-card" href="/blog/it-asset-inventory-spreadsheet-template"><h2>IT Asset and Renewal Spreadsheet</h2><p>A free Excel template with days-left and status columns that update automatically.</p></a>
    <a class="post-card" href="/blog/it-offboarding-checklist"><h2>IT Offboarding Checklist</h2><p>A printable checklist for when an employee leaves: accounts, devices, licenses and access.</p></a>
  </div>
''' + CTA.format(h="Want reminders instead of manual checks?", p="RenewalWatch tracks warranties, licences, domains, certificates and contracts, and emails you before anything expires. Free for up to 25 items, including 3 domains or SSL certificates. Pro ($12/month) adds software, contracts, Teams and Slack alerts and more.") + '</main>')
print('tools done')
