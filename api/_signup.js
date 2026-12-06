import { env, supabase } from './_lib.js';

// Emails the site owner about a new sign-up, then marks it as notified so it is only sent once.
export async function notifySignup(row, total) {
  const key = env('RESEND_API_KEY');
  if (!key) throw new Error('RESEND_API_KEY is not set');
  const to = env('ADMIN_EMAIL', 'support@renewalwatch.ca');
  const when = new Date(row.signed_up_at).toLocaleString('en-CA', { timeZone: 'America/Toronto', dateStyle: 'medium', timeStyle: 'short' });
  const src = row.source || {};
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const line = (k, v) => v ? `<tr><td style="padding:4px 12px 4px 0;color:#64748b">${k}</td><td style="padding:4px 0">${esc(v)}</td></tr>` : '';
  const html = `<div style="font-family:Arial,sans-serif;color:#0f172a">
    <h2 style="margin:0 0 12px">New RenewalWatch sign-up</h2>
    <table style="font-size:15px;border-collapse:collapse">
      ${line('Email', row.email)}${line('Signed up', when + ' (Toronto)')}
      ${line('Came from', src.ref)}${line('First page', src.landing)}${line('Campaign', src.utm)}
      ${line('Total users', total)}
    </table>
    <p style="font-size:13px;color:#64748b;margin-top:16px">See everyone in Supabase: Table Editor, admin_users.</p>
  </div>`;
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env('REMINDER_FROM', 'RenewalWatch <reminders@renewalwatch.ca>'), to: [to],
      subject: `New sign-up: ${row.email}${total ? ` (#${total})` : ''}`, html,
    }),
  });
  if (!res.ok) throw new Error(`Resend failed: ${res.status} ${await res.text()}`);
  await supabase(`signups?id=eq.${row.id}`, { method: 'PATCH', body: { notified_at: new Date().toISOString() } });
}

export async function countSignups() {
  const rows = await supabase('signups?select=id');
  return rows.length;
}

// Sends any notifications that are still pending (backup in case the instant call failed).
export async function sendPendingSignups() {
  const pending = await supabase('signups?select=id,email,signed_up_at,source&notified_at=is.null&order=signed_up_at&limit=50');
  if (!pending.length) return 0;
  const total = await countSignups();
  let sent = 0;
  for (const row of pending) {
    try { await notifySignup(row, total); sent++; } catch (err) { console.error(err); }
  }
  return sent;
}
