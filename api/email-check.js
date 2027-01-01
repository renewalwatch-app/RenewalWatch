import { json } from './_lib.js';
import { cleanHost } from './_expiry.js';

// Free public email security checker (SPF, DKIM, DMARC, MX) for /tools/email-security-checker.
// Uses public DNS-over-HTTPS; nothing is stored.
const hits = new Map();
const LIMIT = 10, WINDOW_MS = 60_000;
const DKIM_SELECTORS = ['google', 'selector1', 'selector2', 'k1', 'k2', 'k3', 's1', 's2', 'default', 'dkim', 'mail', 'smtp',
  'resend', 'mandrill', 'mxvault', 'zoho', 'protonmail', 'protonmail2', 'fm1', 'fm2', 'everlytickey1', 'sig1', 'scph0920', 'turbo-smtp'];

async function dns(name, type) {
  const q = `name=${encodeURIComponent(name)}&type=${type}`;
  for (const base of ['https://cloudflare-dns.com/dns-query?', 'https://dns.google/resolve?']) {
    try {
      const res = await fetch(base + q, { headers: { accept: 'application/dns-json' }, signal: AbortSignal.timeout(5000) });
      if (!res.ok) continue;
      const out = await res.json();
      if (out.Status === 3) return [];                 // NXDOMAIN
      if (out.Status !== 0) continue;
      return (out.Answer || []).map(a => ({ type: a.type, data: a.data }));
    } catch {}
  }
  throw new Error('DNS lookup failed. Please try again.');
}
const txt = d => d.replace(/^"|"$/g, '').replace(/"\s*"/g, '');   // join split TXT strings
async function txtRecords(name) {
  return (await dns(name, 'TXT')).filter(a => a.type === 16).map(a => txt(a.data));
}

// Counts DNS lookups an SPF record causes (the limit is 10), following include/redirect.
async function spfLookups(record, depth = 0, seen = new Set()) {
  let count = 0;
  const terms = record.split(/\s+/).slice(1);
  for (const t of terms) {
    const m = t.replace(/^[+\-~?]/, '').toLowerCase();
    if (/^(a|mx|ptr|exists)([:/]|$)/.test(m)) count++;
    const inc = m.match(/^include:(.+)$/) || m.match(/^redirect=(.+)$/);
    if (inc) {
      count++;
      const target = inc[1];
      if (depth < 4 && !seen.has(target) && seen.size < 15) {
        seen.add(target);
        try {
          const sub = (await txtRecords(target)).find(r => /^v=spf1(\s|$)/i.test(r));
          if (sub) count += await spfLookups(sub, depth + 1, seen);
        } catch {}
      }
    }
  }
  return count;
}

function provider(mx) {
  const s = mx.join(' ').toLowerCase();
  if (/google\.com|googlemail\.com/.test(s)) return 'Google Workspace';
  if (/outlook\.com|protection\.outlook/.test(s)) return 'Microsoft 365';
  if (/zoho/.test(s)) return 'Zoho Mail';
  if (/protonmail|proton\.ch/.test(s)) return 'Proton Mail';
  if (/pphosted|mimecast|barracuda|messagelabs|mailcontrol/.test(s)) return 'Email security gateway';
  if (/privateemail|registrar-servers/.test(s)) return 'Namecheap Private Email';
  if (/secureserver/.test(s)) return 'GoDaddy email';
  return null;
}

