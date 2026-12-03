// Check harness for the "Send the signal" homepage.
// Usage: node tools/signal/check.js <d|m|s> [rm] [shot=/path/to/file.png]
//   d = 1440x900, m = 390x844, s = 360x780; rm = prefers-reduced-motion: reduce;
//   shot= saves a full-page screenshot of the page as loaded (before the scroll checks).
// Prints JSON {viewport, errors, overflow, height, screens, failed, ...} and exits 1 on any failed assertion.
// Without rm it also times the hero sequence on three fresh visits (one play, Replay mashed at 1.5 s and 2.0 s,
// and a load with the hero off screen), about 20 s more; with rm the hero must be "saved" at once with nothing running.
// The page file has no doctype/head on purpose (the publishing host wraps it), so it is served
// through route interception with the same wrapper, never via file://.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const FILE = path.join(ROOT, 'concepts/09-search-results/index.html');
const COPY = path.join(ROOT, 'index.html');
const VIEWPORTS = { d: { width: 1440, height: 900 }, m: { width: 390, height: 844 }, s: { width: 360, height: 780 } };
const args = process.argv.slice(2);
const which = args[0] || 'm';
const rm = args.includes('rm');
const shot = (args.find(a => a.startsWith('shot=')) || '').slice(5);
if (!VIEWPORTS[which]) { console.error('usage: node check.js <d|m|s> [rm] [shot=file.png]'); process.exit(2); }

const H1 = 'Stuck? Send the signal. We save you.';
const WA_NUMBER = '8801732508485';
const SECTIONS = ['top', 'villains', 'squad', 'origin', 'hire', 'faq', 'signal'];
const NAV = [['Villains', '#villains'], ['The squad', '#squad'], ['Hire a hero', '#hire'], ['FAQ', '#faq']];
const FOOT_LINE = 'No cousins were harmed. Dr. Almost-Done remains at large.';

const failed = [];
const ok = (cond, msg) => { if (!cond) failed.push(msg); return !!cond; };
const out = { viewport: which + (rm ? '-rm' : '') };

