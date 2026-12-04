'use strict';
const express = require('express');
const { CTAS } = require('../leads/validate');
const { ipHash } = require('../lib/ip-hash');
const { pool } = require('../db');

const router = express.Router();
const CITIES = new Set(['dhaka', 'london', 'dubai', 'ny']);

// Own counter: 60 clicks per minute per hashed address (one process; a restart clears it).
const LIMIT = 60, WINDOW = 60e3, hits = new Map();
function limited(key) {
  const now = Date.now();
  const list = (hits.get(key) || []).filter((t) => now - t < WINDOW);
  list.push(now);
  hits.set(key, list);
  if (hits.size > 5000) hits.delete(hits.keys().next().value);
  return list.length > LIMIT;
}

// navigator.sendBeacon with a string body arrives as text/plain; the global parser only reads JSON.
router.post('/api/events', express.text({ type: 'text/plain', limit: '2kb' }), async (req, res, next) => {
  try {
    const hash = ipHash(req.ip);
    if (limited(hash)) return res.status(429).json({ error: 'Too many requests' });
    let body = req.body;
    if (typeof body === 'string') { try { body = JSON.parse(body); } catch (_) { body = {}; } }
    if (!body || typeof body !== 'object') body = {};
    if (typeof body.cta !== 'string' || !CTAS.has(body.cta)) return res.status(400).json({ error: 'Unknown cta' });
    const city = typeof body.city === 'string' && CITIES.has(body.city) ? body.city : null;
    const page = (typeof body.page === 'string' ? body.page.trim().slice(0, 120) : '') || '/';
    await pool.query('INSERT INTO cta_events (cta, city, page, ip_hash) VALUES (?, ?, ?, ?)', [body.cta, city, page, hash]);
    res.status(204).end();
  } catch (e) { next(e); }
});

router._resetLimits = () => hits.clear();
module.exports = router;
