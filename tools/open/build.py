#!/usr/bin/env python3
"""Build the "Open sign" homepage (concept 15).

A simple page with one strong hero: a shop sign hanging from a striped awning flips from
CLOSED to OPEN. Headline: "Open for business. Even online. Even at 2am."
Cream + tomato red palette. Reads tools/open/template.html, fills the %%TOKENS%% and writes
concepts/15-open-sign/index.html plus a byte copy at the repository root (index.html).
"""
import json
import pathlib
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'concepts' / '15-open-sign' / 'index.html'
COPY = ROOT / 'index.html'

RED, RED_INK, CREAM, INK, SAND = '#E8452C', '#C8361F', '#FFF6EC', '#1B1B1B', '#F3E3CF'
WA_NUMBER = '8801732508485'


def wa(msg):
    return f'https://wa.me/{WA_NUMBER}?text=' + urllib.parse.quote(msg, safe='!')


WA = wa('Hi Click & Grow! I’d like my business open online. Can you help?')
ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" '
         'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
TICK = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5" fill="none" stroke="currentColor" stroke-width="2.8" '
        'stroke-linecap="round" stroke-linejoin="round"/></svg>')
WA_ICO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 '
          '1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 '
          '2.1c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l2 '
          '.9c.3.2.5.2.5.4.1.1.1.7-.1 1.3z" fill="currentColor"/></svg>')
# the same cursor-in-a-square logo, recoloured for the new palette
LOGO = (f'<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="2" y="2" width="44" height="44" rx="11" fill="{RED}"/>'
        f'<path d="M13.6 11.2h-4M14.3 7.4l-2.9-2.9M17.6 7.1V3.4" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M17.6 11.4v23.9l5.7-5.5 4.1 8.6 4.2-2-4.1-8.5h7.9z" fill="{CREAM}" stroke="{CREAM}" stroke-width="1.2" stroke-linejoin="round"/></svg>')

# PLACEHOLDER prices until the owner confirms them
PRICES = {
    'starter': {'BDT': '৳18,000', 'GBP': '£149', 'AED': 'AED 659', 'USD': '$179'},
    'main': {'BDT': '৳35,000', 'GBP': '£279', 'AED': 'AED 1,279', 'USD': '$349'},
    'feast': {'BDT': '৳65,000', 'GBP': '£519', 'AED': 'AED 2,379', 'USD': '$649'},
}


# ------------------------------------------------------------------ hero: the sign
def bulbs(x0, y0, w, h, step=30):
    pts = []
    x = x0 + 18
    while x <= x0 + w - 18:
        pts += [(x, y0 + 12), (x, y0 + h - 12)]
        x += step
    y = y0 + 12 + step
    while y <= y0 + h - 12 - step / 2:
        pts += [(x0 + 12, y), (x0 + w - 12, y)]
        y += step
    return ''.join(f'<circle class="bulb" cx="{px:.0f}" cy="{py:.0f}" r="4.5"/>' for px, py in pts)


def sign_svg():
    x, y, w, h = 70, 120, 380, 190
    return (f'<svg class="sign" viewBox="0 0 520 400" role="img" aria-labelledby="signT">'
            f'<title id="signT">A shop sign hanging from a hook. It says OPEN, in red, with little lights around the edge.</title>'
            f'<ellipse class="sign-shadow" cx="260" cy="388" rx="150" ry="10" fill="{INK}" opacity=".08"/>'
            f'<g class="swing">'
            f'<path d="M260 24L120 {y + 4}M260 24L400 {y + 4}" stroke="{INK}" stroke-width="3.5" stroke-linecap="round" fill="none"/>'
            f'<circle cx="260" cy="22" r="9" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>'
            f'<g class="flip">'
            # OPEN face
            f'<g class="face open">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{RED}" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x + 14}" y="{y + 14}" width="{w - 28}" height="{h - 28}" rx="16" fill="none" stroke="{CREAM}" stroke-width="2.5" stroke-dasharray="2 8" stroke-linecap="round" opacity=".7"/>'
            f'<g class="bulbs" fill="#FFD66B">{bulbs(x, y, w, h)}</g>'
            f'<text x="260" y="{y + 122}" text-anchor="middle" class="sign-word">OPEN</text>'
            f'<text x="260" y="{y + 160}" text-anchor="middle" class="sign-sub">come in, we’re online</text></g>'
            # CLOSED face
            f'<g class="face closed">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{SAND}" stroke="{INK}" stroke-width="6"/>'
            f'<text x="260" y="{y + 118}" text-anchor="middle" class="sign-word closed-w">CLOSED</text>'
            f'<text x="260" y="{y + 158}" text-anchor="middle" class="sign-sub closed-s">back at 9. customers: gone at 9:01</text></g>'
            f'</g>'
            # little hours plate
            f'<g class="plate"><path d="M210 {y + h + 4}v22M310 {y + h + 4}v22" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="146" y="{y + h + 24}" width="228" height="44" rx="10" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="168" cy="{y + h + 46}" r="6" fill="#2BB673"/>'
            f'<text x="182" y="{y + h + 52}" class="plate-t" id="plateT">Open now</text></g>'
            f'</g></svg>')


