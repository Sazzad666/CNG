'use strict';
// "Fill from BDT": suggests GBP / AED / USD prices from the BDT column, rounded to the nearest 5.
(function () {
  var btn = document.getElementById('fill-from-bdt');
  if (!btn) return;
  var RATES = { gbp: 0.008, aed: 0.036, usd: 0.01 };
  btn.addEventListener('click', function () {
    document.querySelectorAll('input[name^="price_bdt_"]').forEach(function (src) {
      var bdt = parseInt(src.value, 10);
      if (!(bdt > 0)) return;
      var item = src.name.slice('price_bdt_'.length);
      Object.keys(RATES).forEach(function (cur) {
        var el = document.querySelector('input[name="price_' + cur + '_' + item + '"]');
        if (el) el.value = Math.max(5, Math.round(bdt * RATES[cur] / 5) * 5);
      });
    });
  });
})();
