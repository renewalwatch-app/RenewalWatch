import { env, supabase, fetchAll } from './_lib.js';

// Weekly owner report: visits, where they came from, free tool use and sign-ups.
const DAY = 86400000;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const tz = d => new Date(d).toLocaleString('en-CA', { timeZone: 'America/Toronto', dateStyle: 'medium', timeStyle: 'short' });
const dayKey = d => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Toronto', weekday: 'short', month: 'short', day: 'numeric' }).format(new Date(d));
let regionNames;
try { regionNames = new Intl.DisplayNames(['en'], { type: 'region' }); } catch {}
const country = c => (c && regionNames ? (() => { try { return regionNames.of(c); } catch { return c; } })() : c) || 'Unknown';

function countBy(rows, fn, n = 10) {
  const m = new Map();
  for (const r of rows) { const k = fn(r); m.set(k, (m.get(k) || 0) + 1); }
  return [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, n);
}
function change(now, before) {
  if (!before) return now ? '<span style="color:#15803d">new</span>' : '';
  const p = Math.round(((now - before) / before) * 100);
  return `<span style="color:${p >= 0 ? '#15803d' : '#b91c1c'}">${p >= 0 ? '+' : ''}${p}% vs last week</span>`;
}
const table = (head, rows) => rows.length
  ? `<table style="border-collapse:collapse;width:100%;font-size:14px;margin:6px 0 18px">
      <tr>${head.map(h => `<th style="text-align:left;padding:6px 8px;border-bottom:2px solid #e2e8f0;color:#475569">${h}</th>`).join('')}</tr>
      ${rows.map(r => `<tr>${r.map(c => `<td style="padding:6px 8px;border-bottom:1px solid #f1f5f9">${c}</td>`).join('')}</tr>`).join('')}
    </table>`
  : '<p style="color:#64748b;margin:6px 0 18px">None this week.</p>';
const h2 = t => `<h2 style="font-size:17px;margin:22px 0 4px;color:#0f172a">${t}</h2>`;

