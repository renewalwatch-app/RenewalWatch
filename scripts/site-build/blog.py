import datetime
from rwsite import page, md, esc, CTA, SITE
from posts import POSTS

def nice(d): return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')

for p in POSTS:
    url = f'{SITE}/blog/{p["slug"]}'
    others = [o for o in POSTS if o['slug'] != p['slug']][:3]
    related = ''.join(f'<a class="post-card" href="/blog/{o["slug"]}"><h2>{esc(o["h1"])}</h2><p>{esc(o["summary"])}</p></a>' for o in others)
    body = f'''<main class="page">
  <div class="breadcrumb"><a href="/blog">Blog</a></div>
  <article class="article">
    <h1>{esc(p["h1"])}</h1>
    <p class="meta">By the RenewalWatch team · {nice(p["date"])}</p>
    {md(p["body"])}
  </article>
  {CTA.format(h="Never miss an IT renewal", p="RenewalWatch tracks warranties, licences, domains, certificates and contracts, and emails you before anything expires. Free for up to 25 items, including 3 domains or SSL certificates. Pro ($12/month) adds software, contracts, Teams and Slack alerts and more.")}
  <h2 style="margin-top:30px">More from the blog</h2>
  <div class="post-list">{related}</div>
</main>'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": p['h1'], "description": p['desc'],
          "datePublished": p['date'], "dateModified": p['date'], "mainEntityOfPage": url,
          "image": f"{SITE}/assets/og-image.png?v=2",
          "author": {"@type": "Organization", "name": "RenewalWatch", "url": SITE},
          "publisher": {"@type": "Organization", "name": "RenewalWatch", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/icon-512.png"}}}
    page(f'/blog/{p["slug"]}', p['title'] + ' | RenewalWatch', p['desc'], body, og_type='article', jsonld=ld)

cards = ''.join(f'<a class="post-card" href="/blog/{p["slug"]}"><div class="meta">{nice(p["date"])}</div><h2>{esc(p["h1"])}</h2><p>{esc(p["summary"])}</p></a>'
                for p in sorted(POSTS, key=lambda x: x['date'], reverse=True))
page('/blog', 'RenewalWatch Blog: IT Asset, License and Renewal Tips for Small Business',
     'Practical guides for small business IT: tracking software licences, SSL certificates, domains, laptop replacement and offboarding. Free templates and checklists.',
     f'''<main class="page">
  <h1>Blog</h1>
  <p class="lead">Practical guides for keeping small business IT running: renewals, licences, hardware and the things that quietly expire.</p>
  <div class="post-list">{cards}</div>
  {CTA.format(h="Try RenewalWatch free", p="Get emailed before warranties, licences, domains and certificates expire. Free for up to 25 items, including 3 domains or SSL certificates. Pro ($12/month) adds software, contracts, Teams and Slack alerts and more.")}
</main>''')

# sitemap
today = datetime.date.today().isoformat()
urls = [('/', '1.0', 'weekly'), ('/tools', '0.8', 'monthly'), ('/tools/ssl-certificate-checker', '0.9', 'monthly'),
        ('/tools/domain-expiry-checker', '0.9', 'monthly'), ('/tools/email-security-checker', '0.9', 'monthly'), ('/blog', '0.8', 'weekly')]
urls += [(f'/blog/{p["slug"]}', '0.7', 'monthly') for p in POSTS]
urls += [('/compare', '0.7', 'monthly'), ('/compare/renewalwatch-vs-snipe-it', '0.8', 'monthly'), ('/compare/renewalwatch-vs-spreadsheets', '0.8', 'monthly')]
urls += [('/privacy', '0.3', 'yearly'), ('/terms', '0.3', 'yearly')]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{SITE}{u if u != "/" else "/"}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n' for u, pr, c in urls) + '</urlset>\n'
open('/home/claude/renewalwatch/sitemap.xml', 'w').write(sm)
print('blog done', len(POSTS))
