import { supabase } from './_lib.js';
import { readState, signState, tenantFromCode, consentUrl, readLicences, syncWorkspace, backToApp } from './_m365.js';

// Microsoft sends the admin back here twice: after signing in (stage "login") and after granting access (stage "consent").
export async function GET(request) {
  const q = new URL(request.url).searchParams;
  const go = url => Response.redirect(url, 302);
  const st = readState(q.get('state'));
  if (!st) return go(backToApp('error', 'That link expired. Please click Connect again.'));
  if (q.get('error')) {
    const d = q.get('error_description') || '';
    const msg = q.get('error') === 'access_denied' ? 'Access was not granted. You need to be a Microsoft 365 global admin (or ask one to connect).'
      : d.split(/\r?\n/)[0].replace(/^AADSTS\d+:\s*/, '') || 'Microsoft returned an error.';
    return go(backToApp('error', msg));
  }
  try {
    if (st.stage === 'login') {
      const { tenantId } = await tenantFromCode(q.get('code'));
      return go(consentUrl(tenantId, signState({ w: st.w, u: st.u, stage: 'consent', t: tenantId })));
    }
    if (st.stage !== 'consent') throw new Error('Unexpected step');
    if (q.get('admin_consent') !== 'True' || q.get('tenant') !== st.t) throw new Error('Microsoft did not confirm access for your organization.');

    // The person who started this must still own the workspace, and it must still be Pro.
    const [m] = await supabase(`members?select=role,workspaces(id,plan)&workspace_id=eq.${st.w}&user_id=eq.${st.u}`);
    if (!m || m.role !== 'owner' || m.workspaces?.plan !== 'pro') throw new Error('Only the owner of a Pro workspace can connect Microsoft 365.');

    // Microsoft can take a few seconds to apply a new consent, so try a few times.
    let lastErr;
    for (let i = 0; i < 4; i++) {
      try { await readLicences(st.t); lastErr = null; break; } catch (e) { lastErr = e; await new Promise(r => setTimeout(r, 3000)); }
    }
    if (lastErr) throw lastErr;

    await supabase(`workspaces?id=eq.${st.w}`, { method: 'PATCH', prefer: 'return=minimal',
      body: { m365_tenant_id: st.t, m365_connected_at: new Date().toISOString(), m365_error: null } });
    const r = await syncWorkspace({ id: st.w, m365_tenant_id: st.t });
    return go(backToApp('ok', `${r.licences} licence type${r.licences === 1 ? '' : 's'} found`));
  } catch (err) {
    console.error(err);
    return go(backToApp('error', String(err.message || err)));
  }
}
