#!/usr/bin/env python3
"""Build the "Send the signal" homepage.

Reads tools/signal/template.html, replaces every %%TOKEN%% with generated markup
(inline SVG drawings, links), and writes concepts/09-search-results/index.html plus a
byte copy at the repository root (index.html).

Drawing helpers other tasks reuse:
  hero(name, pose, cape, **attrs)  -> <svg> string of one of the five original heroes
  villain(name, **attrs)           -> <svg> string of one of the five villains
  owner(**attrs)                   -> <svg> string of the frazzled shop owner
"""
import math
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASSETS = HERE / 'assets'
OUT = ROOT / 'concepts' / '09-search-results' / 'index.html'
COPY = ROOT / 'index.html'

# ---------------------------------------------------------------- palette
SUN, PINK, MINT, NIGHT, INK, PAPER = '#FFC72C', '#EE4266', '#3BCEAC', '#101A4A', '#1C1A17', '#FFFBF2'
GREEN, GREEN_D = '#006A4E', '#004D38'
# tints of the brand colours used for depth inside drawings
SUN_D, PINK_D, MINT_D = '#E0AE12', '#C42B4D', '#239C80'
NIGHT_HI, NIGHT_MID, NIGHT_LO = '#2C3A85', '#1B2665', '#0B1238'
SKIN = {'a': '#F2C29B', 'b': '#C98B5E', 'c': '#8D5A3B', 'd': '#5E3B26'}

# ---------------------------------------------------------------- links
WA_NUMBER = '8801732508485'


def wa(message):
    """A wa.me link with a prefilled message (every WhatsApp link uses this)."""
    return f'https://wa.me/{WA_NUMBER}?text=' + urllib.parse.quote(message, safe='!')


WA = wa('Hi Click & Grow! I need saving.')

ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" '
         'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
WA_ICO = '<svg aria-hidden="true"><use href="#wa-ico"/></svg>'


def attrs_str(attrs):
    """Turn keyword args into SVG attributes: cls -> class, data_x -> data-x."""
    out = []
    for k, v in attrs.items():
        if v is None:
            continue
        k = 'class' if k == 'cls' else k.replace('_', '-')
        out.append(f'{k}="{v}"')
    return (' ' + ' '.join(out)) if out else ''


def limb(points, color, w, outline=4):
    """A thick limb with an ink outline: an ink stroke under a colour stroke."""
    d = 'M' + 'L'.join(f'{x} {y}' for x, y in points)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + outline}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


# ================================================================ heroes
# Original heroes only: generic caped-hero tropes in brand colours, no existing emblems or costumes.
HEROES = {
    'Captain Pixel': dict(slug='pixel', suit=PINK, cape=SUN, lining=SUN_D, kit=SUN, skin=SKIN['c'], hair='short', emblem='pixel'),
    'The Speedster': dict(slug='speedster', suit=SUN, cape=MINT, lining=MINT_D, kit=MINT, skin=SKIN['a'], hair='spiky', emblem='fast'),
    'Night Shift': dict(slug='nightshift', suit=MINT, cape=PINK, lining=PINK_D, kit=PAPER, skin=SKIN['d'], hair='pony', emblem='bag'),
    'Map Magnet': dict(slug='mapmagnet', suit=NIGHT, cape=SUN, lining=SUN_D, kit=PINK, skin=SKIN['b'], hair='bun', emblem='pin'),
    'Megaphone': dict(slug='megaphone', suit=PAPER, cape=PINK, lining=PINK_D, kit=MINT, skin=SKIN['b'], hair='flat', emblem='horn'),
}
HIP_HAND_L, HIP_HAND_R = [(40, 66), (24, 94), (44, 114)], [(80, 66), (96, 94), (76, 114)]
ARMS = {  # (left arm points, right arm points); hands are at the last point
    'hips': (HIP_HAND_L, HIP_HAND_R),
    'wave': (HIP_HAND_L, [(80, 66), (100, 50), (104, 22)]),
    'snack': (HIP_HAND_L, [(80, 66), (100, 92), (88, 66)]),
    'point': (HIP_HAND_L, [(80, 66), (100, 52), (116, 36)]),
    'thumbs': (HIP_HAND_L, [(80, 66), (100, 90), (98, 66)]),
    'cheer': ([(40, 66), (24, 44), (20, 18)], [(80, 66), (96, 44), (100, 18)]),
}
CAPES = ('flow', 'down', 'flap')


def _cape(c, style):
    if style == 'down':
        outer = 'M40 58L28 170Q44 163 60 172Q76 163 92 170L80 58Z'
        folds = 'M48 76L42 164M72 76L78 164'
    else:  # flow: streams to the left (wind from the right); flap is the mirror image
        outer = 'M40 58C24 82 10 120 0 162Q12 158 20 167Q30 156 40 166Q50 156 58 164L80 60Z'
        folds = 'M42 72Q30 112 20 160M54 80Q46 120 40 160'
    g = (f'<path d="{outer}" fill="{c["cape"]}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
         f'<path d="{folds}" fill="none" stroke="{c["lining"]}" stroke-width="4" stroke-linecap="round"/>'
         f'<path d="{folds}" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>')
    if style == 'flap':
        return f'<g class="cape" transform="translate(120 0) scale(-1 1)">{g}</g>'
    return f'<g class="cape">{g}</g>'


def _hair(style):
    return {
        'short': 'M43 34Q42 16 60 15Q78 16 77 34Q73 25 67 27Q62 20 56 27Q49 23 43 34Z',
        'spiky': 'M44 34L36 20L48 22L46 9L58 18L64 6L69 19L82 13L76 34Q60 24 44 34Z',
        'pony': 'M43 33Q43 15 60 15Q77 15 77 32Q68 23 52 26Q46 28 43 33ZM74 22Q94 24 90 50Q84 36 75 31Z',
        'bun': 'M43 33Q43 15 60 15Q77 15 77 33Q66 22 43 33ZM53 11a7 7 0 1 0 14 0a7 7 0 1 0-14 0Z',
        'flat': 'M43 30Q43 17 60 17Q77 17 77 30L77 33Q60 26 43 33Z',
    }[style]


def _emblem(kind):
    base = f'<circle cx="60" cy="88" r="12.5" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
    s = f'stroke="{INK}" stroke-width="1.2"'
    inner = {
        'pixel': (f'<rect x="52.5" y="80.5" width="7.5" height="7.5" fill="{PINK}" {s}/><rect x="60" y="80.5" width="7.5" height="7.5" fill="{MINT}" {s}/>'
                  f'<rect x="52.5" y="88" width="7.5" height="7.5" fill="{SUN}" {s}/><rect x="60" y="88" width="7.5" height="7.5" fill="{NIGHT}" {s}/>'),
        'fast': f'<path d="M51 82l6 6-6 6M59 82l6 6-6 6" fill="none" stroke="{PINK}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
        'bag': (f'<path d="M56 85q0-6 4-6t4 6" fill="none" stroke="{INK}" stroke-width="1.8"/>'
                f'<rect x="53" y="84.5" width="14" height="11" rx="1.5" fill="{PINK}" stroke="{INK}" stroke-width="1.6"/>'),
        'pin': (f'<path d="M60 98c-5-6-7.5-9-7.5-13a7.5 7.5 0 0 1 15 0c0 4-2.5 7-7.5 13z" fill="{PINK}" stroke="{INK}" stroke-width="1.6"/>'
                f'<circle cx="60" cy="85" r="2.6" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>'),
        'horn': f'<path d="M51 85h4l10-6v18l-10-6h-4z" fill="{SUN}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>',
    }[kind]
    return base + inner


def _ring_bite(cx, cy, r, hole, bx, by, br):
    """A ring (circle with a hole) with a round bite taken out by the circle (bx, by, br)."""
    d = math.hypot(bx - cx, by - cy)
    ux, uy = (bx - cx) / d, (by - cy) / d
    a = (r * r - br * br + d * d) / (2 * d)
    h = math.sqrt(r * r - a * a)
    px, py = cx + a * ux, cy + a * uy
    p1 = (px - h * uy, py + h * ux)
    p2 = (px + h * uy, py - h * ux)
    return (f'M{p1[0]:.2f} {p1[1]:.2f}A{r} {r} 0 1 1 {p2[0]:.2f} {p2[1]:.2f}A{br} {br} 0 0 0 {p1[0]:.2f} {p1[1]:.2f}Z'
            f'M{cx - hole} {cy}a{hole} {hole} 0 1 0 {2 * hole} 0a{hole} {hole} 0 1 0 {-2 * hole} 0Z')


