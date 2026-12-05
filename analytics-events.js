/* Aggregate button counts only. A click is not a received enquiry or sale. */
(function () {
  'use strict';
  document.addEventListener('click', function (event) {
    // Never preventDefault, await or replace the contact destination.
    try {
      // A click can originate from a non-Element target (for example document).
      if (!event.target || typeof event.target.closest !== 'function') return;
      const link = event.target.closest('a[data-contact-button]');
      if (!link) return;
      const attempt = fetch('/api/contact-count', {
        method: 'POST',
        body: link.getAttribute('data-contact-button'),
        headers: { 'Content-Type': 'text/plain' },
        keepalive: true,
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        cache: 'no-store',
        redirect: 'error'
      });
      attempt.catch(function () {});
    } catch (_) {
      // Contact links keep working when scripts, network or counting fail.
    }
  });
})();
