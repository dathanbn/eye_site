"""Build site-v2 from the approved site. Reads site/ (never writes it), writes site-v2/.
Usage: python -I tools/v2-build/build_v2.py <project root> <folder holding v2-add.css, v2-add.js, specialties-main.html, tech-eye.partial.html>
Run make_eye_art.py first if the artwork changed."""
import json, os, re, sys

ROOT, SCRATCH = sys.argv[1], sys.argv[2]
V1, V2 = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'site-v2')
VER = '52'

def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(s)
def rep(s, old, new, count=1):
    n = s.count(old)
    if n < 1 or (count and n != count): raise SystemExit(f'expected {count} of {old[:70]!r}, found {n}')
    return s.replace(old, new)

def no_eyebrow(s, label, count=1):
    """Remove one small label above a heading, and the gap the heading kept for it."""
    s = rep(s, f'<span class="eyebrow">{label}</span>', '', count)
    return s

ARROW = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
def index(items, label, extra=''):
    """A directory of links: a quiet grid of names with hairlines, in place of pill buttons."""
    rows = ''.join(f'<a href="{h}">' + (f'<span class="n">{n}</span>' if n else '') + f'<span class="t">{t}</span>{ARROW}</a>' for n, h, t in items)
    return f'<nav class="index{extra}" aria-label="{label}">{rows}</nav>'
PLAY = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>'

# ---------- videos ----------
videos = json.loads(read(os.path.join(V2, 'assets', 'video', 'videos.json')))
def clock(sec): return f'{sec // 60}:{sec % 60:02d}'
def spoken(sec):
    m, s = divmod(sec, 60)
    parts = ([f'{m} minute' + ('s' if m != 1 else '')] if m else []) + ([f'{s} second' + ('s' if s != 1 else '')] if s else [])
    return ' '.join(parts)
def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
VID = {v['id']: v for v in videos}
def vattrs(v):
    """What the player needs from a video link. The link itself goes straight to the MP4."""
    tr = f'assets/video/captions/{v["id"]}.txt'
    extra = f' data-transcript="{tr}"' if os.path.exists(os.path.join(V2, tr)) else ''
    return (f'href="{v["src"]}" data-video data-title="{esc(v["title"])}" data-poster="{v["poster"]}" data-duration="{v["duration"]}"{extra} '
            f'aria-label="Play video: {esc(v["title"])}, {spoken(v["duration"])}"')
def vimg(v): return f'<span class="thumb"><img src="{v["poster"]}" alt="" width="540" height="960" loading="lazy">{PLAY}</span>'
def vcard(v):
    """One row in a video list: a small thumbnail, the title and the running time."""
    return f'<a class="vcard" {vattrs(v)}>{vimg(v)}<span class="title">{esc(v["title"])}</span><span class="time">{clock(v["duration"])}</span></a>'
def vlist(ids, extra='', attrs=''):
    return f'<div class="vlist{extra}"{attrs}>\n          ' + '\n          '.join(vcard(VID[i]) for i in ids) + '\n        </div>'
def watch(*ids):
    """Videos shown beside the text they explain."""
    return '<div class="watch">' + ''.join(vcard(VID[i]) for i in ids) + '</div>'

# ---------- the video section at the foot of Eye Education, in four layouts ----------
GROUPS = [('Eye conditions', 'Conditions'), ('Tests explained', 'Tests'), ('At your exam', 'Your exam')]
assert sum(1 for v in videos if v['group'] in dict(GROUPS)) == len(videos)
PICKS = ['07-dilation', '02-one-or-two', '03-twenty-twenty', '04-air-puff', '16-prescription-decoded', '23-macular-degeneration']
def vgroups(skip=()):
    out = ''
    for g, _ in GROUPS:
        ids = [v['id'] for v in videos if v['group'] == g and v['id'] not in skip]
        if ids: out += f'      <div class="vgroup">\n        <span class="eyebrow">{g}</span>\n        {vlist(ids)}\n      </div>\n'
    return out
def layout_short():
    rest = len(videos) - len(PICKS)
    return (f'      {vlist(PICKS)}\n      <details class="vmore">\n        <summary><span class="more">{rest} more videos</span><span class="less">Fewer videos</span>{ARROW}</summary>\n'
            f'{vgroups(PICKS)}      </details>\n')
