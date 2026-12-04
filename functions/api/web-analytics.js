const headers = {
  'Content-Type': 'application/javascript; charset=utf-8',
  'Cache-Control': 'no-store',
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
};

export function onRequest({ request, env }) {
  if (request.method !== 'GET' || new URL(request.url).search) {
    return new Response(null, { status: 404, headers });
  }
  // Public beacon identifier supplied at runtime by the existing Cloudflare
  // account owner; no identifier or credential is stored in the repository.
  const token = env.CF_WEB_ANALYTICS_TOKEN;
  if (env.WEB_ANALYTICS_ENABLED !== 'true' || !/^[a-f0-9]{32}$/i.test(token || '')) {
    return new Response(null, { status: 204, headers });
  }
  const config = JSON.stringify(JSON.stringify({ token, spa: false }));
  const script = `(() => {
    if (document.querySelector('script[data-cf-beacon]')) return;
    const beacon = document.createElement('script');
    beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    beacon.defer = true;
    beacon.referrerPolicy = 'no-referrer';
    beacon.setAttribute('data-cf-beacon', ${config});
    document.head.appendChild(beacon);
  })();`;
  return new Response(script, { status: 200, headers });
}
