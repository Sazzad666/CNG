'use strict';
const crypto = require('crypto');
const config = require('../config');

/** Salted SHA-256 of an address, so we can count per visitor without storing the IP itself. */
const ipHash = (ip) => crypto.createHash('sha256').update(config.sessionSecret + '|' + (ip || '')).digest('hex');

module.exports = { ipHash };