def layout_tabs():
    tabs = ''.join(f'<button type="button" data-choice="{k}" aria-pressed="{"true" if k == 2 else "false"}">{short}</button>' for k, (g, short) in enumerate(GROUPS))
    panels = ''.join(f'      {vlist([v["id"] for v in videos if v["group"] == g], "", f""" data-panel="{k}"{"" if k == 2 else " hidden"}""")}\n' for k, (g, short) in enumerate(GROUPS))
    return f'      <div class="vtabs" data-chooser>\n      <div class="seg" role="group" aria-label="Kind of video">{tabs}</div>\n{panels}      </div>\n'
def layout_shelf():
    ids = PICKS + ['01-hot-air-balloon', '09-red-line-scan', '14-amsler-grid', '12-follow-my-finger']
    cards = ''.join(f'<a class="scard" {vattrs(VID[i])}>{vimg(VID[i])}<span class="title">{esc(VID[i]["title"])}</span><span class="time">{clock(VID[i]["duration"])}</span></a>' for i in ids)
    return (f'      <div class="shelf" data-shelf>\n        <div class="shelf-nav"><button type="button" data-dir="-1" aria-label="Earlier videos">{ARROW}</button>'
            f'<button type="button" data-dir="1" aria-label="More videos">{ARROW}</button></div>\n        <div class="shelf-track">{cards}</div>\n      </div>\n')
def layout_spot():
    v = VID[PICKS[0]]
    main = (f'<a class="spot-main" {vattrs(v)}>{vimg(v)}<span class="txt"><span class="title">{esc(v["title"])}</span>'
            f'<span class="blurb">{esc(v["blurb"])}</span><span class="time">{clock(v["duration"])}</span></span></a>')
    return f'      <div class="spot">\n        {main}\n        {vlist(PICKS[1:], " one")}\n      </div>\n'
def vsection(inner, sid=''):
    return f"""  <section class="section tight surface"{sid}>
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">Educational videos</span>
        <h2 class="h2">One-minute answers.</h2>
      </div>
{inner}    </div>
  </section>
"""

# ---------- shared edits ----------
def common(s):
    s = rep(s, '<link rel="stylesheet" href="styles.css?v=13">', f'<meta name="robots" content="noindex">\n<link rel="stylesheet" href="styles.css?v={VER}">')
    s = rep(s, '<script src="site.js?v=4"></script>', f'<script src="site.js?v={VER}"></script>')
    s = rep(s, '<button class="nav-toggle"', '<button type="button" class="nav-toggle"')
    return s

# ---------- styles and script ----------
write(os.path.join(V2, 'styles.css'), read(os.path.join(V1, 'styles.css')).rstrip('\n') + '\n' + read(os.path.join(SCRATCH, 'v2-add.css')))
write(os.path.join(V2, 'site.js'), read(os.path.join(V1, 'site.js')).rstrip('\n') + '\n' + read(os.path.join(SCRATCH, 'v2-add.js')))

# =====================================================================
# index.html
# =====================================================================
s = common(read(os.path.join(V1, 'index.html')))
s = rep(s, '<title>Eye Site Sacramento | Ophthalmology and Optometry in Sacramento and Folsom</title>', '<title>LASIK and Cataract Surgery in Sacramento and Folsom | Eye Site Sacramento</title>')
s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Eye Site Sacramento Medical Group: LASIK and PRK, premium cataract surgery with the Light Adjustable Lens and Clareon PanOptix Pro, glaucoma care and eye exams from board-certified surgeons. Offices in Sacramento and Folsom.">', s, count=1)
LD = {"@context": "https://schema.org", "@graph": [
  {"@type": "MedicalClinic", "name": "Eye Site Sacramento Medical Group, Sacramento", "telephone": "+1-916-452-8105",
   "address": {"@type": "PostalAddress", "streetAddress": "4925 J Street", "addressLocality": "Sacramento", "addressRegion": "CA", "postalCode": "95819", "addressCountry": "US"},
   "openingHours": "Mo-Fr 08:00-17:00"},
  {"@type": "MedicalClinic", "name": "Eye Site Sacramento Medical Group, Folsom", "telephone": "+1-916-983-9823",
   "address": {"@type": "PostalAddress", "streetAddress": "2160 E Bidwell Street", "addressLocality": "Folsom", "addressRegion": "CA", "postalCode": "95630", "addressCountry": "US"},
   "openingHours": ["Mo-Th 08:00-16:30", "Fr 06:30-14:00"]}]}
s = rep(s, '</head>', '<script type="application/ld+json">' + json.dumps(LD, separators=(',', ':')) + '</script>\n</head>')

