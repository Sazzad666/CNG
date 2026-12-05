#!/usr/bin/env python3
"""Build the "What is this?" homepage (concept 14).

Reads tools/wit/template.html, replaces every %%TOKEN%% with generated markup (inline SVG
drawings, copy, links) and writes concepts/14-what-is-this/index.html plus a byte copy at the
repository root (index.html).

The joke: every business owner has stared at something they paid for and said "what is this?".
Each section borrows a meme format everyone knows (expectation vs reality, nobody vs customers at
2am, reject vs approve, how it started vs how it's going), redrawn with our own characters.
No meme images are used.
"""
import json
import pathlib
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'concepts' / '14-what-is-this' / 'index.html'
COPY = ROOT / 'index.html'

GREEN, GREEN_D, SUN, INK, PAPER = '#006A4E', '#004D38', '#FFC72C', '#1C1A17', '#FFFBF2'
PINK, SKY, SKIN, HAIR = '#EE4266', '#5AB8F0', '#C98B5E', '#2B211C'

WA_NUMBER = '8801732508485'


def wa(msg):
    return f'https://wa.me/{WA_NUMBER}?text=' + urllib.parse.quote(msg, safe='!')


WA = wa('Hi Click & Grow! My website is a "what is this?". Can you help?')
WA_ROAST = wa('Hi Click & Grow! Please roast my website for free. Here is the link: ')
ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" '
         'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
WA_ICO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 '
          '1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 '
          '2.1c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l2 '
          '.9c.3.2.5.2.5.4.1.1.1.7-.1 1.3z" fill="currentColor"/></svg>')
TICK = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5" fill="none" stroke="currentColor" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round"/></svg>')
LOGO = ('<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="2" y="2" width="44" height="44" rx="11" fill="#006A4E"/>'
        '<g class="clk"><path d="M13.6 11.2h-4M14.3 7.4l-2.9-2.9M17.6 7.1V3.4" fill="none" stroke="#FFC72C" stroke-width="2.6" stroke-linecap="round"/></g>'
        '<path class="cur" d="M17.6 11.4v23.9l5.7-5.5 4.1 8.6 4.2-2-4.1-8.5h7.9z" fill="#FFFBF2" stroke="#FFFBF2" stroke-width="1.2" stroke-linejoin="round"/></svg>')

CURRENCIES = [('USD', '$'), ('GBP', '£'), ('AED', 'AED'), ('BDT', '৳')]
# PLACEHOLDER prices until the owner confirms them (same figures as concept 09)
PRICES = {
    'starter': {'BDT': '৳18,000', 'GBP': '£149', 'AED': 'AED 659', 'USD': '$179'},
    'main': {'BDT': '৳35,000', 'GBP': '£279', 'AED': 'AED 1,279', 'USD': '$349'},
    'feast': {'BDT': '৳65,000', 'GBP': '£519', 'AED': 'AED 2,379', 'USD': '$649'},
}


# ------------------------------------------------------------------ the owner (our only recurring character)
FACES = {
    'what': (f'<path d="M57 64l15-7M89 60l15 5" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<circle cx="66" cy="83" r="5.5" fill="#fff" stroke="{INK}" stroke-width="2.5"/><circle cx="66" cy="84" r="2.4" fill="{INK}"/>'
             f'<circle cx="96" cy="83" r="5.5" fill="#fff" stroke="{INK}" stroke-width="2.5"/><circle cx="96" cy="84" r="2.4" fill="{INK}"/>'
             f'<ellipse cx="82" cy="104" rx="5.5" ry="7.5" fill="{INK}"/>'),
    'happy': (f'<path d="M58 66q7-6 15-1M89 65q8-5 15 1" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M60 86q6-7 12 0M90 86q6-7 12 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M67 98q15 16 30 0z" fill="#7A2B2B" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'),
    'nope': (f'<path d="M58 70l15 2M89 72l15-2" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M60 85h12M90 85h12" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M72 106q10-7 20 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'),
    'sleep': (f'<path d="M60 84q6 6 12 0M90 84q6 6 12 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
              f'<circle cx="82" cy="104" r="3.5" fill="{INK}"/>'),
    'smug': (f'<path d="M58 64q7-5 15 0M89 68l15-2" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M60 86q6-6 12 0M90 86q6-6 12 0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M70 101q14 9 26-3" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'),
}


