import { createHmac, timingSafeEqual } from 'node:crypto';
import { env, supabase, fetchAll } from './_lib.js';

// Microsoft 365 licence sync. Read-only: uses the Graph "Organization.Read.All" application permission
// to read licence names, seat counts and renewal dates. Never reads mail, files or user data.

const LOGIN = 'https://login.microsoftonline.com';
const GRAPH = 'https://graph.microsoft.com/v1.0';

export const configured = () => !!(env('M365_CLIENT_ID') && env('M365_CLIENT_SECRET'));
export const redirectUri = () => env('M365_REDIRECT_URI', 'https://www.renewalwatch.ca/api/m365-callback');
const appUrl = () => env('APP_URL', 'https://www.renewalwatch.ca').replace(/\/$/, '');

// ---------- signed state (ties the Microsoft round trip to one workspace and user) ----------
const b64 = s => Buffer.from(s).toString('base64url');
const sig = s => createHmac('sha256', env('M365_CLIENT_SECRET')).update(s).digest('base64url');
export function signState(obj) {
  const p = b64(JSON.stringify({ ...obj, exp: Date.now() + 15 * 60_000 }));
  return `${p}.${sig(p)}`;
}
export function readState(state) {
  const [p, s] = String(state || '').split('.');
  if (!p || !s) return null;
  const a = Buffer.from(sig(p)), b = Buffer.from(s);
  if (a.length !== b.length || !timingSafeEqual(a, b)) return null;
  try {
    const obj = JSON.parse(Buffer.from(p, 'base64url').toString());
    return obj.exp > Date.now() ? obj : null;
  } catch { return null; }
}

// Step 1: the admin signs in with Microsoft so we learn (and Microsoft proves) which tenant they belong to.
export function loginUrl(state) {
  const q = new URLSearchParams({
    client_id: env('M365_CLIENT_ID'), response_type: 'code', redirect_uri: redirectUri(),
    response_mode: 'query', scope: 'openid profile', state, prompt: 'select_account',
  });
  return `${LOGIN}/organizations/oauth2/v2.0/authorize?${q}`;
}

// Step 2: the admin grants read-only licence access for exactly that tenant.
export function consentUrl(tenantId, state) {
  const q = new URLSearchParams({
    client_id: env('M365_CLIENT_ID'), redirect_uri: redirectUri(), state,
    scope: 'https://graph.microsoft.com/.default',
  });
  return `${LOGIN}/${encodeURIComponent(tenantId)}/v2.0/adminconsent?${q}`;
}

// Exchanges the sign-in code for an ID token and returns the tenant id it was issued for.
export async function tenantFromCode(code) {
  const res = await fetch(`${LOGIN}/organizations/oauth2/v2.0/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      client_id: env('M365_CLIENT_ID'), client_secret: env('M365_CLIENT_SECRET'), grant_type: 'authorization_code',
      code, redirect_uri: redirectUri(), scope: 'openid profile',
    }),
  });
  const out = await res.json().catch(() => ({}));
  if (!res.ok || !out.id_token) throw new Error(out.error_description?.split('\n')[0] || 'Microsoft sign-in failed');
  // Received directly from Microsoft over TLS in exchange for our secret, so its contents can be trusted.
  const claims = JSON.parse(Buffer.from(out.id_token.split('.')[1], 'base64url').toString());
  if (!claims.tid || claims.aud !== env('M365_CLIENT_ID')) throw new Error('Unexpected sign-in response');
  if (claims.tid === '9188040d-6c67-4c5b-b112-36a304b66dad') throw new Error('That is a personal Microsoft account. Sign in with your work (Microsoft 365) admin account.');
  return { tenantId: claims.tid, who: claims.preferred_username || claims.email || '' };
}

async function appToken(tenantId) {
  const res = await fetch(`${LOGIN}/${encodeURIComponent(tenantId)}/oauth2/v2.0/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      client_id: env('M365_CLIENT_ID'), client_secret: env('M365_CLIENT_SECRET'),
      grant_type: 'client_credentials', scope: 'https://graph.microsoft.com/.default',
    }),
  });
  const out = await res.json().catch(() => ({}));
  if (!res.ok || !out.access_token) {
    const msg = out.error_description?.split('\n')[0] || `token error ${res.status}`;
    throw new Error(/AADSTS7000229|AADSTS65001|AADSTS700016/.test(msg) ? 'Access was removed in Microsoft 365. Connect again.' : msg);
  }
  return out.access_token;
}

