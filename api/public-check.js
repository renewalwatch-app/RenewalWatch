import { json } from './_lib.js';
import { lookup, cleanHost } from './_expiry.js';
import { GET as emailCheck } from './_email.js';

// Free public SSL / domain expiry checker used by the /tools pages. No sign-in needed.
// Abuse protection: per-visitor rate limit, short in-memory cache, and CDN caching of identical requests.
const hits = new Map();   // ip -> recent request times
const cache = new Map();  // "type:host" -> { at, body }
const LIMIT = 15, WINDOW_MS = 60_000, CACHE_MS = 30 * 60_000;

export async function GET(request) {
  const url = new URL(request.url);
  const type = url.searchParams.get('type');
  if (type === 'email') return emailCheck(request);
  const host = cleanHost(url.searchParams.get('host'));
  if (!['ssl', 'domain'].includes(type) || !host) return json({ error: 'Enter a website or domain to check.' }, 400);

  const ip = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() || 'unknown';
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter(t => now - t < WINDOW_MS);
  if (recent.length >= LIMIT) return json({ error: 'Too many checks in a short time. Please wait a minute and try again.' }, 429);
  recent.push(now); hits.set(ip, recent);
  if (hits.size > 5000) hits.clear();

  const key = `${type}:${host}`;
  const hit = cache.get(key);
  if (hit && now - hit.at < CACHE_MS) return respond(hit.body);

  try {
    const result = await lookup(type, host);
    const daysLeft = Math.round((Date.parse(`${result.date}T00:00:00Z`) - Date.parse(new Date().toISOString().slice(0, 10) + 'T00:00:00Z')) / 86400000);
    const body = { type, host: type === 'domain' ? host.replace(/^www\./, '') : host, date: result.date, daysLeft, issuer: result.issuer || null };
    cache.set(key, { at: now, body });
    if (cache.size > 2000) cache.clear();
    return respond(body);
  } catch (err) {
    return json({ error: err.message || 'The check failed. Please try again.' }, 422);
  }
}

function respond(body) {
  return new Response(JSON.stringify(body), {
    headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=0, s-maxage=1800' },
  });
}
