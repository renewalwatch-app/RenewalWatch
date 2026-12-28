import { env, json } from './_lib.js';
import { buildWeeklyReport, sendWeeklyReport } from './_report.js';

// Owner-only: preview (?preview=1) or send the weekly report right now.
// Needs the CRON_SECRET, as a Bearer header or ?key= for opening the preview in a browser.
export async function GET(request) {
  const url = new URL(request.url);
  const secret = env('CRON_SECRET');
  const given = (request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '') || url.searchParams.get('key');
  if (!secret || given !== secret) return json({ error: 'Unauthorized' }, 401);
  try {
    if (url.searchParams.get('preview')) {
      const { html } = await buildWeeklyReport();
      return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
    }
    return json(await sendWeeklyReport());
  } catch (err) {
    return json({ error: String(err.message || err) }, 500);
  }
}