def _snack(x, y):
    """A doughnut with pink icing and sprinkles, one bite missing (top right).
    .snack-whole is the same doughnut before the bite (hidden in the final frame; the bite gag shows it until the chomp);
    .crumbs fall during the bite (hidden in the final frame)."""
    bx, by = x + 9.5, y - 9.5
    ring = lambda r, hole: f'M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0ZM{x - hole} {y}a{hole} {hole} 0 1 0 {2 * hole} 0a{hole} {hole} 0 1 0 {-2 * hole} 0Z'
    sprinkles = f'M{x - 7} {y - 3}l2-1.5M{x - 1} {y - 7.5}l2 1M{x + 5} {y + 3}l1 2M{x - 6} {y + 4}l1.6 1M{x + 1} {y + 7}l2-1'
    return (f'<g class="snack"><path d="{_ring_bite(x, y, 12, 4, bx, by, 6.5)}" fill="#D9A066" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round" fill-rule="evenodd"/>'
            f'<path d="{_ring_bite(x, y, 9.4, 5.6, bx, by, 8.6)}" fill="{PINK}" fill-rule="evenodd"/>'
            f'<path d="{sprinkles}" stroke="{PAPER}" stroke-width="1.7" stroke-linecap="round"/>'
            f'<g class="snack-whole" opacity="0"><path d="{ring(12, 4)}" fill="#D9A066" stroke="{INK}" stroke-width="2.4" fill-rule="evenodd"/>'
            f'<path d="{ring(9.4, 5.6)}" fill="{PINK}" fill-rule="evenodd"/>'
            f'<path d="{sprinkles}M{x + 6} {y - 6}l1.6 1.4" stroke="{PAPER}" stroke-width="1.7" stroke-linecap="round"/></g>'
            f'<g class="crumbs" opacity="0" fill="#D9A066" stroke="{INK}" stroke-width="1">'
            f'<circle cx="{x + 7}" cy="{y - 2}" r="1.8"/><circle cx="{x + 11}" cy="{y + 2}" r="1.4"/><circle cx="{x + 4}" cy="{y + 3}" r="1.2"/></g></g>')


