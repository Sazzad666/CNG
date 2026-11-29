# "Open After Closing" Homepage, Backend and Admin: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the Click & Grow homepage as nine short, funny, animated scenes about a shop that keeps selling after closing. Back it with admin-editable seats, prices and proof, a homepage quote form, and click tracking.

**Architecture:**
- The existing Express + EJS + MySQL app (`server.js`, `src/`, `views/`) renders the homepage from the database.
- Each scene is one EJS partial plus one small ES module in `public/js/scenes/`. A scene starts the first time it is in view, plays once and offers Replay.
- New data lives in two tables (`settings`, `proof_items`) and new `leads` columns. The admin gets three new pages.

**Tech Stack:** Node 22, Express 4, EJS, MySQL/MariaDB (mysql2), Tailwind 3, Motion 14 (`motion` npm, served from `/vendor`), node:test + supertest.

**Spec:** `docs/superpowers/specs/2026-11-29-open-after-closing-design.md`

## Global Constraints

- Node `>=22`. No new runtime dependencies except what `package.json` already lists.
- **Copy:** at most 9 words per headline and 16 words per line under it. Buttons are a verb and an object. No exclamation marks outside speech bubbles.
- **Easing:** entrances `cubic-bezier(.23,1,.32,1)`; movement on screen `cubic-bezier(.77,0,.175,1)`.
- **Timing:** UI under 300ms; scenes under 10s, played once, with a 44px Replay button.
- **Never:** no pinning, scroll-jacking or fade-in-on-scroll headings. Hover effects only inside `@media (hover:hover) and (pointer:fine)`.
- **Reduced motion:** each scene's final frame, still, with all text visible.
- **Phones:** at 390px each scene sits under its headline on the first screen of its section. Tap targets are at least 44px. Nothing overflows sideways at 320px.
- **Cities:** `dhaka|london|dubai|ny` map to `bdt|gbp|aed|usd`. Prices come only from `settings`.
- **Admin:** every admin POST checks CSRF (`src/admin/auth.js csrf`) and requires staff login. Owner-only pages use the new `requireOwner`.
- **Tests:** run with `npm test` against the `cng_test` database (`test/helpers.js`). Each new table is added to `TABLES` in `resetDb`.

## Review Focus

1. **A London, Dubai or New York visitor sends a UK, UAE or US phone number.** Expected: it is accepted and saved in E.164 form (`+447…`). Today only BD numbers pass. Test in Task 2.
2. **The admin sets `seats_taken` higher than `seats_total`, or a price to text or a negative.** Expected: the form shows an error under that field and nothing is saved. Test in Task 3.
3. **A visitor double-taps "Send" on the quote slip.** Expected: one lead, not two. This uses `findRecentDuplicate` and the button disables while sending. Test in Task 2.
4. **No proof items are published.** Expected: the Night shift section is left out entirely, not shown empty. Test in Task 6.
5. **`/api/events` is flooded, or sent junk `cta` values.** Expected: unknown values are rejected with 400, and more than 60 a minute per IP get 429. Test in Task 4.

---

## File structure

| File | Responsibility |
|---|---|
| `database/schema.sql` | Adds `settings`, `proof_items` and `cta_events`; alters `leads` (type `quote`, plus `city`, `pack`, `services`, `cta`, `currency`). |
| `database/seed-settings.sql` | Default settings and sample proof items (`is_sample=1`). |
| `src/settings/store.js` | `getSettings()`, `saveSettings(patch, adminId)`, `validateSettings(patch)`. |
| `src/proof/store.js` | Proof item CRUD and `listPublished()`. |
| `src/events/routes.js` | `POST /api/events`. |
| `src/leads/validate.js` | Adds the `quote` type and international phones. |
| `src/admin/routes.js` | Adds the settings, night shift and admins pages, and the extended dashboard. |
| `src/pages/routes.js` | `/` renders `home-night` with settings and proof. |
| `views/home-night.ejs` + `views/night/*.ejs` | The nine section partials. |
| `public/js/scenes/*.js` | One module per scene, plus `scene-kit.js` (play once, Replay, reduced motion). |
| `public/js/quote-slip.js` | The 3-step slip, posting to `/api/leads`. |
| `views/admin/settings.ejs`, `proof.ejs`, `admins.ejs` | The new admin pages. |