def owner(faces=('what',), arm=None, cls='owner', vb='0 0 160 200', label=None):
    """The shop owner. Several faces can be stacked; the page script shows one at a time (.f-<name>)."""
    arms = {
        None: '',
        'raise': (f'<path d="M118 152q22-18 26-46" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
                  f'<path d="M118 152q22-18 26-46" fill="none" stroke="{GREEN}" stroke-width="9" stroke-linecap="round"/>'
                  f'<rect x="130" y="76" width="26" height="32" rx="10" fill="{SKIN}" stroke="{INK}" stroke-width="3"/>'),
        'point': (f'<path d="M118 154q24-4 34-22" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
                  f'<path d="M118 154q24-4 34-22" fill="none" stroke="{GREEN}" stroke-width="9" stroke-linecap="round"/>'
                  f'<circle cx="152" cy="128" r="10" fill="{SKIN}" stroke="{INK}" stroke-width="3"/>'
                  f'<path d="M156 122l14-10" stroke="{INK}" stroke-width="9" stroke-linecap="round"/><path d="M156 122l14-10" stroke="{SKIN}" stroke-width="4" stroke-linecap="round"/>'),
        'shrug': (f'<path d="M42 156q-22-8-28-30M118 156q22-8 28-30" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
                  f'<path d="M42 156q-22-8-28-30M118 156q22-8 28-30" fill="none" stroke="{GREEN}" stroke-width="9" stroke-linecap="round"/>'
                  f'<circle cx="14" cy="124" r="9" fill="{SKIN}" stroke="{INK}" stroke-width="3"/><circle cx="146" cy="124" r="9" fill="{SKIN}" stroke="{INK}" stroke-width="3"/>'),
    }
    face_svg = ''.join(f'<g class="f f-{f}"{"" if i == 0 else " opacity=\"0\""}>{FACES[f]}</g>' for i, f in enumerate(faces))
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="{vb}" {aria}>'
            f'<path d="M28 202c0-46 22-70 54-70s54 24 54 70z" fill="{GREEN}" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M62 140h40v62H62z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/><path d="M70 160h24" stroke="{SUN}" stroke-width="5" stroke-linecap="round"/>'
            f'<rect x="72" y="110" width="20" height="26" fill="{SKIN}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="45" cy="86" r="8" fill="{SKIN}" stroke="{INK}" stroke-width="3"/><circle cx="119" cy="86" r="8" fill="{SKIN}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="82" cy="82" r="37" fill="{SKIN}" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M45 78c-2-30 22-44 42-41 20 2 34 18 32 40-9-13-23-17-38-15-15 1-27 7-36 16z" fill="{HAIR}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<ellipse cx="60" cy="96" rx="6" ry="3.5" fill="{PINK}" opacity=".35"/><ellipse cx="104" cy="96" rx="6" ry="3.5" fill="{PINK}" opacity=".35"/>'
            f'{face_svg}{arms[arm]}</svg>')


