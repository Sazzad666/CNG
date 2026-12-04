'use strict';
// Pure validation for the three lead types. No I/O.
const site = require('../../config/site');

const TYPES = ['enquiry', 'estimate', 'audit', 'quote'];
const SERVICE_KEYS = new Set(site.services.map((s) => s.key));
const BUDGET_KEYS = new Set(site.budgets.map((b) => b.key));
const QUOTE_SERVICES = ['web', 'shop', 'ads', 'seo', 'brand', 'care'];
const CITY_CURRENCY = { dhaka: 'bdt', london: 'gbp', dubai: 'aed', ny: 'usd' };
const PACKS = ['singara', 'biryani', 'kacchi'];
const CTAS = new Set(['hero_quote', 'hero_whatsapp', 'pack_singara', 'pack_biryani', 'pack_kacchi', 'seats_quote', 'final_quote', 'bar_quote', 'bar_whatsapp']);
const BN_DIGITS = '০১২৩৪৫৬৭৮৯';

const MSG = {
  name: 'Please tell us your name.',
  phone: 'Enter a Bangladeshi mobile number, like 01712-345678.',
  email: 'That email doesn’t look right. Check for a typo.',
  emailRequired: 'We need an email to send your quote.',
  service: 'Choose a service from the list.',
  budget: 'Choose a budget range from the list.',
  phoneIntl: 'Enter your number with the country code, like +44 7700 900123.',
  city: 'Choose your city from the list.',
  quoteServices: 'Choose at least one service from the list.',
  website: 'Enter your website address, like yourbrand.com.',
  answers: 'Answer at least the first question so we can price it properly.',
};

/** '+880 1732-508485', '০১৭৩২৫০৮৪৮৫' … → '01732508485', or null if it isn't a BD mobile number. */
function normalizeBdPhone(input) {
  if (input == null) return null;
  let s = String(input).replace(/[০-৯]/g, (d) => String(BN_DIGITS.indexOf(d))).replace(/\D/g, '');
  if (s.startsWith('880')) s = s.slice(2);
  else if (s.startsWith('88') && s.length === 13) s = s.slice(2);
  return /^01[3-9]\d{8}$/.test(s) ? s : null;
}

/** Dhaka → BD mobile as above. Other cities → E.164 ('+' and 8–15 digits), which needs the country code; else null. */
function normalizePhone(input, city) {
  if (!Object.hasOwn(CITY_CURRENCY, city)) return null;
  if (city === 'dhaka') return normalizeBdPhone(input);
  if (input == null) return null;
  const raw = String(input).trim();
  if (/[^\d\s()+.-]/.test(raw)) return null;
  const digits = raw.replace(/\D/g, '');
  let e164;
  if (raw.startsWith('+')) e164 = digits;
  else if (raw.startsWith('00')) e164 = digits.slice(2);
  else return null;
  return /^[1-9]\d{7,14}$/.test(e164) ? '+' + e164 : null;
}

/** Array, or comma-separated string → trimmed lowercase items, or null if it isn't one. */
function toList(v) {
  if (Array.isArray(v)) return v.map((x) => String(x).trim().toLowerCase()).filter(Boolean);
  if (typeof v === 'string') return v.split(',').map((x) => x.trim().toLowerCase()).filter(Boolean);
  return [];
}

/** Trim, collapse to null when empty, and cut to `max` characters (by code point, so emoji and Bangla stay whole). */
function clean(v, max) {
  if (v == null) return null;
  const s = String(v).replace(/\s+/g, (m) => (m.includes('\n') ? '\n' : ' ')).trim();
  if (!s) return null;
  const chars = [...s];
  return chars.length > max ? chars.slice(0, max).join('').trim() : s;
}

function normalizeWebsite(v) {
  const s = clean(v, 300);
  if (!s) return null;
  const withScheme = /^https?:\/\//i.test(s) ? s : 'https://' + s;
  try {
    const u = new URL(withScheme);
    if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+$/i.test(u.hostname) || /\s/.test(s)) return null;
    return withScheme.replace(/\/$/, '');
  } catch (_) { return null; }
}

function parseAnswers(v) {
  if (v == null || v === '') return null;
  let o = v;
  if (typeof v === 'string') { try { o = JSON.parse(v); } catch (_) { return null; } }
  if (!o || typeof o !== 'object' || Array.isArray(o) || !Object.keys(o).length) return null;
  const json = JSON.stringify(o);
  return json.length <= 8000 ? o : null;
}

/** → { ok: true, data } | { ok: false, errors } */
function validateLead(type, body) {
  body = body || {};
  if (!TYPES.includes(type)) return { ok: false, errors: { type: 'Unknown form.' } };
  const errors = {};

  const name = clean(body.name, 120);
  if (!name) errors.name = MSG.name;

  const isQuote = type === 'quote';
  const city = isQuote ? String(body.city == null ? '' : body.city).trim().toLowerCase() : null;
  if (isQuote && !Object.hasOwn(CITY_CURRENCY, city)) errors.city = MSG.city;
  const phone = isQuote ? normalizePhone(body.phone, city) : normalizeBdPhone(body.phone);
  if (!phone) errors.phone = isQuote && city !== 'dhaka' && !errors.city ? MSG.phoneIntl : MSG.phone;

  let email = clean(body.email, 190);
  if (email) {
    email = email.toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) errors.email = MSG.email;
  } else if (type === 'estimate') errors.email = MSG.emailRequired;

  const service = clean(body.service, 40);
  if (service && !SERVICE_KEYS.has(service)) errors.service = MSG.service;
  const budget = clean(body.budget, 20);
  if (budget && !BUDGET_KEYS.has(budget)) errors.budget = MSG.budget;

  let services = null, pack = null, cta = null;
  if (isQuote) {
    services = [...new Set(toList(body.services))];
    if (!services.length || services.some((k) => !QUOTE_SERVICES.includes(k))) errors.services = MSG.quoteServices;
    const p = clean(body.pack, 20);
    pack = p && PACKS.includes(p.toLowerCase()) ? p.toLowerCase() : null;
    const c = clean(body.cta, 30);
    cta = c && CTAS.has(c) ? c : null;
  }

  let website = null;
  if (type === 'audit' || body.website) {
    website = normalizeWebsite(body.website);
    if (!website && type === 'audit') errors.website = MSG.website;
  }

  let answers = null;
  if (type === 'estimate') {
    answers = parseAnswers(body.answers);
    if (!answers) errors.answers = MSG.answers;
  }

  if (Object.keys(errors).length) return { ok: false, errors };
  return {
    ok: true,
    data: {
      type, name, phone, email: email || null, service: service || null, budget: budget || null,
      message: clean(body.message, 2000), website, answers,
      source_page: clean(body.source_page, 300), utm_source: clean(body.utm_source, 120),
      utm_medium: clean(body.utm_medium, 120), utm_campaign: clean(body.utm_campaign, 120),
      referrer: clean(body.referrer, 300),
      ...(isQuote ? { city, currency: CITY_CURRENCY[city], pack, services, cta } : {}),
    },
  };
}

module.exports = { normalizeBdPhone, normalizePhone, CITY_CURRENCY, validateLead, TYPES, MSG, CTAS };
