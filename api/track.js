import { supabase } from './_lib.js';

// Anonymous page-view and free-tool counter for the weekly report.
// Stores no IP address and sets no cookies.
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|headless|lighthouse|monitor|curl|wget|python|node-fetch/i;
const clip = (v, n) => (typeof v === 'string' ? v.slice(0, n) : null);

export async function POST(request) {
  const ok = new Response(null, { status: 204 });
  const ua = request.headers.get('user-agent') || '';
  if (!ua || BOT.test(ua)) return ok;
  let b;
  try { b = JSON.parse(await request.text()); } catch { return ok; }
  if (!b || !['view', 'tool'].includes(b.kind)) return ok;

  let refHost = null;
  try {
    if (b.ref) {
      const h = new URL(b.ref).hostname.replace(/^www\./, '');
      if (!/(^|\.)renewalwatch\.ca$/.test(h)) refHost = h.slice(0, 100);
    }
  } catch {}
  const row = {
    kind: b.kind,
    path: clip(b.path, 200),
    ref_host: refHost,
    utm: clip(b.utm, 120) || null,
    country: clip(request.headers.get('x-vercel-ip-country'), 4),
    device: /Mobi|Android|iPhone|iPad/i.test(ua) ? 'phone' : 'computer',
    sid: clip(b.sid, 40),
    detail: clip(b.detail, 60),
  };
  try { await supabase('site_events', { method: 'POST', body: row, prefer: 'return=minimal' }); } catch (err) { console.error(err.message); }
  return ok;
}