# ------------------------------------------------------------------ hero: the cursed website, and the fixed one
def hero_scene():
    rb = (f'<defs><linearGradient id="rb" x1="0" x2="1"><stop offset="0" stop-color="#FF3B3B"/><stop offset=".25" stop-color="#FFB800"/>'
          f'<stop offset=".5" stop-color="#3BD16F"/><stop offset=".75" stop-color="#2F8CFF"/><stop offset="1" stop-color="#C13BFF"/></linearGradient>'
          f'<linearGradient id="bev" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF7AE0"/><stop offset="1" stop-color="#3A5BFF"/></linearGradient>'
          f'<pattern id="haz" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="11" height="22" fill="{INK}"/><rect x="11" width="11" height="22" fill="{SUN}"/></pattern>'
          f'<clipPath id="mq"><rect x="62" y="150" width="476" height="30"/></clipPath><clipPath id="win"><rect x="42" y="74" width="516" height="374" rx="4"/></clipPath></defs>')
    cursed = [
        # (id, rotation, svg)
        ('wordart', -3, f'<text x="300" y="128" text-anchor="middle" class="wordart" fill="url(#rb)" stroke="{INK}" stroke-width="1.5">WELCOME 2 MY WEBSITE!!!</text>'),
        ('marquee', 0, f'<rect x="62" y="150" width="476" height="30" fill="{SUN}" stroke="{INK}" stroke-width="2"/>'
                       f'<g clip-path="url(#mq)"><text class="mq-t" x="66" y="171">★ BEST PRICES ★ DM FOR PRICE ★ BEST PRICES ★ DM FOR PRICE ★ BEST PRICES ★ DM FOR PRICE ★ BEST PRICES ★ DM FOR PRICE ★</text></g>'),
        ('broken', -2, f'<rect x="66" y="196" width="200" height="132" fill="#E8E8E8" stroke="#9A9A9A" stroke-width="2" stroke-dasharray="6 5"/>'
                       f'<g transform="translate(150 236)"><rect width="32" height="28" fill="#fff" stroke="#888" stroke-width="2"/><path d="M4 22l8-9 6 6 4-4 6 7" fill="none" stroke="#3BD16F" stroke-width="2.5"/><path d="M24 0l-6 14 6 14" fill="none" stroke="#E33" stroke-width="2.5"/></g>'
                       f'<text x="166" y="296" text-anchor="middle" class="tiny">img_final_FINAL2.jpg</text>'),
        ('construct', 7, f'<rect x="352" y="196" width="184" height="58" fill="url(#haz)" stroke="{INK}" stroke-width="3"/>'
                         f'<rect x="364" y="210" width="160" height="30" fill="{SUN}" stroke="{INK}" stroke-width="2"/><text x="444" y="231" text-anchor="middle" class="uc">UNDER CONSTRUCTION</text>'),
        ('lorem', 1, f'<text x="290" y="286" class="lorem">Lorem ipsum dolor sit amet,</text><text x="290" y="306" class="lorem">consectetur adipiscing elit.</text>'
                     f'<text x="290" y="326" class="lorem it">(write something about us here)</text>'),
        ('spinner', 0, f'<g transform="translate(486 316)"><path d="M-26 -30L0 0M26 -30L0 0M-34 4L0 0M34 4L0 0" stroke="#BBB" stroke-width="1.2"/>'
                       f'<path d="M-13 -15q13 5 26 0M-20 -22q20 8 40 0" fill="none" stroke="#BBB" stroke-width="1.2"/>'
                       f'<g class="spin"><circle r="20" fill="none" stroke="#DDD" stroke-width="7"/><path d="M0 -20a20 20 0 0 1 20 20" fill="none" stroke="{SKY}" stroke-width="7" stroke-linecap="round"/></g></g>'
                       f'<text x="486" y="358" text-anchor="middle" class="tiny">loading since 2021</text>'),
        ('counter', -1, f'<rect x="70" y="350" width="118" height="34" fill="#111" stroke="{INK}" stroke-width="2"/><text x="129" y="374" text-anchor="middle" class="digits">000017</text>'
                        f'<text x="129" y="400" text-anchor="middle" class="tiny">visitors (mostly you)</text>'),
        ('clickhere', -9, f'<rect x="262" y="362" width="150" height="44" rx="6" fill="url(#bev)" stroke="{INK}" stroke-width="3"/>'
                          f'<text x="337" y="391" text-anchor="middle" class="ch">CLICK HERE</text>'),
        ('newstar', 12, f'<path d="M500 82l9 18 20-3-14 15 10 18-20-6-12 17-3-21-20-7 18-10z" fill="{PINK}" stroke="{INK}" stroke-width="2.5"/><text x="503" y="116" text-anchor="middle" class="new">NEW!</text>'),
    ]
    cur = ''.join(f'<g class="cp" data-k="{k}"><g transform="rotate({r} 300 260)">{s}</g></g>' for k, r, s in cursed)
    prods = [('#2F6FD6', 'The blue one', '$24'), (PINK, 'The red one', '$31'), (GREEN, 'The green one', '$18')]
    cards = ''
    for i, (c, n, p) in enumerate(prods):
        x = 66 + i * 160
        cards += (f'<g class="fp"><rect x="{x}" y="262" width="148" height="160" rx="12" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
                  f'<rect x="{x + 10}" y="272" width="128" height="78" rx="8" fill="{c}" opacity=".16"/>'
                  f'<path d="M{x + 52} 296l22-10 22 10-6 10h-6v34h-20v-34h-6z" fill="{c}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
                  f'<text x="{x + 12}" y="372" class="pn">{n}</text><text x="{x + 12}" y="398" class="pp">{p}</text>'
                  f'<rect x="{x + 84}" y="382" width="54" height="26" rx="13" fill="{GREEN}"/><text x="{x + 111}" y="400" text-anchor="middle" class="pb">Order</text></g>')
    fixed = (f'<g class="fp"><rect x="42" y="74" width="516" height="54" fill="#fff"/><rect x="62" y="88" width="26" height="26" rx="7" fill="{GREEN}"/>'
             f'<text x="98" y="107" class="fl">Your Shop</text><text x="332" y="107" class="fn">Shop</text><text x="378" y="107" class="fn">About</text>'
             f'<rect x="438" y="88" width="100" height="28" rx="14" fill="{SUN}" stroke="{INK}" stroke-width="2"/><text x="488" y="107" text-anchor="middle" class="pb ink">WhatsApp</text>'
             f'<path d="M42 128h516" stroke="#E9DDBF" stroke-width="2"/></g>'
             f'<g class="fp"><rect x="62" y="142" width="476" height="106" rx="14" fill="{GREEN}"/>'
             f'<text x="86" y="186" class="fh">Fair prices.</text><text x="86" y="218" class="fh sun">Written on the page.</text>'
             f'<circle cx="474" cy="196" r="34" fill="{SUN}"/><path d="M462 178v34l9-9 6 13 6-3-6-12h12z" fill="{PAPER}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>'
             f'{cards}')
    owner_svg = owner(('what', 'happy'), arm=None, cls='h-owner', vb='0 0 160 200')
    return (f'<div class="scene" id="scene">'
            f'<svg class="site" viewBox="0 0 600 470" role="img" aria-labelledby="sceneT">'
            f'<title id="sceneT">A messy website: rainbow WordArt saying welcome to my website, a scrolling “DM for price” banner, a broken image, an under construction sign, a loading spinner covered in cobwebs, a visitor counter at 17 and a CLICK HERE button. Press Fix it to swap it for a clean shop page with prices.</title>{rb}'
            f'<rect x="40" y="30" width="520" height="420" rx="14" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M40 74V44a14 14 0 0 1 14-14h492a14 14 0 0 1 14 14v30z" fill="#F1E8D2" stroke="{INK}" stroke-width="3.5"/>'
            f'<circle cx="64" cy="52" r="6" fill="{PINK}"/><circle cx="84" cy="52" r="6" fill="{SUN}"/><circle cx="104" cy="52" r="6" fill="#3BCEAC"/>'
            f'<rect x="128" y="41" width="300" height="22" rx="11" fill="#fff" stroke="{INK}" stroke-width="2"/>'
            f'<text x="142" y="57" class="url"><tspan class="u-bad">www.myshop-best-2009.biz/home_new</tspan><tspan class="u-good" x="142">yourshop.com</tspan></text>'
            f'<g clip-path="url(#win)"><g class="cursed">{cur}</g><g class="fixed">{fixed}</g></g>'
            f'</svg>'
            f'<div class="h-who">{owner_svg}'
            f'<p class="say" aria-live="polite"><span class="s-bad">…what is this?</span><span class="s-good">Oh. Oh, that’s nice.</span></p></div>'
            f'<button class="fix" type="button" role="switch" aria-checked="false" id="fix"><span class="fix-track"><span class="fix-knob"></span></span>'
            f'<span class="fix-l"><span class="l-bad">Fix it</span><span class="l-good">Undo (but why)</span></span></button>'
            f'</div>')