# ------------------------------------------------------------------ sections
SERVICES = [
    ('web', 'Websites', 'A proper home for your business. Prices, photos, a WhatsApp button, and it looks right on every phone.'),
    ('shop', 'Online shops', 'Customers order and pay while you sleep. You wake up to orders, not forty “price?” messages.'),
    ('search', 'Google and SEO', 'So people searching “near me” find you, not the shop across the road. Set-up is free with every website.'),
    ('ads', 'Ads', 'Small budgets, spent carefully. We’d rather sell ten cakes than get ten thousand likes.'),
]
ICONS = {
    'web': f'<rect x="6" y="10" width="52" height="40" rx="7" fill="{CREAM}" stroke="{INK}" stroke-width="3.5"/><path d="M6 20h52" stroke="{INK}" stroke-width="3.5"/><circle cx="13" cy="15" r="2" fill="{RED}"/><circle cx="20" cy="15" r="2" fill="{INK}"/><rect x="14" y="27" width="22" height="6" rx="3" fill="{RED}"/><rect x="14" y="37" width="32" height="4" rx="2" fill="{INK}" opacity=".3"/>',
    'shop': f'<path d="M10 24h44l-4 28H14z" fill="{CREAM}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/><path d="M22 24c0-14 20-14 20 0" fill="none" stroke="{INK}" stroke-width="3.5"/><circle cx="32" cy="38" r="7" fill="{RED}"/><path d="M29 38l2.5 2.5 4-5" fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round"/>',
    'search': f'<circle cx="27" cy="27" r="15" fill="{CREAM}" stroke="{INK}" stroke-width="3.5"/><path d="M38 38l14 14" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><path d="M27 19c-5 0-8 3-8 8 0 6 8 12 8 12s8-6 8-12c0-5-3-8-8-8z" fill="{RED}"/><circle cx="27" cy="26" r="2.6" fill="{CREAM}"/>',
    'ads': f'<path d="M12 26l26-12v36L12 38z" fill="{RED}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/><rect x="6" y="24" width="8" height="16" rx="2" fill="{CREAM}" stroke="{INK}" stroke-width="3.5"/><path d="M18 40l4 12h6l-3-10" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/><path d="M46 24l8-4M47 32h9M46 40l8 4" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>',
}


def services_html():
    return ''.join(f'<li class="svc"><svg class="svc-ico" viewBox="0 0 64 64" aria-hidden="true">{ICONS[k]}</svg><h3>{t}</h3><p>{d}</p></li>' for k, t, d in SERVICES)


CHANGES = [('6 pm', 'Your door closes.', 'Your website stays open. People browse, read your prices and order.'),
           ('11 pm', 'Someone searches “near me”.', 'You show up on Google and Maps, with photos and opening hours.'),
           ('2 am', 'They’re ready to buy.', 'They order and pay. You see it with your morning tea.')]


def changes_html():
    return ''.join(f'<li class="ch"><p class="ch-t">{t}</p><h3>{a}</h3><p>{b}</p></li>' for t, a, b in CHANGES)


PLANS = [
    ('starter', 'Starter', 'A one-page website for businesses that currently live on Facebook.',
     ['One page with your prices and photos', 'WhatsApp button on every screen', 'Looks right on every phone', 'Live in about 7 days']),
    ('main', 'Shop', 'An online shop that takes orders and payments.',
     ['Up to 6 pages or 30 products', 'Online orders and payments', 'Google set-up included', 'Live in about 14 days']),
    ('feast', 'Everything', 'Shop, Google and ads. You approve, we do the rest.',
     ['Online shop, up to 200 products', 'Maps and search set-up', 'Ads set up and launched', 'A monthly report in plain words']),
]


def plans_html():
    cur = ''.join(f'<button type="button" data-cur="{c}" aria-pressed="{str(c == "USD").lower()}">{c}</button>' for c in ('USD', 'GBP', 'AED', 'BDT'))
    out = ''
    for k, name, desc, feats in PLANS:
        best = k == 'main'
        li = ''.join(f'<li>{TICK}<span>{f}</span></li>' for f in feats)
        out += (f'<article class="plan{" best" if best else ""}">' + ('<p class="tag">Best value</p>' if best else '')
                + f'<h3>{name}</h3><p class="plan-d">{desc}</p>'
                f'<p class="price"><span>from</span> <b data-price="{k}" data-placeholder>{PRICES[k]["USD"]}</b></p><ul>{li}</ul>'
                f'<a class="btn {"btn-red" if best else "btn-line"}" href="#quote" data-plan="{k}" data-alt="Good choice">{ARROW}<span>Choose {name}</span></a></article>')
    return f'<div class="cur" role="group" aria-label="Show prices in">{cur}</div>', f'<div class="plans">{out}</div>'