async function graph(token, path) {
  const res = await fetch(`${GRAPH}${path}`, { headers: { Authorization: `Bearer ${token}` } });
  const out = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(out.error?.message || `Microsoft Graph ${res.status}`);
  return out.value || [];
}

// ---------- licence data ----------
// Friendly names for common SKUs. Anything else falls back to Microsoft's part number.
const NAMES = {
  O365_BUSINESS_ESSENTIALS: 'Microsoft 365 Business Basic', O365_BUSINESS_PREMIUM: 'Microsoft 365 Business Standard',
  SPB: 'Microsoft 365 Business Premium', O365_BUSINESS: 'Microsoft 365 Apps for business', SMB_BUSINESS: 'Microsoft 365 Apps for business',
  OFFICESUBSCRIPTION: 'Microsoft 365 Apps for enterprise', STANDARDPACK: 'Office 365 E1', ENTERPRISEPACK: 'Office 365 E3',
  ENTERPRISEPREMIUM: 'Office 365 E5', DESKLESSPACK: 'Office 365 F3', SPE_E3: 'Microsoft 365 E3', SPE_E5: 'Microsoft 365 E5',
  SPE_F1: 'Microsoft 365 F3', EXCHANGESTANDARD: 'Exchange Online (Plan 1)', EXCHANGEENTERPRISE: 'Exchange Online (Plan 2)',
  EXCHANGEARCHIVE_ADDON: 'Exchange Online Archiving', ATP_ENTERPRISE: 'Microsoft Defender for Office 365 (Plan 1)',
  THREAT_INTELLIGENCE: 'Microsoft Defender for Office 365 (Plan 2)', EMS: 'Enterprise Mobility + Security E3',
  EMSPREMIUM: 'Enterprise Mobility + Security E5', AAD_PREMIUM: 'Microsoft Entra ID P1', AAD_PREMIUM_P2: 'Microsoft Entra ID P2',
  INTUNE_A: 'Microsoft Intune Plan 1', VISIOCLIENT: 'Visio Plan 2', PROJECTPROFESSIONAL: 'Project Plan 3',
  POWER_BI_PRO: 'Power BI Pro', MCOEV: 'Teams Phone Standard', MCOPSTN1: 'Teams Domestic Calling Plan',
  Microsoft_365_Copilot: 'Microsoft 365 Copilot', Microsoft_Teams_Rooms_Pro: 'Teams Rooms Pro',
  Microsoft_Teams_Premium: 'Teams Premium', WIN_DEF_ATP: 'Microsoft Defender for Endpoint P2', DEFENDER_ENDPOINT_P1: 'Microsoft Defender for Endpoint P1',
};
// Free or system SKUs that aren't worth tracking.
const SKIP = new Set(['FLOW_FREE', 'POWER_BI_STANDARD', 'TEAMS_EXPLORATORY', 'WINDOWS_STORE', 'STREAM', 'MICROSOFT_BUSINESS_CENTER',
  'PHONESYSTEM_VIRTUALUSER', 'POWERAPPS_VIRAL', 'POWERAPPS_DEV', 'CCIBOTS_PRIVPREV_VIRAL', 'RIGHTSMANAGEMENT_ADHOC',
  'MCOPSTNC', 'POWER_BI_INDIVIDUAL_USER', 'Microsoft_Teams_Exploratory_Dept', 'FORMS_PRO', 'PROJECT_MADEIRA_PREVIEW_IW_SKU']);

export const friendlyName = part => NAMES[part] || `Microsoft 365: ${String(part).replace(/_/g, ' ')}`;

