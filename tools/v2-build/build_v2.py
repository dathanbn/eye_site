"""Build site-v2 from the approved site. Reads site/ (never writes it), writes site-v2/.
Usage: python -I tools/v2-build/build_v2.py <project root> <folder holding v2-add.css, v2-add.js, specialties-main.html, tech-eye.partial.html>
Run make_eye_art.py first if the artwork changed."""
import json, os, re, sys

ROOT, SCRATCH = sys.argv[1], sys.argv[2]
V1, V2 = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'site-v2')
VER = '40'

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
PLAY = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>'

# ---------- videos ----------
videos = json.loads(read(os.path.join(V2, 'assets', 'video', 'videos.json')))
def clock(sec): return f'{sec // 60}:{sec % 60:02d}'
def spoken(sec):
    m, s = divmod(sec, 60)
    parts = ([f'{m} minute' + ('s' if m != 1 else '')] if m else []) + ([f'{s} second' + ('s' if s != 1 else '')] if s else [])
    return ' '.join(parts)
def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
def vcard(v):
    """One row in the video list: a small thumbnail, the title and the running time."""
    vid = v['id']
    extra = ''
    for attr, ext in (('data-captions', 'vtt'), ('data-transcript', 'txt')):
        rel = f'assets/video/captions/{vid}.{ext}'
        if os.path.exists(os.path.join(V2, rel)): extra += f' {attr}="{rel}"'
    return (f'<a class="vcard" href="{v["src"]}" data-video data-title="{esc(v["title"])}" data-group="{esc(v["group"])}" data-blurb="{esc(v["blurb"])}"{extra} '
            f'aria-label="Play video: {esc(v["title"])}, {spoken(v["duration"])}">'
            f'<span class="thumb"><img src="{v["poster"]}" alt="" width="540" height="960" loading="lazy">{PLAY}</span>'
            f'<span class="title">{esc(v["title"])}</span><span class="time">{clock(v["duration"])}</span></a>')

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
s = rep(s, '<h2 class="h2">We accept all major plans.</h2>', '<h2 class="h2">We accept Medicare and most major plans.</h2>')
s = rep(s, '\n        <p class="lead">Call either office or send a request online. We confirm every appointment by phone within one business day.</p>', '')
# one layer fewer above each heading
for label in ('The surgeons', 'Specialties', 'Our offices', 'Insurance'):
    s = no_eyebrow(s, label)
s = rep(s, '<h2 class="h2" style="margin-top: 12px">', '<h2 class="h2">', count=3)
s = rep(s, 'Calm rooms, modern lanes, convenient free parking.', 'Calm rooms, convenient free parking.')
s = rep(s, 'Bring your card to your first visit. If your plan is not shown here, call either office and we will check it before you come in.', 'Plan not shown? Call either office and we will check it.')

# split into sections on the comment markers
marks = ['Hero', 'Trust panel', 'About', 'Specialties', 'Technology panels', 'Doctors', 'Office gallery', 'Insurance', 'Locations', 'CTA']
pos = [s.index(f'  <!-- {m} -->') for m in marks]
end = s.index('</main>')
head, tail = s[:pos[0]], s[end:]
sec = {m: s[pos[i]:(pos[i + 1] if i + 1 < len(pos) else end)] for i, m in enumerate(marks)}

# technology: the two panels, kept short. The first one's picture is an eye that shows each technology.
EYE = read(os.path.join(SCRATCH, 'tech-eye.partial.html')).strip()
TECH_ITEMS = [
    ('lens', 'Premium lens implants', 'Clareon PanOptix Pro and the Light Adjustable Lens.', 'A lens implant: a clear round lens with fine rings and two curved support arms'),
    ('laser', 'LenSx femtosecond laser', 'Image-guided, laser-assisted cataract surgery.', "An eye seen from the front with the laser's guide pattern over the lens"),
    ('scan', 'ZEISS OCT 3D imaging', 'Retinal nerve fibers mapped layer by layer.', 'A cross-section of an eye with a scan line reaching the retina, and the layers of the retina shown below it'),
]
buttons = '\n'.join(f'        <button type="button" data-tech-for="tech-eye" data-tech="{k}" data-label="{esc(lab)}" aria-pressed="{"true" if i == 0 else "false"}"><b>{t}</b><span>{d}</span></button>'
                    for i, (k, t, d, lab) in enumerate(TECH_ITEMS))
