import { json, isUuid, supabase } from './_lib.js';
import { workspaceForUser } from './_auth.js';
import { configured, signState, loginUrl, syncWorkspace } from './_m365.js';

// Settings > Microsoft 365: { action: 'start' | 'sync' | 'disconnect', workspaceId }
export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Bad request' }, 400); }
  const { action, workspaceId } = body || {};
  if (!isUuid(workspaceId) || !['start', 'sync', 'disconnect'].includes(action)) return json({ error: 'Bad request' }, 400);
  const ctx = await workspaceForUser(request, workspaceId);
  if (!ctx) return json({ error: 'Please sign in again' }, 401);
  const ws = ctx.workspace;
  if (!configured()) return json({ error: 'Microsoft 365 sync is not set up on this site yet.' }, 503);
  if (ws.plan !== 'pro') return json({ error: 'Microsoft 365 sync is part of Pro.' }, 403);

  if (action === 'start') {
    if (ctx.role !== 'owner') return json({ error: 'Only the workspace owner can connect Microsoft 365.' }, 403);
    return json({ url: loginUrl(signState({ w: ws.id, u: ctx.user.id, stage: 'login' })) });
  }
  if (action === 'disconnect') {
    if (ctx.role !== 'owner') return json({ error: 'Only the workspace owner can disconnect Microsoft 365.' }, 403);
    await supabase(`workspaces?id=eq.${ws.id}`, { method: 'PATCH', prefer: 'return=minimal',
      body: { m365_tenant_id: null, m365_connected_at: null, m365_last_sync: null, m365_error: null } });
    return json({ ok: true });
  }
  // sync
  if (!ws.m365_tenant_id) return json({ error: 'Connect Microsoft 365 first.' }, 400);
  try {
    return json({ ok: true, ...(await syncWorkspace(ws)) });
  } catch (err) {
    return json({ error: err.message }, 422);
  }
}