# hero and proof points
s = rep(s, '<p class="lead">Sacramento\'s most established eye surgeons, since 1987.</p>', '<p class="lead">LASIK, PRK and premium cataract surgery in Sacramento and Folsom.</p>')
s = rep(s, '<span class="num">All major</span><span class="label">Insurance plans accepted, including Medicare</span>',
        '<span class="num">Advanced <em>technology</em></span><span class="label">We invest in the latest technology for diagnosis and surgery</span>')
s = rep(s, 'Named Best Doctors in Sacramento by peer survey', 'Named by their peers in Sacramento Magazine and Sactown Magazine')
s = rep(s, 'Serving Sacramento, with surgeons of up to 40 years of experience', 'Board-certified surgeons with up to 40 years of experience')
s = rep(s, 'Treated as a person, not a problem, from the front desk to the exam chair', 'Treated as a person, not a problem')
s, n = re.subn(r'<span class="src">[^<]*</span>', '', s)
if n != 4: raise SystemExit('proof point sources')
# about: shorter headline, two paragraphs, no photo
s = rep(s, '<h2 class="h2">The premier center for every eye care need in the Sacramento region.</h2>', '<h2 class="h2">Complete eye care for the Sacramento region.</h2>')
s, n = re.subn(r'\n        <p>Working alongside the surgeons, optometrists Drs\. Andrew Chun and Huda Minhas[^\n]*</p>\n        <div class="photo"><img src="assets/img/tower-bridge\.jpg"[^\n]*</div>', '', s)
if n != 1: raise SystemExit('about trim failed')
s = rep(s, '\n        <p class="lead">Call either office or send a request online. We confirm every appointment by phone within one business day.</p>', '')
# one layer fewer above each heading
for label in ('The surgeons', 'Specialties', 'Our offices', 'Insurance'):
    s = no_eyebrow(s, label)
s = rep(s, '<h2 class="h2" style="margin-top: 12px">', '<h2 class="h2">', count=3)
s = rep(s, 'Calm rooms, modern lanes, convenient free parking.', 'Calm rooms, convenient free parking.')
s, n = re.subn(r'\n        <p class="small"[^\n]*Bring your card to your first visit\.[^\n]*</p>', '', s)
if n != 1: raise SystemExit('insurance note')

# split into sections on the comment markers
marks = ['Hero', 'Trust panel', 'About', 'Specialties', 'Technology panels', 'Doctors', 'Office gallery', 'Insurance', 'Locations', 'CTA']
pos = [s.index(f'  <!-- {m} -->') for m in marks]
end = s.index('</main>')
head, tail = s[:pos[0]], s[end:]
sec = {m: s[pos[i]:(pos[i + 1] if i + 1 < len(pos) else end)] for i, m in enumerate(marks)}

# technology: the two panels, kept short. The first one's picture is an eye that shows each technology.
EYE = read(os.path.join(SCRATCH, 'tech-eye.partial.html')).strip()
TECH_ITEMS = [
    ('lens', 'Premium lens implants', 'Clareon PanOptix Pro and the Light Adjustable Lens.',
     'Clareon PanOptix Pro is a trifocal lens for distance, computer and reading vision. The Light Adjustable Lens can be fine-tuned with light treatments after surgery. Toric lenses correct astigmatism.',
     'A lens implant: a clear round lens with fine rings and two curved support arms'),
    ('laser', 'LenSx femtosecond laser', 'Image-guided, laser-assisted cataract surgery.',
     'LenSx maps your eye with built-in imaging, then performs key steps of cataract surgery by laser: the incisions, the opening in the lens capsule and softening the cataract. Your surgeon plans and controls each step.',
     "An eye seen from the front with the laser's guide pattern over the lens"),
    ('scan', 'ZEISS OCT 3D imaging', 'Retinal nerve fibers mapped layer by layer.',
     'A quick, painless scan that takes cross-section pictures of the retina and optic nerve. It helps us find glaucoma and macular changes early, and follow them over time.',
     'A cross-section of an eye with a scan line reaching the retina, and the layers of the retina shown below it'),
]
PLUS = '<svg class="plus" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>'
buttons = '\n'.join(
    f'        <div class="tech-item">\n'
    f'          <button type="button" data-tech="{k}" data-label="{esc(lab)}" aria-expanded="false" aria-controls="tech-more-{k}"><b>{t}</b><span>{d}</span>{PLUS}</button>\n'
    f'          <div class="tech-more" id="tech-more-{k}"><b aria-hidden="true">{t}</b><p>{more}</p></div>\n'
    f'        </div>' for k, t, d, more, lab in TECH_ITEMS)
