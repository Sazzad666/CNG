// HERO: a shop's day on fast-forward. At night the shutter is down, the street becomes a lock screen,
// orders keep arriving, and the shopkeeper snores behind the shutter. Ported from index.html (d6ac767).
import { scene, A, stop, OUT, INOUT, reduced } from './scene-kit.js';
import { fromBdt } from './city.js';

const NS = 'http://www.w3.org/2000/svg';
const $ = (s, r) => r.querySelector(s), $$ = (s, r) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const hero = document.getElementById('hero');
const art = hero && hero.querySelector('[data-scene="hero-day"]');
const stage = art && art.querySelector('.hp-scene');
// The server renders the final night frame (for no-JS and before the start); every run starts from the 10 AM template.
const start = document.getElementById('hero-start');
const TEMPLATE = start ? start.innerHTML : '';

// Two speeds: the day runs fast, the night (where the money is) gets more time.
const DAY = 4800, NIGHT = 4800, C = DAY + NIGHT;   // the last beat lands at ~9.1s; with the pulse it all ends by ~9.7s
const tt = (h) => (h <= 21 ? (h - 10) / 11 * DAY : DAY + (h - 21) / 9.5 * NIGHT);
const hAt = (ms) => (ms <= DAY ? 10 + ms / DAY * 11 : 21 + (ms - DAY) / NIGHT * 9.5);
const clock = (h) => { h = ((h % 24) + 24) % 24; const hh = Math.floor(h), mm = Math.floor((h - hh) * 6) * 10; return `${((hh + 11) % 12) + 1}:${String(mm).padStart(2, '0')} ${hh < 12 ? 'AM' : 'PM'}`; };
const MAX_CARDS = 2;
const ORDERS = [2400, 0, 2250, 0];   // sample orders in taka (one per note below)

const SKIN = ['#C98B5E', '#8C5A3C', '#F1C6A0', '#A86F4C'];
const SHIRT = ['#FF4F8B', '#13A8A0', '#2F5DFF', '#FFC72C', '#9B6BFF', '#E8283F', '#0E8A62'];
const BUYER = { dhaka: 'Rahima', london: 'Sarah', dubai: 'Fatima', ny: 'Mike' };
const ICON = {
  bag: '<svg viewBox="0 0 24 24"><path d="M5 8h14l-1.5 13h-11z" fill="#fff"/><path d="M9 8c0-5 6-5 6 0" fill="none" stroke="#fff" stroke-width="2"/></svg>',
  pay: '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="12" rx="3" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M3 10h18" stroke="#fff" stroke-width="2.2"/></svg>',
  star: '<svg viewBox="0 0 24 24"><path d="M12 3l2.7 5.8 6.3.7-4.7 4.3 1.3 6.2L12 16.9 6.4 20l1.3-6.2L3 9.5l6.3-.7z" fill="#fff"/></svg>',
};
const notes = ({ city, money }) => {
  const bd = city === 'dhaka', m = (b) => money(fromBdt(b));
  return [
    { t: '11:42 PM', app: 'Your shop', icon: 'bag', bg: '#006A4E', title: 'New order #1043', body: `2 × Katan silk · ${m(2400)}` },
    { t: '1:15 AM', app: bd ? 'bKash' : 'Card payments', icon: 'pay', bg: bd ? '#E2136E' : '#2F5DFF', title: 'Payment received', body: `${m(2400)} from ${BUYER[city] || 'Rahima'}` },
    { t: '3:08 AM', app: 'Your shop', icon: 'bag', bg: '#006A4E', title: 'New order #1044', body: `Cotton lawn, 5 yards · ${m(2250)}` },
    { t: '6:30 AM', app: 'Google', icon: 'star', bg: '#F2A600', title: 'New 5★ review', body: '“Ordered at 3am. It arrived by lunch!”' },
  ];
};
const noteHTML = (n) => `<li class="nt"><i style="background:${n.bg}" aria-hidden="true">${ICON[n.icon]}</i><span class="app">${esc(n.app)}<time>${n.t}</time></span><b>${esc(n.title)}</b><span class="body">${esc(n.body)}</span></li>`;
const totalOf = () => ORDERS.reduce((s, b) => s + (b ? fromBdt(b) : 0), 0);

