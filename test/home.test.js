'use strict';
const { resetDb, closeDb } = require('./helpers');
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const request = require('supertest');
const app = require('../server');
const { pool } = require('../src/db');
const { seed } = require('../scripts/db-seed');
const settings = require('../src/settings/store');
const { formatMoney } = require('../src/settings/money');

before(async () => { await resetDb(); await seed(pool); settings.clearCache(); });
after(closeDb);

const heroOf = (html) => html.slice(html.indexOf('id="hero"'), html.indexOf('</section>', html.indexOf('id="hero"')));

test('home renders the hero headline and a 44px replay button', async () => {
  const r = await request(app).get('/');
  assert.equal(r.status, 200);
  assert.match(r.text, /<h1[^>]*>Websites that <span[^>]*>take orders<\/span> after you pull the shutter down\.<\/h1>/);
  assert.equal((r.text.match(/<h1[\s>]/g) || []).length, 1);
  const hero = heroOf(r.text);
  assert.match(hero, /<button[^>]*class="[^"]*\breplay\b[^"]*"/);
  const css = await request(app).get('/css/night.css');
  assert.equal(css.status, 200);
  assert.match(css.text, /\.replay\{[^}]*min-height:44px/);
  assert.match(r.text, /<script type="module" src="\/js\/scenes\/hero-day\.js"><\/script>/);
  assert.equal((await request(app).get('/js/scenes/scene-kit.js')).status, 200);
});

test('home shows the web price from settings in the visitor\'s currency', async () => {
  const london = await request(app).get('/').set('Cookie', 'cg_city=london');
  assert.match(heroOf(london.text), /data-price="web"[^>]*>£200</);
  assert.match(london.text, /data-city="london" aria-pressed="true"/);
  const dhaka = await request(app).get('/');
  assert.match(heroOf(dhaka.text), /data-price="web"[^>]*>৳25,000</);
  const junk = await request(app).get('/').set('Cookie', 'cg_city=<script>');
  assert.match(heroOf(junk.text), /data-price="web"[^>]*>৳25,000</);
});

test('the hero shows seats left from settings and the CTA hooks', async () => {
  await pool.query("UPDATE settings SET v = '5' WHERE k = 'seats_taken'");
  settings.clearCache();
  const r = await request(app).get('/');
  const hero = heroOf(r.text);
  assert.match(hero, /<a href="#seats"[^>]*>1 seat left this month<\/a>/);
  assert.match(hero, /<a [^>]*href="#quote"[^>]*data-cta="hero_quote"/);
  assert.match(hero, /<a [^>]*href="https:\/\/wa\.me\/[^"]*"[^>]*data-cta="hero_whatsapp"/);
  assert.equal((r.text.match(/data-cta="hero_whatsapp"/g) || []).length, 1);
  assert.match(r.text, /<script src="\/js\/cta-track\.js" defer><\/script>/);
  await pool.query("UPDATE settings SET v = '4' WHERE k = 'seats_taken'");
  settings.clearCache();
});

test('without JavaScript the hero shows the final night frame with the total and the lock screen', async () => {
  const r = await request(app).get('/');
  const scene = r.text.slice(r.text.indexOf('<div class="hp-scene">'), r.text.indexOf('</div>', r.text.indexOf('class="hp-lock"')));
  assert.match(scene, /class="hp-lock"[^>]*style="opacity:1"/);
  assert.match(scene, /<b class="earn-n">৳4,650<\/b>/);
  assert.equal((scene.match(/<li class="nt">/g) || []).length, 2);
  assert.match(scene, /CLOSED · 6:30 AM/);
  assert.doesNotMatch(scene, /OPEN · 10:00 AM/);
  assert.match(scene, /class="zzz" opacity="1"/);
  // the 10 AM start state lives in a template that play() starts from
  assert.match(r.text, /<template id="hero-start">[\s\S]*OPEN · 10:00 AM[\s\S]*<\/template>/);
  const london = await request(app).get('/').set('Cookie', 'cg_city=london');
  assert.match(london.text, /<b class="earn-n">£40<\/b>/);
});

test('with no WhatsApp number in settings the buttons fall back to the site phone', async () => {
  const r = await request(app).get('/');
  const digits = require('../src/config').site.phoneHref.replace(/\D/g, '');
  assert.ok(digits.length > 6);
  const links = r.text.match(/href="https:\/\/wa\.me\/[^"]*"/g) || [];
  assert.ok(links.length >= 2);
  for (const l of links) assert.equal(l, `href="https://wa.me/${digits}"`);
});

test('prices are embedded as JSON for the city picker, with < escaped', async () => {
  const r = await request(app).get('/');
  const json = r.text.match(/<script type="application\/json" id="cg-prices">([\s\S]*?)<\/script>/);
  assert.ok(json, 'prices JSON present');
  const prices = JSON.parse(json[1]);
  assert.equal(prices.gbp.web, 200);
  assert.equal(prices.bdt.web, 25000);
  for (const c of ['dhaka', 'london', 'dubai', 'ny']) assert.match(r.text, new RegExp(`<button[^>]*data-city="${c}"`));
});

test('the new home does not load the garden layout', async () => {
  const r = await request(app).get('/');
  assert.match(r.text, /<link rel="stylesheet" href="\/css\/night\.css">/);
  assert.doesNotMatch(r.text, /\/css\/app\.css|garden\.js|gsap/);
  assert.ok(r.text.indexOf('<header') < r.text.indexOf('id="hero"'));
  assert.ok(r.text.lastIndexOf('<footer') > r.text.indexOf('id="hero"'));
});

test('formatMoney uses each currency\'s format', () => {
  assert.equal(formatMoney(25000, 'bdt'), '৳25,000');
  assert.equal(formatMoney(120000, 'bdt'), '৳1,20,000');
  assert.equal(formatMoney(200, 'gbp'), '£200');
  assert.equal(formatMoney(1620, 'aed'), 'AED 1,620');
  assert.equal(formatMoney(250, 'usd'), '$250');
  assert.equal(formatMoney(1000, 'usd'), '$1,000');
});

// Cross-page checks for the pages that keep the garden layout. '/' moved to the new home (ruling R9).
test('every enquiry opener still works without JavaScript', async () => {
  for (const url of ['/services/web-design', '/work']) {
    const r = await request(app).get(url);
    const openers = r.text.match(/<a [^>]*data-open-enquiry[^>]*>/g) || [];
    assert.ok(openers.length >= 2, url);
    for (const tag of openers) assert.match(tag, /href="(\/contact[^"]*|#cta|#plant)"/, tag);
  }
});

test('the enquiry panel and the mobile action bar are on every garden page', async () => {
  for (const url of ['/about', '/services']) {
    const r = await request(app).get(url);
    assert.match(r.text, /id="enquiry-panel"/, url);
    assert.match(r.text, /data-mobile-bar/, url);
  }
});