panels = sec['Technology panels']
a = panels.index('  <section class="feature">')
b = panels.index('  <section class="feature flip">')
PANEL1 = f'''  <section class="feature" id="technology" data-tech>
    <div class="photo tech-eye" data-tech-eye data-mode="lens">
      {EYE}
    </div>
    <div class="panel ice">
      <h2 class="h2">Laser precision, surgeon's judgment.</h2>
      <div class="tech-list">
{buttons}
      </div>
      <a class="link" href="specialties.html#cataract">Explore cataract surgery {ARROW}</a>
    </div>
  </section>
'''
panels = panels[:a] + PANEL1 + panels[b:]

# doctors: the same line under every name goes
doctors = sec['Doctors']
doctors = rep(doctors, '<span class="role">Board-certified ophthalmologist</span>', '', count=5)
doctors = rep(doctors, 'Four decades of surgical experience. Recognized by their peers.', 'Board-certified surgeons, recognized by their peers.')

# specialties: three cards, then the rest as links
def card(href, photo, title, text):
    return (f'        <a class="card" href="{href}">\n          {photo}\n'
            f'          <div class="body"><h3 class="h3">{title}</h3><p>{text}</p><span class="link">Learn more {ARROW}</span></div>\n        </a>\n')
def photo(src, alt, cls='zoom'):
    return f'<div class="photo {cls}"><img src="assets/img/{src}" alt="{alt}" loading="lazy"></div>'
cards = ''.join([
    card('specialties.html#laser', photo('v2/eye-lasik.svg', 'An eye with a colored map of the cornea laid over it', 'zoom art'), 'LASIK and PRK',
         'Laser vision correction.'),
    card('specialties.html#cataract', photo('v2/premium-lens.svg', 'A cross-section of an eye with a lens implant, and the implant enlarged to show its fine rings', 'zoom art'), 'Premium cataract surgery',
         'Premium lens implant specialists.'),
    card('specialties.html#directory', photo('exam-closeup.jpg', 'A slit lamp examination'), 'Comprehensive eye care',
         'Glaucoma, macular degeneration, dry eye, diabetic eye care and eye exams.'),
])
MORE = [('', 'specialties.html#glaucoma', 'Glaucoma'), ('', 'specialties.html#diabetic', 'Diabetic eye care'), ('', 'specialties.html#macular', 'Macular degeneration'),
        ('', 'specialties.html#dry-eye', 'Dry eye therapy'), ('', 'specialties.html#vision', 'Eye exams'), ('', 'specialties.html#cataract', 'Light Adjustable Lens'),
        ('', 'specialties.html#more', 'Floaters and flashes'), ('', 'specialties.html', 'All specialties')]
more = '      ' + index(MORE, 'More specialties', ' after-cards') + '\n'
spec = sec['Specialties']
a, b = spec.index('      <div class="cards">\n') + len('      <div class="cards">\n'), spec.index('      </div>\n    </div>\n  </section>')
spec = spec[:a] + cards + '      </div>\n' + more + spec[b + len('      </div>\n'):]
spec = rep(spec, 'Complete eye care, from your first exam through surgery.', 'LASIK, premium cataract surgery, <em class="accent">and more.</em>')

order = [sec['Hero'], sec['Trust panel'], sec['About'], panels, doctors, spec, sec['Office gallery'], sec['Insurance'], sec['CTA']]   # no locations section: the page ends on the two offices in the call to action
write(os.path.join(V2, 'index.html'), head + ''.join(order) + tail)

# =====================================================================
# doctors.html
# =====================================================================
s = common(read(os.path.join(V1, 'doctors.html')))
s = rep(s, "Sacramento's most established eye surgeons, and the optometrists who work", 'Board-certified eye surgeons, and the optometrists who work')
s = rep(s, '<dt>Hometown</dt><dd>Born and raised in Sacramento</dd>', '<dt>Service</dt><dd>U.S. Air Force veteran</dd>\n            <dt>Hometown</dt><dd>Born and raised in Sacramento</dd>')
s = rep(s, 'Home-grown in Sacramento, Dr. Chun has provided', 'Home-grown in Sacramento and a U.S. Air Force veteran, Dr. Chun has provided')
s = rep(s, 'Dr. Chun received his Doctor of Optometry degree from the Southern California College of Optometry in 2007.', 'Dr. Chun served in the U.S. Air Force before earning his Doctor of Optometry degree from the Southern California College of Optometry in 2007.')
s = rep(s, 'Capital City Surgery Center', 'Capitol City Surgery Center', count=2)
# beside each heading, a small portrait for every doctor in that group, linking to their profile
s = rep(s, '\n      <p class="lead">Five esteemed board-certified ophthalmologists, and two optometrists, in practice here since 1987.</p>', '')
def doc_head(title, label, docs):
    for k, _ in docs: assert f'id="{k}"' in s and os.path.exists(os.path.join(V1, 'assets', 'img', f'dr-{k}.jpg'))
    jump = ''.join(f'<a href="#{k}"><span class="ph"><img src="assets/img/dr-{k}.jpg" alt="" width="56" height="56"></span><span><span class="dr">Dr. </span>{n}</span></a>' for k, n in docs)
    return f'<div class="doc-head">\n        <h2 class="h2">{title}</h2>\n        <nav class="doc-jump" aria-label="{label}">{jump}</nav>\n      </div>'
