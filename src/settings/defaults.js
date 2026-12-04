'use strict';
// Single source of truth for default settings. Used by scripts/db-seed.js and by getSettings() fallbacks.
const DEFAULTS = {
  seats_total: 6,
  seats_taken: 4,
  whatsapp_number: '',
  banner_text: '',
  prices: {
    bdt: { web: 25000, shop: 45000, ads: 10000, seo: 12000, brand: 8000, care: 3000, singara: 18000, biryani: 35000, kacchi: 65000 },
    gbp: { web: 200, shop: 360, ads: 80, seo: 95, brand: 65, care: 25, singara: 145, biryani: 280, kacchi: 520 },
    aed: { web: 900, shop: 1620, ads: 360, seo: 430, brand: 290, care: 110, singara: 650, biryani: 1260, kacchi: 2340 },
    usd: { web: 250, shop: 450, ads: 100, seo: 120, brand: 80, care: 30, singara: 180, biryani: 350, kacchi: 650 },
  },
};
const CURRENCIES = ['bdt', 'gbp', 'aed', 'usd'];
const ITEMS = Object.keys(DEFAULTS.prices.bdt);

module.exports = { DEFAULTS, CURRENCIES, ITEMS };