panels = sec['Technology panels']
a = panels.index('  <section class="feature">')
b = panels.index('  <section class="feature flip">')
PANEL1 = f'''  <section class="feature" id="technology">
    <div class="photo tech-eye" id="tech-eye" data-tech-eye data-mode="lens">
      {EYE}
    </div>
    <div class="panel ice">
      <h2 class="h2">Laser precision, surgeon's judgment.</h2>
      <div class="tech-list" role="group" aria-label="Choose a technology to see its picture">
{buttons}
      </div>
      <a class="link" href="specialties.html#cataract">Premium cataract surgery {ARROW}</a>
    </div>
  </section>
'''
panels = panels[:a] + PANEL1 + panels[b:]
panels, n = re.subn(r'\n      <p>Once your eye has healed, a series of painless light treatments[^\n]*</p>', '', panels)
if n != 1: raise SystemExit('LAL text')

# doctors: the same line under every name goes
doctors = sec['Doctors']
doctors = rep(doctors, '<span class="role">Board-certified ophthalmologist</span>', '', count=5)
doctors = rep(doctors, 'Four decades of surgical experience. Recognized by their peers.', 'Board-certified surgeons, recognized by their peers.')
doctors, n = re.subn(r'<span class="spec">Comprehensive and diabetic eye exams[^<]*</span>\s*', '', doctors)
if n != 1: raise SystemExit('optometry line')
doctors, n = re.subn(r'<span class="accolade">.*?</span></a>', '</a>', doctors)
if n != 5: raise SystemExit('accolades')

# specialties: three cards, then the rest as links
def card(href, photo, title, text):
    return (f'        <a class="card" href="{href}">\n          {photo}\n'
            f'          <div class="body"><h3 class="h3">{title}</h3><p>{text}</p><span class="link">Learn more {ARROW}</span></div>\n        </a>\n')
def photo(src, alt, cls='zoom'):
    return f'<div class="photo {cls}"><img src="assets/img/{src}" alt="{alt}" loading="lazy"></div>'
cards = ''.join([
    card('specialties.html#laser', photo('v2/eye-lasik.svg', 'An eye with a colored map of the cornea laid over it', 'zoom art'), 'LASIK and PRK',
         'Laser vision correction.'),
    card('specialties.html#cataract', photo('v2/lens-implant.svg', 'Illustration of a lens implant', 'zoom art'), 'Premium cataract surgery',
         'Premium lens implant specialists.'),
    card('specialties.html#glaucoma', photo('exam-closeup.jpg', 'A slit lamp examination'), 'Glaucoma',
         'Care that protects your optic nerve.'),
])
MORE = [('specialties.html#diabetic', 'Diabetic eye care'), ('specialties.html#macular', 'Macular degeneration'), ('specialties.html#dry-eye', 'Dry eye therapy'),
        ('specialties.html#vision', 'Eye exams'), ('specialties.html#more', 'And more')]
more = ('      <ul class="pills">' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in MORE) + '</ul>\n')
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
# a small portrait for each doctor at the top, linking to their profile
DOCS = [('jones', 'Dr. Jones'), ('serdahl', 'Dr. Serdahl'), ('kira', 'Dr. Kira'), ('palmer', 'Dr. Palmer'), ('rashidi', 'Dr. Rashidi'), ('chun', 'Dr. Chun'), ('minhas', 'Dr. Minhas')]
for k, _ in DOCS: assert f'id="{k}"' in s and os.path.exists(os.path.join(V1, 'assets', 'img', f'dr-{k}.jpg'))
jump = ('<nav class="doc-jump" aria-label="Jump to a doctor">' + ''.join(
    f'<a href="#{k}"><span class="ph"><img src="assets/img/dr-{k}.jpg" alt="" width="64" height="64"></span><span>{n}</span></a>' for k, n in DOCS) + '</nav>')