---

### Task 1: Database: settings, proof, events and new lead fields

**Files:**
- Modify: `database/schema.sql`, `test/helpers.js` (add the 3 tables to `TABLES`)
- Create: `database/seed-settings.sql`
- Test: `test/schema.test.js`

**Interfaces:**
- Produces:
  - **settings:** table `settings(k VARCHAR(60) PK, v JSON, updated_by INT NULL, updated_at)`.
  - **proof_items:** table `proof_items(id, client VARCHAR(80), label VARCHAR(120), amount INT, currency CHAR(3), time_label VARCHAR(12), is_sample TINYINT, is_published TINYINT, sort INT)`.
  - **cta_events:** table `cta_events(id, cta VARCHAR(30), city VARCHAR(10), page VARCHAR(120), ip_hash CHAR(64), created_at)`.
  - **leads:** type ENUM gains `'quote'`. New columns: `city VARCHAR(10)`, `pack VARCHAR(20)`, `services JSON`, `cta VARCHAR(30)`, `currency CHAR(3)`.

- [ ] **Step 1: Write the failing test** `schema has the new tables and lead columns`. It queries `information_schema` and asserts:
  - `settings`, `proof_items` and `cta_events` exist;
  - `leads` has `city, pack, services, cta, currency`;
  - `leads.type` accepts `'quote'`.
- [ ] **Step 2:** Run `npm test -- --test-name-pattern="schema"`. Expected: FAIL.
- [ ] **Step 3:** Add the DDL with `CREATE TABLE IF NOT EXISTS` and `ALTER TABLE leads ADD COLUMN IF NOT EXISTS …`, so running it again is safe. Write the seed with these values:
  - seats: `seats_total=6`, `seats_taken=4`;
  - pack prices in BDT: singara 18000, biryani 35000, kacchi 65000;
  - service "from" prices in BDT: web 25000, shop 45000, ads 10000, seo 12000, brand 8000, care 3000;
  - GBP, AED and USD values converted at 0.008, 0.036 and 0.01, rounded to the nearest 5;
  - `whatsapp_number` blank;
  - three sample proof items, each with `is_sample=1`.
- [ ] **Step 4:** Run `npm run db:init` then `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat(db): settings, proof items, cta events and quote lead fields`.

### Task 2: Quote leads with international phones

**Files:**
- Modify: `src/leads/validate.js`, `src/leads/store.js insertLead`, `src/leads/routes.js`
- Test: `test/validate.test.js`, `test/leads.test.js`

**Interfaces:**
- Consumes: the `leads` columns from Task 1.
- Produces:
  - `normalizePhone(input: string, city: string) -> string|null`. Dhaka returns `01XXXXXXXXX` as now. Other cities return E.164 (`+` followed by 8–15 digits).
  - Type `quote` requires `name`, `phone`, `city` and at least one of `services`. `pack` is one of `singara|biryani|kacchi|null`.

- [ ] **Step 1:** Write these failing tests:
  - `quote from London accepts +44 7700 900123` → saved as `+447700900123`, `city='london'`, `currency='gbp'`.
  - `quote from Dhaka rejects +44 number` → 400 with the BD phone message.
  - `quote needs a service` → 400 `{ errors: { services } }`.
  - `double send within 2 minutes saves one quote`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. `currency` comes from `city` through one map, `CITY_CURRENCY`, in `validate.js`. The redirect is `/thank-you?type=quote`.
- [ ] **Step 4:** Run `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat(leads): homepage quote type and international phones`.

