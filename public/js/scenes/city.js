// The visitor's city: Dhaka, London, Dubai or New York. Mirrors src/settings/money.js.
// The server renders prices for the cg_city cookie; picking a city here swaps them without a reload.
const CUR = { dhaka: 'bdt', london: 'gbp', dubai: 'aed', ny: 'usd' };
const NAME = { dhaka: 'Dhaka', london: 'London', dubai: 'Dubai', ny: 'New York' };
const FMT = {
  bdt: (n) => '৳' + n.toLocaleString('en-IN'),
  gbp: (n) => '£' + n.toLocaleString('en-GB'),
  aed: (n) => 'AED ' + n.toLocaleString('en-US'),
  usd: (n) => '$' + n.toLocaleString('en-US'),
};

let prices = {};
try { prices = JSON.parse(document.getElementById('cg-prices').textContent); } catch (e) { /* keep the server's text */ }

const fromCookie = () => { const m = document.cookie.match(/(?:^|;\s*)cg_city=([^;]*)/); return m && CUR[m[1]] ? m[1] : null; };
const rendered = CUR[document.documentElement.dataset.cgCity] ? document.documentElement.dataset.cgCity : 'dhaka';
let city = rendered;

export const getCity = () => city;
export const getCurrency = () => CUR[city];
export const formatMoney = (n, cur = CUR[city]) => (FMT[cur] || FMT.bdt)(Math.round(Number(n) || 0));
/** Sample amounts are written in taka; other currencies use the ratio of the web price, rounded to 5. */
export function fromBdt(bdt, cur = CUR[city]) {
  if (cur === 'bdt' || !prices[cur] || !prices.bdt) return bdt;
  return Math.max(5, Math.round((bdt * prices[cur].web / prices.bdt.web) / 5) * 5);
}

function guess() {
  let tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { /* no Intl */ }
  if (tz === 'Asia/Dhaka') return 'dhaka';
  if (tz === 'Europe/London') return 'london';
  if (tz === 'Asia/Dubai') return 'dubai';
  if (tz.startsWith('America/')) return 'ny';
  return 'dhaka';
}

function paint() {
  const cur = CUR[city];
  document.querySelectorAll('[data-price]').forEach((el) => {
    const v = prices[cur] && prices[cur][el.dataset.price];
    if (v != null) el.textContent = formatMoney(v, cur);
  });
  document.querySelectorAll('[data-city-name]').forEach((el) => { el.textContent = NAME[city]; });
  document.querySelectorAll('button[data-city]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.city === city)));
  document.documentElement.dataset.cgCity = city;
}

export function setCity(c) {
  if (!CUR[c]) return;
  document.cookie = `cg_city=${c}; path=/; max-age=31536000; SameSite=Lax`;
  if (c === city) return;
  city = c;
  paint();
  document.dispatchEvent(new CustomEvent('cg:city', { detail: { city, currency: CUR[city] } }));
}

document.addEventListener('click', (e) => {
  const b = e.target.closest && e.target.closest('button[data-city]');
  if (b) setCity(b.dataset.city);
});

if (!fromCookie()) setCity(guess());