# ------------------------------------------------------------------ ticker
TICKER = ['“Can you make the logo bigger? And also smaller?”', '“My nephew does websites. He’s twelve.”', '“Just make it pop.”',
          '“We don’t need a website, we have Facebook.”', '“It was working yesterday.”', '“Can we use Comic Sans? It feels friendly.”',
          '“The developer went quiet in March.”', '“Price? Inbox.”', '“Can it be like Amazon, but by Friday?”', '“Who has the password? Anyone? Hello?”']


def ticker_html():
    items = ''.join(f'<li>{t}</li>' for t in TICKER)
    return (f'<div class="ticker" role="region" aria-label="Overheard in client meetings"><p class="tk-tag">Overheard</p>'
            f'<div class="tk-win"><ul class="tk-list">{items}</ul></div>'
            f'<button type="button" class="tk-pause" aria-pressed="false" aria-label="Pause the ticker">Pause</button></div>')


# ------------------------------------------------------------------ expectation vs reality
def evr_art(kind):
    if kind == 'logo':
        exp = (f'<rect width="300" height="190" fill="#F4EFE2"/><circle cx="96" cy="95" r="44" fill="{GREEN}"/>'
               f'<text x="96" y="108" text-anchor="middle" class="ev-mono">BS</text><text x="156" y="90" class="ev-word">Best Shop</text>'
               f'<text x="157" y="114" class="ev-sub">Since this morning</text>')
        rea = (f'<rect width="300" height="190" fill="#FFF7B0"/><path d="M40 40l14 28 30-4-22 22 14 28-28-14-22 22 4-30-28-14 30-4z" fill="#FF3B3B" stroke="{INK}" stroke-width="2"/>'
               f'<text x="168" y="92" text-anchor="middle" class="wordart sm" fill="url(#rb2)" stroke="{INK}" stroke-width="1.2" transform="rotate(-6 168 92)">BeSt ShOp!!</text>'
               f'<text x="170" y="132" text-anchor="middle" class="comic">est. 2024 ★ ★ ★</text><circle cx="250" cy="40" r="18" fill="#fff" opacity=".8"/><circle cx="250" cy="40" r="7" fill="#fff"/>'
               f'<path d="M226 40h48M250 16v48" stroke="#fff" stroke-width="2" opacity=".9"/>')
    elif kind == 'speed':
        exp = (f'<rect width="300" height="190" fill="#F4EFE2"/><rect x="40" y="30" width="220" height="130" rx="10" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
               f'<rect x="56" y="48" width="120" height="14" rx="7" fill="{GREEN}"/><rect x="56" y="72" width="188" height="44" rx="8" fill="{SUN}" opacity=".5"/>'
               f'<rect x="56" y="124" width="56" height="22" rx="6" fill="#E9DDBF"/><rect x="122" y="124" width="56" height="22" rx="6" fill="#E9DDBF"/><rect x="188" y="124" width="56" height="22" rx="6" fill="#E9DDBF"/>'
               f'<circle cx="244" cy="40" r="16" fill="{GREEN}"/><path d="M236 40l6 6 10-11" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>')
        rea = (f'<rect width="300" height="190" fill="#EDEDED"/><path d="M0 0l70 60M0 60L70 0M35 0v60M0 30h70" stroke="#BBB" stroke-width="1"/>'
               f'<path d="M14 12q21 14 42 0M8 24q27 18 54 0" fill="none" stroke="#BBB"/>'
               f'<g transform="translate(150 86)"><circle r="28" fill="none" stroke="#D5D5D5" stroke-width="8"/><path class="spin" d="M0 -28a28 28 0 0 1 28 28" fill="none" stroke="{SKY}" stroke-width="8" stroke-linecap="round"/></g>'
               f'<text x="150" y="150" text-anchor="middle" class="comic">Loading… since 2021</text><text x="150" y="172" text-anchor="middle" class="tiny">(please do not refresh, it makes it worse)</text>')
    else:
        exp = (f'<rect width="300" height="190" fill="#F4EFE2"/><rect x="102" y="14" width="96" height="164" rx="14" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
               f'<rect x="112" y="34" width="76" height="70" rx="6" fill="{SUN}"/><path d="M134 84l16-24 16 24z" fill="{GREEN}"/>'
               f'<text x="114" y="122" class="ev-sub">12.4k likes</text>'
               + ''.join(f'<path class="heart" d="M{x} {y}c-4-6-14-3-10 5l10 9 10-9c4-8-6-11-10-5z" fill="{PINK}"/>' for x, y in ((60, 60), (240, 50), (226, 120), (70, 136), (250, 160)))
               + f'<text x="150" y="160" text-anchor="middle" class="ev-sub">“Viral by Friday”</text>')
        rea = (f'<rect width="300" height="190" fill="#F2F2F2"/><rect x="102" y="14" width="96" height="164" rx="14" fill="#fff" stroke="{INK}" stroke-width="2.5"/>'
               f'<rect x="112" y="34" width="76" height="70" rx="6" fill="#DADADA"/><text x="150" y="74" text-anchor="middle" class="tiny">blurry photo</text>'
               f'<path d="M118 120c-3-4-10-2-7 3l7 6 7-6c3-5-4-7-7-3z" fill="#AAA"/><text x="132" y="126" class="ev-sub">3 likes</text>'
               f'<text x="112" y="144" class="tiny">Mum. Your cousin.</text><text x="112" y="158" class="tiny">You, by accident.</text>')
    return exp, rea