s = rep(s, '<div class="section-head split">\n        <div><span class="eyebrow">Ophthalmologists</span><h2 class="h2" style="margin-top: 12px">Medical and surgical eye care</h2></div>\n      </div>',
        doc_head('Ophthalmologists', 'Jump to an ophthalmologist', [('jones', 'Jones'), ('serdahl', 'Serdahl'), ('kira', 'Kira'), ('palmer', 'Palmer'), ('rashidi', 'Rashidi')]))
s = rep(s, '<div class="section-head split">\n        <div><span class="eyebrow">Optometrists</span><h2 class="h2" style="margin-top: 12px">Eye exams and medical eye care, alongside the surgeons</h2></div>\n      </div>',
        doc_head('Optometrists', 'Jump to an optometrist', [('chun', 'Chun'), ('minhas', 'Minhas')]))
# Dr. Jones does not speak Spanish (owner, 2026-12-15); the line is gone from site/ too, so only check it stays gone
a, b = s.index('<article class="profile" id="jones">'), s.index('<article class="profile" id="serdahl">')
assert 'Spanish' not in s[a:b]
s = rep(s, '\n        <p class="lead">Request an appointment with any of our doctors at either office. We confirm by phone within one business day.</p>', '')
write(os.path.join(V2, 'doctors.html'), s)

# =====================================================================
# eye-education.html
# =====================================================================
s = common(read(os.path.join(V1, 'eye-education.html')))
# the names on the left were each printed twice, as a small label and as the heading
s, n = re.subn(r'(<div class="meta">)<span class="eyebrow">[^<]*</span>', r'\1', s)
if n != 6: raise SystemExit('education labels')
EDU = [('', '#cataracts', 'Cataracts'), ('', '#glaucoma', 'Glaucoma'), ('', '#laser-refractive', 'Laser refractive surgery'), ('', '#dry-eyes', 'Dry eyes'),
       ('', '#floaters', 'Floaters'), ('', '#educational-videos', 'Educational videos'), ('', '#videos', 'Procedure videos')]
s = rep(s, '  <section class="section tight">\n    <div class="container">\n      <article class="topic" id="cataracts">',
        '  <section class="section tight">\n    <div class="container">\n      ' + index(EDU, 'On this page', ' down') + '\n      <article class="topic" id="cataracts">')
s = rep(s, 'Treatment lowers pressure with drops, laser or surgery, and the vision you have is protected.', 'Treatment lowers pressure with drops, laser or surgery, to help protect the vision you have.')
# a video or two beside the topic it explains
for tid, ids in (('cataracts', ('19-cataract', '18-measuring-for-cataract-surgery')), ('glaucoma', ('20-glaucoma', '08-clicker-test')),
                 ('laser-refractive', ('17-corneal-map',)), ('floaters', ('21-floaters', '22-flashes-curtain'))):
    s, n = re.subn(rf'(<article class="topic" id="{tid}">\s*<div class="meta"><h2 class="h2">[^<]*</h2>)(</div>)', lambda m: m.group(1) + watch(*ids) + m.group(2), s)
    if n != 1: raise SystemExit('education video: ' + tid)
VIDEOS = '    </div>\n  </section>\n\n' + vsection(layout_short(), ' id="educational-videos"') + '\n  <section class="section tight">\n    <div class="container">\n'
i = s.index('      <article class="topic" id="videos">')
s = s[:i].rstrip() + '\n' + VIDEOS + s[i:]
s = rep(s, 'A laser can reshape it so light focuses correctly without glasses.', 'A laser can reshape it so light focuses more accurately, reducing your dependence on glasses and contact lenses.')
s = rep(s, 'but it is the better choice for thinner corneas and some active lifestyles.', 'but it is often the better choice for thinner corneas and some active lifestyles.')
write(os.path.join(V2, 'eye-education.html'), s)

