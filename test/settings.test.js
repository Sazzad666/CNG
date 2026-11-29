'use strict';
const { resetDb, closeDb } = require('./helpers');
const { test, beforeEach, after } = require('node:test');
const assert = require('node:assert/strict');
const request = require('supertest');
const app = require('../server');
const { pool } = require('../src/db');
const { hash } = require('../src/admin/auth');
const settings = require('../src/settings/store');
const { DEFAULTS } = require('../src/settings/defaults');

const PASS = 'Correct-Horse-42';
const csrfOf = (html) => html.match(/name="_csrf" value="([^"]+)"/)[1];

async function login(agent) {
  const page = await agent.get('/admin/login');
  await agent.post('/admin/login').type('form').send({ username: 'sadia', password: PASS, _csrf: csrfOf(page.text) });
}

// Form body that mirrors the page's inputs; override fields per test.
function body(over = {}) {
  const b = { seats_total: '8', seats_taken: '3', whatsapp: '+8801711111111', banner: 'Open after closing' };
  for (const [cur, items] of Object.entries(DEFAULTS.prices)) for (const [k, v] of Object.entries(items)) b[`price_${cur}_${k}`] = String(v);
  return { ...b, ...over };
}

beforeEach(async () => {
  await resetDb();
  settings.clearCache();
  await pool.query('INSERT INTO admins (username, full_name, password_hash) VALUES (?, ?, ?)', ['sadia', 'Sadia Islam', await hash(PASS)]);
});
after(closeDb);

test('getSettings falls back to defaults when rows are missing', async () => {
  const s = await settings.getSettings();
  assert.deepEqual(s.seats, { total: 6, taken: 4 });
  assert.equal(s.prices.bdt.web, 25000);
  assert.equal(s.whatsapp, '');
});

test('staff can save seats and prices', async () => {
  const agent = request.agent(app);
  await login(agent);
  const page = await agent.get('/admin/settings');
  assert.equal(page.status, 200);
  const r = await agent.post('/admin/settings').type('form').send(body({ _csrf: csrfOf(page.text), price_bdt_web: '27000', price_usd_kacchi: '700' }));
  assert.equal(r.status, 303);
  assert.match(r.headers.location, /saved=1/);
  const s = await settings.getSettings();
  assert.deepEqual(s.seats, { total: 8, taken: 3 });
  assert.equal(s.prices.bdt.web, 27000);
  assert.equal(s.prices.usd.kacchi, 700);
  assert.equal(s.whatsapp, '+8801711111111');
  assert.equal(s.banner, 'Open after closing');
});

test('taken above total is rejected', async () => {
  const agent = request.agent(app);
  await login(agent);
  const page = await agent.get('/admin/settings');
  const r = await agent.post('/admin/settings').type('form').send(body({ _csrf: csrfOf(page.text), seats_total: '5', seats_taken: '9' }));
  assert.equal(r.status, 422);
  assert.ok(r.text.includes('Taken seats can’t be more than total seats.'));
  assert.match(r.text, /name="seats_taken"[^>]* value="9"/);
  assert.equal((await settings.getSettings()).seats.total, 6);
});

test('negative or non-number price is rejected', async () => {
  const agent = request.agent(app);
  await login(agent);
  const page = await agent.get('/admin/settings');
  const t = csrfOf(page.text);
  for (const bad of ['-5', 'abc', '0', '12.5', '']) {
    const r = await agent.post('/admin/settings').type('form').send(body({ _csrf: t, price_gbp_web: bad }));
    assert.equal(r.status, 422, bad);
    assert.match(r.text, /Enter a whole number above 0/);
  }
  assert.equal((await settings.getSettings()).prices.gbp.web, 200);
});

test('validateSettings checks whatsapp and banner', () => {
  assert.equal(settings.validateSettings(body({ whatsapp: '12ab' })).errors.whatsapp.length > 0, true);
  assert.equal(settings.validateSettings(body({ banner: 'x'.repeat(141) })).errors.banner.length > 0, true);
  assert.equal(settings.validateSettings(body({ whatsapp: '', banner: '' })).ok, true);
});

test('POST without CSRF is 403', async () => {
  const agent = request.agent(app);
  await login(agent);
  const r = await agent.post('/admin/settings').type('form').send(body());
  assert.equal(r.status, 403);
});

test('logged-out GET redirects to /admin/login', async () => {
  const r = await request(app).get('/admin/settings');
  assert.equal(r.status, 302);
  assert.equal(r.headers.location, '/admin/login');
});