EVR = [
    ('logo', 'The logo', 'People judge a business in about 50 milliseconds. That logo used all 50.'),
    ('speed', 'The website', 'Nobody waits for a spinner. They’re already on the next shop’s site.'),
    ('ad', 'The ad', 'You paid for those three likes. One of them was you.'),
]


def evr_html():
    out = ''
    for i, (k, title, cost) in enumerate(EVR):
        exp, rea = evr_art(k)
        defs = ('<defs><linearGradient id="rb2" x1="0" x2="1"><stop offset="0" stop-color="#FF3B3B"/><stop offset=".33" stop-color="#FFB800"/>'
                '<stop offset=".66" stop-color="#2F8CFF"/><stop offset="1" stop-color="#C13BFF"/></linearGradient></defs>') if i == 0 else ''
        out += (f'<article class="evr" data-evr data-state="reality">'
                f'<div class="evr-top"><h3>{title}</h3><div class="evr-tabs" role="group" aria-label="{title}: compare">'
                f'<button type="button" data-show="expectation" aria-pressed="false">Expectation</button>'
                f'<button type="button" data-show="reality" aria-pressed="true">Reality</button></div></div>'
                f'<div class="evr-art"><svg class="ev-exp" viewBox="0 0 300 190" aria-hidden="true">{defs}{exp}</svg>'
                f'<svg class="ev-rea" viewBox="0 0 300 190" aria-hidden="true">{rea}</svg>'
                f'<span class="evr-stamp" aria-hidden="true">Reality</span><span class="evr-line" aria-hidden="true"></span></div>'
                f'<p class="evr-cost">{cost}</p></article>')
    return out