(async () => {
  const src = fs.readFileSync(FILE, 'utf8');
  // ---- static checks on the file itself
  ok(src.startsWith('<title>'), 'file must start at <title> (no doctype/head wrapper)');
  ok(!/<!doctype/i.test(src), 'file must not contain a doctype');
  ok(fs.existsSync(COPY) && fs.readFileSync(COPY, 'utf8') === src, 'root index.html must be a byte copy of the concept file');
  ok(/fonts\.googleapis\.com\/css2\?[^"]*family=Archivo:ital,wdth,wght@0,62\.\.125,400\.\.900;1,62\.\.125,400\.\.900/.test(src), 'Google Fonts link must load variable-width Archivo');
  ok(/fonts\.googleapis\.com\/css2\?[^"]*family=Bangers/.test(src), 'Google Fonts link must load Bangers');
  ok(/<section[^>]*\bid="top"[^>]*\bdata-state="saved"|<section[^>]*\bdata-state="saved"[^>]*\bid="top"/.test(src), 'hero section #top must carry data-state="saved" in markup (finished frame is the default)');
  ok(!/%%[A-Z0-9_]+%%/.test(src), 'no unreplaced %%TOKENS%%');

  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: VIEWPORTS[which], reducedMotion: rm ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push(m.text()); });
  const html = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + src;
  await page.route('http://local.test/', r => r.fulfill({ body: html, contentType: 'text/html; charset=utf-8' }));
  await page.goto('http://local.test/');
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);

  // ---- layout and content
  const info = await page.evaluate(({ SECTIONS, NAV }) => {
    const norm = s => (s || '').replace(/\s+/g, ' ').trim();
    const h1 = document.querySelector('h1');
    const r = el => { if (!el) return null; const b = el.getBoundingClientRect(); return { top: b.top + scrollY, bottom: b.bottom + scrollY, left: b.left, right: b.right, w: b.width, h: b.height }; };
    const wa = [...document.querySelectorAll('a[href*="wa.me"]')].map(a => a.href);
    const navLinks = [...document.querySelectorAll('header nav a')].map(a => [norm(a.textContent), a.getAttribute('href')]);
    const headBtn = document.querySelector('header a.btn');
    const hero = document.getElementById('top');
    const acts = hero && hero.querySelectorAll('.acts a');
    return {
      h1: h1 ? norm(h1.textContent) : null, h1Count: document.querySelectorAll('h1').length, h1Box: r(h1),
      scrollWidth: document.documentElement.scrollWidth, innerWidth, innerHeight,
      height: document.documentElement.scrollHeight,
      wa, navLinks,
      headBtn: headBtn ? [norm(headBtn.textContent), headBtn.getAttribute('href')] : null,
      sections: SECTIONS.filter(id => !document.getElementById(id)),
      heroState: hero ? hero.dataset.state : null,
      heroActs: acts ? [...acts].map(a => [norm(a.textContent), a.getAttribute('href')]) : [],
      scene: r(hero && hero.querySelector('.scene')),
      landers: hero ? hero.querySelectorAll('.lander').length : 0,
      saved: hero ? !!hero.querySelector('.sfx-saved') : false,
      signal: hero ? !!hero.querySelector('.signal') : false,
      foot: norm((document.querySelector('footer') || {}).textContent),
      dashes: (document.title + ' ' + document.body.innerText).match(/[–—]/g) || [],
      bar: !!document.querySelector('.pbar'),
      barLinks: [...document.querySelectorAll('.pbar a')].map(a => [norm(a.textContent), a.getAttribute('href')]),
      running: document.getAnimations().filter(a => a.playState === 'running').length,
      replay: (() => { const b = hero && hero.querySelector('button.replay'); if (!b) return null; const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return { w: r.width, h: r.height, shown: !b.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0, text: norm(b.textContent) }; })(),
      bangersOnly: [...document.querySelectorAll('body *')].filter(el => /Bangers/.test(getComputedStyle(el).fontFamily) && el.closest('.sfx, .sfx-saved') === null && !el.closest('svg')).length,
    };
  }, { SECTIONS, NAV });

  out.errors = errors;
  out.overflow = info.scrollWidth > info.innerWidth;
  out.height = info.height;
  out.screens = +(info.height / info.innerHeight).toFixed(2);
  out.waLinks = info.wa.length;
  out.landers = info.landers;
  out.running = info.running;

  ok(info.h1Count === 1, `exactly one h1 (found ${info.h1Count})`);
  ok(info.h1 === H1, `h1 text must be "${H1}" (got "${info.h1}")`);
  ok(!out.overflow, `no horizontal overflow (scrollWidth ${info.scrollWidth} > ${info.innerWidth})`);
  ok(info.wa.length > 0, 'at least one WhatsApp link');
  info.wa.forEach(h => { ok(h.includes(WA_NUMBER), `wa.me link must use ${WA_NUMBER}: ${h}`); ok(/[?&]text=./.test(h), `wa.me link must carry a prefilled message: ${h}`); });
  if (which === 'm') ok(out.screens <= 13.5, `phone length at most 13.5 screens (got ${out.screens})`);
  ok(info.sections.length === 0, `missing section ids: ${info.sections.join(', ')}`);
  ok(JSON.stringify(info.navLinks) === JSON.stringify(NAV), `header nav must be ${JSON.stringify(NAV)} (got ${JSON.stringify(info.navLinks)})`);
  ok(info.headBtn && info.headBtn[0] === 'Send the signal' && info.headBtn[1] === '#signal', `header button "Send the signal" -> #signal (got ${JSON.stringify(info.headBtn)})`);
  ok(info.heroActs.length === 2 && info.heroActs[0][0] === 'Send the signal' && info.heroActs[0][1] === '#signal', `hero primary button "Send the signal" -> #signal (got ${JSON.stringify(info.heroActs)})`);
  ok(info.heroActs.length === 2 && info.heroActs[1][0] === 'Call the hotline' && /wa\.me/.test(info.heroActs[1][1]), `hero second button "Call the hotline" -> WhatsApp (got ${JSON.stringify(info.heroActs)})`);
  ok(info.landers === 3, `three heroes landed in the hero frame (found ${info.landers})`);
  ok(info.saved, 'hero frame has the SAVED! sticker (.sfx-saved)');
  ok(info.signal, 'hero frame has the Cursor Signal (.signal)');
  ok(info.foot.includes(FOOT_LINE), `footer must say "${FOOT_LINE}"`);
  ok(info.dashes.length === 0, `no em or en dashes in visible copy (found ${info.dashes.length})`);
  ok(info.bangersOnly === 0, `Bangers is for sound-effect stickers only (${info.bangersOnly} other elements use it)`);
  ok(info.bar, 'phone bar (.pbar) exists');
  ok(info.barLinks.length === 2 && info.barLinks[0][0] === 'Hotline' && /wa\.me/.test(info.barLinks[0][1]) && info.barLinks[1][0] === 'Send the signal' && info.barLinks[1][1] === '#signal', `phone bar: Hotline (WhatsApp) + Send the signal (#signal) (got ${JSON.stringify(info.barLinks)})`);
  if (which !== 'd') {
    ok(info.h1Box && info.h1Box.bottom <= info.innerHeight, 'h1 fits in the first phone screen');
    ok(info.scene && info.scene.top < info.innerHeight - info.scene.h / 2, 'at least half of the hero scene is in the first phone screen');
  }
  if (rm) ok(info.running === 0, `reduced motion: zero running animations (found ${info.running})`);
  // the hero's state is read at runtime (dataset.state), not only from the markup
  out.heroState = info.heroState;
  if (rm) {
    ok(info.heroState === 'saved', `reduced motion: hero state is "saved" at once (got "${info.heroState}")`);
    ok(!info.replay || !info.replay.shown, 'reduced motion: no Replay button (there is nothing to replay)');
  } else {
    ok(['waiting', 'signal', 'swoop', 'saved'].includes(info.heroState), `hero state is one of waiting|signal|swoop|saved (got "${info.heroState}")`);
    ok(info.replay && info.replay.shown, 'hero has a visible Replay button (button.replay)');
    ok(info.replay && /^Replay\b/.test(info.replay.text), `Replay button text starts with "Replay" (got ${JSON.stringify(info.replay && info.replay.text)})`);
    ok(info.replay && info.replay.w >= 44 && info.replay.h >= 44, `Replay tap target at least 44x44 (got ${info.replay && Math.round(info.replay.w)}x${info.replay && Math.round(info.replay.h)})`);
    if (info.replay) {
      const focus = await page.evaluate(() => { const b = document.querySelector('#top button.replay'); b.focus(); const cs = getComputedStyle(b); const r = { fv: b.matches(':focus-visible'), style: cs.outlineStyle, width: parseFloat(cs.outlineWidth) }; b.blur(); return r; });
      ok(focus.fv && focus.style !== 'none' && focus.width >= 2, `Replay shows a visible focus ring (${JSON.stringify(focus)})`);
    }
  }

  if (shot) { await page.screenshot({ path: shot, fullPage: true }); out.shot = shot; }

  // ---- phone bar behaviour: hidden while the hero buttons show, shown after they scroll away, hidden over the form
  const barState = () => page.evaluate(() => { const b = document.querySelector('.pbar'); if (!b) return null; const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return { show: b.classList.contains('show'), onScreen: cs.display !== 'none' && cs.visibility !== 'hidden' && r.height > 0 && r.top < innerHeight - 4, inert: b.hasAttribute('inert') }; });
  const settle = () => page.waitForTimeout(rm ? 150 : 450);
  if (info.bar) {
    await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' })); await settle();
    const atTop = await barState();
    ok(!atTop.onScreen, 'phone bar hidden while the hero buttons are on screen');
    // scroll the hero buttons out of view; pad the page only while it is too short for the form to be off screen there
    await page.evaluate(() => {
      const acts = document.querySelector('#top .acts'); const target = acts.getBoundingClientRect().bottom + scrollY + 40;
      const formTop = document.getElementById('signal').getBoundingClientRect().top + scrollY;
      const need = target + innerHeight + 120 - formTop;
      if (need > 0) { const pad = document.createElement('div'); pad.id = 'check-pad'; pad.style.height = need + 'px'; document.getElementById('villains').appendChild(pad); }
      scrollTo({ top: target, behavior: 'instant' });
    });
    await settle();
    const past = await barState();
    if (which === 'd') ok(!past.onScreen, 'no phone bar on desktop');
    else ok(past.show && past.onScreen && !past.inert, 'phone bar shown after the hero buttons scroll away');
    await page.evaluate(() => { const f = document.getElementById('signal'); const r = f.getBoundingClientRect(); scrollTo({ top: r.top + scrollY - innerHeight / 3, behavior: 'instant' }); });
    await settle();
    const overForm = await barState();
    ok(!overForm.onScreen, 'phone bar hidden over the form (#signal)');
    await page.evaluate(() => { const p = document.getElementById('check-pad'); if (p) p.remove(); scrollTo({ top: 0, behavior: 'instant' }); });
    out.bar = { atTop: atTop.onScreen, past: past.onScreen, overForm: overForm.onScreen };
  }

  // ---- the hero sequence (fresh visits, timed from load): waiting -> signal -> swoop -> saved
  if (!rm) {
    const seq = ['waiting', 'signal', 'swoop', 'saved'];
    const dedupe = list => list.filter((s, i) => i === 0 || s !== list[i - 1]);
    // the off-screen variant pushes the hero below the first screen with a spacer, so it starts off screen at load
    await ctx.route('http://local.test/off', r => r.fulfill({ body: html.replace('<main id="main">', '<main id="main"><div id="check-spacer" style="height:300vh"></div>'), contentType: 'text/html; charset=utf-8' }));
    await ctx.route('http://local.test/', r => r.fulfill({ body: html, contentType: 'text/html; charset=utf-8' }));
    const visit = async (url = 'http://local.test/') => {
      const p = await ctx.newPage();
      p.on('pageerror', e => errors.push(e.message));
      // log every data-state change on the hero with its time (ms since navigation)
      await p.addInitScript(() => {
        window.__states = [];
        new MutationObserver(ms => ms.forEach(m => { if (m.target.id === 'top') window.__states.push([Math.round(performance.now()), m.target.dataset.state]); }))
          .observe(document, { subtree: true, attributes: true, attributeFilter: ['data-state'] });
      });
      await p.goto(url);
      const t0 = Date.now();
      return { p, until: ms => p.waitForTimeout(Math.max(0, t0 + ms - Date.now())), since: () => Date.now() - t0 };
    };
    // the frame as it stands vs the static final frame (every hero animation cancelled): landers, signal, SAVED!, bubbles, switch
    const frame = p => p.evaluate(() => {
      const hero = document.getElementById('top'), sc = hero.querySelector('.scene').getBoundingClientRect();
      const ls = [...hero.querySelectorAll('.lander')];
      const opac = el => { let o = 1; for (let e = el; e && e !== hero; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
      const vis = el => { const r = el.getBoundingClientRect(); const ix = Math.max(0, Math.min(r.right, sc.right) - Math.max(r.left, sc.left)); const iy = Math.max(0, Math.min(r.bottom, sc.bottom) - Math.max(r.top, sc.top)); return r.width > 0 && ix * iy >= .9 * r.width * r.height && opac(el) > .99 && getComputedStyle(el).visibility === 'visible'; };
      const keys = [...ls, ...hero.querySelectorAll('.signal, .sfx-saved, .bub, .switch')];
      const box = () => keys.map(el => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(v => Math.round(v)).join(',') + '@' + opac(el).toFixed(2); });
      const res = { state: hero.dataset.state, landers: ls.length, visible: ls.filter(vis).length, landerAnims: ls.flatMap(l => l.getAnimations({ subtree: true })).filter(a => a.playState === 'running').length, now: box() };
      hero.getAnimations({ subtree: true }).forEach(a => a.cancel());
      res.final = box();
      res.drift = res.now.map((v, i) => v === res.final[i] ? null : `${keys[i].getAttribute('class')}: ${v} vs ${res.final[i]}`).filter(Boolean);
      return res;
    });

    // 1) one visit: by 7 s the hero has played every beat in order and sits in the final frame
    {
      const v = await visit();
      await v.until(7000);
      const states = await v.p.evaluate(() => window.__states);
      const f = await frame(v.p);
      out.sequence = { states: states.map(s => s.join(':')), ...f, now: undefined, final: undefined };
      ok(f.state === 'saved', `7 s after load the hero is "saved" (got "${f.state}")`);
      ok(JSON.stringify(dedupe(states.map(s => s[1]))) === JSON.stringify(seq), `the hero plays waiting -> signal -> swoop -> saved once (got ${JSON.stringify(dedupe(states.map(s => s[1])))})`);
      ok(f.landers === 3 && f.visible === 3, `after the sequence exactly three heroes are visible (${f.visible} of ${f.landers})`);
      ok(f.drift.length === 0, `after the sequence the frame matches the static final frame (${f.drift.join(' | ')})`);
      await v.p.close();
    }
    // 2) mashing Replay at 1.5 s and 2.0 s: it restarts cleanly and still ends saved with exactly three heroes
    {
      const v = await visit();
      await v.until(1500);
      const tap = () => v.p.click('#top button.replay', { timeout: 1500 }).catch(() => failed.push(`could not click Replay at ${v.since()} ms`));
      await tap();
      await v.until(2000);
      const clickAt = await v.p.evaluate(() => performance.now());
      await tap();
      const right = await v.p.evaluate(() => document.getElementById('top').dataset.state);
      await v.until(9000);
      const states = await v.p.evaluate(() => window.__states);
      const after = dedupe(states.filter(s => s[0] >= clickAt - 5).map(s => s[1]));
      const f = await frame(v.p);
      out.replay = { states: states.map(s => s.join(':')), ...f, now: undefined, final: undefined };
      ok(right === 'waiting', `Replay restarts the sequence at "waiting" (got "${right}")`);
      ok(JSON.stringify(after) === JSON.stringify(seq), `after the second Replay the hero plays waiting -> signal -> swoop -> saved (got ${JSON.stringify(after)})`);
      ok(f.state === 'saved', `after mashing Replay the hero ends "saved" (got "${f.state}")`);
      ok(f.landers === 3 && f.visible === 3, `after mashing Replay exactly three heroes are visible (${f.visible} visible of ${f.landers})`);
      ok(f.landerAnims === 0, `after mashing Replay no hero is still moving (${f.landerAnims} running)`);
      ok(f.drift.length === 0, `after mashing Replay the frame matches the static final frame (${f.drift.join(' | ')})`);
      await v.p.close();
    }
    // 3) off screen at load: the sequence waits, then plays when the hero scrolls into view
    {
      const v = await visit('http://local.test/off');
      await v.until(2500);
      const held = await v.p.evaluate(() => { const h = document.getElementById('top'); return { state: h.dataset.state, running: h.getAnimations({ subtree: true }).filter(a => a.playState === 'running').length, states: window.__states.map(s => s[1]) }; });
      ok(!held.states.includes('signal') && held.running === 0, `off screen at load, the hero sequence waits (states ${JSON.stringify(held.states)}, ${held.running} running)`);
      const seenAt = await v.p.evaluate(() => { document.getElementById('top').scrollIntoView({ block: 'start', behavior: 'instant' }); return performance.now(); });
      await v.p.waitForTimeout(6000);
      const states = await v.p.evaluate(() => window.__states);
      const after = dedupe(states.filter(s => s[0] >= seenAt - 5).map(s => s[1]));
      out.offscreen = { held, after };
      ok(after.includes('signal') && after.includes('swoop') && after[after.length - 1] === 'saved', `scrolled into view, the hero plays and ends saved (got ${JSON.stringify(after)})`);
      await v.p.close();
    }
  }

  // ---- sections below the hero (tasks 3 to 6)
  const instant = y => page.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), y);
  {
    // villains: five wanted posters, each defeated once it has been on screen (at once with reduced motion)
    const ids = await page.$$eval('.villain', vs => vs.map(v => v.dataset.villain));
    ok(JSON.stringify(ids) === JSON.stringify(['almost-done', 'dm-for-price', 'spinner', 'invisible', 'bounce']), `five villain posters in order (got ${JSON.stringify(ids)})`);
    if (!rm) for (const id of ids) { await page.evaluate(id => { const v = document.querySelector(`.villain[data-villain="${id}"]`); scrollTo({ top: v.getBoundingClientRect().top + scrollY - innerHeight / 4, behavior: 'instant' }); }, id); await page.waitForTimeout(250); }
    await page.waitForTimeout(rm ? 100 : 1600);
    const defeated = await page.$$eval('.villain', vs => vs.filter(v => v.classList.contains('defeated')).length);
    out.villains = { count: ids.length, defeated };
    ok(defeated === 5, `all five villains defeated after scrolling past them (${defeated})`);
    // the squad and the origin story
    const squad = await page.$$eval('.hero-card', cs => cs.map(c => ({ name: c.querySelector('h3').textContent, power: !!(c.querySelector('.power') || {}).textContent, catch: !!(c.querySelector('.catch') || {}).textContent, gets: c.querySelectorAll('.gets li').length })));
    ok(JSON.stringify(squad.map(c => c.name)) === JSON.stringify(['Captain Pixel', 'The Speedster', 'Night Shift', 'Map Magnet', 'Megaphone']), `five hero cards in order (got ${JSON.stringify(squad.map(c => c.name))})`);
    ok(squad.every(c => c.power && c.catch && c.gets === 3), `every hero card has a power, a catchphrase and 3 "you get" items (${JSON.stringify(squad)})`);
    const subs = await page.$$eval('.origin .panel', ps => ps.map(p => ((p.querySelector('.sub') || {}).textContent || '').trim()));
    ok(subs.length === 4 && subs.every(Boolean), `four origin panels, each with a subtitle (got ${JSON.stringify(subs)})`);
    // hire a hero: utility belt and FAQ
    ok(await page.$$eval('.belt .pouch', x => x.length) === 4, 'utility belt has 4 pouches');
    const faqN = await page.$$eval('#faq details', x => x.length);
    ok(faqN >= 6, `FAQ has at least 6 entries (got ${faqN})`);
    await page.evaluate(() => document.querySelector('#faq summary').scrollIntoView({ block: 'center', behavior: 'instant' }));
    await page.click('#faq summary');
    ok(await page.$eval('#faq details', d => d.open), 'an FAQ entry opens on click');
    // plan buttons preselect the form budget
    await page.evaluate(() => document.querySelector('[data-pack="feast"]').scrollIntoView({ block: 'center', behavior: 'instant' }));
    await page.click('[data-pack="feast"]');
    ok(await page.$eval('input[name=budget][value=feast]', i => i.checked), '"Hire the Full Squad" preselects the Full Squad plan in the form');
    // the form: an empty send focuses the name and shows four errors
    await page.evaluate(() => document.getElementById('quote').scrollIntoView({ block: 'start', behavior: 'instant' }));
    await page.click('#send');
    const empty = await page.evaluate(() => ({ focus: document.activeElement && document.activeElement.id, errs: [...document.querySelectorAll('#quote .err')].filter(e => e.textContent.trim()).length, sum: document.querySelectorAll('#errSum li').length }));
    await page.click('#errSum li a'); ok(await page.evaluate(() => document.activeElement.id) === 'f-name', 'the first summary link moves focus to its field');
    ok(empty.focus === 'errSum' && empty.errs === 4 && empty.sum === 4, `empty send focuses the error summary listing 4 errors (${JSON.stringify(empty)})`);
    // a 40-character shop name wraps inside the signal banner and the sky
    const longName = 'Rahman Brothers Electronics and Mobiles!';
    await page.fill('#f-name', 'Sadia Islam'); await page.fill('#f-biz', longName);
    const fit = await page.evaluate(() => { const b = document.getElementById('signName').getBoundingClientRect(), l = document.querySelector('.sig-label').getBoundingClientRect(), s = document.querySelector('.sky').getBoundingClientRect(); return { inLabel: b.right <= l.right + .5 && b.left >= l.left - .5, inSky: l.right <= s.right + .5 && l.left >= s.left - .5, text: document.getElementById('signName').textContent }; });
    ok(longName.length === 40 && fit.text === longName && fit.inLabel && fit.inSky, `a 40-character shop name stays inside the signal banner (${JSON.stringify(fit)})`);
    // keyboard: Tab from the last field reaches the send button with a visible focus ring
    await page.focus('#f-note'); await page.keyboard.press('Tab');
    const ring = await page.evaluate(() => { const a = document.activeElement, cs = getComputedStyle(a); return { id: a.id, fv: a.matches(':focus-visible'), style: cs.outlineStyle, width: parseFloat(cs.outlineWidth) }; });
    ok(ring.id === 'send' && ring.fv && ring.style !== 'none' && ring.width >= 2, `Tab reaches the send button with a visible focus ring (${JSON.stringify(ring)})`);
    // a valid send shows SIGNAL RECEIVED and a WhatsApp link that carries the shop name
    await page.check('#needs input[value="Website"]'); await page.fill('#f-contact', '+44 7700 900123');
    await page.click('#send'); await page.waitForTimeout(1300);
    const done = await page.evaluate(() => { const d = document.getElementById('done'); return { shown: !d.hidden && d.getBoundingClientRect().height > 0, text: d.textContent, wa: (document.getElementById('doneWa') || {}).href || '' }; });
    ok(done.shown && /signal received/i.test(done.text), 'a valid send shows the SIGNAL RECEIVED card');
    ok(done.wa.includes('8801732508485') && decodeURIComponent(done.wa).includes(longName), `the WhatsApp link after sending carries the shop name (${done.wa})`);
  }
  // currency: guessed from the time zone, switchable, and still right when localStorage throws
  {
    const cur = async (tz, blockStorage) => {
      const c = await browser.newContext({ viewport: VIEWPORTS[which], timezoneId: tz, reducedMotion: rm ? 'reduce' : 'no-preference' });
      const p = await c.newPage(); const errs = [];
      p.on('pageerror', e => errs.push(e.message));
      if (blockStorage) await p.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); });
      await p.route('http://local.test/', r => r.fulfill({ body: html, contentType: 'text/html; charset=utf-8' }));
      await p.goto('http://local.test/'); await p.waitForTimeout(300);
      const first = await p.$eval('.plans [data-price="starter"]', e => e.textContent);
      let usd = null;
      if (!blockStorage) { await p.evaluate(() => document.querySelector('[data-cur="USD"]').scrollIntoView({ block: 'center', behavior: 'instant' })); await p.click('[data-cur="USD"]'); usd = await p.$eval('.plans [data-price="starter"]', e => e.textContent); }
      await c.close();
      return { first, usd, errs };
    };
    const london = await cur('Europe/London', false), blocked = await cur('Europe/London', true);
    out.currency = { london, blocked };
    ok(london.first === '£149', `with time zone Europe/London the first plan shows £149 (got ${london.first})`);
    ok(london.usd === '$179', `clicking $ USD shows $179 (got ${london.usd})`);
    ok(blocked.first === '£149' && blocked.errs.length === 0, `with localStorage blocked the guessed currency still shows and nothing errors (${JSON.stringify(blocked)})`);
  }

  if (errors.length) failed.push(`page errors: ${errors.join(' | ')}`);
  out.failed = failed;
  console.log(JSON.stringify(out, null, 2));
  await browser.close();
  process.exit(failed.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