function mk(tag, attrs = {}, parent, text) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text != null) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
function person(parent, i, flip) {
  const o = mk('g', { transform: 'translate(0 516) scale(1.15)' }, parent);
  const mv = mk('g', {}, o), bob = mk('g', {}, mv);
  const inner = mk('g', flip ? { transform: 'translate(44 0) scale(-1 1)' } : {}, bob);
  mk('use', { href: '#hp-p', width: 44, height: 110 }, inner);
  inner.style.color = SHIRT[i % SHIRT.length]; inner.style.setProperty('--skin', SKIN[i % SKIN.length]);
  const glow = mk('rect', { x: 24, y: 49, width: 7, height: 12, rx: 1.5, fill: '#5BF09A', opacity: 0 }, inner);
  return { mv, bob, glow, inner };
}
const bobbing = (p) => A(p.bob, [{ transform: 'translateY(0px)' }, { transform: 'translateY(-3px)' }], { duration: 320, iterations: Infinity, direction: 'alternate', easing: 'ease-in-out' });
function bubble(parent, x, y, text) {
  const size = 22, h = 44, w = text.length * size * 0.58 + 30, g = mk('g', {}, parent);
  mk('rect', { x: x - w / 2, y: y - h, width: w, height: h, rx: h / 2, fill: '#D7F2E4', stroke: '#1C1A17', 'stroke-width': 3 }, g);
  mk('text', { x, y: y - 14, 'text-anchor': 'middle', 'font-family': "'Inter Tight', sans-serif", 'font-weight': 600, 'font-size': size, fill: '#0A4D39' }, g, text);
  g.style.transformBox = 'fill-box'; g.style.transformOrigin = '50% 100%';
  A(g, [{ opacity: 0, transform: 'translateY(8px) scale(0.92)' }, { opacity: 1, transform: 'translateY(0px) scale(1)' }], { duration: 260 });
  A(g, [{ opacity: 1 }, { opacity: 0 }], { duration: 300, delay: 900, easing: 'ease', fill: 'forwards' }).onfinish = () => g.remove();
}
function shutter(r, open, instant) {
  const sh = $('.shutter', r), ins = $('.inside', r), bulbs = $$('.bulbs circle', r);
  if (instant) { sh.style.transform = open ? 'scaleY(0.04)' : 'none'; ins.style.opacity = open ? 1 : 0; bulbs.forEach((b) => { b.style.opacity = open ? 1 : 0.25; }); return; }
  stop(sh); stop(ins);
  A(sh, open ? [{ transform: 'scaleY(1)' }, { transform: 'scaleY(0.04)' }] : [{ transform: 'scaleY(0.04)' }, { transform: 'scaleY(1)' }], { duration: open ? 900 : 700, easing: INOUT });
  A(ins, open ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 1 }, { opacity: 0 }], { duration: 500, delay: open ? 100 : 300, easing: 'ease' });
  bulbs.forEach((b, i) => { stop(b); A(b, open ? [{ opacity: 0.25 }, { opacity: 1 }, { opacity: 0.4 }, { opacity: 1 }] : [{ opacity: 1 }, { opacity: 0.25 }], { duration: 500, delay: open ? 550 + i * 80 : 400, easing: 'linear' }); });
}
// Screen-reader caption: one polite line per beat (the live region stays outside the re-rendered stage).
const caption = (text) => { const s = art.querySelector('.hp-cap span'); if (s) s.textContent = text; };
const render = () => { stage.innerHTML = TEMPLATE; return stage; };

function final(ctx) {
  const { money } = ctx;
  const r = render();
  shutter(r, false, true);
  ['.night', '.stars', '.nwin', '.zzz'].forEach((s) => $(s, r).setAttribute('opacity', 1));
  $('.dim', r).setAttribute('opacity', 0.55); $('.sun', r).setAttribute('opacity', 0);
  const moon = $('.moon', r); moon.setAttribute('opacity', 1); moon.style.transform = 'translate(820px,84px)';
  $('.signsub', r).textContent = 'CLOSED · 6:30 AM';
  $('.lock-list', r).innerHTML = notes(ctx).slice(4 - MAX_CARDS).reverse().map(noteHTML).join('');
  $('.lock-time', r).textContent = '6:30 AM'; $('.hp-lock', r).style.opacity = 1;
  const total = totalOf();
  $('.earn-n', r).textContent = money(total); $('.hp-earn', r).style.opacity = 1;
  caption(`Overnight, while the shutter was down, the website took 2 orders worth ${money(total)} and a 5-star review.`);
}

