// Counts clicks on [data-cta] buttons. No names, phones or emails are sent, only which button, city and page.
(function () {
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-cta]');
    if (!el) return;
    var m = document.cookie.match(/(?:^|;\s*)cg_city=([^;]*)/);
    var city = m ? decodeURIComponent(m[1]) : 'dhaka';
    var data = JSON.stringify({ cta: el.getAttribute('data-cta'), city: city || 'dhaka', page: location.pathname });
    try {
      if (navigator.sendBeacon && navigator.sendBeacon('/api/events', data)) return;
      fetch('/api/events', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: data, keepalive: true }).catch(function () {});
    } catch (_) {}
  });
})();