### Task 3: Settings store and admin "Shop settings" page

**Files:**
- Create: `src/settings/store.js`, `views/admin/settings.ejs`
- Modify: `src/admin/routes.js`, `views/admin/_top.ejs` (nav item)
- Test: `test/settings.test.js`

**Interfaces:**
- Produces:
  - `getSettings() -> Promise<{ seats:{total,taken}, prices:{bdt:{web,…,kacchi},gbp:{…},aed:{…},usd:{…}}, whatsapp:string, banner:string }>`. Results are cached for 30s and the cache is cleared on save.
  - `validateSettings(patch) -> { ok:true, value } | { ok:false, errors:{[field]:string} }`.
  - Routes: `GET /admin/settings` and `POST /admin/settings`.

- [ ] **Step 1:** Write these failing tests:
  - `staff can save seats and prices`: they appear in `getSettings()`.
  - `taken above total is rejected` → the page re-renders with `errors.seats_taken = 'Taken seats can’t be more than total seats.'`.
  - `negative or non-number price is rejected`.
  - `POST without CSRF is 403`.
  - `logged-out GET redirects to /admin/login`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement the page. It has three groups:
  - **Seats:** two number inputs.
  - **Prices:** a table with 9 items as rows and 4 currencies as columns. A "Fill from BDT" button suggests the other currencies.
  - **Contact:** WhatsApp number and banner text.

  Each error shows under its own field.
- [ ] **Step 4:** Run `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat(admin): shop settings for seats, prices and WhatsApp`.

### Task 4: Click tracking

**Files:**
- Create: `src/events/routes.js`, `public/js/cta-track.js`
- Modify: `server.js` (mount the route)
- Test: `test/events.test.js`

**Interfaces:**
- Produces: `POST /api/events` with body `{cta, city, page}` returns 204.
  - `cta` is one of `hero_quote|hero_whatsapp|pack_<id>|seats_quote|final_quote|bar_quote|bar_whatsapp`.
  - Anything else returns 400. More than 60 requests a minute per hashed IP returns 429.
- Produces: `cta-track.js` sends `navigator.sendBeacon('/api/events', …)` for every `[data-cta]` click.

- [ ] **Step 1:** Write these failing tests:
  - `valid cta is stored` (204 and 1 row);
  - `unknown cta is 400`;
  - `61st call in a minute is 429`;
  - `no name, phone or email columns exist on cta_events`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Reuse the IP hashing the leads routes already use.
- [ ] **Step 4:** Run `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: count quote and WhatsApp button clicks`.

### Task 5: Scene kit and the hero scene

**Files:**
- Create:
  - `public/js/scenes/scene-kit.js`
  - `public/js/scenes/hero-day.js`
  - `views/home-night.ejs`, `views/night/hero.ejs`
  - `src/styles/night.css` (imported in `input.css`)
- Modify: `src/pages/routes.js` (`/` renders `home-night` with `settings`, `proof` and `city`)
- Test: `test/home.test.js`

**Interfaces:**
- Consumes: `getSettings()` (Task 3).
- Produces:
  - `scene(el, { play(ctx) -> Promise<void>, final(ctx) -> void })`, where `ctx = { A, wait, money, city }`.
  - The scene starts when `el` is 60% in view, runs once and then shows `.replay`.
  - Under reduced motion it calls `final()` only.
  - It pauses (cancels and calls `final()`) when the tab is hidden.

- [ ] **Step 1:** Write these failing tests:
  - `home renders the hero headline and a 44px replay button`: check the HTML for the `h1` text and `.replay`.
  - `home shows the web price from settings in the visitor's currency`: with a London cookie, `£200` appears.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Move the hero from `index.html` (the version from commit `d6ac767`) into the kit:
  - **Timing:** the day runs fast, about 4.8s; the night runs slower, about 5.4s.
  - **Night:** up to 2 notification cards; "Earned after closing" rolls up to ৳4,650 in about 600ms with a cubic ease-out per step.
  - **Ending:** one pulse on the quote button.
  - **Phones:** the picture sits under the `h1`.
  - **The joke:** the shopkeeper's "Zzz" bubble appears at 1 AM.