// Pure function: turns Graph responses into one row per licence type.
export function summarizeLicences(subscriptions, skus) {
  const used = new Map(skus.map(s => [s.skuId, s.consumedUnits ?? 0]));
  const bySku = new Map();
  const useSubs = Array.isArray(subscriptions);
  const source = useSubs ? subscriptions : skus.map(s => ({
    skuId: s.skuId, skuPartNumber: s.skuPartNumber, status: s.capabilityStatus === 'Enabled' ? 'Enabled' : s.capabilityStatus,
    totalLicenses: s.prepaidUnits?.enabled ?? 0, nextLifecycleDateTime: null, isTrial: false,
  }));
  for (const s of source) {
    if (!['Enabled', 'Warning'].includes(s.status)) continue;
    if (SKIP.has(s.skuPartNumber) || (s.totalLicenses ?? 0) >= 10000 || !(s.totalLicenses > 0)) continue;
    const r = bySku.get(s.skuId) || { skuId: s.skuId, part: s.skuPartNumber, total: 0, renew: null, trial: false, warning: false };
    r.total += s.totalLicenses;
    const d = s.nextLifecycleDateTime ? s.nextLifecycleDateTime.slice(0, 10) : null;
    if (d && (!r.renew || d < r.renew)) r.renew = d;
    r.trial ||= !!s.isTrial;
    r.warning ||= s.status === 'Warning';
    bySku.set(s.skuId, r);
  }
  return [...bySku.values()].map(r => ({ ...r, used: used.get(r.skuId) ?? 0, name: friendlyName(r.part) }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

export async function readLicences(tenantId) {
  const token = await appToken(tenantId);
  const [subs, skus] = await Promise.all([
    graph(token, '/directory/subscriptions').catch(() => null),  // has renewal dates
    graph(token, '/subscribedSkus'),                             // has seats in use
  ]);
  return summarizeLicences(subs, skus);
}

// Creates or updates one SaaS item per licence type. Names and notes you edit are never overwritten.
export async function syncWorkspace(ws) {
  const today = new Date().toISOString().slice(0, 10);
  try {
    const licences = await readLicences(ws.m365_tenant_id);
    const existing = await fetchAll(`items?select=id,expiry_date,details&workspace_id=eq.${ws.id}&details->>m365_sku_id=not.is.null`);
    const bySku = new Map(existing.map(i => [i.details.m365_sku_id, i]));
    let added = 0, updated = 0;
    for (const l of licences) {
      const facts = { m365_sku_id: l.skuId, m365_sku: l.part, seats_total: l.total, seats_used: l.used };
      if (l.trial) facts.plan_tier = 'Trial'; else if (l.warning) facts.plan_tier = 'Expired, in grace period';
      const it = bySku.get(l.skuId);
      if (!it) {
        await supabase('items', { method: 'POST', prefer: 'return=minimal', body: {
          workspace_id: ws.id, category: 'saas', name: l.name, vendor: 'Microsoft', status: 'active',
          expiry_date: l.renew, auto_renew: true, billing_cycle: null,
          notes: 'Added by Microsoft 365 sync. Seat counts and renewal date update daily.',
          details: { ...facts, admin_portal: 'https://admin.microsoft.com/#/licenses', last_synced: today },
        } });
        added++;
      } else {
        const details = { ...it.details, ...facts, last_synced: today };
        if (!facts.plan_tier && ['Trial', 'Expired, in grace period'].includes(it.details.plan_tier)) delete details.plan_tier;
        const changed = it.expiry_date !== (l.renew || it.expiry_date) || it.details.seats_total !== l.total
          || it.details.seats_used !== l.used || it.details.plan_tier !== details.plan_tier || it.details.last_synced !== today;
        if (changed) {
          await supabase(`items?id=eq.${it.id}`, { method: 'PATCH', prefer: 'return=minimal',
            body: { details, ...(l.renew ? { expiry_date: l.renew } : {}) } });
          updated++;
        }
      }
    }
    await supabase(`workspaces?id=eq.${ws.id}`, { method: 'PATCH', prefer: 'return=minimal',
      body: { m365_last_sync: new Date().toISOString(), m365_error: null } });
    return { licences: licences.length, added, updated };
  } catch (err) {
    const msg = String(err.message || err).slice(0, 300);
    await supabase(`workspaces?id=eq.${ws.id}`, { method: 'PATCH', prefer: 'return=minimal', body: { m365_error: msg } }).catch(() => {});
    throw new Error(msg);
  }
}

// Daily: sync every Pro workspace that has connected Microsoft 365.
export async function syncAllM365() {
  if (!configured()) return { skipped: 'not configured' };
  const list = await fetchAll('workspaces?select=id,plan,m365_tenant_id&plan=eq.pro&m365_tenant_id=not.is.null');
  let ok = 0, failed = 0;
  for (const ws of list) {
    try { await syncWorkspace(ws); ok++; } catch { failed++; }
  }
  return { workspaces: list.length, ok, failed };
}

export const backToApp = (status, message = '') =>
  `${appUrl()}/app?m365=${status}${message ? `&msg=${encodeURIComponent(message.slice(0, 200))}` : ''}#settings`;