# ------------------------------------------------------------------ 2am scroll scene
def chat_html():
    msgs = [(1, 'in', 'hi'), (1, 'in', 'price?'), (1, 'in', 'price??'), (1, 'in', 'hello is the blue one available'), (1, 'in', 'PRICE'),
            (2, 'in', 'nvm found it somewhere else'), (2, 'out', 'Hi! It’s $24 😊'), (2, 'seen', 'Seen 7:31 am')]
    m = ''.join(f'<li class="msg {d}" data-b="{b}">{t}</li>' for b, d, t in msgs)
    caps = ['<b>2:03 am.</b> Someone finds your page. They want the blue one.',
            '<b>2:04 am.</b> You’re asleep. They ask for the price four times.',
            '<b>7:30 am.</b> You reply. They bought it next door at 2:05.',
            '<b>Same night, new website.</b> They see the price, tap Order and pay. You find out at breakfast.']
    c = ''.join(f'<li data-scene-caption{" aria-current=\"true\"" if i == 0 else ""} data-i="{i}">{t}</li>' for i, t in enumerate(caps))
    sleeper = owner(('sleep', 'what', 'happy'), cls='sleeper', vb='20 30 124 110')
    return (f'<div class="chat-track" data-scene-track id="chatTrack"><div class="chat-stage">'
            f'<div class="wrap chat-grid">'
            f'<div class="chat-copy"><h2 id="t-chat"><span class="nobody">Nobody:</span> Your customers at 2am:</h2>'
            f'<ol class="ch-caps">{c}</ol><div class="ch-bar" aria-hidden="true"><span></span></div></div>'
            f'<div class="chat-phone"><div class="phone" data-scene-token><div class="ph-top"><span id="chClock">2:03</span><span class="ph-isl"></span><span>●●●</span></div>'
            f'<div class="ph-screen"><div class="ph-chat"><p class="ph-name"><span class="av"></span>Customer · Messenger</p><ul class="msgs">{m}</ul></div>'
            f'<div class="ph-shop" aria-hidden="true"><p class="ph-url">yourshop.com</p><div class="ph-prod"><span class="ph-img"></span><b>The blue one</b><span class="ph-price">$24</span>'
            f'<span class="ph-order">Order now</span></div><p class="ph-toast"><b>New order</b> The blue one · Paid</p></div></div></div>'
            f'<div class="bed">{sleeper}<span class="zz" aria-hidden="true">z<i>z</i><i>z</i></span><span class="ding" aria-hidden="true">Ding</span></div></div>'
            f'</div></div></div>'
            f'<div class="wrap chat-cta"><a class="btn btn-y" href="#quote" data-plan="main" data-alt="Open all night">{ARROW}<span>Build my shop</span></a>'
            f'<p>Your shop, open while you sleep.</p></div>')


# ------------------------------------------------------------------ excuses deck
EXCUSES = [
    ('It works on my machine.', 'We test it on your phone. And your mum’s phone.'),
    ('That’s a phase two thing.', 'If it’s in the quote, it’s in the build.'),
    ('The client changed the scope.', 'The price is agreed before we start. Then it stays put.'),
    ('Just a small extra charge.', 'Fixed quote. No small extras. No medium ones either.'),
    ('Who set up your Google? No idea.', 'Google and SEO set-up comes free with every website.'),
    ('The developer moved abroad.', 'Free help after launch. We’re still here, replying.'),
    ('I’ll send it tomorrow.', 'You see the design before we build a thing.'),
]


def excuses_html():
    li = ''.join(f'<li class="xc" data-i="{i}"><p class="xc-q">“{q}”</p><p class="xc-a"><b>What we say instead:</b> {a}</p></li>' for i, (q, a) in enumerate(EXCUSES))
    return (f'<div class="deck-wrap"><ul class="deck" id="deck" aria-live="polite">{li}</ul>'
            f'<div class="deck-ctl"><button type="button" class="btn btn-ghost" id="xPrev" aria-label="Previous excuse">Back</button>'
            f'<p class="deck-n" id="deckN">1 of {len(EXCUSES)}</p>'
            f'<button type="button" class="btn btn-y" id="xNext">Next excuse {ARROW}</button></div>'
            f'<p class="deck-hint">Drag the card, or press Next.</p></div>')