STEPS = [('Tell us about your business', 'Two minutes on the form or WhatsApp.'),
         ('Get a fixed quote', 'A clear price and a plan, agreed before any work starts.'),
         ('See it, then go live', 'You see the design first. We build it, you open. Pay in parts if you like.')]


def steps_html():
    return ''.join(f'<li class="step"><span class="n">{i + 1}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(STEPS))


FAQ = [
    ('How much does a website cost?', 'The plans above show where prices start. After a short chat you get a fixed quote, and once you say yes it doesn’t change.'),
    ('How long does it take?', 'A one-page site takes about a week. A full shop takes about two. Your quote has the actual date.'),
    ('I already have a website. Can you help?', 'Yes. Ask for a free check-up and we’ll tell you honestly what works, what doesn’t and what it might be costing you.'),
    ('Do I need to be in Bangladesh?', 'No. We’re a small remote team in Dhaka working with businesses in the UK, Europe, the Gulf, North America and Australia. Everything happens on WhatsApp, email and video calls.'),
    ('How do I pay?', 'Card, bank transfer or PayPal. bKash or Nagad if you’re in Bangladesh. You can split it into parts.'),
    ('Will my cousin be offended?', 'Probably. He can still come to the launch.'),
]


def faq_html():
    return ''.join(f'<details class="qa"><summary><span>{q}</span><i aria-hidden="true"></i></summary><div class="qa-a"><p>{a}</p></div></details>' for q, a in FAQ)


NEEDS = ['Website', 'Online shop', 'Google and SEO', 'Ads', 'Logo', 'Free check-up', 'Not sure yet']


def form_html():
    chips = ''.join(f'<label class="chip"><input type="checkbox" name="need" value="{n}"><span>{n}</span></label>' for n in NEEDS)
    return (f'<form class="qf" id="qf" novalidate><div id="qfBody">'
            f'<div class="err-sum" id="errSum" tabindex="-1" role="alert" hidden><b>A few things are missing:</b><ul></ul></div>'
            f'<div class="row2"><div class="fld"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" placeholder="Sadia…"><p class="err" id="e-name"></p></div>'
            f'<div class="fld"><label for="f-biz">Business name</label><input id="f-biz" name="shop" autocomplete="organization" placeholder="Sadia’s Bakes…"><p class="err" id="e-biz"></p></div></div>'
            f'<fieldset class="fld" id="needs"><legend>What do you need? <span class="opt">(pick any)</span></legend><div class="chips">{chips}</div><p class="err" id="e-need"></p></fieldset>'
            f'<div class="fld"><label for="f-contact">WhatsApp number or email</label><input id="f-contact" name="contact" autocomplete="email" spellcheck="false" autocapitalize="off" placeholder="So we can reply…"><p class="err" id="e-contact"></p></div>'
            f'<button class="btn btn-red big" type="submit" data-alt="Opening soon">{ARROW}<span>Get my fixed quote</span></button>'
            f'<p class="fine">Price agreed before we start. No pressure, no dinner-time calls.</p></div>'
            f'<div class="done" id="done" hidden tabindex="-1"><p class="done-sign">OPEN</p><h3 id="doneT">Message ready.</h3>'
            f'<p>This page is a preview, so nothing has been sent yet. Tap below to send it on WhatsApp and a real person will reply.</p>'
            f'<a class="btn btn-red" id="doneWa" href="{WA}" target="_blank" rel="noopener">{WA_ICO}<span>Send on WhatsApp</span></a></div></form>')


FACTS = ['This website has been open since you arrived. Not to brag.', 'No shop signs were flipped by hand in the making of this page.',
         'Our office plant has been “almost dead” for two years. Like most websites we fix.', 'We tried writing CLOSED on the footer. It felt wrong.']


def build():
    t = (HERE / 'template.html').read_text()
    rep = {'LOGO': LOGO, 'WA': WA, 'WA_ICO': WA_ICO, 'ARROW': ARROW, 'TICK': TICK, 'SIGN': sign_svg(), 'SERVICES': services_html(),
           'CHANGES': changes_html(), 'PLANS_CUR': plans_html()[0], 'PLANS': plans_html()[1], 'STEPS': steps_html(), 'FAQ': faq_html(), 'FORM': form_html(),
           'PRICES': json.dumps(PRICES, ensure_ascii=False), 'FACTS': json.dumps(FACTS, ensure_ascii=False)}
    for k, v in rep.items():
        t = t.replace(f'%%{k}%%', v)
    assert '%%' not in t, t[t.index('%%'):t.index('%%') + 40]
    for bad in ('—', '–'):
        assert bad not in t, f'dash {bad!r}'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(t)
    COPY.write_text(t)
    print(f'written {OUT.relative_to(ROOT)} and index.html ({len(t.encode()):,} bytes)')


if __name__ == '__main__':
    build()
