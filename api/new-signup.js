import { json, supabase, isUuid } from './_lib.js';
import { notifySignup, countSignups } from './_signup.js';

// Called by the database (pg_net) right after someone signs up.
// Needs no secret: it only emails about real sign-ups that haven't been emailed yet,
// so calling it from anywhere else can't send anything new.
export async function POST(request) {
  let id;
  try { ({ id } = await request.json()); } catch { return json({ error: 'Bad request' }, 400); }
  if (!isUuid(id)) return json({ error: 'Bad request' }, 400);
  try {
    const [row] = await supabase(`signups?id=eq.${id}&notified_at=is.null&select=id,email,signed_up_at,source`);
    if (!row) return json({ ok: true, sent: false });
    await notifySignup(row, await countSignups());
    return json({ ok: true, sent: true });
  } catch (err) {
    console.error(err);
    return json({ error: 'Failed' }, 500);
  }
}