export async function checkEmail(domain) {
  const [mxAns, rootTxt, dmarcTxt] = await Promise.all([dns(domain, 'MX'), txtRecords(domain), txtRecords(`_dmarc.${domain}`)]);
  const mx = mxAns.filter(a => a.type === 15).map(a => a.data.split(/\s+/)[1]?.replace(/\.$/, '')).filter(Boolean);

  // SPF
  const spfRecs = rootTxt.filter(r => /^v=spf1(\s|$)/i.test(r));
  const spf = { status: 'bad', record: spfRecs[0] || null, notes: [] };
  if (!spfRecs.length) spf.notes.push('No SPF record found. Anyone can send email pretending to be from this domain, and your own email is more likely to land in spam.');
  else if (spfRecs.length > 1) spf.notes.push('There is more than one SPF record. Receivers treat that as an error; merge them into one.');
  else {
    const all = (spf.record.match(/\s([+\-~?]?)all\b/i) || [])[1];
    spf.lookups = await spfLookups(spf.record);
    if (all === '-') { spf.status = 'ok'; spf.notes.push('Ends in -all: mail from servers not listed is rejected. This is the strictest setting.'); }
    else if (all === '~') { spf.status = 'ok'; spf.notes.push('Ends in ~all (soft fail): mail from unlisted servers is marked as suspicious. Fine, especially with a DMARC policy.'); }
    else if (all === '?' ) { spf.status = 'warn'; spf.notes.push('Ends in ?all (neutral), which gives almost no protection. Change it to ~all or -all.'); }
    else if (all === '+' || all === '') { spf.status = 'bad'; spf.notes.push('Ends in +all, which allows any server in the world to send as this domain. Change it to ~all or -all.'); }
    else { spf.status = 'warn'; spf.notes.push('There is no "all" at the end, so mail from unlisted servers is not flagged. Add ~all or -all.'); }
    if (spf.lookups > 10) { spf.status = 'bad'; spf.notes.push(`It needs ${spf.lookups} DNS lookups. The limit is 10, so many receivers will treat SPF as failed. Remove unused include: entries.`); }
    else if (spf.lookups >= 8) { if (spf.status === 'ok') spf.status = 'warn'; spf.notes.push(`It uses ${spf.lookups} of the 10 allowed DNS lookups. Adding another service could break it.`); }
  }

  // DMARC
  const dmarcRec = dmarcTxt.find(r => /^v=DMARC1/i.test(r)) || null;
  const dmarc = { status: 'bad', record: dmarcRec, notes: [] };
  if (!dmarcRec) dmarc.notes.push('No DMARC record found. Google, Yahoo and Microsoft expect one from anyone sending bulk email, and without it spoofed email from this domain is not blocked.');
  else {
    const tag = k => (dmarcRec.match(new RegExp(`(?:^|;)\\s*${k}\\s*=\\s*([^;]+)`, 'i')) || [])[1]?.trim().toLowerCase();
    dmarc.policy = tag('p');
    const pct = tag('pct');
    if (dmarc.policy === 'reject') { dmarc.status = 'ok'; dmarc.notes.push('Policy is reject: email that fails checks is blocked. This is the strongest setting.'); }
    else if (dmarc.policy === 'quarantine') { dmarc.status = 'ok'; dmarc.notes.push('Policy is quarantine: email that fails checks goes to spam.'); }
    else if (dmarc.policy === 'none') { dmarc.status = 'warn'; dmarc.notes.push('Policy is none: failures are only reported, not blocked. Once reports look clean, move to quarantine, then reject.'); }
    else dmarc.notes.push('The record has no valid p= policy, so receivers ignore it.');
    if (pct && pct !== '100' && dmarc.policy !== 'none') dmarc.notes.push(`Only ${pct}% of failing mail gets the policy (pct=${pct}).`);
    dmarc.notes.push(tag('rua') ? 'Aggregate reports are being sent to the rua address.' : 'No rua= address, so you get no reports about who is sending as your domain.');
  }

  // DKIM (common selectors only; a domain can use others)
  const found = [];
  await Promise.all(DKIM_SELECTORS.map(async sel => {
    try {
      const ans = await dns(`${sel}._domainkey.${domain}`, 'TXT');
      if (ans.some(a => a.type === 16 && /p=/i.test(a.data)) || ans.some(a => a.type === 5)) found.push(sel);
    } catch {}
  }));
  const dkim = found.length
    ? { status: 'ok', selectors: found.sort(), notes: [`DKIM key found for selector${found.length > 1 ? 's' : ''}: ${found.sort().join(', ')}.`] }
    : { status: 'warn', selectors: [], notes: ['No DKIM key found under common selector names. It may use a custom selector; check your email provider\'s settings to confirm DKIM signing is on.'] };

  const mxInfo = { records: mx.slice(0, 10), provider: provider(mx), status: mx.length ? 'ok' : 'warn',
    notes: [mx.length ? `Mail is handled by ${provider(mx) || mx[0]}.` : 'No MX records: this domain cannot receive email. If it never sends email either, publish "v=spf1 -all" and a DMARC reject policy so nobody can spoof it.'] };

  const parts = [spf.status, dmarc.status, dkim.status];
  const score = parts.reduce((s, p) => s + (p === 'ok' ? 2 : p === 'warn' ? 1 : 0), 0);   // 0 to 6
  const grade = score >= 6 ? 'A' : score === 5 ? 'B' : score >= 3 ? 'C' : score >= 1 ? 'D' : 'F';
  return { domain, grade, spf, dmarc, dkim, mx: mxInfo };
}

export async function GET(request) {
  const url = new URL(request.url);
  const raw = (url.searchParams.get('domain') || '').trim().split('@').pop();
  const domain = cleanHost(raw)?.replace(/^www\./, '');
  if (!domain || !domain.includes('.')) return json({ error: 'Enter a domain, like example.com.' }, 400);
  const ip = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() || 'unknown';
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter(t => now - t < WINDOW_MS);
  if (recent.length >= LIMIT) return json({ error: 'Too many checks in a short time. Please wait a minute and try again.' }, 429);
  recent.push(now); hits.set(ip, recent);
  if (hits.size > 5000) hits.clear();
  try {
    const body = await checkEmail(domain);
    return new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=0, s-maxage=900' } });
  } catch (err) {
    return json({ error: err.message || 'The check failed. Please try again.' }, 422);
  }
}
