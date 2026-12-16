"""Draws the V2 eye artwork in code.
  tech-eye.partial.html          inline SVG for the homepage technology panel (one scene per technology)
  site-v2/assets/img/v2/eye-diabetic.svg, eye-dry.svg, eye-exam.svg   pictures for the Specialties page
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

# ---------- anatomical cross-section, drawn in millimetres ----------
# Horizontal section, cornea on the left. Globe centre is (0, 0); outer scleral radius 11.5,
# corneal radius 7.8 (apex at -12.54), axial length about 24. Lens poles at -9.0 and -5.0,
# equator +/-4.75. The optic nerve leaves 16 degrees to the nasal side of the fovea.
def marc(r, a0, a1):
    x0, y0 = pol(0, 0, r, a0); x1, y1 = pol(0, 0, r, a1)
    return f'M{x0:.2f} {y0:.2f}A{r} {r} 0 {1 if abs(a1 - a0) > 180 else 0} 1 {x1:.2f} {y1:.2f}'

def xsec(uid, lens='natural', rays=(), nerve=True):
    """lens: natural, cataract, iol or none. rays: list of (y at the cornea, opacity)."""
    o = []
    o.append(f'<circle r="10.6" fill="{SKY}" fill-opacity="0.07"/>')
    # sclera
    o.append(f'<path d="M-9.9 -5.85A11.5 11.5 0 1 1 -9.9 5.85L-9 5.5A10.6 10.6 0 1 0 -9 -5.5Z" fill="#e9f2fa" fill-opacity="0.2" stroke="{MIST}" stroke-width="0.1" stroke-linejoin="round"/>')
    # choroid and retina, open at the optic disc
    for r, col, w, op in ((10.44, '#2f7fbe', 0.24, 0.95), (10.14, '#cfe3f5', 0.3, 0.95)):
        o.append(f'<path d="{marc(r, -108, 11.6)}{marc(r, 20.4, 108)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round"/>')
    # fovea: a shallow pit in the retina on the visual axis
    o.append(f'<path d="M10.28 -0.5Q10.02 0 10.28 0.5" fill="none" stroke="{DEEP}" stroke-width="0.2" stroke-linecap="round"/>')
    if nerve:
        o.append(f'<g transform="rotate(16)"><path d="M10.2 -0.8L10.9 -1.5L15.6 -1.7L15.6 1.7L10.9 1.5L10.2 0.8Q10.6 0 10.2 -0.8Z" fill="#e9f2fa" fill-opacity="0.22" stroke="{MIST}" stroke-width="0.1" stroke-linejoin="round"/>'
                 f'<path d="M10.9 -0.75L15.6 -0.85M10.9 0L15.6 0M10.9 0.75L15.6 0.85" stroke="{MIST}" stroke-opacity="0.55" stroke-width="0.06"/></g>')
    # ciliary body, zonules and iris, top then mirrored
    half = (f'<path d="M-9 -5.5L-8.15 -5.3Q-7.35 -5.55 -7 -6.6L-6.3 -8.52A10.6 10.6 0 0 0 -9 -5.5Z" fill="#2f7fbe" fill-opacity="0.85" stroke="{MIST}" stroke-opacity="0.6" stroke-width="0.06" stroke-linejoin="round"/>'
            f'<path d="M-8.05 -5.32L-7.9 -4.62M-7.75 -5.42L-7.45 -4.76M-7.4 -5.62L-7.05 -4.62" stroke="{MIST}" stroke-opacity="0.75" stroke-width="0.05"/>'
            f'<path d="M-9.05 -5.45L-9.36 -1.92Q-9.2 -1.62 -8.86 -1.76L-8.6 -5.2Z" fill="url(#{uid}irisx)" stroke="{DEEP}" stroke-opacity="0.4" stroke-width="0.05" stroke-linejoin="round"/>')
    o.append(half + f'<g transform="scale(1 -1)">{half}</g>')
    LENS = 'M-7.4 -4.75A7.85 7.85 0 0 0 -7.4 4.75A5.9 5.9 0 0 0 -7.4 -4.75Z'
    if lens == 'natural':
        o.append(f'<path d="{LENS}" fill="url(#{uid}optic)" stroke="#fff" stroke-opacity="0.9" stroke-width="0.09"/>')
    elif lens == 'cataract':
        o.append(f'<path d="{LENS}" fill="url(#{uid}cloud)" stroke="#fff" stroke-opacity="0.9" stroke-width="0.09"/>')
    elif lens == 'iol':
        # the empty capsular bag, then the implant held in it by two fine arms
        o.append(f'<path d="{LENS}" fill="none" stroke="{MIST}" stroke-opacity="0.6" stroke-width="0.06" stroke-dasharray="0.3 0.3"/>')
        o.append(f'<path d="M-7.42 -2.95Q-7.75 -4 -7.5 -4.68M-7.42 2.95Q-7.05 4 -7.3 4.68" fill="none" stroke="#fff" stroke-width="0.11" stroke-linecap="round"/>')
        o.append(f'<path d="M-7.4 -3A10.2 10.2 0 0 0 -7.4 3A10.2 10.2 0 0 0 -7.4 -3Z" fill="url(#{uid}optic)" stroke="#fff" stroke-width="0.11" filter="url(#{uid}glowx)"/>')
    # cornea last, so its edge reads over the iris root
    o.append(f'<path d="M-9.9 -5.85A7.8 7.8 0 0 0 -9.9 5.85L-9 5.5A6.5 6.5 0 0 1 -9 -5.5Z" fill="{SKY}" fill-opacity="0.34" stroke="#fff" stroke-opacity="0.95" stroke-width="0.1" stroke-linejoin="round"/>')
    for y, op in rays:
        xc = -4.74 - math.sqrt(7.8 ** 2 - y ** 2)
        o.append(f'<path d="M-30 {y}L{xc:.2f} {y}L-7.4 {y * 0.7:.2f}L10 0" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="0.07"/>')
    return '\n'.join(o)

def xdefs(uid):
    return (f'<linearGradient id="{uid}irisx" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SKY}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
            f'<radialGradient id="{uid}cloud" cx="45%" cy="50%" r="60%"><stop offset="0" stop-color="#f3ead2" stop-opacity="0.95"/><stop offset="0.7" stop-color="#d9d3c0" stop-opacity="0.8"/><stop offset="1" stop-color="{MIST}" stop-opacity="0.55"/></radialGradient>'
            f'<filter id="{uid}glowx" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="0.25" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')

def oct_layers(x0, x1, y, h, dip=1.0):
    """A cross-section of the retina as an OCT scan shows it: bright and dark bands with the foveal pit."""
    xm, w = (x0 + x1) / 2, x1 - x0
    bands = (('#fff', 0.95, 0.03), (SKY, 0.95, 0.11), (MIST, 0.55, 0.05), (SKY, 0.5, 0.12), (MIST, 0.4, 0.04), ('#fff', 0.85, 0.035), ('#fff', 0.95, 0.07))
    offs = (0.0, 0.1, 0.27, 0.42, 0.62, 0.78, 0.9)
    pit = (1.0, 0.95, 0.75, 0.5, 0.2, 0.0, 0.0)
    o = []
    for (col, op, sw), off, pk in zip(bands, offs, pit):
        yy = y + off * h
        d = h * 0.32 * pk * dip
        o.append(f'<path d="M{f(x0)} {f(yy)}C{f(xm - w * 0.2)} {f(yy)} {f(xm - w * 0.1)} {f(yy)} {f(xm - w * 0.05)} {f(yy + d * 0.55)}C{f(xm - w * 0.02)} {f(yy + d)} {f(xm + w * 0.02)} {f(yy + d)} {f(xm + w * 0.05)} {f(yy + d * 0.55)}C{f(xm + w * 0.1)} {f(yy)} {f(xm + w * 0.2)} {f(yy)} {f(x1)} {f(yy)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{f(max(1.2, sw * h))}" stroke-linecap="round"/>')
    return '\n'.join(o)

# ---------- the homepage technology panel: one picture per technology ----------
uid = 'te-'
S = 17.5
scan = (f'<g transform="translate(318 236) scale({S})">{xsec(uid, rays=())}'
        f'<path d="M-30 0L10 0" stroke="{SKY}" stroke-opacity="0.45" stroke-width="0.5" stroke-linecap="round"/><path d="M-30 0L10 0" stroke="#fff" stroke-width="0.14" stroke-linecap="round"/>'
        f'<circle cx="10" r="1.5" fill="none" stroke="#fff" stroke-width="0.1"/></g>'
        f'<path d="M474 262L196 452M519 236L404 452" stroke="{MIST}" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="3 5" fill="none"/>'
        f'<rect x="150" y="452" width="300" height="118" rx="8" fill="{DEEP}" fill-opacity="0.9" stroke="{MIST}" stroke-opacity="0.55"/>'
        f'{oct_layers(166, 434, 474, 78)}')
rays = ''.join(f'<path d="M0 {300 + d}L300 {300 + d * 0.5}L600 {300 - d * 0.12}" stroke="{SKY}" stroke-opacity="0.16" stroke-width="1" fill="none"/>' for d in (-120, -80, -40, 0, 40, 80, 120))
inline = f'''<svg class="tech-eye-svg" viewBox="0 0 600 600" role="img" aria-label="A lens implant: a clear round lens with fine rings and two curved support arms" focusable="false">
{defs(uid)}<defs>{xdefs(uid)}</defs>
<g class="scene scene-lens">{rays}{hud()}<g transform="rotate(-18 300 300)">{implant(uid, 300, 300, 132, 92, rings=14)}</g></g>
<g class="scene scene-laser">{hud()}{base_eye(uid)}{ov_laser(uid)}</g>
<g class="scene scene-scan">{scan}</g>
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

# ---------- Diabetic eye care: the retina as the doctor sees it ----------
uid = 'dr-'
cx, cy, R = 460, 250, 196
dx, dy = cx + 92, cy            # optic disc, to the nasal side of the macula
def vessel(pts, w, op=0.85, col='#dcebf8'):
    return f'<path d="{pts}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round"/>'
v = []
for sgn in (-1, 1):
    Y = lambda t: cy + sgn * t
    v.append(vessel(f'M{dx} {Y(6)}C{dx - 20} {Y(70)} {cx - 20} {Y(150)} {cx - 172} {Y(86)}', 4.2))
    v.append(vessel(f'M{dx - 2} {Y(10)}C{dx - 6} {Y(58)} {cx + 20} {Y(120)} {cx - 96} {Y(128)}', 2.6, 0.7))
    v.append(vessel(f'M{cx + 16} {Y(112)}C{cx - 10} {Y(86)} {cx - 36} {Y(74)} {cx - 62} {Y(52)}', 1.8, 0.6))
    v.append(vessel(f'M{cx - 70} {Y(124)}C{cx - 96} {Y(104)} {cx - 122} {Y(100)} {cx - 150} {Y(66)}', 1.6, 0.55))
    v.append(vessel(f'M{cx + 40} {Y(88)}C{cx + 30} {Y(120)} {cx + 34} {Y(150)} {cx + 14} {Y(180)}', 1.8, 0.6))
    v.append(vessel(f'M{dx + 6} {Y(8)}C{dx + 34} {Y(44)} {dx + 62} {Y(66)} {dx + 86} {Y(112)}', 3, 0.8))
    v.append(vessel(f'M{dx + 40} {Y(52)}C{dx + 60} {Y(50)} {dx + 78} {Y(40)} {dx + 96} {Y(30)}', 1.6, 0.55))
    v.append(vessel(f'M{dx + 8} {Y(2)}C{dx + 40} {Y(10)} {dx + 70} {Y(6)} {dx + 100} {Y(12)}', 1.6, 0.5))
rnd = random.Random(11)
spots = []
for (px, py) in ((cx - 62, cy - 58), (cx - 118, cy + 12), (cx - 30, cy + 78), (cx + 8, cy - 92), (cx - 96, cy - 96), (cx + 30, cy + 44), (cx - 150, cy - 30)):
    spots.append(f'<circle cx="{px}" cy="{py}" r="{rnd.choice((4, 5, 6.5))}" fill="#f6c04e" fill-opacity="0.95"/>')
ring = ''.join(f'M{f(pol(cx, cy, 214 if i % 9 else 210, i * 4)[0])} {f(pol(cx, cy, 214 if i % 9 else 210, i * 4)[1])}L{f(pol(cx, cy, 222, i * 4)[0])} {f(pol(cx, cy, 222, i * 4)[1])}' for i in range(90))
fundus = (f'<defs><radialGradient id="{uid}f" cx="42%" cy="50%" r="62%"><stop offset="0" stop-color="#0a3a66"/><stop offset="0.18" stop-color="#1c5d98"/><stop offset="0.7" stop-color="#17528a"/><stop offset="1" stop-color="#0c3460"/></radialGradient>'
          f'<radialGradient id="{uid}d" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff"/><stop offset="0.55" stop-color="#e9f2fa"/><stop offset="1" stop-color="{MIST}"/></radialGradient>'
          f'<clipPath id="{uid}c"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath></defs>'
          f'<path d="{ring}" stroke="{MIST}" stroke-opacity="0.4" stroke-width="1.1" fill="none"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#{uid}f)"/>'
          f'<g clip-path="url(#{uid}c)">{"".join(v)}{"".join(spots)}</g>'
          f'<circle cx="{dx}" cy="{dy}" r="25" fill="url(#{uid}d)"/><circle cx="{dx}" cy="{dy}" r="9" fill="#fff"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#fff" stroke-opacity="0.85" stroke-width="1.6"/>')
with open(os.path.join(OUT, 'eye-diabetic.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, fundus, uid))
with open(os.path.join(OUT, 'eye-retina.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, fundus.replace(''.join(spots), ''), uid))

# ---------- Dry eye: a tear film that has broken into patches ----------
uid = 'de-'
patches = ('M236 262C250 236 292 230 318 246C340 260 330 292 304 298C276 304 226 292 236 262Z',
           'M330 318C352 306 386 314 392 338C396 358 366 372 344 362C326 354 314 330 330 318Z',
           'M226 334C244 324 270 332 272 350C274 366 250 374 234 366C220 358 214 342 226 334Z',
           'M352 236C366 228 388 236 388 252C388 266 368 272 356 264C346 258 342 242 352 236Z')
drop = lambda x, y, k: f'<path d="M{x} {y - 34 * k}C{x + 20 * k} {y - 6 * k} {x + 20 * k} {y + 18 * k} {x} {y + 18 * k}C{x - 20 * k} {y + 18 * k} {x - 20 * k} {y - 6 * k} {x} {y - 34 * k}Z" fill="{SKY}" fill-opacity="0.35" stroke="#fff" stroke-width="2" filter="url(#{uid}glow)"/>'
def dry_eye(broken):
    film = (f'<circle cx="300" cy="300" r="150" fill="#fff" fill-opacity="0.07"/>'
            f'<path d="{arc(300, 300, 128, 196, 262)}" stroke="#fff" stroke-opacity="0.7" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="{arc(300, 300, 136, 20, 62)}" stroke="#fff" stroke-opacity="0.28" stroke-width="3" fill="none" stroke-linecap="round"/>')
    spots = ''.join(f'<path d="{d}" fill="{DEEP}" fill-opacity="0.34" stroke="#fff" stroke-opacity="0.9" stroke-width="1.6" stroke-dasharray="3 5" stroke-linecap="round"/>' for d in patches)
    return (f'<g transform="translate(160 -50)">{defs(uid)}{hud()}{base_eye(uid, pupil=56)}'
            f'<g clip-path="url(#{uid}lid)"><g clip-path="url(#{uid}irisclip)">{spots if broken else film}</g></g></g>')
for name, broken in (('eye-tears.svg', False), ('eye-dry.svg', True)):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, dry_eye(broken), uid))

# ---------- Eye exams: an eye behind a trial lens, with a line of chart letters ----------
uid = 'ex-'
tk = []
for i in range(36):
    a = i * 10
    r0 = 172 if i % 3 == 0 else 178
    x0, y0 = pol(300, 300, r0, a); x1, y1 = pol(300, 300, 186, a)
    tk.append(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}')
letters = ''.join(f'<text x="{x}" y="448" font-family="Georgia, \'Times New Roman\', serif" font-size="{sz}" fill="#fff" fill-opacity="{op}" text-anchor="middle">{ch}</text>'
                  for x, sz, op, ch in ((318, 46, 0.95, 'E'), (378, 36, 0.9, 'F'), (424, 36, 0.9, 'P'), (474, 27, 0.8, 'T'), (508, 27, 0.8, 'O'), (542, 27, 0.8, 'Z'), (580, 19, 0.7, 'L'), (603, 19, 0.7, 'P'), (626, 19, 0.7, 'E'), (649, 19, 0.7, 'D')))
exam = (f'<g transform="translate(160 -88)">{defs(uid)}{base_eye(uid, pupil=52)}'
        f'<circle cx="300" cy="300" r="166" fill="{SKY}" fill-opacity="0.08" stroke="#fff" stroke-width="2.2" filter="url(#{uid}glow)"/>'
        f'<circle cx="300" cy="300" r="190" fill="none" stroke="{MIST}" stroke-opacity="0.55" stroke-width="1.4"/>'
        f'<path d="{"".join(tk)}" stroke="{MIST}" stroke-opacity="0.6" stroke-width="1.2"/>'
        f'<path d="M110 300H134M466 300H490" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>{letters}')
with open(os.path.join(OUT, 'eye-exam.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, exam, uid))

# =====================================================================
# Procedure picture options (for choosing; not used by the site until one is picked)
# =====================================================================
OPT = os.path.join(HERE, 'procedure-options')
os.makedirs(OPT, exist_ok=True)
def save(name, body, uid):
    with open(os.path.join(OPT, name), 'w', encoding='utf-8', newline='\n') as fh: fh.write(page(920, 500, body, uid))

# 1. front view: the implant in place, plain or with the rings of a multifocal lens
for name, rings in (('basic-1-front.svg', 0), ('premium-1-front.svg', 9)):
    uid = 'o1-'
    save(name, f'<g transform="translate(160 -50)">{defs(uid)}{hud()}{base_eye(uid)}{implant(uid, 300, 300, 64, 58, rings=rings)}</g>', uid)

# 2. drawn cross-section
S2, OX, OY = 17.2, 432, 250
RAYS = [(-2.6, 0.35), (-1.3, 0.55), (0, 0.7), (1.3, 0.55), (2.6, 0.35)]
focus = '<circle cx="10" r="0.9" fill="#fff" fill-opacity="0.25"/><circle cx="10" r="0.3" fill="#fff"/>'
uid = 'o2-'
head = f'<defs>{defs(uid)[6:-7]}{xdefs(uid)}</defs>'
save('basic-2-section.svg', f'{head}<g transform="translate({OX} {OY}) scale({S2})">{xsec(uid, lens="iol", rays=RAYS)}{focus}</g>', uid)
# premium: the same section, with the ringed optic called out
call = (f'<path d="M{f(OX - 7.4 * S2)} {f(OY - 3.2 * S2)}L716 132" stroke="{MIST}" stroke-opacity="0.5" stroke-width="1" stroke-dasharray="3 5"/>'
        f'<circle cx="776" cy="112" r="86" fill="{DEEP}" fill-opacity="0.9" stroke="{MIST}" stroke-opacity="0.55"/>'
        f'<g transform="rotate(-18 776 112)">{implant(uid, 776, 112, 46, 30, rings=9, glow=False)}</g>')
save('premium-2-section.svg', f'{head}<g transform="translate({OX} {OY}) scale({S2})">{xsec(uid, lens="iol", rays=RAYS)}{focus}</g>{call}', uid)

# ---------- chosen 2026-12-15: Basic 1 and Premium 2 ----------
uid = 'bl-'
with open(os.path.join(OUT, 'basic-lens.svg'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(page(920, 500, f'<g transform="translate(160 -50)">{defs(uid)}{hud()}{base_eye(uid)}{implant(uid, 300, 300, 64, 58, rings=0)}</g>', uid))
uid = 'pl-'
head = f'<defs>{defs(uid)[6:-7]}{xdefs(uid)}</defs>'
call = (f'<path d="M{f(OX - 7.4 * S2)} {f(OY - 3.2 * S2)}L690 150" stroke="{MIST}" stroke-opacity="0.5" stroke-width="1" stroke-dasharray="3 5"/>'
        f'<circle cx="752" cy="118" r="82" fill="{DEEP}" fill-opacity="0.9" stroke="{MIST}" stroke-opacity="0.55"/>'
        f'<g transform="rotate(-18 752 118)">{implant(uid, 752, 118, 44, 28, rings=9, glow=False)}</g>')
with open(os.path.join(OUT, 'premium-lens.svg'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(page(920, 500, f'{head}<g transform="translate({OX} {OY}) scale({S2})">{xsec(uid, lens="iol", rays=RAYS)}{focus}</g>{call}', uid))

# ---------- LASIK and PRK: where light comes to a focus. The script moves the focus with the slider. ----------
uid = 'fo-'
FX0 = 6.6                                   # nearsighted: the focus falls in front of the retina
def ray_d(y, fx):
    xc = -4.74 - math.sqrt(7.8 ** 2 - y ** 2); yl = y * 0.7
    return f'M-30 {y}L{xc:.2f} {y}L-7.4 {yl:.2f}L10.1 {yl * (1 - 17.5 / (fx + 7.4)):.2f}'
rays = ''.join(f'<path class="ray" data-y="{y}" d="{ray_d(y, FX0)}" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="0.07"/>' for y, op in RAYS)
focus_svg = (f'<svg class="focus-svg" viewBox="0 0 800 600" role="img" aria-label="A cross-section of an eye. Light comes to a focus in front of the retina, as in a nearsighted eye." focusable="false">'
             f'<defs>{defs(uid)[6:-7]}{xdefs(uid)}</defs>'
             f'<g transform="translate(392 300) scale(22.5)">{xsec(uid, lens="natural")}{rays}'
             f'<ellipse class="blur" cx="10.1" cy="0" rx="0.18" ry="0.5" fill="#fff" fill-opacity="0.35"/>'
             f'<circle class="spot" cx="{FX0}" cy="0" r="0.3" fill="#fff"/><circle class="halo" cx="{FX0}" cy="0" r="0.9" fill="#fff" fill-opacity="0.22"/></g></svg>')
with open(os.path.join(HERE, 'focus-eye.partial.html'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(focus_svg)
print('art written')
