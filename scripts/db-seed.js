'use strict';
// Loads default settings + sample proof items (idempotent, never overwrites). Usage: npm run db:seed
const fs = require('fs');
const path = require('path');

const sql = () => fs.readFileSync(path.join(__dirname, '..', 'database', 'seed-settings.sql'), 'utf8');

// Runs against an existing mysql2 pool/connection (multipleStatements not needed: split on blank line).
async function seed(conn) {
  const { DEFAULTS } = require('../src/settings/defaults');
  for (const [k, v] of Object.entries(DEFAULTS)) {
    await conn.query('INSERT IGNORE INTO settings (k, v) VALUES (?, ?)', [k, JSON.stringify(v)]);
  }
  for (const stmt of sql().split(/;\s*\n/).map((s) => s.trim()).filter((s) => s && !/^--[^\n]*$/.test(s))) {
    await conn.query(stmt.replace(/^--[^\n]*\n/, ''));
  }
}

module.exports = { seed };

if (require.main === module) {
  const mysql = require('mysql2/promise');
  const { db } = require('../src/config');
  (async () => {
    const conn = await mysql.createConnection({ ...db, charset: 'utf8mb4' });
    await seed(conn);
    await conn.end();
    console.log(`Seed ready in database "${db.database}".`);
  })().catch((e) => { console.error(e.message); process.exit(1); });
}