# video-options.html: the four layouts for that section, one under another, for the owner to choose from
a, b = s.index('<main id="main">'), s.index('</main>')
OPTS = [('Short list', 'Six picks in a tidy list. One line opens the rest. This is what the Eye Education page shows now.', layout_short()),
        ('Tabs', 'Every video, one group at a time.', layout_tabs()),
        ('Sliding row', 'Ten picks with larger pictures. The arrows, or a swipe, move the row.', layout_shelf()),
        ('Featured video', 'One video with its description, and five more beside it.', layout_spot())]
body = ('\n  <section class="page-head">\n    <div class="bg"><img src="assets/img/exam-closeup.jpg" alt="" style="object-position: 50% 35%"></div>\n    <div class="container">\n      <span class="eyebrow">Preview only</span>\n'
        '      <h1 class="h1" style="margin-top: 16px">Four ways to show the videos.</h1>\n'
        '      <p class="lead">Each one is a working version of the video section at the foot of the Eye Education page.</p>\n    </div>\n  </section>\n')
for k, (name, note, inner) in enumerate(OPTS, 1):
    body += (f'\n  <section class="section tight" style="padding-block: 0">\n    <div class="container opt-intro">\n      <h2 class="h3">Option {k}: {name}</h2>\n'
             f'      <p>{note}</p>\n    </div>\n  </section>\n' + vsection(inner))
o = s[:a] + '<main id="main">' + body + s[b:]
o = rep(o, '<title>Eye Education | Eye Site Sacramento</title>', '<title>Video section options | Eye Site Sacramento</title>')
write(os.path.join(V2, 'video-options.html'), o)

# =====================================================================
# locations.html: as approved, with a shorter request section
# =====================================================================
s = common(read(os.path.join(V1, 'locations.html')))
s, n = re.subn(r'\n      <p class="lead">Our Sacramento office is centrally located[^\n]*</p>', '', s)
if n != 1: raise SystemExit('locations lead')
s = rep(s, '''        <span class="eyebrow">Request an appointment</span>
        <h2 class="h2">Tell us when works, and we will call to confirm.</h2>
        <p>Prefer to talk? Call the office you would like to visit. For a same-day concern such as sudden vision loss, new flashes or floaters, or an eye injury, call rather than using this form.</p>''',
        '''        <h2 class="h2">Request an appointment</h2>
        <p>For a same-day concern such as sudden vision loss, new flashes or floaters, or an eye injury, call immediately.</p>''')
def drop_field(s, fid):
    s, n = re.subn(r'        <div class="field(?: wide)?">\n          <label for="' + fid + r'">.*?\n        </div>\n', '', s, flags=re.S)
    if n != 1: raise SystemExit('field ' + fid)
    return s
for fid in ('email', 'insurance', 'when'): s = drop_field(s, fid)
s = rep(s, '<div class="field">\n          <label for="reason">', '<div class="field wide">\n          <label for="reason">')
# hours last, so the address and parking rows line up across the two offices
s, n = re.subn(r'(\n              <dt>Hours</dt><dd>[^\n]*</dd>)(\n              <dt>Parking</dt><dd>[^\n]*</dd>)', r'\2\1', s)
if n != 2: raise SystemExit('office rows')
write(os.path.join(V2, 'locations.html'), s)

# =====================================================================
# specialties.html: the body comes from a separate file
# =====================================================================
s = common(read(os.path.join(V1, 'specialties.html')))
body = read(os.path.join(SCRATCH, 'specialties-main.html')).replace('{{ARROW}}', ARROW).replace('{{FOCUS}}', read(os.path.join(SCRATCH, 'focus-eye.partial.html')).strip())
a, b = s.index('<main id="main">'), s.index('</main>') + len('</main>')
s = s[:a] + body.strip() + s[b:]
for sid, vid in (('cataract', '19-cataract'), ('glaucoma', '20-glaucoma'), ('macular', '23-macular-degeneration'), ('vision', '07-dilation')):
    a = s.index(f'<article class="specialty" id="{sid}">')
    a = s.index('<div class="spec-body prose">', a)
    b = s.index('\n        </div>', a)
    s = s[:b] + '\n          ' + watch(vid) + s[b:]
write(os.path.join(V2, 'specialties.html'), s)
print('built', len(videos), 'videos')
