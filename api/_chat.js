// Microsoft Teams (Workflows) and Slack incoming-webhook alerts.

const ALLOWED = /^https:\/\/(hooks\.slack\.com\/|[a-z0-9.-]+\.(logic\.azure\.com|powerplatform\.com|webhook\.office\.com)(:443)?\/)/i;

export const isAllowedWebhook = url => typeof url === 'string' && url.length < 2000 && ALLOWED.test(url.trim());
export const isSlack = url => /^https:\/\/hooks\.slack\.com\//i.test(url);

function whenText(left) {
  return left < 0 ? `${-left} day${left === -1 ? '' : 's'} overdue` : left === 0 ? 'today' : `in ${left} day${left === 1 ? '' : 's'}`;
}

// lines: [{ name, label, date, left, vendor }]
export function buildChatPayload(url, { title, subtitle, lines = [], text, appUrl }) {
  const rows = lines.slice(0, 25).map(l => ({
    main: `${l.name}${l.vendor ? ` (${l.vendor})` : ''}`,
    detail: `${l.label} ${l.date}, ${whenText(l.left)}`,
    urgent: l.left <= 7,
  }));
  const more = lines.length > 25 ? `…and ${lines.length - 25} more in RenewalWatch.` : '';

  if (isSlack(url)) {
    const body = [
      `*${title}*${subtitle ? `\n${subtitle}` : ''}`,
      ...rows.map(r => `${r.urgent ? '🔴' : '🟡'} *${r.main}*: ${r.detail}`),
      text || '', more, appUrl ? `<${appUrl}|Open RenewalWatch>` : '',
      '_Sent by <https://www.renewalwatch.ca/?utm_source=slack&utm_medium=chat|RenewalWatch>, the free renewal tracker for small IT teams_',
    ].filter(Boolean).join('\n');
    return { text: body };
  }

  // Teams: an Adaptive Card, the format the "Post to a channel when a webhook request is received" workflow expects.
  const body = [
    { type: 'TextBlock', text: title, weight: 'Bolder', size: 'Medium', wrap: true },
    ...(subtitle ? [{ type: 'TextBlock', text: subtitle, isSubtle: true, spacing: 'None', wrap: true }] : []),
    ...rows.map(r => ({ type: 'TextBlock', wrap: true, text: `**${r.main}**  \n${r.detail}`, color: r.urgent ? 'Attention' : 'Default' })),
    ...(text ? [{ type: 'TextBlock', text, wrap: true }] : []),
    ...(more ? [{ type: 'TextBlock', text: more, isSubtle: true, wrap: true }] : []),
    { type: 'TextBlock', text: 'Sent by [RenewalWatch](https://www.renewalwatch.ca/?utm_source=teams&utm_medium=chat), the free renewal tracker for small IT teams', isSubtle: true, size: 'Small', wrap: true },
  ];
  return {
    type: 'message',
    attachments: [{
      contentType: 'application/vnd.microsoft.card.adaptive',
      content: {
        $schema: 'http://adaptivecards.io/schemas/adaptive-card.json', type: 'AdaptiveCard', version: '1.4', body,
        ...(appUrl ? { actions: [{ type: 'Action.OpenUrl', title: 'Open RenewalWatch', url: appUrl }] } : {}),
      },
    }],
  };
}

export async function sendChat(url, message) {
  if (!isAllowedWebhook(url)) throw new Error('That webhook address is not a Teams or Slack webhook.');
  const res = await fetch(url.trim(), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(buildChatPayload(url.trim(), message)),
    redirect: 'error',
  });
  if (!res.ok) throw new Error(`The webhook answered ${res.status}. Check the link is still active.`);
}