# ------------------------------------------------------------------ plans
PLANS = [
    ('starter', 'Just a Page', 'Pick this if your website is currently a Facebook page and hope.',
     ['One page with your prices and photos', 'WhatsApp button on every screen', 'Looks right on every phone', 'Live in about 7 days']),
    ('main', 'The Shop', 'Pick this if you’re done typing “price is in the description”.',
     ['Up to 6 pages or 30 products', 'Online orders and payments', 'Google set-up included', 'Live in about 14 days']),
    ('feast', 'The Whole Thing', 'Pick this if you want us to do everything and you just say yes.',
     ['Online shop, up to 200 products', 'Maps and search set-up', 'Ads set up and launched', 'A monthly report in plain words']),
]
EXTRAS = [('Free logo', 'With every website.'), ('Free Google and SEO set-up', 'So people can find you.'),
          ('Free help after launch', '“Where did my button go?” Answered.'), ('Pay in parts', 'Split it. Nobody’s judging.')]


def plans_html():
    cur = ''.join(f'<button type="button" data-cur="{c}" aria-pressed="{str(c == "USD").lower()}">{c}</button>' for c, _ in CURRENCIES)
    cards = ''
    for k, name, pick, feats in PLANS:
        best = k == 'main'
        f = ''.join(f'<li>{TICK}<span>{x}</span></li>' for x in feats)
        cards += (f'<article class="plan{" best" if best else ""}" data-plan-card="{k}">'
                  + ('<p class="best-tag">Best value</p>' if best else '')
                  + f'<h3>{name}</h3><p class="pick">{pick}</p>'
                  f'<p class="price"><span class="from">from</span> <b data-price="{k}" data-placeholder>{PRICES[k]["USD"]}</b></p>'
                  f'<ul>{f}</ul><a class="btn {"btn-y" if best else "btn-ink"}" href="#quote" data-plan="{k}" data-alt="Yes, this one">{ARROW}<span>Get this quote</span></a></article>')
    ex = ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in EXTRAS)
    return (f'<div class="cur" role="group" aria-label="Show prices in">{cur}</div><div class="plans">{cards}</div>'
            f'<div class="extras"><p class="ex-h">Free with every plan</p><ul>{ex}</ul></div>'
            f'<p class="slots">We only take a few projects each month, so each one gets proper attention.</p>')


# ------------------------------------------------------------------ reject / approve
NOPE = ['Hourly billing', 'Surprise invoices', '“Just a small extra charge”', 'A developer who goes quiet in March']
YES = ['One fixed price, agreed before we start', 'Pay in parts', 'Free help after launch', 'A real person on WhatsApp']


def ar_html():
    n = ''.join(f'<li><span>{x}</span><i class="strike" aria-hidden="true"></i></li>' for x in NOPE)
    y = ''.join(f'<li>{TICK}<span>{x}</span></li>' for x in YES)
    return (f'<div class="ar">'
            f'<div class="ar-row nope"><div class="ar-pic">{owner(("nope",), arm="raise", cls="ar-owner", label="The owner, looking away, hand up: no thanks")}</div>'
            f'<div class="ar-list"><p class="ar-k">No thanks</p><ul>{n}</ul></div></div>'
            f'<div class="ar-row yes"><div class="ar-pic">{owner(("happy",), arm="point", cls="ar-owner", label="The owner, smiling and pointing: yes please")}</div>'
            f'<div class="ar-list"><p class="ar-k">Yes please</p><ul>{y}</ul></div></div></div>')


# ------------------------------------------------------------------ how it started / how it's going
STEPS = [('How it started', 'You send a message.', 'Two minutes. Fewer questions than a bank form.'),
         ('How it’s going', 'You get a fixed quote.', 'A clear price and a plan, agreed before any work starts.'),
         ('How it’s going (great)', 'You see the design. Then we build.', 'You say yes, we launch. Pay in parts if you like.')]


def steps_html():
    li = ''.join(f'<li class="st"><span class="st-n">{i + 1}</span><p class="st-k">{k}</p><h3>{h}</h3><p>{p}</p></li>' for i, (k, h, p) in enumerate(STEPS))
    cursor = ('<svg class="st-cur" viewBox="0 0 30 34" aria-hidden="true"><path d="M3 2v26l7-7 5 11 5-2.4-5-10.6h10z" fill="#FFFBF2" stroke="#1C1A17" '
              'stroke-width="2.5" stroke-linejoin="round"/></svg>')
    return f'<div class="steps-wrap"><div class="st-line" aria-hidden="true"><span class="st-fill"></span>{cursor}</div><ol class="steps">{li}</ol></div>'


