// Scene kit: every scene on the page plays once, the first time it is 60% in view, then offers Replay.
// Reduced motion shows the final frame only. A hidden tab cancels the run and shows the final frame.
//   scene(el, { play(ctx) -> Promise<void>, final(ctx) -> void })
//   ctx = { A, wait, money, city }
import { getCity, formatMoney } from './city.js';

export const OUT = 'cubic-bezier(0.23, 1, 0.32, 1)';     // entrances
export const INOUT = 'cubic-bezier(0.77, 0, 0.175, 1)';  // movement on screen
export const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// WAAPI with sensible defaults. Easing on a multi-step effect goes on each step; on the effect it would warp the whole timeline.
export function A(el, kf, o = {}) {
  if (!el) return null;
  const opts = Object.assign({ fill: 'both', easing: OUT }, o);
  if (kf.length > 2 && opts.easing !== 'linear') { kf = kf.map((k) => Object.assign({ easing: opts.easing }, k)); opts.easing = 'linear'; }
  return el.animate(kf, opts);
}
export const stop = (el) => el && el.getAnimations().forEach((a) => a.cancel());

const CANCEL = Symbol('scene cancelled');

export function scene(el, { play, final }) {
  if (!el) return null;
  const replay = el.querySelector('.replay');
  let run = 0, state = 'idle';           // idle | running | done
  const pending = new Map();             // timer id -> reject

  const showReplay = (on) => { if (replay) replay.classList.toggle('on', on); };

  function cancel() {
    run++;
    pending.forEach((reject, id) => { clearTimeout(id); reject(CANCEL); });
    pending.clear();
    el.getAnimations({ subtree: true }).forEach((a) => a.cancel());
  }

  function ctxFor(id) {
    return {
      A,
      city: getCity(),
      money: (n) => formatMoney(n),
      // Resolves after ms; rejects as soon as this run is cancelled, so play() unwinds.
      wait: (ms) => new Promise((resolve, reject) => {
        if (id !== run) { reject(CANCEL); return; }
        const t = setTimeout(() => { pending.delete(t); resolve(); }, ms);
        pending.set(t, reject);
      }),
    };
  }

  // A normal finish leaves nothing behind: no pending waits, no endless animation.
  function settle() {
    pending.forEach((reject, id) => { clearTimeout(id); reject(CANCEL); });
    pending.clear();
    el.getAnimations({ subtree: true }).forEach((a) => { if (a.effect && a.effect.getTiming().iterations === Infinity) a.cancel(); });
  }

  function showFinal() {
    cancel();
    final(ctxFor(run));
    state = 'done';
    showReplay(!reduced());
  }

  async function start() {
    if (reduced()) { showFinal(); return; }
    cancel();
    const id = run;
    state = 'running';
    showReplay(false);
    try {
      await play(ctxFor(id));
      if (id === run) { settle(); state = 'done'; showReplay(true); }
    } catch (e) {
      if (e !== CANCEL) { console.error(e); if (id === run) showFinal(); }
    }
  }

  if (replay) replay.addEventListener('click', start);

  document.addEventListener('visibilitychange', () => { if (document.hidden && state === 'running') showFinal(); });

  // A new city: restart a running scene, refresh a finished or waiting one in place.
  document.addEventListener('cg:city', () => { if (state === 'running') start(); else if (state === 'done') showFinal(); });

  if (reduced()) showFinal();
  else if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      if (!entries.some((e) => e.isIntersecting)) return;
      io.disconnect();
      start();
    }, { threshold: 0.6 });
    io.observe(el);
  } else start();

  return { start, showFinal, get state() { return state; } };
}
