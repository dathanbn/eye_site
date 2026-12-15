"""Second pass on two illustrations: larger type, labels moved into the page's own captions."""
import math, os, sys

out = sys.argv[1]
SANS = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

def amsler():
    W, H, S, N = 800, 600, 330, 20
    cell = S / N
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
             '<title id="t">Amsler grid, normal and with macular degeneration</title>',
             '<desc id="d">Two square grids. On the left every line is straight. On the right the lines near the center bend and a gray smudge covers the middle.</desc>',
             '<defs><radialGradient id="smudge"><stop offset="0" stop-color="#4a5a6e" stop-opacity="0.92"/><stop offset="0.45" stop-color="#5c6d81" stop-opacity="0.6"/><stop offset="1" stop-color="#5c6d81" stop-opacity="0"/></radialGradient>',
             '<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter></defs>',
             f'<rect width="{W}" height="{H}" fill="#f4f7fa"/>']
    def grid(x0, y0, warp):
        cx, cy = x0 + S / 2, y0 + S / 2
        g = [f'<rect x="{x0}" y="{y0}" width="{S}" height="{S}" fill="#ffffff" stroke="#102040" stroke-width="2"/>']
        def pt(x, y):
            if not warp: return x, y
            dx, dy = x - cx, y - cy
            a = 11 * math.exp(-(math.hypot(dx, dy) / 80) ** 2)
            return x + a * math.sin(dy / 13 + 0.6), y + a * math.cos(dx / 15 - 0.4)
        for i in range(1, N):
            for vertical in (True, False):
                pts = []
                for j in range(0, 81):
                    t = j / 80 * S
                    x, y = (x0 + i * cell, y0 + t) if vertical else (x0 + t, y0 + i * cell)
                    px, py = pt(x, y)
                    pts.append(f'{px:.1f},{py:.1f}')
                g.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#102040" stroke-width="1.2" stroke-opacity="0.78"/>')
        if warp:
            g.append(f'<ellipse cx="{cx + 6}" cy="{cy + 4}" rx="64" ry="56" fill="url(#smudge)" filter="url(#soft)"/>')
        g.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#102040"/>')
        return g
    lx, rx, y0 = 46, 424, 100
    parts += grid(lx, y0, False) + grid(rx, y0, True)
    for x, label in ((lx, 'Healthy macula'), (rx, 'Macular degeneration')):
        parts.append(f'<text x="{x}" y="72" font-family="{SANS}" font-size="30" fill="#102040">{label}</text>')
    parts.append(f'<text x="{lx}" y="{y0 + S + 62}" font-family="{SANS}" font-size="26" fill="#4a5a6e">Lines look straight</text>')
    parts.append(f'<text x="{rx}" y="{y0 + S + 62}" font-family="{SANS}" font-size="26" fill="#4a5a6e">Lines bend, the center fades</text>')
    parts.append('</svg>')
    return '\n'.join(parts)

def rnfl():
    W, H = 640, 400
    L, R, T, B = 28, 612, 28, 318
    def X(deg): return L + (R - L) * deg / 360
    def Y(um): return B - (B - T) * um / 180
    def thick(d): return 70 + 58 * math.exp(-((d - 90) / 38) ** 2) + 60 * math.exp(-((d - 270) / 38) ** 2) + 6 * math.exp(-((d - 180) / 40) ** 2)
    degs = [i * 3 for i in range(121)]
    def path(f): return ' '.join(f'{X(d):.1f},{Y(f(d)):.1f}' for d in degs)
    def band(top, bottom, fill, op):
        up = [f'{X(d):.1f},{Y(top(d)):.1f}' for d in degs]
        dn = [f'{X(d):.1f},{Y(bottom(d)):.1f}' for d in reversed(degs)]
        return f'<polygon points="{" ".join(up + dn)}" fill="{fill}" fill-opacity="{op}"/>'
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Nerve fiber layer thickness chart</title>',
         '<desc id="d">A white line with two peaks, the measured thickness of the nerve fiber layer around the optic nerve, sitting inside a green band that marks the expected range. Yellow and red bands below mark thinner than expected.</desc>',
         f'<rect width="{W}" height="{H}" fill="#081838"/>']
    p.append(band(lambda d: thick(d) + 26, lambda d: thick(d) - 24, '#3ab084', 0.42))
    p.append(band(lambda d: thick(d) - 24, lambda d: thick(d) - 38, '#e2d448', 0.42))
    p.append(band(lambda d: thick(d) - 38, lambda d: 0, '#c63232', 0.26))
    for um in (0, 60, 120, 180):
        p.append(f'<line x1="{L}" y1="{Y(um):.1f}" x2="{R}" y2="{Y(um):.1f}" stroke="#b3cfea" stroke-opacity="0.22"/>')
    for d in (0, 90, 180, 270, 360):
        p.append(f'<line x1="{X(d):.1f}" y1="{T}" x2="{X(d):.1f}" y2="{B}" stroke="#b3cfea" stroke-opacity="0.22"/>')
    wob = lambda d: thick(d) + 5 * math.sin(d / 11) + 3 * math.sin(d / 4.3)
    p.append(f'<polyline points="{path(wob)}" fill="none" stroke="#ffffff" stroke-width="3" stroke-linejoin="round"/>')
    lx = L
    for col, lab, w in (('#3ab084', 'Expected', 138), ('#e2d448', 'Borderline', 152), ('#c63232', 'Thinner than expected', 0)):
        p.append(f'<rect x="{lx}" y="{H - 48}" width="20" height="20" rx="3" fill="{col}"/>')
        p.append(f'<text x="{lx + 30}" y="{H - 31}" font-family="{SANS}" font-size="21" fill="#e6eef8">{lab}</text>')
        lx += w
    p.append('</svg>')
    return '\n'.join(p)

for name, fn in (('amsler-grid.svg', amsler), ('oct-nerve-fiber.svg', rnfl)):
    path = os.path.join(out, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(fn())
    print(name, os.path.getsize(path))
