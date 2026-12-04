'use strict';
const { resetDb, closeDb } = require('./helpers');
const { test, beforeEach, after } = require('node:test');
const assert = require('node:assert/strict');
const request = require('supertest');
const app = require('../server');
const { pool } = require('../src/db');
const events = require('../src/events/routes');

beforeEach(async () => { await resetDb(); events._resetLimits(); });
after(closeDb);

test('valid cta is stored', async () => {
  const r = await request(app).post('/api/events').send({ cta: 'hero_quote', city: 'london', page: '/' });
  assert.equal(r.status, 204);
  assert.equal(r.text, '');
  const [rows] = await pool.query('SELECT * FROM cta_events');
  assert.equal(rows.length, 1);
  assert.equal(rows[0].cta, 'hero_quote');
  assert.equal(rows[0].city, 'london');
  assert.equal(rows[0].page, '/');
  assert.equal(rows[0].ip_hash.length, 64);
});

test('sendBeacon text/plain JSON body is accepted; bad city is stored as null', async () => {
  const r = await request(app).post('/api/events').set('Content-Type', 'text/plain;charset=UTF-8')
    .send(JSON.stringify({ cta: 'pack_kacchi', city: 'mars', page: ' /pricing ' }));
  assert.equal(r.status, 204);
  const [[row]] = await pool.query('SELECT * FROM cta_events');
  assert.equal(row.cta, 'pack_kacchi');
  assert.equal(row.city, null);
  assert.equal(row.page, '/pricing');
});

test('unknown cta is 400', async () => {
  const r = await request(app).post('/api/events').send({ cta: 'evil' });
  assert.equal(r.status, 400);
  assert.ok(r.body.error);
  const [[{ n }]] = await pool.query('SELECT COUNT(*) n FROM cta_events');
  assert.equal(n, 0);
});

test('61st call in a minute is 429', async () => {
  for (let i = 0; i < 60; i++) assert.equal((await request(app).post('/api/events').send({ cta: 'bar_quote' })).status, 204);
  assert.equal((await request(app).post('/api/events').send({ cta: 'bar_quote' })).status, 429);
});

test('no name, phone or email columns exist on cta_events', async () => {
  const [cols] = await pool.query("SELECT column_name c FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'cta_events'");
  const names = cols.map((c) => c.c.toLowerCase());
  for (const bad of ['name', 'phone', 'email']) assert.ok(!names.some((n) => n.includes(bad)), bad);
});
