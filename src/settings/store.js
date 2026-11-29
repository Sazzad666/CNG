'use strict';
const { pool } = require('../db');
const { DEFAULTS, CURRENCIES, ITEMS } = require('./defaults');

const TTL_MS = 30e3;
let cache = null;
const clearCache = () => { cache = null; };

async function getSettings() {
  if (cache && cache.exp > Date.now()) return cache.value;
  const [rows] = await pool.query('SELECT k, v FROM settings');
  const r = Object.fromEntries(rows.map((x) => [x.k, x.v]));   // JSON columns arrive parsed
  const num = (v, d) => (Number.isFinite(Number(v)) && v !== null && v !== '' ? Number(v) : d);
  const prices = {};
  for (const c of CURRENCIES) prices[c] = { ...DEFAULTS.prices[c], ...((r.prices && r.prices[c]) || {}) };
  const value = {
    seats: { total: num(r.seats_total, DEFAULTS.seats_total), taken: num(r.seats_taken, DEFAULTS.seats_taken) },
    prices,
    whatsapp: typeof r.whatsapp_number === 'string' ? r.whatsapp_number : DEFAULTS.whatsapp_number,
    banner: typeof r.banner_text === 'string' ? r.banner_text : DEFAULTS.banner_text,
  };
  cache = { value, exp: Date.now() + TTL_MS };
  return value;
}

const WHOLE = /^\d+$/;

/** Takes flat form fields (seats_total, seats_taken, whatsapp, banner, price_<cur>_<item>). */
function validateSettings(p) {
  const errors = {};
  const str = (v) => (typeof v === 'string' ? v.trim() : '');
  const value = { seats: {}, prices: {}, whatsapp: '', banner: '' };

  const total = str(p.seats_total), taken = str(p.seats_taken);
  if (!WHOLE.test(total) || +total < 1 || +total > 50) errors.seats_total = 'Enter a whole number from 1 to 50.';
  else value.seats.total = +total;
  if (!WHOLE.test(taken)) errors.seats_taken = 'Enter a whole number, 0 or more.';
  else if (value.seats.total !== undefined && +taken > value.seats.total) errors.seats_taken = 'Taken seats can’t be more than total seats.';
  else value.seats.taken = +taken;

  for (const c of CURRENCIES) {
    value.prices[c] = {};
    for (const i of ITEMS) {
      const f = `price_${c}_${i}`, v = str(p[f]);
      if (!WHOLE.test(v) || +v < 1 || !Number.isSafeInteger(+v)) errors[f] = 'Enter a whole number above 0.';
      else value.prices[c][i] = +v;
    }
  }

  const wa = str(p.whatsapp).replace(/[\s-]/g, '');
  if (wa && !/^\+?\d{8,15}$/.test(wa)) errors.whatsapp = 'Use 8 to 15 digits, with an optional + at the start.';
  else value.whatsapp = wa;

  const banner = str(p.banner);
  if (banner.length > 140) errors.banner = 'Keep it to 140 characters or fewer.';
  else value.banner = banner;

  return Object.keys(errors).length ? { ok: false, errors } : { ok: true, value };
}

async function saveSettings(value, adminId) {
  const rows = [
    ['seats_total', value.seats.total], ['seats_taken', value.seats.taken],
    ['whatsapp_number', value.whatsapp], ['banner_text', value.banner], ['prices', value.prices],
  ];
  for (const [k, v] of rows) {
    await pool.query(
      'INSERT INTO settings (k, v, updated_by) VALUES (?, ?, ?) ON DUPLICATE KEY UPDATE v = VALUES(v), updated_by = VALUES(updated_by)',
      [k, JSON.stringify(v), adminId || null]);
  }
  clearCache();
}

module.exports = { getSettings, validateSettings, saveSettings, clearCache };
