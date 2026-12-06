import { env, json, isUuid } from './_lib.js';
import { workspaceForUser } from './_auth.js';
import { sendChat, isAllowedWebhook } from './_chat.js';

// "Send test message" button in Settings. Sends to the webhook saved on the workspace.
export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Bad request' }, 400); }
  if (!isUuid(body?.workspaceId)) return json({ error: 'Bad request' }, 400);
  const ctx = await workspaceForUser(request, body.workspaceId);
  if (!ctx) return json({ error: 'Please sign in again' }, 401);
  const url = ctx.workspace.chat_webhook;
  if (ctx.workspace.plan !== 'pro') return json({ error: 'Teams and Slack alerts are part of Pro.' }, 403);
  if (!url || !isAllowedWebhook(url)) return json({ error: 'Save a Teams or Slack webhook link first.' }, 400);
  try {
    await sendChat(url, {
      title: 'RenewalWatch is connected ✅',
      subtitle: ctx.workspace.name,
      text: 'Renewal reminders for this workspace will be posted here on the same days as your reminder emails.',
      appUrl: env('APP_URL', 'https://www.renewalwatch.ca').replace(/\/$/, '') + '/app',
    });
    return json({ ok: true });
  } catch (err) {
    return json({ error: err.message }, 422);
  }
}