# ------------------------------------------------------------------ FAQ
FAQ = [
    ('Are you a real agency or a meme page?', 'Yes. We’re a small remote team in Dhaka that builds websites, online shops, Google set-ups and ads for businesses all over the world. The memes are free.'),
    ('I already have a website.', 'Great. Send us the link and we’ll roast it for free: what works, what doesn’t, and what it might be costing you. No obligation, mild burns.'),
    ('My cousin said he can do it.', 'He said that in 2022. If he finishes, brilliant. If not, we’re here.'),
    ('How much does it cost?', 'The plans above show where prices start. Your fixed quote comes after a short chat, and once you say yes it doesn’t change.'),
    ('How long does it take?', 'A one-page site takes about a week. A full shop takes about two. Your quote has the actual date in it.'),
    ('I’m not in Bangladesh. Is that a problem?', 'Not at all. We work remotely with businesses in the UK, Europe, the Gulf, North America and Australia. Everything happens on WhatsApp, email and video calls.'),
    ('How do I pay?', 'Card, bank transfer or PayPal. bKash or Nagad if you’re in Bangladesh. You can split it into parts.'),
]


def faq_html():
    return ''.join(f'<details class="qa"><summary><span>{q}</span><i aria-hidden="true"></i></summary><div class="qa-a"><p>{a}</p></div></details>' for q, a in FAQ)


# ------------------------------------------------------------------ form
NEEDS = ['Website', 'Online shop', 'Google and SEO', 'Ads', 'Logo', 'Free roast', 'Not sure yet']


def form_html():
    chips = ''.join(f'<label class="chip"><input type="checkbox" name="need" value="{n}"><span>{n}</span></label>' for n in NEEDS)
    return (f'<form class="qf" id="qf" novalidate>'
            f'<div id="qfBody"><div class="err-sum" id="errSum" tabindex="-1" role="alert" hidden><b>Nearly there. A few things are missing:</b><ul></ul></div>'
            f'<div class="fld"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" placeholder="Sadia…"><p class="err" id="e-name"></p></div>'
            f'<div class="fld"><label for="f-biz">Business name</label><input id="f-biz" name="shop" autocomplete="organization" placeholder="Sadia’s Bakes…"><p class="err" id="e-biz"></p></div>'
            f'<fieldset class="fld" id="needs"><legend>What do you need? <span class="opt">(pick any)</span></legend><div class="chips">{chips}</div><p class="err" id="e-need"></p></fieldset>'
            f'<div class="fld"><label for="f-contact">WhatsApp number or email</label><input id="f-contact" name="contact" autocomplete="email" spellcheck="false" autocapitalize="off" placeholder="So we can reply…"><p class="err" id="e-contact"></p></div>'
            f'<div class="fld"><label for="f-site">Current website <span class="opt">(optional, for the roast)</span></label><input id="f-site" name="site" type="url" inputmode="url" autocomplete="url" spellcheck="false" placeholder="https://…"></div>'
            f'<button class="btn btn-y big" type="submit" id="send" data-alt="Let’s fix it">{ARROW}<span>Get my fixed quote</span></button>'
            f'<p class="fine">Price agreed before we start. Free roast if you just want an honest look.</p></div>'
            f'<div class="done" id="done" hidden tabindex="-1">{owner(("happy",), arm="point", cls="done-owner")}'
            f'<h3 id="doneT">Message ready.</h3><p>This page is a preview, so nothing has been sent yet. Tap below to send it on WhatsApp and a real person will reply.</p>'
            f'<a class="btn btn-y" id="doneWa" href="{WA}" target="_blank" rel="noopener">{WA_ICO}<span>Send it on WhatsApp</span></a></div>'
            f'</form>')


FACTS = ['No websites were harmed in the making of this page. Several were roasted.', 'This page has zero spinning globes. We checked twice.',
         'Our designer once fixed the spacing on a restaurant menu while eating there. Uninvited.', 'Comic Sans was considered for this footer, then politely declined.',
         'Somewhere, a visitor counter just hit 18. Congratulations to everyone involved.']


def build():
    t = (HERE / 'template.html').read_text()
    rep = {
        'LOGO': LOGO, 'WA': WA, 'WA_ROAST': WA_ROAST, 'WA_ICO': WA_ICO, 'ARROW': ARROW,
        'HERO_SCENE': hero_scene(), 'TICKER': ticker_html(), 'EVR': evr_html(), 'CHAT': chat_html(),
        'EXCUSES': excuses_html(), 'PLANS': plans_html(), 'AR': ar_html(), 'STEPS': steps_html(),
        'FAQ': faq_html(), 'FORM': form_html(), 'PRICES': json.dumps(PRICES, ensure_ascii=False), 'FACTS': json.dumps(FACTS, ensure_ascii=False),
    }
    for k, v in rep.items():
        t = t.replace(f'%%{k}%%', v)
    assert '%%' not in t, t[t.index('%%'):t.index('%%') + 40]
    for bad in ('—', '–'):
        assert bad not in t, f'dash {bad!r} in page'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(t)
    COPY.write_text(t)
    print(f'written {OUT.relative_to(ROOT)} and index.html ({len(t.encode()):,} bytes)')


if __name__ == '__main__':
    build()
