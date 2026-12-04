'use strict';
// Visitor city and money formats. public/js/scenes/city.js mirrors formatMoney and fromBdt for the browser.
const CITY_CURRENCY = { dhaka: 'bdt', london: 'gbp', dubai: 'aed', ny: 'usd' };
const CITIES = Object.keys(CITY_CURRENCY);

const FORMATS = {
  bdt: (n) => '৳' + n.toLocaleString('en-IN'),
  gbp: (n) => '£' + n.toLocaleString('en-GB'),
  aed: (n) => 'AED ' + n.toLocaleString('en-US'),
  usd: (n) => '$' + n.toLocaleString('en-US'),
};

function formatMoney(amount, currency) {
  const f = FORMATS[currency] || FORMATS.bdt;
  return f(Math.round(Number(amount) || 0));
}

/** The city in the cg_city cookie, or dhaka. */
function cityFromCookie(header) {
  const m = /(?:^|;\s*)cg_city=([^;]*)/.exec(header || '');
  const c = m ? m[1].trim() : '';
  return CITY_CURRENCY[c] ? c : 'dhaka';
}

/** Scene sample amounts are written in taka; other currencies use the ratio of the web price, rounded to 5. Mirrors city.js fromBdt. */
function fromBdt(bdt, prices, currency) {
  if (currency === 'bdt' || !prices[currency] || !prices.bdt) return bdt;
  return Math.max(5, Math.round((bdt * prices[currency].web / prices.bdt.web) / 5) * 5);
}

module.exports = { CITY_CURRENCY, CITIES, formatMoney, cityFromCookie, fromBdt };
