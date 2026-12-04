'use strict';
const { resetDb, closeDb } = require('./helpers');
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const app = require('../server');
const { pool } = require('../src/db');
const { seed } = require('../scripts/db-seed');
const settings = require('../src/settings/store');

let server, base, browser;
before(async () => {
  await resetDb(); await seed(pool); settings.clearCache();
  server = app.listen(0); base = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch();
});
after(async () => { await browser.close(); server.close(); await closeDb(); });

test('the hero scene plays once in under 10s, ends on the total, and leaves nothing running', async () => {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'Asia/Dhaka' });
  // Count timers set after the scene ends.
  await ctx.addInitScript(() => {
    window.__timers = 0;
    const st = window.setTimeout; window.setTimeout = function (...a) { window.__timers++; return st.apply(this, a); };
    const si = window.setInterval; window.setInterval = function (...a) { window.__timers++; return si.apply(this, a); };
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(base + '/');
  // Started: the sign runs the clock from 10 AM.
  await page.waitForFunction(() => /OPEN/.test(document.querySelector('.signsub').textContent) && !document.querySelector('.replay').classList.contains('on'));
  const t0 = Date.now();
  await page.waitForFunction(() => document.querySelector('.replay').classList.contains('on'), null, { timeout: 15000 });
  const took = Date.now() - t0;
  assert.ok(took <= 10000, `scene took ${took}ms`);
  assert.equal(await page.textContent('.earn-n'), '৳4,650');
  assert.equal(await page.locator('.nt').count(), 2);
  await page.waitForTimeout(1000);
  const left = await page.evaluate(() => {
    const before = window.__timers;
    return new Promise((res) => requestAnimationFrame(() => {
      const running = document.getAnimations().filter((a) => a.playState === 'running').length;
      const sign = document.querySelector('.signsub').textContent;
      // eslint-disable-next-line no-restricted-globals
      Promise.resolve().then(() => res({ running, sign, before }));
    }));
  });
  assert.equal(left.running, 0, 'no animation still running');
  await page.waitForTimeout(1000);
  assert.equal(await page.evaluate(() => window.__timers), left.before, 'no new timers after the end');
  assert.equal(await page.textContent('.signsub'), left.sign);
  assert.deepEqual(errors, []);
  await ctx.close();
});
