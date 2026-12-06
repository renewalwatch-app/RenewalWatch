import { env } from './_lib.js';

// Reads the signed-in user's token from the request and calls Supabase as that user,
// so row level security decides what they can see.
export function bearer(request) {
  return (request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
}

export async function asUser(token, path, { method = 'GET', body } = {}) {
  const url = env('SUPABASE_URL').replace(/\/$/, '');
  const res = await fetch(`${url}/${path}`, {
    method,
    headers: { apikey: env('SUPABASE_ANON_KEY'), Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) { const e = new Error(`Supabase ${res.status}`); e.status = res.status; throw e; }
  return text ? JSON.parse(text) : null;
}

// Returns { user, workspace, role } if the token is valid and the user belongs to the workspace.
export async function workspaceForUser(request, workspaceId) {
  const token = bearer(request);
  if (!token) return null;
  let user;
  try { user = await asUser(token, 'auth/v1/user'); } catch { return null; }
  if (!user?.id) return null;
  const rows = await asUser(token, `rest/v1/members?select=role,workspaces(*)&workspace_id=eq.${workspaceId}&user_id=eq.${user.id}`);
  if (!rows?.length || !rows[0].workspaces) return null;
  return { user, role: rows[0].role, workspace: rows[0].workspaces };
}
