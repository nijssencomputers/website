import { BUTTONS } from '../../contact-buttons.js';

const headers = {
  'Cache-Control': 'no-store',
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
};
const reply = (status) => new Response(null, { status, headers });

// Read a bounded body. Never inspect, forward or log identifying request headers.
async function readButton(request) {
  if (!request.body) return null;
  const reader = request.body.getReader();
  const chunks = [];
  let length = 0;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > 128) {
        await reader.cancel();
        return null;
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }
  const bytes = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  return new TextDecoder().decode(bytes);
}

export async function onRequest({ request, env }) {
  const url = new URL(request.url);
  if (request.method !== 'POST') return reply(404);
  if (url.search || request.headers.get('Origin') !== url.origin) return reply(403);
  const site = request.headers.get('Sec-Fetch-Site');
  if (site && site !== 'same-origin') return reply(403);
  if (request.headers.get('Content-Type')?.split(';')[0] !== 'text/plain') return reply(415);
  if (Number(request.headers.get('Content-Length') || 0) > 128) return reply(413);
  try {
    const button = await readButton(request);
    if (!BUTTONS.includes(button)) return reply(400);
    // Fail closed until the reviewer has connected a separate D1 binding and
    // verified that request/observability/Logpush logging is disabled.
    if (env.CONTACT_COUNTER_ENABLED !== 'true' || !env.CONTACT_COUNTS) return reply(503);
    const day = new Date().toISOString().slice(0, 10); // UTC; no sub-day timestamp.
    await env.CONTACT_COUNTS.prepare(
      'INSERT INTO contact_counts (day, button, count) VALUES (?, ?, 1) ' +
      'ON CONFLICT(day, button) DO UPDATE SET count = count + 1'
    ).bind(day, button).run();
    return reply(204);
  } catch {
    // Do not log errors: provider errors can contain request context.
    return reply(503);
  }
}
