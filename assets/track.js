// Anonymous visit counter for RenewalWatch's weekly report. No cookies, no personal data.
(function () {
  function sid() {
    try {
      var s = sessionStorage.getItem('rw_sid');
      if (!s) { s = Math.random().toString(36).slice(2) + Date.now().toString(36); sessionStorage.setItem('rw_sid', s); }
      return s;
    } catch (e) { return ''; }
  }
  function send(kind, detail) {
    try {
      var q = new URLSearchParams(location.search);
      var body = JSON.stringify({
        kind: kind, path: location.pathname, ref: document.referrer || '', sid: sid(), detail: detail || '',
        utm: [q.get('utm_source'), q.get('utm_medium'), q.get('utm_campaign')].filter(Boolean).join(' / ')
      });
      if (navigator.sendBeacon) navigator.sendBeacon('/api/track', new Blob([body], { type: 'application/json' }));
      else fetch('/api/track', { method: 'POST', body: body, keepalive: true, headers: { 'content-type': 'application/json' } });
    } catch (e) {}
  }
  window.rwBeacon = send;
  send('view');
})();