def hero(name, pose='hips', cape='flow', **attrs):
    """One of the five original heroes as an <svg viewBox="0 0 120 190"> string (feet at y=186).
    pose: hips | wave | snack | point | thumbs | cheer; cape: flow | down | flap.
    Extra keyword args become attributes (x, y, width, height, cls, ...) so it can sit inside a scene.
    Motion hooks: .head (tilts on the neck); with the snack pose, .forearm (bends at the elbow with the glove and
    doughnut), .cheek (chews), and the doughnut's .snack-whole and .crumbs (see _snack)."""
    if name not in HEROES:
        raise ValueError(f'unknown hero {name!r}; one of {list(HEROES)}')
    if pose not in ARMS:
        raise ValueError(f'unknown pose {pose!r}; one of {list(ARMS)}')
    if cape not in CAPES:
        raise ValueError(f'unknown cape {cape!r}; one of {CAPES}')
    c = HEROES[name]
    arm_l, arm_r = ARMS[pose]
    cls = ('hero-fig ' + attrs.pop('cls', '')).strip()
    p = [_cape(c, cape)]
    # legs and boots
    p.append(limb([(50, 122), (46, 176)], c['suit'], 14))
    p.append(limb([(70, 122), (74, 176)], c['suit'], 14))
    p.append(f'<path d="M46 150L46 174M74 150L74 174" stroke="{c["kit"]}" stroke-width="14" stroke-linecap="butt"/>')
    p.append(f'<path d="M39 150h14M67 150h14" stroke="{INK}" stroke-width="2.5"/>')
    p.append(f'<ellipse cx="42" cy="180" rx="12" ry="6.5" fill="{c["kit"]}" stroke="{INK}" stroke-width="3"/>'
             f'<ellipse cx="78" cy="180" rx="12" ry="6.5" fill="{c["kit"]}" stroke="{INK}" stroke-width="3"/>')
    # torso, belt, emblem
    p.append(f'<path d="M37 62Q60 53 83 62L77 124Q60 129 43 124Z" fill="{c["suit"]}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    p.append(f'<path d="M43 115L77 115L77 124Q60 129 43 124Z" fill="{INK}"/><rect x="54" y="114" width="12" height="10" rx="2" fill="{SUN}" stroke="{INK}" stroke-width="2"/>')
    p.append(_emblem(c['emblem']))
    # neck and head
    p.append(f'<rect x="54" y="48" width="12" height="12" fill="{c["skin"]}" stroke="{INK}" stroke-width="3"/>')
    p.append('<g class="head" style="transform-origin:60px 50px">')
    p.append(f'<circle cx="60" cy="35" r="17" fill="{c["skin"]}" stroke="{INK}" stroke-width="3.5"/>')
    p.append(f'<path d="{_hair(c["hair"])}" fill="{INK}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')
    # domino mask, eyes, grin
    p.append(f'<path d="M42 33Q51 27 60 32Q69 27 78 33Q79 42 70 42Q63 42 60 38Q57 42 50 42Q41 42 42 33Z" fill="{INK}"/>'
             f'<ellipse cx="51.5" cy="35.5" rx="4" ry="2.8" fill="{PAPER}"/><ellipse cx="68.5" cy="35.5" rx="4" ry="2.8" fill="{PAPER}"/>'
             f'<circle cx="52.5" cy="35.5" r="1.5" fill="{INK}"/><circle cx="69.5" cy="35.5" r="1.5" fill="{INK}"/>')
    if pose == 'snack':
        p.append(f'<path d="M53 45q4 3 8 1" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
                 f'<circle class="cheek" style="transform-origin:66px 45px" cx="67" cy="45" r="3.6" fill="{c["skin"]}" stroke="{INK}" stroke-width="1.6"/>')
    else:
        p.append(f'<path d="M52 44Q60 52 68 44Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    p.append('</g>')
    # cape clasps, arms, gloves
    p.append(f'<circle cx="42" cy="62" r="3.4" fill="{c["kit"]}" stroke="{INK}" stroke-width="2"/><circle cx="78" cy="62" r="3.4" fill="{c["kit"]}" stroke="{INK}" stroke-width="2"/>')
    glove = lambda hx, hy: f'<circle cx="{hx}" cy="{hy}" r="7.5" fill="{c["kit"]}" stroke="{INK}" stroke-width="3"/>'
    p.append(limb(arm_l, c['suit'], 11))
    if pose == 'snack':  # the forearm is its own group so the doughnut can travel to the mouth
        p.append(limb(arm_r[:2], c['suit'], 11))
        ex, ey = arm_r[1]
        p.append(f'<g class="forearm" style="transform-origin:{ex}px {ey}px">{limb(arm_r[1:], c["suit"], 11)}'
                 f'<circle cx="{ex}" cy="{ey}" r="5.5" fill="{c["suit"]}"/>{glove(*arm_r[-1])}{_snack(92, 57)}</g>')
    else:
        p.append(limb(arm_r, c['suit'], 11))
    p.append(glove(*arm_l[-1]))
    if pose != 'snack':
        p.append(glove(*arm_r[-1]))
    if pose == 'thumbs':
        p.append(f'<path d="M98 60v-9" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M98 60v-9" stroke="{c["kit"]}" stroke-width="3.6" stroke-linecap="round"/>')
    if pose == 'point':
        p.append(f'<path d="M118 34l7-7" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M118 34l7-7" stroke="{c["kit"]}" stroke-width="3.6" stroke-linecap="round"/>')
    a = dict(viewBox='0 0 120 190', overflow='visible', cls=cls, data_hero=c['slug'], aria_hidden='true')
    a.update(attrs)
    return f'<svg{attrs_str(a)}>{"".join(p)}</svg>'


# ================================================================ villains
VILLAINS = ('almost-done', 'dm-for-price', 'spinner', 'invisible', 'bounce')


def villain(name, **attrs):
    """One of the five villains as an <svg viewBox="0 0 160 160"> string.
    almost-done uses the cousin symbol (#cz) that the page defines once."""
    L = f'stroke="{INK}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"'
    if name == 'almost-done':  # Dr. Almost-Done: the cousin, a villain moustache and a progress bar stuck at 12%
        body = (f'<use href="#cz" x="35" y="6" width="90" height="150"/>'
                f'<path d="M70 44q5-5 10-1q5-4 10 1q-3 0-4 3q-3-2-6-1q-3-1-6 1q-1-3-4-3z" fill="{INK}"/>'
                f'<path d="M68 44q-5 0-6-5M92 44q5 0 6-5" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<g transform="rotate(-6 122 110)"><rect x="96" y="98" width="58" height="26" rx="4" fill="{PAPER}" {L}/>'
                f'<rect x="102" y="106" width="46" height="10" rx="2" fill="none" stroke="{INK}" stroke-width="2"/><rect x="102" y="106" width="6" height="10" fill="{PINK}"/>'
                f'<path d="M118 124v14" {L}/></g>')
    elif name == 'dm-for-price':  # Captain DM-for-Price: a chat bubble in a captain's hat
        body = (f'<path d="M30 46h100a12 12 0 0 1 12 12v56a12 12 0 0 1-12 12H72l-26 22 6-22H30a12 12 0 0 1-12-12V58a12 12 0 0 1 12-12z" fill="{PAPER}" {L}/>'
                f'<path d="M44 46q4-26 36-28q32 2 36 28z" fill="{NIGHT}" {L}/><path d="M36 46h88" {L}/><circle cx="80" cy="33" r="6" fill="{SUN}" {L}/>'
                f'<path d="M50 72l14 4M110 72l-14 4" {L}/><circle cx="60" cy="84" r="5" fill="{INK}"/><circle cx="100" cy="84" r="5" fill="{INK}"/>'
                f'<path d="M62 104q18-10 36 0" fill="none" {L}/><text x="80" y="122" text-anchor="middle" class="vt" fill="{PINK}">DM</text>')
    elif name == 'spinner':  # The Loading Spinner: a ring of dots that never finishes
        dots = ''.join(f'<circle cx="{80 + 52 * math.cos(math.radians(a)):.1f}" cy="{78 + 52 * math.sin(math.radians(a)):.1f}" r="{5 + k * 1.1:.1f}" fill="{MINT if k < 7 else PINK}" stroke="{INK}" stroke-width="2.5"/>'
                       for k, a in enumerate(range(-90, 225, 36)))
        body = (f'{dots}<circle cx="80" cy="78" r="30" fill="{SUN}" {L}/>'
                f'<path d="M64 68l10 5M96 68l-10 5" {L}/><circle cx="70" cy="80" r="4" fill="{INK}"/><circle cx="90" cy="80" r="4" fill="{INK}"/>'
                f'<path d="M70 94q10-6 20 0" fill="none" {L}/><path d="M66 108l-8 34M94 108l8 34M50 142h14M96 142h14" fill="none" {L}/>')
    elif name == 'invisible':  # The Invisible Shop: a shop nobody can find, only its eyes show
        body = (f'<g fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="7 6" stroke-linecap="round">'
                f'<path d="M26 60h108l-10-26H36z"/><path d="M34 60v80h92V60"/><path d="M64 140V96h32v44"/></g>'
                f'<ellipse cx="66" cy="80" rx="8" ry="6" fill="{PAPER}" {L}/><ellipse cx="94" cy="80" rx="8" ry="6" fill="{PAPER}" {L}/>'
                f'<circle cx="68" cy="80" r="3" fill="{INK}"/><circle cx="96" cy="80" r="3" fill="{INK}"/>'
                f'<text x="128" y="36" class="vt" fill="{PINK}">?</text>')
    elif name == 'bounce':  # Baron Bounce: a bouncy ball in a top hat with a monocle
        body = (f'<path d="M20 150q20-60 40-8q14-48 30-10" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="4 6" stroke-linecap="round"/>'
                f'<ellipse cx="106" cy="148" rx="26" ry="5" fill="{INK}" opacity=".25"/>'
                f'<circle cx="106" cy="100" r="36" fill="{PINK}" {L}/><path d="M84 84q8-14 22-14" fill="none" stroke="{PAPER}" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
                f'<path d="M84 64h44M90 64l4-40h24l4 40" fill="{INK}" {L}/><rect x="93" y="52" width="26" height="6" fill="{PINK}"/>'
                f'<circle cx="94" cy="96" r="4" fill="{INK}"/><circle cx="118" cy="96" r="8" fill="{PAPER}" fill-opacity=".5" {L}/><circle cx="118" cy="96" r="3" fill="{INK}"/>'
                f'<path d="M126 102q8 12 2 22" fill="none" stroke="{INK}" stroke-width="2"/><path d="M96 116q10 6 20-2" fill="none" {L}/>')
    else:
        raise ValueError(f'unknown villain {name!r}; one of {VILLAINS}')
    cls = ('villain-fig ' + attrs.pop('cls', '')).strip()
    a = dict(viewBox='0 0 160 160', cls=cls, data_villain=name, aria_hidden='true')
    a.update(attrs)
    return f'<svg{attrs_str(a)}>{body}</svg>'


# ================================================================ the owner
def owner(**attrs):
    """The frazzled small-shop owner, phone held high (left hand), right hand on the switch.
    <svg viewBox="0 0 110 180">, feet at y=176; phone top at (23, 4), right hand at (100, 112)."""
    skin, hair = SKIN['b'], INK
    p = []
    p.append(limb([(44, 120), (40, 172)], INK, 13, 3))
    p.append(limb([(64, 120), (70, 172)], INK, 13, 3))
    p.append(f'<ellipse cx="36" cy="174" rx="11" ry="5.5" fill="{PAPER}" stroke="{INK}" stroke-width="3"/><ellipse cx="74" cy="174" rx="11" ry="5.5" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    # shirt, apron with pocket and pen
    p.append(f'<path d="M34 64Q54 56 76 64L72 126H38Z" fill="{PAPER}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    p.append(f'<path d="M42 72h26l4 62H38z" fill="{MINT}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/><path d="M44 72q11-10 22 0" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    p.append(f'<rect x="47" y="96" width="16" height="12" rx="2" fill="{MINT_D}" stroke="{INK}" stroke-width="2"/><path d="M58 98v-9" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>')
    # arms: left up holding the phone, right down on the switch
    p.append(limb([(36, 70), (20, 52), (22, 30)], PAPER, 11))
    p.append(limb([(74, 70), (90, 92), (100, 112)], PAPER, 11))
    p.append(f'<circle cx="22" cy="30" r="6.5" fill="{skin}" stroke="{INK}" stroke-width="3"/><circle cx="100" cy="112" r="6.5" fill="{skin}" stroke="{INK}" stroke-width="3"/>')
    # phone, buzzing, 99+ unread
    p.append(f'<g class="phone" style="transform-origin:23px 20px"><rect x="13" y="4" width="20" height="32" rx="4" fill="{INK}"/><rect x="16" y="8" width="14" height="22" rx="1.5" fill="{SUN}"/>'
             f'<path d="M18.5 13h9M18.5 17h6M18.5 21h8" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
             f'<path d="M6 8l-4-3M5 18H0M6 28l-4 3M40 8l4-3M41 18h5M40 28l4 3" stroke="{PAPER}" stroke-width="2.4" stroke-linecap="round"/>'
             f'<circle cx="33" cy="5" r="7" fill="{PINK}" stroke="{INK}" stroke-width="2"/><text x="33" y="7.6" text-anchor="middle" class="badge">99+</text></g>')
    # head: messy hair, sweat, wide relieved eyes
    p.append(f'<rect x="49" y="50" width="12" height="12" fill="{skin}" stroke="{INK}" stroke-width="3"/>')
    p.append(f'<circle cx="55" cy="38" r="18" fill="{skin}" stroke="{INK}" stroke-width="3.5"/>')
    p.append(f'<path d="M37 36L32 24L41 27L39 14L48 21L52 8L58 19L66 9L67 21L77 15L73 27L80 30L73 36Q66 26 56 28Q46 26 37 36Z" fill="{hair}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')
    p.append(f'<circle cx="48" cy="39" r="5" fill="{PAPER}" stroke="{INK}" stroke-width="2"/><circle cx="62" cy="39" r="5" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
             f'<circle cx="48.5" cy="39.5" r="1.8" fill="{INK}"/><circle cx="62.5" cy="39.5" r="1.8" fill="{INK}"/>'
             f'<path d="M43 31l9 1M58 32l9-1" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
             f'<path class="smile" d="M48 49q7 6 14 0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path class="frown" opacity="0" d="M48 52q7-6 14 0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    p.append(f'<path d="M78 34q4 6 0 9q-4-3 0-9z" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/><path d="M84 22q3 5 0 7q-3-2 0-7z" fill="{PAPER}" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M84 46l7 3M86 40l7 0" stroke="{PAPER}" stroke-width="2.2" stroke-linecap="round"/>')
    cls = ('owner ' + attrs.pop('cls', '')).strip()
    a = dict(viewBox='0 0 110 180', overflow='visible', cls=cls, aria_hidden='true')
    a.update(attrs)
    return f'<svg{attrs_str(a)}>{"".join(p)}</svg>'


# ================================================================ comic bits
def bubble(x, y, w, h, text, toward, rot=0, cls='bub'):
    """A speech bubble at (x, y, w, h) whose tail points toward a point (the speaker).
    The outer group (class cls) has its transform-origin on the tail tip, so it can pop out of the speaker;
    the tilt sits on an inner group."""
    bx, by = x + w / 2, y + h
    dx, dy = toward[0] - bx, toward[1] - by
    n = math.hypot(dx, dy) or 1
    tip = (bx + dx / n * 26, by + dy / n * 26)
    t1, t2 = (bx - 10, by - 2), (bx + 10, by - 2)
    f1, f2 = (bx - 7.5, by - 4), (bx + 7.5, by - 4)
    tail = f'M{t1[0]:.1f} {t1[1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{t2[0]:.1f} {t2[1]:.1f}Z'
    seam = f'M{f1[0]:.1f} {f1[1]:.1f}L{tip[0] - dx / n * 3:.1f} {tip[1] - dy / n * 3:.1f}L{f2[0]:.1f} {f2[1]:.1f}Z'
    cx, cy, ra = bx, y + h / 2, math.radians(rot)
    ox = cx + (tip[0] - cx) * math.cos(ra) - (tip[1] - cy) * math.sin(ra)
    oy = cy + (tip[0] - cx) * math.sin(ra) + (tip[1] - cy) * math.cos(ra)
    return (f'<g class="{cls}" style="transform-origin:{ox:.1f}px {oy:.1f}px"><g transform="rotate({rot} {cx:.1f} {cy:.1f})">'
            f'<path d="{tail}" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:.1f}" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
            f'<path d="{seam}" fill="{PAPER}"/>'
            f'<text x="{bx:.1f}" y="{y + h / 2 + 8:.1f}" text-anchor="middle" class="bt">{text}</text></g></g>')


def burst(cx, cy, rx, ry, n=14, inner=.74, jitter=(1, .9, 1.06, .94)):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        k = 1 if i % 2 == 0 else inner
        k *= jitter[i % len(jitter)] if i % 2 == 0 else 1
        pts.append(f'{cx + rx * k * math.cos(a):.1f} {cy + ry * k * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


def sfx(word, cx, cy, rx, ry, rot=-8, size=50, cls='sfx', fill=SUN, color=PINK):
    """A comic sound-effect sticker: an ink-shadowed starburst with the word in Bangers.
    The outer group (class cls) has its transform-origin at the centre so it can slam in; the tilt sits on an inner group."""
    d = burst(cx, cy, rx, ry)
    return (f'<g class="{cls}" style="transform-origin:{cx}px {cy}px"><g transform="rotate({rot} {cx} {cy})">'
            f'<path d="{d}" fill="{INK}" transform="translate(6 6)"/>'
            f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<text x="{cx}" y="{cy + size * .36:.1f}" text-anchor="middle" class="sfx-t" font-size="{size}" fill="{color}">{word}</text></g></g>')


def star(x, y, r, color=PAPER):
    return f'<path d="M{x} {y - r}Q{x + r * .18} {y - r * .18} {x + r} {y}Q{x + r * .18} {y + r * .18} {x} {y + r}Q{x - r * .18} {y + r * .18} {x - r} {y}Q{x - r * .18} {y - r * .18} {x} {y - r}Z" fill="{color}"/>'


def cloud(circles, fill=NIGHT_HI, cls='cloud'):
    """Puffy cloud as a union of circles with one ink outline (ink circles under fill circles)."""
    under = ''.join(f'<circle cx="{x}" cy="{y}" r="{r + 3.5}" fill="{INK}"/>' for x, y, r in circles)
    over = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>' for x, y, r in circles)
    return f'<g class="{cls}">{under}{over}</g>'


def logo_inner(recolour=True):
    """The logo's drawing without its <svg> wrapper (viewBox 0 0 48 48)."""
    svg = (ASSETS / 'logo.svg').read_text().strip()
    inner = svg[svg.index('>') + 1:svg.rindex('</svg>')]
    if recolour:
        inner = inner.replace('#FFC72C', SUN).replace('#1C1A17', INK)
    return inner


def pigeon(x0, y0):
    """A rooftop pigeon facing left, feet at (x0, y0). Off frame in the final frame; the gag walks it across the ledge.
    .pigeon (walk), .pg-bob (body bob) and .pg-head (peck) carry no transform attributes, so the
    script can move them in scene units; the drawing's own offset sits on inner groups."""
    at = f'transform="translate({x0} {y0})"'
    L = f'stroke="{INK}" stroke-linejoin="round" stroke-linecap="round"'
    legs = (f'<g {at}><path d="M-3 -7L-5 0M5 -7L5 0M-10 0h8M1 0h8" fill="none" stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M-3 -7L-5 0M5 -7L5 0M-10 0h8M1 0h8" fill="none" stroke="{PINK}" stroke-width="2.2" stroke-linecap="round"/></g>')
    body = (f'<g {at}><path d="M12 -17L31 -23L29 -11L14 -8Z" fill="#6E78B8" {L} stroke-width="2.2"/>'
            f'<path d="M-15 -17Q-15 -31 2 -29Q21 -27 19 -13Q15 -3 0 -4Q-15 -5 -15 -17Z" fill="#B7BDE3" {L} stroke-width="2.6"/>'
            f'<path d="M-2 -23Q10 -27 19 -16Q12 -8 0 -12Q-7 -16 -2 -23Z" fill="#9098CC" {L} stroke-width="2"/>'
            f'<path d="M4 -20l6 4M9 -22l6 4" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/></g>')
    head = (f'<g {at}><path d="M-17 -22Q-15 -31 -9 -33L-4 -24Q-8 -18 -14 -16Z" fill="{MINT}" {L} stroke-width="1.6"/>'
            f'<circle cx="-13" cy="-35" r="7.5" fill="#9AA3D6" {L} stroke-width="2.4"/>'
            f'<path d="M-20 -36L-27.5 -33.5L-20 -31.5Z" fill="{SUN}" {L} stroke-width="1.5"/><circle cx="-20" cy="-35.8" r="1.4" fill="{PAPER}"/>'
            f'<circle cx="-14.5" cy="-36.5" r="2.5" fill="{SUN}" stroke="{INK}" stroke-width="1.2"/><circle cx="-15" cy="-36.5" r="1.1" fill="{INK}"/></g>')
    return (f'<g class="pigeon" style="transform-origin:{x0}px {y0 - 14}px">{legs}'
            f'<g class="pg-bob">{body}<g class="pg-head" style="transform-origin:{x0 - 7}px {y0 - 23}px">{head}</g></g></g>')


# ================================================================ the hero scene (final frame: SAVED)
W, H = 680, 560
FLOOR = 530          # feet line on the roof
SIGNAL = (446, 112)  # centre of the Cursor Signal on the clouds
SIGNAL_R = 62


def hero_scene():
    s = []
    s.append('<defs>'
             f'<linearGradient id="sg-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset=".75" stop-color="{NIGHT_MID}"/><stop offset="1" stop-color="#26357F"/></linearGradient>'
             f'<pattern id="sg-dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="1.5" fill="{PAPER}"/></pattern>'
             f'<pattern id="sg-ink" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.5" fill="{INK}"/></pattern>'
             f'<radialGradient id="sg-glow"><stop offset="0" stop-color="{SUN}" stop-opacity=".75"/><stop offset=".55" stop-color="{SUN}" stop-opacity=".28"/><stop offset="1" stop-color="{SUN}" stop-opacity="0"/></radialGradient>'
             '</defs>')
    # sky, halftone haze over the city, stars
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sg-sky)"/>')
    s.append(f'<rect y="210" width="{W}" height="270" fill="url(#sg-dots)" opacity=".09"/>')
    s.append('<g class="stars">' + ''.join(star(x, y, r, c) for x, y, r, c in [
        (40, 40, 6, PAPER), (150, 26, 4, SUN), (214, 110, 5, PAPER), (300, 30, 4, PAPER), (560, 20, 5, SUN), (668, 140, 4, PAPER),
        (24, 140, 4, SUN), (250, 168, 3.5, PAPER), (520, 236, 4, PAPER)]) + '</g>')
    # the moon (winks later: the right eye shuts and .moon-lid, a closed-eye line hidden in the final frame, shows)
    s.append(f'<g class="moon" style="transform-origin:618px 64px"><circle cx="618" cy="64" r="32" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>'
             f'<circle cx="604" cy="80" r="5" fill="#EFE3C2"/><circle cx="634" cy="48" r="4" fill="#EFE3C2"/>'
             f'<g class="moon-eye moon-eye-l"><ellipse cx="608" cy="60" rx="3" ry="4" fill="{INK}"/></g><g class="moon-eye moon-eye-r" style="transform-origin:626px 60px"><ellipse cx="626" cy="60" rx="3" ry="4" fill="{INK}"/></g>'
             f'<path class="moon-lid" opacity="0" d="M621 61.5q5-5.5 10 0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="M607 72q10 8 20 0" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/></g>')
    # the city: back row, antenna, front row with lit windows
    back = [(0, 62, 296), (56, 50, 262), (100, 72, 316), (164, 42, 284), (200, 66, 246), (260, 54, 304), (306, 82, 272), (382, 48, 232),
            (424, 72, 292), (490, 56, 254), (540, 62, 300), (596, 50, 266), (640, 46, 290)]
    front = [(-4, 82, 362), (70, 52, 394), (116, 68, 342), (178, 46, 382), (218, 76, 354), (288, 62, 388), (344, 54, 348), (392, 82, 374),
             (468, 50, 342), (512, 72, 390), (578, 62, 352), (634, 50, 378)]
    city = ['<g class="city">']
    for x, w, top in back:
        city.append(f'<rect x="{x}" y="{top}" width="{w}" height="{480 - top}" fill="{NIGHT_MID}" stroke="{INK}" stroke-width="2.5"/>')
    city.append(f'<path d="M406 232v-34" stroke="{INK}" stroke-width="3"/><circle cx="406" cy="196" r="4.5" fill="{PINK}" stroke="{INK}" stroke-width="2" class="blink"/>')
    for i, (x, w, top) in enumerate(front):
        city.append(f'<rect x="{x}" y="{top}" width="{w}" height="{480 - top}" fill="{NIGHT_LO}" stroke="{INK}" stroke-width="2.5"/>')
        cols = max(2, int((w - 10) // 14))
        gap = (w - cols * 8) / (cols + 1)
        for r in range(int((470 - top - 14) // 18)):
            for k in range(cols):
                lit = (i * 3 + r * 5 + k * 7) % 6
                col = SUN if lit == 0 else (PINK if lit == 3 and (i + r) % 3 == 0 else '#1E2A6B')
                city.append(f'<rect x="{x + gap + k * (8 + gap):.1f}" y="{top + 12 + r * 18}" width="8" height="10" fill="{col}"/>')
    city.append('</g>')
    s.append(''.join(city))
    # clouds the signal lands on
    s.append(cloud([(300, 86, 26), (334, 70, 34), (378, 60, 40), (430, 56, 48), (486, 62, 44), (530, 80, 32), (560, 100, 24),
                    (520, 120, 34), (460, 132, 40), (396, 128, 36), (340, 114, 30), (370, 98, 26)]))
    s.append(cloud([(150, 84, 16), (172, 74, 20), (196, 82, 16)], cls='cloud cloud-sm'))
    s.append(cloud([(596, 100, 14), (618, 96, 18), (642, 104, 14)], cls='cloud cloud-sm'))
    # searchlight geometry (pivot on the roof, drum aimed at the signal)
    piv = (276, 474)
    ang = math.atan2(SIGNAL[1] - piv[1], SIGNAL[0] - piv[0])
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    lens = (piv[0] + 34 * dx, piv[1] + 34 * dy)
    lr, sr = 17, SIGNAL_R + 4
    beam = [(lens[0] - lr * nx, lens[1] - lr * ny), (SIGNAL[0] - sr * nx, SIGNAL[1] - sr * ny),
            (SIGNAL[0] + sr * nx, SIGNAL[1] + sr * ny), (lens[0] + lr * nx, lens[1] + lr * ny)]
    bd = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in beam) + 'Z'
    # the beam fades out at its far end (under the signal disc in the final frame), so it reads as light while it sweeps
    s.append(f'<g class="beam" style="transform-origin:{piv[0]}px {piv[1]}px"><linearGradient id="sg-beam" gradientUnits="userSpaceOnUse" x1="{lens[0]:.1f}" y1="{lens[1]:.1f}" x2="{SIGNAL[0]}" y2="{SIGNAL[1]}">'
             f'<stop offset="0" stop-color="{SUN}" stop-opacity=".9"/><stop offset=".78" stop-color="{SUN}" stop-opacity=".42"/><stop offset="1" stop-color="{SUN}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="sg-beam-line" gradientUnits="userSpaceOnUse" x1="{lens[0]:.1f}" y1="{lens[1]:.1f}" x2="{SIGNAL[0]}" y2="{SIGNAL[1]}">'
             f'<stop offset=".7" stop-color="{PAPER}"/><stop offset="1" stop-color="{PAPER}" stop-opacity="0"/></linearGradient>'
             f'<path d="{bd}" fill="url(#sg-beam)"/>'
             f'<path d="M{lens[0]:.1f} {lens[1]:.1f}L{SIGNAL[0]:.1f} {SIGNAL[1]:.1f}" stroke="url(#sg-beam-line)" stroke-width="6" opacity=".35" stroke-linecap="round"/></g>')
    # the Cursor Signal: the logo projected on the clouds
    sx, sy = SIGNAL
    k = 2.3
    s.append(f'<g class="signal" style="transform-origin:{sx}px {sy}px"><circle class="glow" style="transform-origin:{sx}px {sy}px" cx="{sx}" cy="{sy}" r="{SIGNAL_R * 2}" fill="url(#sg-glow)"/>'
             f'<circle cx="{sx}" cy="{sy}" r="{SIGNAL_R}" fill="#FFF3C4" stroke="{SUN}" stroke-width="6"/>'
             f'<circle cx="{sx}" cy="{sy}" r="{SIGNAL_R - 7}" fill="none" stroke="{PAPER}" stroke-width="2" opacity=".8"/>'
             f'<g transform="translate({sx - 24 * k:.1f} {sy - 24 * k:.1f}) scale({k})">{logo_inner()}</g></g>')
    # the rooftop: parapet behind, floor with halftone shade, front ledge
    s.append(f'<g class="roof"><rect x="-4" y="468" width="{W + 8}" height="12" fill="#3B4789" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="-4" y="480" width="{W + 8}" height="{H - 480 + 4}" fill="#2F3A78" stroke="{INK}" stroke-width="3"/>'
             f'<rect x="0" y="482" width="{W}" height="{H - 482}" fill="url(#sg-ink)" opacity=".28"/>'
             f'<path d="M0 548H{W}" stroke="{INK}" stroke-width="3"/><rect x="0" y="549" width="{W}" height="12" fill="#232C62"/>'
             f'<path d="M120 482l-20 66M330 482l-6 66M560 482l14 66" stroke="{INK}" stroke-width="1.6" opacity=".45"/></g>')
    # searchlight on its yoke
    deg = math.degrees(ang)
    s.append(f'<g class="lamp"><path d="M{piv[0] - 26} {FLOOR}l10-26h32l10 26z" fill="#5A66A8" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
             f'<path d="M{piv[0] - 16} {FLOOR - 26}L{piv[0] - 18} {piv[1]}M{piv[0] + 16} {FLOOR - 26}L{piv[0] + 18} {piv[1]}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
             f'<g class="drum" style="transform-origin:{piv[0]}px {piv[1]}px"><g transform="translate({piv[0]} {piv[1]}) rotate({deg:.1f})">'
             f'<rect x="-24" y="-17" width="58" height="34" rx="6" fill="#7F8AC6" stroke="{INK}" stroke-width="3.5"/>'
             f'<path d="M-12 -17v34M0 -17v34" stroke="{INK}" stroke-width="2" opacity=".6"/>'
             f'<rect x="30" y="-21" width="10" height="42" rx="3" fill="{INK}"/><ellipse cx="40" cy="0" rx="5" ry="18" fill="{SUN}" stroke="{INK}" stroke-width="2.5"/></g>'
             f'<circle cx="{piv[0]}" cy="{piv[1]}" r="6" fill="{SUN}" stroke="{INK}" stroke-width="3"/></g></g>')
    # the big red switch, flipped ON
    s.append(f'<g class="switch"><g class="lever" style="transform-origin:172px 492px">'
             f'<path d="M150 452L172 492" stroke="{INK}" stroke-width="10" stroke-linecap="round"/><path d="M150 452L172 492" stroke="#9AA3D6" stroke-width="5" stroke-linecap="round"/>'
             f'<circle cx="148" cy="449" r="11" fill="{PINK}" stroke="{INK}" stroke-width="3.5"/><circle cx="145" cy="445" r="3.5" fill="{PAPER}" opacity=".8"/></g>'
             f'<rect x="148" y="486" width="56" height="44" rx="5" fill="{PINK}" stroke="{INK}" stroke-width="3.5"/>'
             f'<rect x="158" y="500" width="36" height="20" rx="3" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
             f'<text x="176" y="516" text-anchor="middle" class="on">ON</text>'
             f'<g class="off" opacity="0"><rect x="159.5" y="501.5" width="33" height="17" rx="2" fill="{NIGHT_MID}"/><text x="176" y="516" text-anchor="middle" class="on" style="fill:#9AA3D6">OFF</text></g>'
             f'<path class="sparks" style="transform-origin:150px 450px" d="M162 436l9-7M156 428l3-11M166 450h11" stroke="{SUN}" stroke-width="4" stroke-linecap="round"/></g>')
    # the owner, then three heroes landed beside them (right to left so capes tuck behind)
    s.append(f'<g class="who" style="transform-origin:90px {FLOOR}px">{owner(x=36, y=356, width=108, height=176)}</g>')

    def lander(name, pose, cape, x, y, w, h, order):
        fx, fy = x + w / 2, y + 186 * h / 190  # feet, bottom centre
        return (f'<g class="lander" data-order="{order}" style="transform-origin:{fx:.0f}px {fy:.0f}px">'
                f'<g class="squash" style="transform-origin:{fx:.0f}px {fy:.0f}px">{hero(name, pose, cape, x=x, y=y, width=w, height=h)}</g></g>')
    s.append(lander('The Speedster', 'wave', 'flow', 560, 352, 114, 180, 3))
    s.append(lander('Night Shift', 'snack', 'down', 452, 356, 111, 176, 2))
    s.append(lander('Captain Pixel', 'hips', 'flow', 344, 350, 116, 183, 1))
    # the rooftop pigeon waits off frame (left) for its walk
    s.append(pigeon(-60, 547))
    # the phone's messages, all at once
    phone = (36 + 25 * 108 / 110, 356 + 4 * 176 / 180)
    s.append(bubble(18, 170, 116, 46, 'price??', phone, -5))
    s.append(bubble(150, 214, 126, 46, 'hello???', phone, 6))
    s.append(bubble(10, 256, 152, 46, 'DM for price', phone, -2))
    # SAVED!
    s.append(sfx('SAVED!', 562, 238, 94, 57, rot=-9, size=52, cls='sfx-saved sfx'))
    return f'<svg viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">{"".join(s)}</svg>'


SCENE_LABEL = ('Comic panel. At night on a city rooftop, a frazzled shop owner holds up a buzzing phone full of messages: '
               'price??, hello???, DM for price. They have flipped a big red switch, and a searchlight beams the Click and Grow '
               'sunflower cursor onto the clouds. Three caped heroes have landed beside them, one still holding a doughnut. SAVED!')


# ================================================================ sections below the hero
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def glove(color=PINK, cls='glove'):
    """A hero's gloved fist punching to the left, <svg viewBox="0 0 150 90">; speed lines trail to the right."""
    L = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
    return (f'<svg class="{cls}" viewBox="0 0 150 90" aria-hidden="true" overflow="visible">'
            f'<path d="M104 24h40M110 46h34M104 68h40" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
            f'<rect x="72" y="26" width="34" height="40" rx="6" fill="{SUN}" {L}/><path d="M82 26v40M94 26v40" stroke="{INK}" stroke-width="2" opacity=".5"/>'
            f'<path d="M76 20Q76 8 60 8H26Q6 8 6 30v30Q6 82 28 82h34Q76 82 76 70Z" fill="{color}" {L}/>'
            f'<path d="M14 30h26M12 46h28M14 62h26" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" opacity=".6"/>'
            f'<path d="M40 56q20-4 30 10" fill="none" {L}/><path d="M20 18q6-6 16-4" fill="none" stroke="{PAPER}" stroke-width="4" stroke-linecap="round" opacity=".6"/></svg>')


def pow_sticker(word='POW!', fill=SUN, color=PINK):
    return (f'<svg class="pow" viewBox="0 0 160 110" aria-hidden="true" overflow="visible">'
            f'{sfx(word, 80, 55, 74, 46, rot=-10, size=40, cls="sfx", fill=fill, color=color)}</svg>')


VILLAIN_INFO = [
    ('almost-done', 'Dr. <span class="nw">Almost-Done</span>', 'Your cousin. Promised a free website “this weekend” in 2023. It is 12% done. He is still choosing a font.', 'Captain Pixel', PINK),
    ('dm-for-price', 'Captain <span class="nw">DM-for-Price</span>', 'Hides every price behind “DM for price”. Customers don’t DM. They buy next door, from the shop that just wrote the price.', 'Night Shift', MINT),
    ('spinner', 'The Loading Spinner', 'Makes your page load for nine seconds. Your customer leaves at three. He keeps spinning out of pure spite.', 'The Speedster', SUN),
    ('invisible', 'The Invisible Shop', 'Not on Google. Not on Maps. Your best customer walked past twice and asked a stranger if you’d closed down.', 'Map Magnet', NIGHT),
    ('bounce', 'Baron Bounce', 'Visitors arrive, meet a wall of text from 2014, and leave. Thousands of clicks. Zero sales. Weirdly proud of it.', 'Megaphone', PINK),
]


def villains_html():
    cards = []
    for i, (slug, name, bio, by, col) in enumerate(VILLAIN_INFO):
        left = slug == 'bounce'
        stamp = 'Gone' if left else 'Defeated'
        note = '<p class="left-note">He left. Typical.</p>' if left else ''
        cards.append(
            f'<article class="villain defeated" data-villain="{slug}" style="--tilt:{(-2.2, 1.8, -1.4, 2.4, -2)[i]}deg">'
            f'<p class="wanted" aria-hidden="true">Wanted</p>'
            f'<div class="mug">{villain(slug)}<span class="stamp" aria-hidden="true">{stamp}</span>'
            f'{pow_sticker("WHIFF!" if left else "POW!")}{glove(HEROES[by]["kit"] if HEROES[by]["kit"] != PAPER else PINK)}</div>'
            f'<h3>{name}</h3><p class="bio">{bio}</p>{note}'
            f'<p class="by">{"Chased off" if left else "Defeated"} by <b>{esc(by)}</b></p></article>')
    return ('<div class="wrap"><div class="sec-h"><p class="caption">Most wanted</p><h2 id="t-villains">The villains ruining your sales</h2>'
            '<p>Every shop owner has met at least two of them. Usually before lunch. Keep scrolling and watch the squad sort them out.</p></div>'
            f'<div class="posters">{"".join(cards)}</div></div>')


SQUAD = [
    ('Captain Pixel', 'Design', 'hips', 'flow', 'Mild-mannered designer. Wears glasses at the office. Nobody has ever recognised him.',
     'Makes your shop look like the expensive one across the street.', 'Comic Sans. Also your nephew’s logo.', 'Bigger logo? No.',
     ['A look that fits your shop', 'Designs you click through before we build', 'Photos that don’t look like 2009']),
    ('The Speedster', 'Fast websites', 'point', 'flow', 'Delivery rider who got bored of waiting for pages to load.',
     'Pages open before your customer finishes blinking.', 'Queues. Any queue. He vibrates.', 'Loaded. You were saying?',
     ['A site that loads in a blink', 'Works on every phone, old ones too', 'Hosting and set-up done for you']),
    ('Night Shift', 'Online shops', 'thumbs', 'down', 'Lives in a basement full of servers. Only comes out at night. Very serious.',
     'Sells while you sleep. Has never taken a day off. Has never smiled.', 'Daylight. Small talk. Emojis.', 'I am the order notification.',
     ['Every product with its price', 'Card, mobile wallet or cash on delivery', 'Order alerts on WhatsApp']),
    ('Map Magnet', 'Google and SEO', 'wave', 'flap', 'Knows where everything is. Your keys are in the fridge, by the way.',
     'Pulls every “near me” search straight to your door.', 'Still can’t find a parking spot.', 'Found you. So did everyone else.',
     ['Your Google Business Profile, done right', 'A pin on Maps with your hours', 'Pages written to be found']),
    ('Megaphone', 'Ads', 'cheer', 'flow', 'Banned from three libraries and one wedding.',
     'Tells exactly the right people about your offer. Loudly.', 'Whispering. Has never managed it.', 'Not everyone. Just buyers.',
     ['Facebook and Instagram ads', 'Google ads for people ready to buy', 'A monthly report in plain words']),
]


def squad_html():
    cards = []
    for name, job, pose, cape, alias, power, weak, catch, gets in SQUAD:
        slug = HEROES[name]['slug']
        lis = ''.join(f'<li><svg aria-hidden="true"><use href="#tick"/></svg>{g}</li>' for g in gets)
        cards.append(
            f'<article class="hero-card" data-hero="{slug}" style="--c:{HEROES[name]["suit"]}">'
            f'<div class="pic"><span class="achoo" aria-hidden="true">Achoo!</span>{hero(name, pose, cape)}</div>'
            f'<div class="txt"><p class="job">{job}</p><h3>{esc(name)}</h3>'
            f'<p class="alias">{alias}</p><p class="power"><b>Power:</b> {power}</p><p class="weak"><b>Weakness:</b> {weak}</p><p class="catch">“{catch}”</p>'
            f'<p class="get-h">You get</p><ul class="gets">{lis}</ul></div></article>')
    return ('<div class="wrap"><div class="sec-h"><p class="caption">Assemble!</p><h2 id="t-squad">The squad</h2>'
            '<p>Five heroes, one for each job. Real skills, mild personal problems. Hire one, or call the whole team. They all answer the same WhatsApp.</p></div>'
            f'<div class="cards">{"".join(cards)}</div></div>')


ORIGIN_SUBS = ['“Free” turned out to be the most expensive word of your year.', 'He chose Comic Sans. On purpose.',
               '14 missed calls. 0 websites.', 'Your domain expired. A dentist in Ohio owns it now.']


def origin_html():
    import json
    panels = json.loads((ASSETS / 'panels.json').read_text())
    out = []
    for p, sub in zip(panels, ORIGIN_SUBS):
        p = re.sub(r'\s*\n\s*', '', p).replace('class="bub"', 'class="say"').replace('#FFC72C', SUN).replace('#1C1A17', INK)
        out.append(p.replace('</figure>', f'<p class="sub">{sub}</p></figure>'))
    return ('<div class="wrap"><div class="sec-h"><p class="caption">Origin story</p><h2 id="t-origin">How Dr. <span class="nw">Almost-Done</span> was born</h2>'
            '<p>Every villain starts somewhere. This one started with “Bhai, I’ll do it this weekend.”</p></div>'
            f'<div class="strip">{"".join(out)}</div></div>')


CURRENCIES = [('BDT', '৳ BDT'), ('GBP', '£ GBP'), ('AED', 'AED'), ('USD', '$ USD')]
PRICES = {
    'starter': {'BDT': '৳18,000', 'GBP': '£149', 'AED': 'AED 659', 'USD': '$179'},
    'main': {'BDT': '৳35,000', 'GBP': '£279', 'AED': 'AED 1,279', 'USD': '$349'},
    'feast': {'BDT': '৳65,000', 'GBP': '£519', 'AED': 'AED 2,379', 'USD': '$649'},
}
PLANS = [
    ('starter', 'Sidekick', 'Night Shift', 'snack', 'For shops whose whole website is currently “DM for price”.',
     ['One page with prices and photos', 'WhatsApp button on every screen', 'Works on every phone', 'Live in 7 days']),
    ('main', 'Hero', 'Captain Pixel', 'hips', 'Most shops pick this. Including the ones who said they wouldn’t.',
     ['Up to 6 pages or 30 products', 'Online orders and payments', 'Google set-up included', 'Live in 14 days']),
    ('feast', 'Full Squad', 'Megaphone', 'cheer', 'Shop, Google and ads. Everyone flies in. Megaphone included, sorry.',
     ['Online shop, up to 200 products', 'Maps and search set-up', 'Ads set up and launched', 'A monthly report in plain words']),
]
BELT = [('Free logo', 'With every website. Sharp on screens, signs and stickers.'), ('Free Google set-up', 'Your shop on Search and Maps.'),
        ('Free help after launch', 'Questions, fixes, “where did my button go”.'), ('Pay in parts', 'Split it. Nobody judges.')]
STEPS = [('Send the signal', 'Two minutes. Fewer questions than a bank form.'),
         ('Get a fixed quote', 'A clear price and a plan, agreed before any work starts.'),
         ('Click through, then launch', 'You try the design first. We build. You go live. You pay in parts if you like.')]


def hire_html():
    cur = ''.join(f'<button type="button" data-cur="{c}" aria-pressed="{str(c == "USD").lower()}">{label}</button>' for c, label in CURRENCIES)
    plans = []
    for key, name, who, pose, line, inc in PLANS:
        pick = key == 'main'
        lis = ''.join(f'<li><svg aria-hidden="true"><use href="#tick"/></svg>{x}</li>' for x in inc)
        plans.append(
            f'<article class="plan{" pick" if pick else ""}">{"<span class=pick-tag>Our pick</span>" if pick else ""}'
            f'<div class="plan-top"><div><h3>{name}</h3><p class="line">{line}</p></div>{hero(who, pose, "down", cls="plan-fig")}</div>'
            f'<p class="price"><small>from</small> <b data-price="{key}">{PRICES[key]["USD"]}</b> <small>one time</small></p>'
            f'<ul>{lis}</ul><a class="btn{" btn--sun" if pick else ""}" href="#signal" data-pack="{key}">Hire the {name} {ARROW}</a></article>')
    belt = ''.join(f'<li class="pouch"><b>{t}</b><span>{d}</span></li>' for t, d in BELT)
    steps = ''.join(f'<li><span class="n" aria-hidden="true">{i}</span><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(STEPS, 1))
    return ('<div class="wrap"><div class="sec-h"><p class="caption">Rates for heroes</p><h2 id="t-hire">Hire a hero</h2>'
            '<p>A fixed price before any work starts. No payment until you say yes, and the price we quote is the price you pay.</p></div>'
            f'<ol class="steps" aria-label="How a rescue works">{steps}</ol>'
            f'<div class="cur" role="group" aria-label="Show prices in">{cur}</div>'
            f'<div class="plans">{"".join(plans)}</div>'
            f'<div class="belt"><p class="belt-h"><b>Utility belt.</b> Comes with every plan, at no extra cost.</p><ul>{belt}</ul></div></div>')


FAQ = [
    ('Is the quote really free?', 'Yes. A fixed price and a plan, free. You pay nothing until you say yes. Saying no is also free, and we won’t sulk. Much.'),
    ('The logo needs to be bigger.', 'It doesn’t. We’ll show you both, and you’ll pick the smaller one. Everyone does.'),
    ('Will it work on my uncle’s Nokia?', 'If it has a browser, yes. If it only has Snake, he can still call us.'),
    ('Can my cousin help?', 'Lovely. He can hold the torch. Just keep him away from the fonts.'),
    ('Do the heroes really wear capes to work?', 'Only on Thursdays. Night Shift wears his all the time. We’ve stopped asking.'),
    ('How do I pay?', 'Card, bank transfer or PayPal anywhere. bKash or Nagad in Bangladesh. Split it into parts if you like.'),
    ('You’re in Dhaka. I’m in London, Dubai or New York.', 'Works fine. Calls in your hours, updates on WhatsApp or email, invoices in your currency. Time zones are just another villain.'),
    ('What if I don’t like the design?', 'We change it before we build anything. You click through it first. Nobody gets a surprise website.'),
]


def faq_html():
    items = ''.join(f'<details><summary><span class="q">{q}</span><span class="pl" aria-hidden="true"></span></summary><p class="a">{a}</p></details>' for q, a in FAQ)
    return ('<div class="wrap faq-grid"><div class="sec-h"><p class="caption">Letters page</p><h2 id="t-faq">Questions from worried citizens</h2>'
            '<p>Still unsure? Ask the hotline. A real human answers. Sometimes in a cape.</p></div>'
            f'<div class="qs">{items}</div></div>')


COMPARE = [
    ('Price', '“Free”. Then 19 months.', 'A kidney, plus VAT', 'Fixed quote, agreed before we start'),
    ('Paying', 'In biryani, forever', 'All upfront, in advance', 'Pay in parts'),
    ('Logo', 'Clip art. Comic Sans.', 'Separate invoice', 'Free with every website'),
    ('Google', '“What’s Google set-up?”', 'Another package', 'Free Google and SEO set-up'),
    ('After launch', 'Moved to Toronto', 'Please open a ticket', 'Free help after launch'),
]


def compare_html():
    head = '<div class="cmp-row cmp-head" role="row"><span role="columnheader"><span class="sr">What you get</span></span><span role="columnheader">Your cousin</span><span role="columnheader">A big agency</span><span role="columnheader" class="us">Click &amp; Grow</span></div>'
    rows = ''.join(f'<div class="cmp-row" role="row"><span role="rowheader">{k}</span><span role="cell" data-l="Your cousin">{a}</span><span role="cell" data-l="Big agency">{b}</span><span role="cell" class="us" data-l="Click &amp; Grow">{c}</span></div>' for k, a, b, c in COMPARE)
    return ('<div class="wrap"><div class="sec-h"><p class="caption">An honest comparison</p><h2 id="t-compare">Three ways to get a website</h2>'
            '<p>We are not the cheapest option. Your cousin is. Here is what “free” actually costs.</p></div>'
            f'<div class="cmp" role="table" aria-label="Your cousin, a big agency and Click and Grow compared">{head}{rows}</div>'
            f'<div class="cmp-cta"><a class="btn btn--sun" href="#signal">Get my fixed quote {ARROW}</a><a class="txt-link" href="#signal" data-checkup>Or start with a free website check-up</a></div></div>')


TICKER = ['Local bakery found on Google. Owner faints into the flour.', 'Dr. Almost-Done spotted choosing a font. Again.',
          'Night Shift answers a WhatsApp at 3am. Says “I am the notification.”', 'Captain Pixel takes off his glasses. Nobody recognises him. Again.',
          'Shop stops saying “DM for price”. Sales up. Thumbs rested.', 'The Speedster loaded this headline before you read it.',
          'Megaphone asked to use his indoor voice. Declines.', 'Map Magnet finds a lost customer, lost keys and one lost cousin.',
          'Baron Bounce seen leaving a website after 0.4 seconds. Typical.', 'Pigeon on our roof promoted to Head of Security.']


def ticker_html():
    items = ''.join(f'<li>{t}</li>' for t in TICKER)
    return (f'<div class="ticker" role="region" aria-label="Breaking news"><span class="tk-tag">Breaking</span>'
            f'<div class="tk-win"><ul class="tk-list">{items}</ul></div><button type="button" class="tk-pause" aria-pressed="false" aria-label="Pause the news ticker">Pause</button></div>')


def sky_html():
    """The small night sky above the form: the Cursor Signal on a cloud, a beam from below, the shop's name on a banner."""
    sx, sy, r = 150, 62, 40
    s = [f'<rect width="300" height="170" fill="{NIGHT}"/>',
         ''.join(star(x, y, rr, c) for x, y, rr, c in [(24, 24, 4, PAPER), (70, 54, 3, SUN), (240, 22, 4, PAPER), (276, 70, 3, SUN), (40, 96, 3, PAPER)]),
         cloud([(96, 70, 18), (122, 56, 24), (150, 50, 28), (182, 56, 24), (206, 72, 18), (150, 82, 22)], cls='cloud'),
         f'<path class="sky-beam" style="transform-origin:150px 190px" d="M140 190L{sx - r} {sy}L{sx + r} {sy}L160 190Z" fill="{SUN}" opacity=".35"/>',
         f'<g class="sky-signal" style="transform-origin:{sx}px {sy}px"><circle cx="{sx}" cy="{sy}" r="{r}" fill="#FFF3C4" stroke="{SUN}" stroke-width="5"/>'
         f'<g transform="translate({sx - 24 * 1.45:.1f} {sy - 24 * 1.45:.1f}) scale(1.45)">{logo_inner()}</g></g>']
    return f'<svg viewBox="0 0 300 170" aria-hidden="true" preserveAspectRatio="xMidYMid slice">{"".join(s)}</svg>'


def form_html():
    budget = ''.join(f'<label><input type="radio" name="budget" value="{k}"{" checked" if k == "main" else ""}><span>{n}<small data-price="{k}">{PRICES[k]["USD"]}</small></span></label>'
                     for k, n, *_ in PLANS) + '<label><input type="radio" name="budget" value="bigger"><span>Bigger<small>Let’s talk</small></span></label>'
    needs = ''.join(f'<label><input type="checkbox" name="need" value="{v}"><span>{t}</span></label>' for v, t in [
        ('Website', 'A website'), ('Online shop', 'An online shop'), ('Ads', 'Ads that sell'), ('Google and SEO', 'Google and SEO'), ('Free check-up', 'A free website check-up'), ('Not sure', 'Not sure yet')])
    when = ''.join(f'<label><input type="radio" name="when" value="{v}"{" checked" if v == "Whenever" else ""}><span>{v}</span></label>' for v in ('Whenever', 'This month', 'Yesterday'))
    return f'''<div class="wrap"><div class="sec-h"><p class="caption">Hotline open</p><h2 id="t-signal">Send the signal</h2><p>Fill in the blanks. A hero (also a designer) replies with a fixed price and a plan, then leaves you to think. Nobody calls during dinner.</p></div>
<div class="sig-grid">
<div class="sky-col"><div class="sky">{sky_html()}<p class="sig-label"><small>Signal for</small><b id="signName">Your shop</b></p></div>
<dl class="sum"><dt>Shop</dt><dd id="tBiz">Not named yet</dd><dt>Send</dt><dd id="tNeed">Pick a hero</dd><dt>Plan</dt><dd id="tBudget">Hero</dd><dt>When</dt><dd id="tWhen">Whenever</dd></dl></div>
<form class="letter" id="quote" novalidate>
<div id="formBody">
<div class="err-sum" id="errSum" tabindex="-1" role="alert" hidden><b>Almost. A few things are missing:</b><ul></ul></div>
<p class="ml-hello">Dear heroes,</p>
<p class="ml-line"><label for="f-name">My name is</label> <span class="ml-in"><input id="f-name" name="name" autocomplete="name" placeholder="your name" aria-describedby="e-name"></span> <label for="f-biz">and I run</label> <span class="ml-in"><input id="f-biz" name="shop" autocomplete="organization" maxlength="40" placeholder="shop name" aria-describedby="e-biz"></span><span class="ml-dot">.</span></p>
<p class="err" id="e-name"></p><p class="err" id="e-biz"></p>
<fieldset class="group"><legend>Please send help with <span class="opt">(pick any)</span></legend><div class="chips" id="needs">{needs}</div><p class="err" id="e-need"></p></fieldset>
<fieldset class="group"><legend>Plan</legend><div class="chips" id="budget">{budget}</div></fieldset>
<fieldset class="group"><legend>and I need it</legend><div class="chips" id="when">{when}</div></fieldset>
<p class="ml-line"><label for="f-contact">Reach me at</label> <span class="ml-in wide"><input id="f-contact" name="contact" autocomplete="email" spellcheck="false" autocapitalize="off" placeholder="WhatsApp number or email…" aria-describedby="e-contact"></span><span class="ml-dot">.</span></p>
<p class="err" id="e-contact"></p>
<p class="ml-line"><label for="f-note">PS:</label> <span class="ml-in wide"><input id="f-note" name="note" autocomplete="off" placeholder="my cousin started a site, please save it…"></span></p>
<div class="submit-row"><button class="btn btn--sun" type="submit" id="send">Send the signal {ARROW}</button><small>Free quote. No payment until you say yes.</small></div>
</div>
<div class="done" id="done" hidden>
<div class="done-fig">{hero("The Speedster", "thumbs", "flow", cls="done-hero")}</div>
<p class="stamp-big">Signal received</p>
<h3 id="doneTitle">A hero is on the way.</h3>
<p>A hero (also a designer) will reply within one working day. Want it faster? Send it on WhatsApp too.</p>
<a class="btn" id="doneWa" href="{WA}" target="_blank" rel="noopener"><span class="wa">{WA_ICO}</span>Send it on WhatsApp</a>
<p class="fine">This page is a preview, so the form itself sent nothing yet.</p>
</div>
<p class="sr" role="status" aria-live="polite" id="live"></p>
</form></div></div>'''


# ================================================================ build
def build():
    tpl = (HERE / 'template.html').read_text()
    logo = (ASSETS / 'logo.svg').read_text().strip()
    tokens = {
        '%%SYMBOLS%%': (ASSETS / 'symbols.svg').read_text().strip(),
        '%%CZ%%': (ASSETS / 'cz.svg').read_text().strip(),
        '%%LOGO%%': logo,
        '%%WA%%': WA,
        '%%WA_ICO%%': WA_ICO,
        '%%ARROW%%': ARROW,
        '%%HERO_SCENE%%': hero_scene(),
        '%%SCENE_LABEL%%': SCENE_LABEL,
        '%%VILLAINS%%': villains_html(),
        '%%SQUAD%%': squad_html(),
        '%%ORIGIN%%': origin_html(),
        '%%HIRE%%': hire_html(),
        '%%FAQ%%': faq_html(),
        '%%FORM%%': form_html(),
        '%%COMPARE%%': compare_html(),
        '%%TICKER%%': ticker_html(),
        '%%PRICES%%': __import__('json').dumps(PRICES, ensure_ascii=False),
    }
    html = tpl
    for k, v in tokens.items():
        assert k in html, f'token {k} missing from template'
        html = html.replace(k, v)
    left = re.findall(r'%%[A-Z0-9_]+%%', html)
    assert not left, f'unreplaced tokens: {left}'
    assert html.startswith('<title>'), 'the page must start at <title> (the host adds doctype and head)'
    OUT.write_text(html)
    COPY.write_text(html)
    print(f'written {OUT.relative_to(ROOT)} and {COPY.relative_to(ROOT)} ({len(html):,} bytes)')


if __name__ == '__main__':
    build()
