# Builds the static marketing pages (free tools + blog) for RenewalWatch.
import html, json, re, os
ROOT = '/home/claude/renewalwatch'
SITE = 'https://www.renewalwatch.ca'

def esc(s): return html.escape(s, quote=True)

def md(text):
    """Tiny markdown: ## h2, ### h3, - lists, 1. lists, [ ] checklists, **bold**, [link](url), blank-line paragraphs, > callout."""
    out, block, kind = [], [], None
    def inline(s):
        s = esc(s)
        s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'\[(.+?)\]\((.+?)\)', lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
        return s
    def flush():
        nonlocal block, kind
        if not block: return
        if kind == 'ul': out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in block) + '</ul>')
        elif kind == 'ol': out.append('<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in block) + '</ol>')
        elif kind == 'check': out.append('<ul class="checklist">' + ''.join(f'<li><label><input type="checkbox"><span>{inline(x)}</span></label></li>' for x in block) + '</ul>')
        elif kind == 'note': out.append(f'<div class="callout">{inline(" ".join(block))}</div>')
        else: out.append(f'<p>{inline(" ".join(block))}</p>')
        block, kind = [], None
    for line in text.strip().split('\n'):
        l = line.strip()
        if not l: flush(); continue
        if l.startswith('### '): flush(); out.append(f'<h3>{inline(l[4:])}</h3>'); continue
        if l.startswith('## '): flush(); out.append(f'<h2 id="{re.sub(r"[^a-z0-9]+","-",l[3:].lower()).strip("-")}">{inline(l[3:])}</h2>'); continue
        if l.startswith('[ ] '): k, v = 'check', l[4:]
        elif l.startswith('- '): k, v = 'ul', l[2:]
        elif re.match(r'^\d+\. ', l): k, v = 'ol', re.sub(r'^\d+\. ', '', l)
        elif l.startswith('> '): k, v = 'note', l[2:]
        else: k, v = 'p', l
        if kind != k: flush(); kind = k
        block.append(v)
    flush()
    return '\n'.join(out)

CSS = '''
.lp-nav { max-width: 1100px; margin: auto; padding: 16px 20px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.lp-nav .logo { color: var(--ink); } .lp-nav .logo-mark { color: #fff; }
.lp-links { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.lp-links a.plain { color: var(--ink); text-decoration: none; font-weight: 600; padding: 8px 10px; border-radius: 8px; }
.lp-links a.plain:hover { background: var(--gray-soft); }
.page { max-width: 760px; margin: auto; padding: 20px 20px 60px; }
.page.wide { max-width: 1000px; }
.page h1 { font-size: clamp(1.8rem, 4vw, 2.5rem); letter-spacing: -.01em; margin: 10px 0 12px; }
.lead { font-size: 1.15rem; color: #334155; }
.article h2 { font-size: 1.45rem; margin: 1.8em 0 .5em; }
.article h3 { font-size: 1.15rem; margin: 1.4em 0 .4em; }
.article p, .article li { font-size: 1.05rem; line-height: 1.7; color: #1e293b; }
.article li { margin: 4px 0; }
.meta { color: var(--muted); font-size: 14px; }
.callout { background: var(--brand-soft); border-left: 4px solid var(--brand); padding: 14px 16px; border-radius: 8px; margin: 18px 0; line-height: 1.6; }
.checklist { list-style: none; padding-left: 0; }
.checklist label { display: flex; gap: 10px; align-items: flex-start; font-weight: 400; font-size: 1.05rem; color: #1e293b; cursor: pointer; }
.checklist input { margin-top: 6px; flex: none; }
.post code, article code { overflow-wrap: anywhere; word-break: break-word; }
.cta-box { background: var(--ink); color: #fff; border-radius: 14px; padding: 24px; margin: 36px 0 10px; }
.cta-box h2 { color: #fff; margin: 0 0 6px; font-size: 1.35rem; }
.cta-box p { color: #cbd5e1; margin: 0 0 14px; }
.post-list { display: grid; gap: 14px; }
.post-card { display: block; background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; text-decoration: none; color: var(--ink); }
.post-card:hover { border-color: var(--brand); }
.post-card h2 { font-size: 1.2rem; margin: 0 0 6px; }
.post-card p { margin: 0; color: #475569; }
.tool-box { background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 22px; box-shadow: var(--shadow); margin: 18px 0; }
.tool-row { display: flex; gap: 10px; flex-wrap: wrap; }
.tool-row input { flex: 1; min-width: 220px; font-size: 1.05rem; padding: 12px 14px; }
.tool-row .btn { padding: 12px 20px; font-size: 1.05rem; }
.result { margin-top: 18px; padding: 18px; border-radius: 12px; display: none; }
.result.show { display: block; }
.result.ok { background: var(--brand-soft); } .result.warn { background: var(--amber-soft); } .result.bad, .result.err { background: var(--red-soft); }
.result .big { font-size: 1.6rem; font-weight: 800; margin: 4px 0; }
.tools-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
@media (max-width: 700px) { .tools-grid { grid-template-columns: 1fr; } }
.site-footer { text-align: center; color: var(--muted); font-size: 13px; padding: 30px 20px 50px; border-top: 1px solid var(--line); margin-top: 30px; }
.site-footer a { color: var(--muted); }
.breadcrumb { font-size: 14px; color: var(--muted); margin-top: 6px; } .breadcrumb a { color: var(--muted); }
@media print { .lp-nav, .site-footer, .cta-box, .no-print { display: none !important; } body { background: #fff; } }
'''

HEADER = '''<nav class="lp-nav">
  <a class="logo" href="/"><img class="logo-mark" src="/assets/favicon.svg?v=2" alt="" width="26" height="26">RenewalWatch</a>
  <div class="lp-links"><a class="plain" href="/tools">Free tools</a><a class="plain" href="/blog">Blog</a>
    <a class="btn" href="/app">Sign in</a><a class="btn primary" href="/app?signup=1">Start free</a></div>
</nav>'''

FOOTER = '''<footer class="site-footer">
  © <span id="yr"></span> RenewalWatch · Made in Canada 🇨🇦 · <a href="/tools">Free tools</a> · <a href="/blog">Blog</a> · <a href="/compare">Compare</a> · <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a>
  <div style="margin-top:12px"><a href="https://www.saashub.com/renewalwatch-ca?utm_source=badge&amp;utm_campaign=badge&amp;utm_content=renewalwatch-ca&amp;badge_variant=color&amp;badge_kind=approved" target="_blank" rel="noopener"><img src="https://cdn-b.saashub.com/img/badges/approved-color.png?v=1" alt="RenewalWatch.ca badge" style="max-width: 150px;" loading="lazy"></a></div>
</footer>'''

ANALYTICS = '''<script type="module">
  document.getElementById('yr').textContent = new Date().getFullYear();
  try { if (!localStorage.getItem('rw_src')) { const q = new URLSearchParams(location.search); const r = document.referrer; localStorage.setItem('rw_src', JSON.stringify({ ref: r && !r.includes(location.host) ? r.slice(0, 200) : '', landing: location.pathname, utm: [q.get('utm_source'), q.get('utm_medium'), q.get('utm_campaign')].filter(Boolean).join(' / ') })); } } catch (e) {}
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
  fetch('/api/config').then(r => r.json()).then(async c => {
    if (!c.gaMeasurementId) return;
    const ga = await import('/assets/analytics.js');
    ga.initAnalytics(c.gaMeasurementId);
    window.rwTrack = ga.track;
    document.addEventListener('click', e => {
      const a = e.target.closest('a.btn, a.post-card, .cta-box a');
      if (a) ga.track('site_click', { label: (a.textContent || '').trim().slice(0, 60), page: location.pathname });
    });
  }).catch(() => {});
</script>'''

def page(path, title, description, body, extra_head='', og_type='website', jsonld=None):
    url = SITE + path
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ''
    doc = f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="/assets/favicon.svg?v=2" type="image/svg+xml">
  <link rel="manifest" href="/manifest.webmanifest">
  <meta name="theme-color" content="#0f172a">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=2">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="RenewalWatch">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE}/assets/og-image.png?v=2">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/styles.css">
  <link rel="stylesheet" href="/assets/site.css?v=2">
  {ld}
  {extra_head}
  <script src="/assets/track.js" defer></script>
</head>
<body>
{HEADER}
{body}
{FOOTER}
{ANALYTICS}
</body>
</html>
'''
    out = ROOT + (path.rstrip('/') or '/index') + ('.html' if not path.endswith('.html') else '')
    if path in ('/tools', '/blog', '/compare'): out = ROOT + path + '/index.html'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(doc)
    return out

CTA = '''<div class="cta-box"><h2>{h}</h2><p>{p}</p>
<a class="btn primary" href="/app?signup=1">Start free, no card needed</a></div>'''
