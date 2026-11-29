'use strict';
const { closeDb } = require('./helpers');
const { test, after } = require('node:test');
const assert = require('node:assert/strict');
const { pool } = require('../src/db');

after(closeDb);

test('schema has the new tables and lead columns', async () => {
  const [tables] = await pool.query(
    "SELECT table_name n FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name IN ('settings','proof_items','cta_events')");
  assert.deepEqual(tables.map((t) => t.n).sort(), ['cta_events', 'proof_items', 'settings']);

  const [cols] = await pool.query(
    "SELECT column_name n, column_type t FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'leads'");
  const names = cols.map((c) => c.n);
  for (const c of ['city', 'pack', 'services', 'cta', 'currency']) assert.ok(names.includes(c), 'leads.' + c);
  assert.match(cols.find((c) => c.n === 'type').t, /'quote'/);
});

test('seed script is idempotent and does not overwrite settings', async () => {
  const { seed } = require('../scripts/db-seed');
  await pool.query("DELETE FROM settings WHERE k IN ('seats_taken','prices')");
  await seed(pool);
  await pool.query("UPDATE settings SET v = '5' WHERE k = 'seats_taken'");
  await seed(pool);
  const [rows] = await pool.query('SELECT k, v FROM settings');
  const s = Object.fromEntries(rows.map((r) => [r.k, r.v]));
  assert.equal(s.seats_total, 6);
  assert.equal(s.seats_taken, 5);
  assert.equal(s.whatsapp_number, '');
  assert.deepEqual(s.prices.bdt, { web: 25000, shop: 45000, ads: 10000, seo: 12000, brand: 8000, care: 3000, singara: 18000, biryani: 35000, kacchi: 65000 });
  assert.equal(s.prices.gbp.web, 200);
  assert.equal(s.prices.aed.singara, 650);
  assert.equal(s.prices.usd.kacchi, 650);
  const [[p]] = await pool.query('SELECT COUNT(*) n, SUM(is_sample) s FROM proof_items');
  assert.equal(Number(p.n), 3);
  assert.equal(Number(p.s), 3);
});