s = rep(s, '<p class="lead">Five esteemed board-certified ophthalmologists, and two optometrists, in practice here since 1987.</p>', jump)
s = rep(s, '<span class="eyebrow">Ophthalmologists</span><h2 class="h2" style="margin-top: 12px">Medical and surgical eye care</h2>', '<h2 class="h2">Ophthalmologists</h2>')
s = rep(s, '<span class="eyebrow">Optometrists</span><h2 class="h2" style="margin-top: 12px">Eye exams and medical eye care, alongside the surgeons</h2>', '<h2 class="h2">Optometrists</h2>')
s = rep(s, '\n        <p class="lead">Request an appointment with any of our doctors at either office. We confirm by phone within one business day.</p>', '')
write(os.path.join(V2, 'doctors.html'), s)

# =====================================================================
# eye-education.html
# =====================================================================
s = common(read(os.path.join(V1, 'eye-education.html')))
s = rep(s, 'Bring your questions to your visit.</p>\n    </div>\n  </section>', 'Bring your questions to your visit.</p>\n      <ul class="jump"><li><a href="#educational-videos">Educational videos</a></li><li><a href="#videos">Procedure videos</a></li></ul>\n    </div>\n  </section>')
s = rep(s, 'Treatment lowers pressure with drops, laser or surgery, and the vision you have is protected.', 'Treatment lowers pressure with drops, laser or surgery, to help protect the vision you have.')
groups = ['Eye conditions', 'Tests explained', 'At your exam']
gh = ''
for g in groups:
    vs = [v for v in videos if v['group'] == g]
    gh += (f'      <div class="vgroup">\n        <span class="eyebrow">{g}</span>\n'
           f'        <div class="vlist">\n          ' + '\n          '.join(vcard(v) for v in vs) + '\n        </div>\n      </div>\n')
assert sum(1 for v in videos if v['group'] in groups) == len(videos)
VIDEOS = f'''    </div>
  </section>

  <section class="section tight surface" id="educational-videos">
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">Educational videos</span>
        <h2 class="h2">One-minute answers.</h2>
      </div>
{gh}    </div>
  </section>

  <section class="section tight">
    <div class="container">
'''
i = s.index('      <article class="topic" id="videos">')
s = s[:i].rstrip() + '\n' + VIDEOS + s[i:]
s = rep(s, 'A laser can reshape it so light focuses correctly without glasses.', 'A laser can reshape it so light focuses more accurately, reducing your dependence on glasses and contact lenses.')
s = rep(s, 'but it is the better choice for thinner corneas and some active lifestyles.', 'but it is often the better choice for thinner corneas and some active lifestyles.')
write(os.path.join(V2, 'eye-education.html'), s)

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
        <p>For a same-day concern such as sudden vision loss, new flashes or floaters, or an eye injury, call rather than using this form.</p>''')
def drop_field(s, fid):
    s, n = re.subn(r'        <div class="field(?: wide)?">\n          <label for="' + fid + r'">.*?\n        </div>\n', '', s, flags=re.S)
    if n != 1: raise SystemExit('field ' + fid)
    return s
for fid in ('email', 'insurance', 'when', 'notes'): s = drop_field(s, fid)
s = rep(s, '<div class="field">\n          <label for="reason">', '<div class="field wide">\n          <label for="reason">')
write(os.path.join(V2, 'locations.html'), s)

# =====================================================================
# specialties.html: the body comes from a separate file
# =====================================================================
s = common(read(os.path.join(V1, 'specialties.html')))
body = read(os.path.join(SCRATCH, 'specialties-main.html')).replace('{{ARROW}}', ARROW)
a, b = s.index('<main id="main">'), s.index('</main>') + len('</main>')
s = s[:a] + body.strip() + s[b:]
write(os.path.join(V2, 'specialties.html'), s)
print('built', len(videos), 'videos')
