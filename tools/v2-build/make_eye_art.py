"""Draws the V2 eye artwork in code.
  tech-eye.partial.html          inline SVG for the homepage technology panel (three switchable overlays)
  site-v2/assets/img/v2/eye-lasik.svg      an eye with a corneal map over it (LASIK and PRK)
  site-v2/assets/img/v2/lens-implant.svg   a lens implant (premium cataract surgery)
Usage: python -I make_eye_art.py <project root>"""
import math, os, random, sys

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'site-v2', 'assets', 'img', 'v2')
MIST, SKY, BLUE, NAVY, DEEP = '#b3cfea', '#78aedd', '#0063a0', '#102040', '#081838'

def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
def f(x): return f'{x:.1f}'.rstrip('0').rstrip('.')

def arc(cx, cy, r, a0, a1):
    x0, y0 = pol(cx, cy, r, a0); x1, y1 = pol(cx, cy, r, a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    return f'M{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 {large} 1 {f(x1)} {f(y1)}'

LID = 'M52 300C170 128 430 128 548 300C430 462 170 462 52 300Z'

def defs(uid):
    return f'''<defs>
<radialGradient id="{uid}iris" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{SKY}"/><stop offset="0.45" stop-color="#2f7fbe"/><stop offset="0.8" stop-color="{BLUE}"/><stop offset="1" stop-color="#0a3a66"/></radialGradient>
<radialGradient id="{uid}sclera" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="#e9f2fa" stop-opacity="0.2"/><stop offset="1" stop-color="#e9f2fa" stop-opacity="0.05"/></radialGradient>
<radialGradient id="{uid}optic" cx="38%" cy="32%" r="80%"><stop offset="0" stop-color="#fff" stop-opacity="0.5"/><stop offset="0.5" stop-color="{MIST}" stop-opacity="0.2"/><stop offset="1" stop-color="{SKY}" stop-opacity="0.12"/></radialGradient>
<filter id="{uid}glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="{uid}lid"><path d="{LID}"/></clipPath>
<clipPath id="{uid}irisclip"><circle cx="300" cy="300" r="150"/></clipPath>
</defs>'''

def base_eye(uid, pupil=72, seed=7):
    rnd = random.Random(seed)
    cx = cy = 300
    out = [f'<path d="{LID}" fill="url(#{uid}sclera)"/>', f'<g clip-path="url(#{uid}lid)">',
           f'<circle cx="300" cy="300" r="150" fill="url(#{uid}iris)"/>']
    fib = []
    for i in range(150):
        a = i * 360 / 150 + rnd.uniform(-1, 1)
        r0 = pupil + rnd.uniform(2, 26); r1 = rnd.uniform(108, 147)
        x0, y0 = pol(cx, cy, r0, a); x1, y1 = pol(cx, cy, r1, a + rnd.uniform(-2.5, 2.5))
        fib.append(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}')
    out.append(f'<path d="{"".join(fib)}" stroke="#eaf3fb" stroke-opacity="0.26" stroke-width="1.1" fill="none"/>')
    out.append(f'<circle cx="300" cy="300" r="{pupil + 10}" fill="none" stroke="{DEEP}" stroke-opacity="0.35" stroke-width="14"/>')
    out.append(f'<circle cx="300" cy="300" r="150" fill="none" stroke="{DEEP}" stroke-opacity="0.55" stroke-width="10"/>')
    out.append(f'<circle cx="300" cy="300" r="{pupil}" fill="#040b1a"/>')
    out.append('</g>')
    out.append(f'<path d="{LID}" fill="none" stroke="{MIST}" stroke-opacity="0.75" stroke-width="1.6"/>')
    out.append(f'<ellipse cx="258" cy="252" rx="16" ry="9" fill="#fff" fill-opacity="0.55" transform="rotate(-28 258 252)"/>')
    return '\n'.join(out)

def hud():
    cx = cy = 300
    ticks = []
    for i in range(72):
        a = i * 5
        r0, r1 = (214, 226) if i % 6 == 0 else (218, 224)
        x0, y0 = pol(cx, cy, r0, a); x1, y1 = pol(cx, cy, r1, a)
        ticks.append(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}')
    out = [f'<path d="{"".join(ticks)}" stroke="{MIST}" stroke-opacity="0.5" stroke-width="1.2" fill="none"/>',
           f'<path d="{arc(cx, cy, 238, -62, -28)}{arc(cx, cy, 238, 118, 152)}" stroke="{SKY}" stroke-opacity="0.7" stroke-width="2" fill="none" stroke-linecap="round"/>',
           f'<path d="{arc(cx, cy, 250, 28, 52)}{arc(cx, cy, 250, 208, 232)}" stroke="{MIST}" stroke-opacity="0.35" stroke-width="1.2" fill="none"/>']
    br = []
    for x, y, sx, sy in ((24, 24, 1, 1), (576, 24, -1, 1), (24, 576, 1, -1), (576, 576, -1, -1)):
        br.append(f'M{x} {y + 26 * sy}L{x} {y}L{x + 26 * sx} {y}')
    out.append(f'<path d="{"".join(br)}" stroke="{MIST}" stroke-opacity="0.45" stroke-width="1.4" fill="none"/>')
    return '\n'.join(out)

def ov_laser(uid):
    cx = cy = 300
    p = [f'<path d="M36 300H196M404 300H564M300 36V150M300 450V564" stroke="{MIST}" stroke-opacity="0.4" stroke-width="1"/>']
    # softening pattern inside the lens: a grid of chords and rings
    lines = []
    for a in (0, 45, 90, 135):
        x0, y0 = pol(cx, cy, 52, a); x1, y1 = pol(cx, cy, 52, a + 180)
        lines.append(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}')
    p.append(f'<path d="{"".join(lines)}" stroke="{SKY}" stroke-opacity="0.85" stroke-width="1.2"/>')
    p.append(f'<circle cx="300" cy="300" r="20" fill="none" stroke="{SKY}" stroke-opacity="0.85" stroke-width="1.2"/><circle cx="300" cy="300" r="37" fill="none" stroke="{SKY}" stroke-opacity="0.85" stroke-width="1.2"/>')
    # the circular opening, drawn as pulses of light
    p.append(f'<circle cx="300" cy="300" r="58" fill="none" stroke="#fff" stroke-width="2.6" stroke-dasharray="2 6" stroke-linecap="round" filter="url(#{uid}glow)"/>')
    # two incisions at the edge of the cornea
    p.append(f'<path d="{arc(cx, cy, 160, -14, 14)}{arc(cx, cy, 160, 118, 134)}" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" filter="url(#{uid}glow)"/>')
    p.append(f'<circle cx="300" cy="300" r="3" fill="#fff"/>')
    return '\n'.join(p)

def haptic(cx, cy, r, rot, reach):
    """One curved support arm, leaving the optic at angle rot and sweeping round it."""
    x0, y0 = pol(cx, cy, r, rot)
    c1 = pol(cx, cy, r + reach * 0.55, rot + 6)
    c2 = pol(cx, cy, r + reach * 1.05, rot + 46)
    x1, y1 = pol(cx, cy, r + reach * 0.86, rot + 96)
    return f'M{f(x0)} {f(y0)}C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(x1)} {f(y1)}'

def implant(uid, cx, cy, r, reach, rings=9, glow=True):
    p = [f'<path d="{haptic(cx, cy, r * 0.98, 20, reach)}{haptic(cx, cy, r * 0.98, 200, reach)}" stroke="{MIST}" stroke-width="{f(max(2.2, r * 0.045))}" fill="none" stroke-linecap="round"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{uid}optic)" stroke="#fff" stroke-width="{f(max(1.6, r * 0.022))}"' + (f' filter="url(#{uid}glow)"' if glow else '') + '/>']
    # the fine rings of a multifocal optic, closer together toward the edge
    for i in range(1, rings + 1):
        rr = r * 0.9 * math.sqrt(i / rings)
        p.append(f'<circle cx="{cx}" cy="{cy}" r="{f(rr)}" fill="none" stroke="#fff" stroke-opacity="{f(0.5 - 0.3 * i / rings)}" stroke-width="1"/>')
    p.append(f'<path d="{arc(cx, cy, r * 0.8, 205, 250)}" stroke="#fff" stroke-opacity="0.8" stroke-width="{f(max(2, r * 0.03))}" fill="none" stroke-linecap="round"/>')
    return '\n'.join(p)

def ov_scan(uid):
    rows = ''.join(f'M150 {y}H450' for y in range(168, 440, 12))
    p = [f'<g clip-path="url(#{uid}irisclip)"><path d="{rows}" stroke="{MIST}" stroke-opacity="0.4" stroke-width="1"/></g>',
         f'<path d="M132 300H468" stroke="#fff" stroke-width="2.4" stroke-linecap="round" filter="url(#{uid}glow)"/>',
         f'<path d="M132 300L176 486M468 300L424 486" stroke="{MIST}" stroke-opacity="0.4" stroke-width="1" stroke-dasharray="3 5"/>',
         f'<rect x="176" y="486" width="248" height="86" rx="6" fill="{DEEP}" fill-opacity="0.85" stroke="{MIST}" stroke-opacity="0.5"/>']
    # a cross-section of the retina: layered bands that dip at the center
    for k, (col, op, w) in enumerate(((('#fff'), 0.95, 2.2), (SKY, 0.9, 5), (MIST, 0.6, 2), (SKY, 0.55, 7), ('#fff', 0.8, 2.4))):
        y = 508 + k * 11
        dip = max(0, 13 - k * 4)
        p.append(f'<path d="M188 {y}C240 {y} 262 {y} 280 {y + dip * 0.5}C290 {y + dip} 310 {y + dip} 320 {y + dip * 0.5}C338 {y} 360 {y} 412 {y}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round"/>')
    return '\n'.join(p)

# ---------- the interactive eye for the homepage ----------
uid = 'te-'
inline = f'''<svg class="tech-eye-svg" viewBox="0 0 600 600" role="img" aria-label="An eye with a lens implant in place" focusable="false">
{defs(uid)}
{hud()}
{base_eye(uid)}
<g class="ov ov-lens">{implant(uid, 300, 300, 64, 58)}</g>
<g class="ov ov-laser">{ov_laser(uid)}</g>
<g class="ov ov-scan">{ov_scan(uid)}</g>
</svg>'''
with open(os.path.join(HERE, 'tech-eye.partial.html'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(inline)

def page(w, h, body, uid):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<defs><radialGradient id="{uid}bg" cx="22%" cy="0%" r="120%"><stop offset="0" stop-color="#17305a"/><stop offset="0.5" stop-color="{NAVY}"/><stop offset="1" stop-color="{DEEP}"/></radialGradient></defs>\n'
            f'<rect width="{w}" height="{h}" fill="url(#{uid}bg)"/>\n{body}\n</svg>\n')

# ---------- LASIK: an eye with its corneal map laid over it ----------
uid = 'el-'
ramp = ['#1c60b2', '#2e9cc4', '#3ab084', '#80c454', '#e2d448', '#f0a32b', '#e26830']
bands = []
for i, col in enumerate(ramp):
    t = 1 - i / len(ramp)
    rx, ry = 150 * t * (0.86 if i > 2 else 1), 150 * t
    bands.append(f'<ellipse cx="300" cy="300" rx="{f(rx)}" ry="{f(ry)}" fill="{col}" fill-opacity="0.62"/>')
grid = ''.join(f'<circle cx="300" cy="300" r="{r}" fill="none" stroke="#fff" stroke-opacity="0.28" stroke-width="1"/>' for r in (30, 60, 90, 120))
lasik = (f'<g transform="translate(160 -50)">{defs(uid)}{hud()}{base_eye(uid, pupil=46)}'
         f'<g clip-path="url(#{uid}lid)"><g clip-path="url(#{uid}irisclip)">{"".join(bands)}{grid}'
         f'<path d="M150 300H450M300 150V450" stroke="#fff" stroke-opacity="0.35" stroke-width="1"/></g></g>'
         f'<circle cx="300" cy="300" r="150" fill="none" stroke="#fff" stroke-opacity="0.8" stroke-width="1.6"/></g>')
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'eye-lasik.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, lasik, uid))

# ---------- Premium cataract surgery: the lens implant itself ----------
uid = 'li-'
cx, cy = 460, 250
rays = ''.join(f'<path d="M{cx - 400} {cy + d}L{cx} {cy + d * 0.5}L{cx + 400} {cy - d * 0.12}" stroke="{SKY}" stroke-opacity="0.16" stroke-width="1" fill="none"/>' for d in (-96, -64, -32, 0, 32, 64, 96))
ring = []
for i in range(90):
    a = i * 4
    r0, r1 = (206, 218) if i % 9 == 0 else (210, 216)
    x0, y0 = pol(cx, cy, r0, a); x1, y1 = pol(cx, cy, r1, a)
    ring.append(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}')
lens = (f'{defs(uid)}{rays}<path d="{"".join(ring)}" stroke="{MIST}" stroke-opacity="0.4" stroke-width="1.1" fill="none"/>'
        f'<path d="{arc(cx, cy, 230, -50, -20)}{arc(cx, cy, 230, 130, 160)}" stroke="{SKY}" stroke-opacity="0.7" stroke-width="2" fill="none" stroke-linecap="round"/>'
        f'<g transform="rotate(-18 {cx} {cy})">{implant(uid, cx, cy, 128, 96, rings=14)}</g>')
with open(os.path.join(OUT, 'lens-implant.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, lens, uid))
print('art written')
