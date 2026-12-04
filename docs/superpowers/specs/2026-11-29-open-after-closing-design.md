# Click & Grow: "Open After Closing" Homepage Redesign

Date: 2026-11-29
Status: draft, for the client to edit

## 1. The idea in one line

A shop closes at 9 PM. Its website keeps selling until morning. Every section shows that in one funny
picture. Text is kept to a headline and one short line.

The tone is borrowed from artattackk.com: bold statements, cheeky jokes about the market, and an
agency that clearly has fun. The presentation is our own: a Dhaka shop street, drawn in our flat
illustration style, played as small scenes.

## 2. Who it sells to, and what they do

- **Buyer:** shop and small-brand owners in Dhaka first, plus Bangladeshi owners abroad (London,
  Dubai, New York). They decide on a phone, usually from Facebook or WhatsApp.
- **Main action:** "Get my free quote" (a short form). **Second action:** "Chat on WhatsApp".
- **Success:** more quote requests per visit, and more of them with a pack and budget chosen.

## 3. Rules for the whole page

- **Words:** each section has at most a 9-word headline and one line of up to 16 words. Button
  labels are a verb and an object. Jokes go in the pictures and speech bubbles, never in paragraphs.
- **Motion** (Emil Kowalski rules):
  - Easing: entrances use `cubic-bezier(.23,1,.32,1)`; movement on screen uses `cubic-bezier(.77,0,.175,1)`.
  - Timing: UI under 300ms; scenes under 10s that play once with a Replay control; staggers 40–80ms.
  - Avoid: scroll-jacking, pinning, fading every heading in on scroll, and endless loops on
    content. A scene starts the first time it is fully in view.
  - Reduced motion shows each scene's final frame, perfectly still.
- **Layout:** mobile first. On a 390px phone each scene sits directly under its headline, on the
  first screen of its section. Every tap target is at least 44px tall.
- **Honesty:** sample numbers and orders carry a "sample" flag in the data and are replaced from the
  admin before launch. The seat count is real and set from the admin.
- **Cities:** Dhaka, London, Dubai and New York change the prices, currency and a few words. The
  city is guessed from the visitor's time zone and can be changed.

## 4. Sections (in order)

| # | Section | Headline (draft) | Scene | The joke |
|---|---|---|---|---|
| 1 | Hero | Websites that take orders after you pull the shutter down. | The day runs 10 AM to 6:30 AM. The shutter opens, a queue forms, the shop closes, then the street turns into a lock screen as orders arrive and "Earned after closing" rolls up to ৳4,650. | The shopkeeper snores while the bKash pings keep coming. |
| 2 | Your search ends here | Two websites, one customer, five seconds. | Two phones race to load: the cousin's site spins, ours loads and takes the order. A tap replays it. | The cousin's site shows "Under construction since 2017". |
| 3 | Your cousin tried | Your cousin tried his best. | A 4-panel comic: Day 1 "Easy, bhai", Week 3 at a wedding, Month 2 moved to Toronto, Today the site is down. | Each panel is one line of dialogue. |
| 4 | The counter (services) | Everything a shop needs to sell online. | Six items on a shop counter: website, online shop, Facebook & Google ads, SEO, branding and a care plan. Hover or tap and each one plays a 2-second loop. Each shows a "from" price. | Each item has a price tag in the city's currency. |
| 5 | Night shift (proof) | Orders our clients got while asleep. | A wall of phone notifications, one per real client. They drop in once, then sit still. | The time stamps are 2 AM, 3 AM and 4 AM. |
| 6 | Packs | Pick a plate. | Three plates (Singara, Biryani, Kacchi) slide onto the table. Choosing one fills the quote form. | The "Most ordered" badge is a steam cloud. |
| 7 | Seats | One more, one more. | A CNG with 6 seats, some taken, and a conductor waving. Taken seats come from the admin. | The conductor shouts "Ar ekjon!". |
| 8 | Quote | Order a website like you order cha. | A 3-step slip: what (multi-pick), how big (budget slider with a tea cup that fills), and where to send it (name, phone, email optional). On send, a tea cup is stamped "Order received". | The cup gets fuller as the budget goes up. |
| 9 | FAQ and footer | Questions people ask over cha. | — | — |

## 5. Backend and admin

Built on the existing Express + EJS + MySQL app (`server.js`, `src/`, `views/`, `database/schema.sql`).

- **Leads:**
  - Add a fourth type, `quote`, for the homepage slip.
  - New fields: `city`, `pack`, `services` (JSON list), `cta` (which button opened the form) and `currency`.
  - Phone numbers outside Bangladesh are allowed when the city is not Dhaka.
- **Settings** (one row per key, edited in the admin):
  - `seats_total`, `seats_taken`;
  - `whatsapp_number`, `banner_text`;
  - the pack and service "from" prices per currency.
  - The homepage renders from these. There are no prices in the HTML.
- **Night shift wall:** a `proof_items` table (`client`, `label`, `amount`, `currency`, `time_label`,
  `is_sample`, `is_published`, `sort`). The admin adds, edits, orders and publishes items.
- **Click tracking:** `POST /api/events` records clicks on the quote and WhatsApp buttons by `cta`,
  `city` and `page`. It records no personal data and is rate limited. The dashboard counts them.
- **Admin pages** (staff login, CSRF and lockout are already built):
  - **Dashboard:**
    - leads this week and month;
    - leads by city and by pack;
    - button clicks against leads (a simple conversion rate);
    - seats left.
  - **Leads:** the existing inbox, plus filters for city, pack and type, and the new fields on the
    lead page. CSV export includes them.
  - **Shop settings:** seats, prices, WhatsApp number and banner. Changes show on the homepage
    right away.
  - **Night shift:** add, edit, order, publish or hide proof items. Sample items carry a visible tag.
  - **Admins:** add or remove staff and reset passwords (owner role only).

## 6. Quality gates

- `npm test` passes (node:test + supertest, with the separate test database).
- The design-taste-frontend gate passes on the homepage (`gate.mjs`, with copy-lint and
  consistency at 1440 and 390). Any waiver needs a written reason.
- Emil review: every animation is checked against section 3 (`review-animations` skill).
- Performance: the homepage under 200KB of JS and no layout shift from the scenes.

## 7. Not in this version

A blog, a Bangla version, online payment and a client login.