- [ ] **Step 4:** Run `npm test`. Then run the gate on the rendered page: `node .claude/skills/design-taste-frontend/scripts/gate.mjs --start http://localhost:3000/ --kind service --category "websites, online shops and ads" --primary "Get my free quote"`. Expected: PASS, or OPEN with each waiver given a reason.
- [ ] **Step 5:** Commit `feat(home): scene kit and the open-after-closing hero`.

### Task 6: The other scenes (search race, cousin comic, counter, night shift, packs, seats)

**Files:**
- Create: `views/night/{search,cousin,counter,proof,packs,seats}.ejs` and `public/js/scenes/{race,comic,counter,proof,packs,seats}.js`
- Modify: `views/home-night.ejs`
- Test: `test/home.test.js`

**Interfaces:**
- Consumes: `scene()` (Task 5), `getSettings()`, and `listPublished()` (from `src/proof/store.js`, added here or in Task 7, whichever runs first).
- Produces: each pack button carries `data-cta="pack_<id>"` and `data-pack="<id>"`, which preselect the slip (Task 8).

- [ ] **Step 1:** Write these failing tests:
  - `night shift section is omitted when no proof is published`.
  - `published proof items render in sort order with a sample tag when is_sample=1`.
  - `seats show taken and free from settings`: 4 taken, 2 free.
  - `every section has one h2 of at most 9 words`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Build each scene to the spec's section 4 table, using the scene kit only.
  - **Race:** two phone frames. The cousin's spinner turns while ours paints in 3 steps (80ms stagger) and shows an order toast.
  - **Comic:** the panels enter one by one, 60ms apart, with an 8px rise. Each speech bubble is the only text.
  - **Counter:** each item's 2s loop plays on hover or tap only, never on its own. The price tag flips to the current currency in 200ms.
  - **Proof:** cards drop in once, 70ms apart, then sit still.
  - **Packs:** the plates slide in from the right with movement easing; choosing one scrolls to the slip.
  - **Seats:** taken seats fill in left to right; the conductor waves twice, then stops.