export async function buildWeeklyReport(now = Date.now()) {
  const since = new Date(now - 7 * DAY).toISOString();
  const prev = new Date(now - 14 * DAY).toISOString();

  let events = [], statsMissing = false;
  try {
    events = await fetchAll(`site_events?select=at,kind,path,ref_host,utm,country,device,sid,detail&at=gte.${prev}`);
  } catch (err) { statsMissing = true; console.error(err.message); }
  const [signups, pro, items] = await Promise.all([
    fetchAll('signups?select=id,email,name,signed_up_at,source', 'signed_up_at'),
    fetchAll('workspaces?select=id&plan=eq.pro'),
    fetchAll('items?select=id,created_at'),
  ]);

  const thisWeek = events.filter(e => e.at >= since), lastWeek = events.filter(e => e.at < since);
  const views = thisWeek.filter(e => e.kind === 'view'), lastViews = lastWeek.filter(e => e.kind === 'view');
  const visits = new Set(views.map(e => e.sid || e.at)).size, lastVisits = new Set(lastViews.map(e => e.sid || e.at)).size;
  const tools = thisWeek.filter(e => e.kind === 'tool'), lastTools = lastWeek.filter(e => e.kind === 'tool');
  const newUsers = signups.filter(s => s.signed_up_at >= since).reverse();
  const lastNewUsers = signups.filter(s => s.signed_up_at >= prev && s.signed_up_at < since).length;
  const newItems = items.filter(i => i.created_at >= since).length;

  // One row per visit (first page of each visit) for "where visitors came from".
  const firstOfVisit = new Map();
  for (const e of views) { const k = e.sid || e.at; if (!firstOfVisit.has(k)) firstOfVisit.set(k, e); }
  const visitRows = [...firstOfVisit.values()];

  const byDay = new Map();
  for (let i = 6; i >= 0; i--) byDay.set(dayKey(now - i * DAY), new Set());
  for (const e of views) { const k = dayKey(e.at); if (byDay.has(k)) byDay.get(k).add(e.sid || e.at); }

  const toolName = t => ({ ssl: 'SSL certificate checker', domain: 'Domain expiry checker' }[t] || t);
  const toolRows = countBy(tools, e => (e.detail || '').split(':')[0], 5).map(([t, n]) => [toolName(t), n]);
  const resultName = r => ({ ok: 'More than 30 days left', warn: 'Expiring within 30 days', bad: 'Already expired', err: 'Lookup failed' }[r] || r || 'Unknown');

  const card = (label, value, sub = '') => `<td style="padding:12px 14px;background:#f8fafc;border-radius:10px;width:25%;vertical-align:top">
      <div style="font-size:26px;font-weight:800;color:#0f172a">${value}</div>
      <div style="font-size:13px;color:#475569">${label}</div><div style="font-size:12px;margin-top:2px">${sub}</div></td>`;

  const appUrl = env('APP_URL', 'https://www.renewalwatch.ca').replace(/\/$/, '');
  const html = `<div style="font-family:Arial,sans-serif;color:#0f172a;max-width:680px">
    <h1 style="font-size:22px;margin:0 0 4px">RenewalWatch weekly report</h1>
    <p style="color:#64748b;margin:0 0 16px">${tz(since)} to ${tz(now)} (Toronto time)</p>
    ${statsMissing ? '<p style="background:#fef3c7;padding:10px;border-radius:8px">Visit counting isn\'t switched on yet: run supabase/upgrade-2026-12-stats.sql in Supabase.</p>' : ''}
    <table style="width:100%;border-spacing:8px;margin:0 -8px"><tr>
      ${card('Visits', visits, change(visits, lastVisits))}
      ${card('Page views', views.length, change(views.length, lastViews.length))}
      ${card('Free tool checks', tools.length, change(tools.length, lastTools.length))}
      ${card('New sign-ups', newUsers.length, change(newUsers.length, lastNewUsers))}
    </tr></table>
    <p style="font-size:14px;color:#334155">All time: <b>${signups.length}</b> users, <b>${pro.length}</b> on Pro, <b>${items.length}</b> items tracked (${newItems} added this week).</p>

    ${h2('New sign-ups')}
    ${table(['When', 'Name', 'Email', 'Came from'], newUsers.map(s => [esc(tz(s.signed_up_at)), esc(s.name || ''), esc(s.email),
      esc(s.source?.via === 'google' ? 'Google sign-in' : [s.source?.ref && s.source.ref.replace(/^https?:\/\/(www\.)?/, '').split('/')[0], s.source?.landing, s.source?.utm].filter(Boolean).join(' · ') || 'Direct')]))}

    ${h2('Visits by day')}
    ${table(['Day', 'Visits'], [...byDay.entries()].map(([d, s]) => [d, s.size]))}

    ${h2('Where visitors came from')}
    ${table(['Source', 'Visits'], countBy(visitRows, e => e.utm ? `Campaign: ${e.utm}` : e.ref_host || 'Direct or unknown').map(([k, n]) => [esc(k), n]))}

    ${h2('Most viewed pages')}
    ${table(['Page', 'Views'], countBy(views, e => e.path || '/').map(([k, n]) => [esc(k), n]))}

    ${h2('Free tools')}
    ${table(['Tool', 'Checks'], toolRows)}
    ${tools.length ? table(['Result', 'Checks'], countBy(tools, e => (e.detail || '').split(':')[1], 5).map(([k, n]) => [resultName(k), n])) : ''}

    ${h2('Countries')}
    ${table(['Country', 'Visits'], countBy(visitRows, e => country(e.country)).map(([k, n]) => [esc(k), n]))}

    ${h2('Phone or computer')}
    ${table(['Device', 'Visits'], countBy(visitRows, e => e.device === 'phone' ? 'Phone or tablet' : 'Computer').map(([k, n]) => [k, n]))}

    <p style="font-size:12px;color:#94a3b8;margin-top:24px">Visits are counted without cookies, so some may be missing if a visitor's browser blocks the counter.
    Full user list: Supabase, Table Editor, admin_users. Site: <a href="${appUrl}">${appUrl}</a></p>
  </div>`;

  // Keep the table small: drop events older than 400 days.
  if (!statsMissing) {
    await supabase(`site_events?at=lt.${new Date(now - 400 * DAY).toISOString()}`, { method: 'DELETE', prefer: 'return=minimal' }).catch(() => {});
  }
  return { html, subject: `RenewalWatch weekly: ${visits} visits, ${newUsers.length} sign-up${newUsers.length === 1 ? '' : 's'}, ${tools.length} tool checks` };
}

export async function sendWeeklyReport(now = Date.now()) {
  const { html, subject } = await buildWeeklyReport(now);
  const key = env('RESEND_API_KEY');
  if (!key) throw new Error('RESEND_API_KEY is not set');
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: env('REMINDER_FROM', 'RenewalWatch <reminders@renewalwatch.ca>'), to: [env('ADMIN_EMAIL', 'support@renewalwatch.ca')], subject, html }),
  });
  if (!res.ok) throw new Error(`Resend failed: ${res.status} ${await res.text()}`);
  return { sent: true, subject };
}