async function play(ctx) {
  const { wait, money } = ctx;
  const r = render();
  const at = (h, fn) => wait(tt(h)).then(fn, () => {});
  const after = (ms, fn) => wait(ms).then(fn, () => {});
  const sub = $('.signsub', r), peds = $('.peds', r), lock = $('.hp-lock', r), list = $('.lock-list', r), ltime = $('.lock-time', r);
  const earn = $('.hp-earn', r), earnN = $('.earn-n', r), zzz = $('.zzz', r);
  let total = 0;
  // The total rolls up to each new figure instead of jumping (about 600ms, cubic ease-out per step).
  const rollTo = (v) => {
    const from = total, t1 = performance.now(); total = v;
    const step = (now) => { if (!earnN.isConnected) return; const k = Math.min(1, (now - t1) / 600), e = 1 - Math.pow(1 - k, 3); earnN.textContent = money(Math.round(from + (v - from) * e)); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };

  shutter(r, false, true);
  const t0 = performance.now();
  (async () => { try { for (let ms = 0; ms < C;) { await wait(130); ms = performance.now() - t0; const h = hAt(Math.min(ms, C)), hm = h % 24; sub.textContent = (hm >= 21 || hm < 10 ? 'CLOSED · ' : 'OPEN · ') + clock(h); } } catch (e) { /* cancelled */ } })();
  A($('.sun', r), [{ transform: 'translate(200px,100px)' }, { transform: 'translate(550px,62px)', offset: 0.35 }, { transform: 'translate(900px,100px)', offset: 0.75 }, { transform: 'translate(1070px,340px)' }], { duration: tt(19.5), easing: 'linear' });
  A($('.dusk', r), [{ opacity: 0 }, { opacity: 0.85 }, { opacity: 0 }], { duration: tt(20.5) - tt(17), delay: tt(17), easing: 'ease-in-out' });
  const nightKf = (v) => [{ opacity: 0 }, { opacity: v, offset: 0.14 }, { opacity: v }];  // night holds: the day ends on the money
  [$('.night', r), $('.stars', r), $('.nwin', r)].forEach((el) => A(el, nightKf(1), { duration: tt(30.5) - tt(19.5), delay: tt(19.5), easing: 'ease-in-out' }));
  A($('.dim', r), nightKf(0.55), { duration: tt(30.5) - tt(19.5), delay: tt(19.5), easing: 'ease-in-out' });
  A($('.moon', r), [{ opacity: 0, transform: 'translate(80px,190px)' }, { opacity: 1, transform: 'translate(260px,100px)', offset: 0.15 }, { opacity: 1, transform: 'translate(820px,84px)' }], { duration: tt(30.5) - tt(20), delay: tt(20), easing: 'linear' });

  caption('10 AM. You pull up the shutter.');
  after(150, () => shutter(r, true));
  const walk = (i, from, to, dur, delay, done) => {
    const p = person(peds, i, to < from); bobbing(p);
    A(p.mv, [{ transform: `translateX(${from}px)`, opacity: 0 }, { opacity: 1, offset: 0.1 }, { transform: `translateX(${to}px)`, opacity: 1 }], { duration: dur, delay, easing: 'linear' });
    after(delay + dur, () => { stop(p.bob); if (done) done(p); });
    return p;
  };
  const vanish = (p) => A(p.mv, [{ opacity: 1 }, { opacity: 0 }], { duration: 250, easing: 'ease' });
  walk(0, -60, 470, 2000, 300, vanish);
  walk(1, 1160, 600, 1800, 700, vanish);
  at(13, () => caption('Afternoon. A queue, and everyone’s on their phone.'));
  const spots = [330, 385, 680, 735, 275, 790];
  const crowd = spots.map((x, i) => walk(i + 2, x < 550 ? -80 - i * 40 : 1180 + i * 40, x, 1500, tt(12.5) + i * 140, (p) => A(p.glow, [{ opacity: 0 }, { opacity: 0.95 }], { duration: 200, easing: 'ease' })));
  [13.6, 14.6, 15.6, 16.6].forEach((h, k) => at(h, () => bubble(crowd[[0, 3, 1, 2][k]].mv, 22, -6, k % 2 ? 'Paid!' : 'Ordered!')));
  at(18.4, () => crowd.forEach((p, i) => {
    const x = spots[i], away = x < 550 ? -120 : 1220;
    stop(p.mv); p.inner.setAttribute('transform', x < 550 ? 'translate(44 0) scale(-1 1)' : ''); bobbing(p);
    A(p.mv, [{ transform: `translateX(${x}px)` }, { transform: `translateX(${away}px)` }], { duration: 1400, delay: i * 60, easing: 'linear' });
    after(1400 + i * 60, () => stop(p.bob));
  }));
  at(21, () => { shutter(r, false); caption('9 PM. You lock up and go home.'); });

  // Night: the dimmed street becomes a lock screen; each order lands on top and pushes the rest down together.
  at(22.4, () => {
    caption('Your website is still open.');
    ltime.textContent = '11:30 PM'; earnN.textContent = money(0); total = 0;
    A(lock, [{ opacity: 0 }, { opacity: 1 }], { duration: 400, easing: 'ease' });
    A(earn, [{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0px)' }], { duration: 320, delay: 200 });
    A(ltime, [{ opacity: 0, transform: 'scale(0.96)' }, { opacity: 1, transform: 'scale(1)' }], { duration: 400 });
  });
  // The joke: at 1 AM the shopkeeper is asleep behind the shutter, and the phone keeps pinging.
  at(25, () => A(zzz, [{ opacity: 0, transform: 'translateY(10px) scale(0.85)' }, { opacity: 1, transform: 'translateY(0px) scale(1)' }], { duration: 360 }));
  zzz.style.transformBox = 'fill-box'; zzz.style.transformOrigin = '50% 100%';
  const NOTES = notes(ctx);
  NOTES.forEach((note, k) => at([23.7, 25.2, 27.1, 29.5][k], () => {
    const before = new Map($$('.nt', list).map((el) => [el, el.getBoundingClientRect().top]));
    list.insertAdjacentHTML('afterbegin', noteHTML(note));
    const fresh = list.firstElementChild;
    const extra = $$('.nt', list)[MAX_CARDS];
    if (extra) { extra.remove(); before.delete(extra); }
    before.forEach((top, el) => { const dy = top - el.getBoundingClientRect().top; if (dy) A(el, [{ transform: `translateY(${dy}px)` }, { transform: 'translateY(0px)' }], { duration: 320 }); });
    A(fresh, [{ opacity: 0, transform: 'translateY(-14px) scale(0.97)' }, { opacity: 1, transform: 'translateY(0px) scale(1)' }], { duration: 360 });
    // the phone gives a small buzz with each one
    A(list, [{ transform: 'translateX(0px)' }, { transform: 'translateX(-3px)' }, { transform: 'translateX(3px)' }, { transform: 'translateX(-2px)' }, { transform: 'translateX(0px)' }], { duration: 260, easing: 'ease-in-out' });
    if (ORDERS[k]) { rollTo(total + fromBdt(ORDERS[k])); A(earn, [{ transform: 'scale(1)' }, { transform: 'scale(1.06)' }, { transform: 'scale(1)' }], { duration: 360 }); }
    ltime.textContent = note.t;
    if (k === 1) caption('After midnight. The orders keep coming.');
  }));
  await wait(tt(29.5) + 300);
  caption(`And a 5-star review before breakfast. ${money(totalOf())} earned after closing.`);
  // Ending: one pulse on the quote button.
  const cta = hero.querySelector('[data-pulse]');
  if (cta) await cta.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.04)' }, { transform: 'scale(1)' }], { duration: 280, easing: OUT }).finished.catch(() => {});
}

// The hero's words enter once on load (not on scroll); the picture is the scene itself.
if (hero && !reduced()) {
  [hero.querySelector('.eyebrow'), hero.querySelector('h1'), hero.querySelector('.lede'), hero.querySelector('.hero-cta')]
    .forEach((el, i) => A(el, [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'translateY(0px)' }], { duration: 500, delay: i * 60, fill: 'backwards' }));
}
if (stage) scene(art, { play, final });