- [ ] **Step 4:** Run `npm test` and the gate (Task 5's command). Expected: PASS or OPEN with reasons.
- [ ] **Step 5:** Commit `feat(home): race, comic, counter, night shift, packs and seats scenes`.

### Task 7: Admin "Night shift" page (proof items)

**Files:**
- Create: `src/proof/store.js`, `views/admin/proof.ejs`
- Modify: `src/admin/routes.js`, `views/admin/_top.ejs`
- Test: `test/proof.test.js`

**Interfaces:**
- Produces:
  - `listAll()`, `listPublished()`, `saveItem(item, adminId) -> id`, `deleteItem(id)` and `move(id, dir:'up'|'down')`.
  - Routes `GET|POST /admin/proof` and `POST /admin/proof/:id/{delete,move}`.

- [ ] **Step 1:** Write these failing tests:
  - `staff can add, publish and reorder an item`.
  - `amount must be a whole number above 0`.
  - `time_label must look like 2:14 AM`.
  - `delete needs CSRF`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement a table with a live preview card on the right. Use the same card markup as the homepage, so the admin sees exactly what visitors will see.
- [ ] **Step 4:** Run `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat(admin): manage the night shift proof wall`.

### Task 8: The quote slip

**Files:**
- Create: `views/night/quote.ejs`, `public/js/quote-slip.js`
- Modify: `views/home-night.ejs`, and remove `views/partials/enquiry-form.ejs` from home only
- Test: `test/home.test.js` (markup), `test/leads.test.js` (the post is covered in Task 2)

**Interfaces:**
- Consumes: `POST /api/leads` with `type=quote` (Task 2), and `data-pack` from Task 6.
- Produces: a 3-step slip.
  1. **What:** multi-pick of the 6 services.
  2. **How big:** a budget slider; the tea cup fill follows the value.
  3. **Where to send it:** name, phone (with the city's country code), and email (optional).

- [ ] **Step 1:** Write these failing tests:
  - `slip has 3 fieldsets with visible labels and a progress of Step 1 of 3`.
  - `pack query preselects the matching services`: `/?pack=biryani` checks website and ads.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement:
  - **Validation:** each step checks itself before Next, with the error under its own field.
  - **Send:** the button disables and shows "Sending…".
  - **Success:** the "Order received" stamp (scale `.85` to `1` in 260ms, entrance easing), then the thank-you redirect.
  - **No JavaScript:** without JS it is one long form that still posts.
- [ ] **Step 4:** Run `npm test`. Then do a manual run on a 390px phone: fill in all 3 steps, send, and confirm the lead appears in `/admin/leads`.
- [ ] **Step 5:** Commit `feat(home): three-step quote slip`.

### Task 9: Admin dashboard, lead filters and staff management

**Files:**
- Modify:
  - `src/leads/store.js countsBy` (adds `byCity`, `byPack`, `ctaClicks`, `thisWeek`, `thisMonth`)
  - `views/admin/dashboard.ejs`, `views/admin/leads.ejs`, `views/admin/lead.ejs`
  - `src/admin/routes.js` (CSV columns)
  - `src/admin/auth.js` (adds `requireOwner`)
- Create: `views/admin/admins.ejs`; add `role ENUM('owner','staff') DEFAULT 'staff'` to `admins` in `schema.sql`
- Test: `test/admin.test.js`

**Interfaces:**
- Consumes: `cta_events` (Task 4) and the new lead fields (Task 2).
- Produces:
  - Dashboard numbers: leads this week and month, by city, by pack, clicks against leads per CTA, and seats left.
  - `/admin/leads?city=&pack=&type=quote` filters.
  - `/admin/admins` (owner only): add staff, deactivate staff and reset a password. Passwords use the existing `strongPassword` and `hash`.

- [ ] **Step 1:** Write these failing tests:
  - `dashboard shows quote count by city`.
  - `leads filter by pack returns only biryani`.
  - `CSV has city, pack, services, cta, currency columns`.
  - `staff cannot open /admin/admins (403)`.
  - `owner can add staff with a strong password; weak one shows the rule under the field`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. `scripts/create-admin.js` makes the first user an owner.
- [ ] **Step 4:** Run `npm test`. Expected: PASS.
- [ ] **Step 5:** Commit `feat(admin): dashboard by city and pack, filters, staff management`.

### Task 10: Audit and apply the recommendations

**Files:** whatever the audits flag, in `views/night/*`, `public/js/scenes/*` and `src/styles/night.css`.

- [ ] **Step 1:** Run the motion review with the `review-animations` skill on `public/js/scenes/`. Record each finding with its file and line in `docs/superpowers/audits/2026-11-29-motion.md`.
- [ ] **Step 2:** Run `copy-lint.mjs` on the rendered home page, then pass the flagged lines through the `humanizer` skill. Expected: 0 FAIL, and every WARN kept has a written reason.
- [ ] **Step 3:** Run the gate (Task 5's command) and `consistency.mjs --widths 1440,1024,820,768,390`. Expected: `GATE: PASS` or `GATE: OPEN` with waivers in `.taste-skill/waivers.json`.
- [ ] **Step 4:** Run `perf.mjs`. Expected: no FAIL rows, homepage JS under 200KB, CLS 0.
- [ ] **Step 5:** Fix every finding and re-run Steps 2–4 until they pass. Then commit `fix(home): apply motion, copy and layout audit findings`.
