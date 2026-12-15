"""Build site-v2 from the approved site. Reads site/ (never writes it), writes site-v2/.
Usage: python -I tools/v2-build/build_v2.py <project root> <folder holding v2-add.css, v2-add.js, specialties-main.html>"""
import json, os, re, sys

ROOT, SCRATCH = sys.argv[1], sys.argv[2]
V1, V2 = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'site-v2')
VER = '21'

def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(s)
def rep(s, old, new, count=1):
    n = s.count(old)
    if n < 1 or (count and n != count): raise SystemExit(f'expected {count} of {old[:70]!r}, found {n}')
    return s.replace(old, new)

ARROW = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
PHONE = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'
PLAY = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>'

def call_row(about=''):
    a = f' about {about}' if about else ''
    return (f'<div class="call-row"><a class="btn btn-call" href="tel:+19164528105">{PHONE}<span><b>Call Sacramento</b>{a} · 916-452-8105</span></a>'
            f'<a class="btn btn-call" href="tel:+19169839823">{PHONE}<span><b>Call Folsom</b>{a} · 916-983-9823</span></a></div>')

# ---------- videos ----------
videos = json.loads(read(os.path.join(V2, 'assets', 'video', 'videos.json')))
BYID = {v['id']: v for v in videos}
def clock(sec): return f'{sec // 60}:{sec % 60:02d}'
def spoken(sec):
    m, s = divmod(sec, 60)
    parts = ([f'{m} minute' + ('s' if m != 1 else '')] if m else []) + ([f'{s} second' + ('s' if s != 1 else '')] if s else [])
    return ' '.join(parts)
def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
def vcard(v):
    vid = v['id']
    extra = ''
    for attr, ext in (('data-captions', 'vtt'), ('data-transcript', 'txt')):
        rel = f'assets/video/captions/{vid}.{ext}'
        if os.path.exists(os.path.join(V2, rel)): extra += f' {attr}="{rel}"'
    return (f'<a class="vcard" href="{v["src"]}" data-video data-title="{esc(v["title"])}" data-group="{esc(v["group"])}" data-blurb="{esc(v["blurb"])}"{extra} '
            f'aria-label="Play video: {esc(v["title"])}, {spoken(v["duration"])}">'
            f'<span class="poster"><img src="{v["poster"]}" alt="" width="540" height="960" loading="lazy"><span class="play">{PLAY}</span><span class="time">{clock(v["duration"])}</span></span>'
            f'<span class="title">{esc(v["title"])}</span><span class="blurb">{esc(v["blurb"])}</span></a>')

# ---------- shared edits ----------
NAV_PHONES = '<div class="nav-phones"><span>Sacramento <a href="tel:+19164528105">916-452-8105</a></span><span>Folsom <a href="tel:+19169839823">916-983-9823</a></span></div>\n      '
def common(s, topo=False):
    s = rep(s, '<link rel="stylesheet" href="styles.css?v=13">', f'<meta name="robots" content="noindex">\n<link rel="stylesheet" href="styles.css?v={VER}">')
    scripts = f'<script src="site.js?v={VER}"></script>' + (f'\n<script src="topo.js?v={VER}"></script>' if topo else '')
    s = rep(s, '<script src="site.js?v=4"></script>', scripts)
    s, n = re.subn(r'(<a class="btn btn-primary" href="(?:locations\.html)?#appointment">Schedule</a>)', lambda m: NAV_PHONES + m.group(1), s)
    if n != 1: raise SystemExit(f'nav button: {n}')
    s = rep(s, '>Schedule Appointment</a>', '>Schedule by phone</a>', count=0)
    s = rep(s, '<li><a href="locations.html#appointment">Request an appointment</a></li>', '<li><a href="locations.html#appointment">Schedule by phone</a></li>')
    s = rep(s, '<button class="nav-toggle"', '<button type="button" class="nav-toggle"')
    return s

# ---------- styles and script ----------
write(os.path.join(V2, 'styles.css'), read(os.path.join(V1, 'styles.css')).rstrip('\n') + '\n' + read(os.path.join(SCRATCH, 'v2-add.css')))
js = read(os.path.join(V1, 'site.js'))
js, n = re.subn(r"\n  // Appointment request form:.*?\n  \}\n(?=\}\)\(\);)", '\n', js, flags=re.S)
if n != 1 or 'Request received' in js: raise SystemExit('form handler not removed')
write(os.path.join(V2, 'site.js'), js.rstrip('\n') + '\n' + read(os.path.join(SCRATCH, 'v2-add.js')))

# =====================================================================
# index.html
# =====================================================================
s = common(read(os.path.join(V1, 'index.html')), topo=True)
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

# hero, trust, about
s = rep(s, '<p class="lead">Sacramento\'s most established eye surgeons, since 1987.</p>', '<p class="lead">LASIK, PRK and premium cataract surgery in Sacramento and Folsom.</p>')
s = rep(s, '<a class="btn btn-secondary" href="doctors.html">Meet the doctors</a>', '<a class="btn btn-secondary" href="specialties.html">LASIK and lens options</a>')
s = rep(s, '<span class="num">All major</span><span class="label">Insurance plans accepted, including Medicare</span>', '<span class="num">Medicare</span><span class="label">And most major insurance plans accepted</span>')
s = rep(s, '<h2 class="h2">The premier center for every eye care need in the Sacramento region.</h2>', '<h2 class="h2">Complete eye care for the Sacramento region, from one team.</h2>')
s = rep(s, '<h2 class="h2">We accept all major plans.</h2>', '<h2 class="h2">We accept Medicare and most major plans.</h2>')
s = rep(s, 'Call either office or send a request online. We confirm every appointment by phone within one business day.', 'Call the office you would like to visit. New patients are welcome at both.')

# split into sections on the comment markers
marks = ['Hero', 'Trust panel', 'About', 'Specialties', 'Technology panels', 'Doctors', 'Office gallery', 'Insurance', 'Locations', 'CTA']
pos = [s.index(f'  <!-- {m} -->') for m in marks]
end = s.index('</main>')
head, tail = s[:pos[0]], s[end:]
sec = {m: s[pos[i]:(pos[i + 1] if i + 1 < len(pos) else end)] for i, m in enumerate(marks)}

TECH = f'''  <!-- Technology: measurement -->
  <section class="section navy tech" id="technology">
    <div class="container">
      <div class="tech-top">
        <div class="tech-map">
          <canvas id="topo-main" data-topo="astig" width="500" height="500">A colored map of a cornea with astigmatism: a warm, steeper band runs top to bottom through a cooler, flatter surround.</canvas>
          <div class="topo-scale" aria-hidden="true"><span>Flatter</span><i></i><span>Steeper</span></div>
          <div class="seg" role="group" aria-label="Choose an example cornea">
            <button type="button" data-topo-for="topo-main" data-topo-mode="round" aria-pressed="false">Round cornea</button>
            <button type="button" data-topo-for="topo-main" data-topo-mode="astig" aria-pressed="true">Astigmatism</button>
          </div>
          <p class="desc" data-topo-desc="topo-main" aria-live="polite">A warm bow-tie: this cornea is steeper top to bottom than side to side. That is astigmatism, and it changes which lens or laser treatment fits.</p>
          <p class="fine">Illustrative example, not a patient's scan</p>
        </div>
        <div class="tech-copy">
          <span class="eyebrow">Technology</span>
          <h2 class="h2">Measured <em class="accent">before</em> anything is decided.</h2>
          <p class="lead">Before LASIK or cataract surgery, we map each eye with the NIDEK OPD-Scan III. In one sitting it charts the shape of your cornea and how light travels through the whole eye, so your surgeon plans around your eye, not an average one.</p>
          <p>The colored map is called a corneal topography. Warm colors show where the cornea is steeper, cool colors where it is flatter. It helps your surgeon judge whether laser vision correction suits you, and which lens fits your eye in cataract surgery.</p>
          <dl class="tech-stats">
            <div><dt>measurements in one sitting</dt><dd>5</dd></div>
            <div><dt>or more points mapped across the cornea</dt><dd>11,880</dd></div>
            <div><dt>seconds or less for each eye</dt><dd>10</dd></div>
          </dl>
          <p class="src">Figures as published for the OPD-Scan III by NIDEK and its U.S. distributor.</p>
        </div>
      </div>
      <div class="tech-top second">
        <div class="tech-copy">
          <span class="eyebrow">ZEISS OCT</span>
          <h3 class="h2">Retinal nerve fiber imaging.</h3>
          <p class="lead">Optical coherence tomography scans the back of your eye with light. Nothing touches the eye, and the scan takes a few minutes.</p>
          <p>It measures the thickness of the nerve fiber layer around your optic nerve and compares it with the expected range. That can help our doctors find signs of glaucoma damage early, often before you notice a change in vision. The same instrument scans the macula, the center of the retina, which helps us follow macular degeneration and diabetic changes over time.</p>
          <a class="link" href="specialties.html#glaucoma" style="justify-self: start">About glaucoma care {ARROW}</a>
        </div>
        <figure class="tech-chart">
          <img src="assets/img/v2/oct-nerve-fiber.svg" width="640" height="400" loading="lazy" alt="Chart of nerve fiber layer thickness around the optic nerve: a white line with two peaks sitting inside a green band that marks the expected range.">
          <figcaption>Illustrative example, not a patient's scan</figcaption>
        </figure>
      </div>
    </div>
  </section>

'''

panels = sec['Technology panels'].replace('<!-- Technology panels -->', '<!-- Premium cataract surgery panels -->')
panels = rep(panels, '<span class="eyebrow">Technology</span>', '<span class="eyebrow">Premium cataract surgery</span>')
panels = rep(panels, '<span>Multifocal and toric lens implants</span>', '<span>Clareon PanOptix Pro trifocal and toric lens implants</span>')
panels = rep(panels, '<span>Zeiss OCT retinal nerve-fiber imaging</span>', '<span>The Light Adjustable Lens, fine-tuned after surgery</span>')
panels = rep(panels, f'About cataract surgery {ARROW}', f'Premium cataract surgery {ARROW}')
panels = rep(panels, 'a series of painless light treatments adjusts the lens to your real-world vision, so the prescription is set by what you see, not by a prediction made before surgery.',
             'a series of light treatments in our office adjusts the lens to your real-world vision, so the prescription is set by what you see, not by a prediction made before surgery. You wear UV-protective glasses until the final treatment locks the lens in.')

def card(href, photo, title, text):
    return (f'        <a class="card" href="{href}">\n          {photo}\n'
            f'          <div class="body"><h3 class="h3">{title}</h3><p>{text}</p><span class="link">Learn more {ARROW}</span></div>\n        </a>\n')
def photo(src, alt, style=''):
    st = f' style="{style}"' if style else ''
    return f'<div class="photo zoom"><img src="assets/img/{src}" alt="{alt}" loading="lazy"{st}></div>'
cards = ''.join([
    card('specialties.html#laser', '<div class="photo drawn"><canvas data-topo="astig" data-topo-static width="300" height="300">A colored map of a cornea.</canvas></div>', 'LASIK and PRK',
         'Laser vision correction for people who want to depend less on glasses and contacts. It starts with a candidacy exam and a map of your cornea.'),
    card('specialties.html#cataract', photo('cataract-anatomy.jpg', "Cross-section animation of the eye from the practice's cataract video"), 'Premium cataract surgery',
         'Laser-assisted LenSx surgery with premium lens options: the Light Adjustable Lens, fine-tuned after your procedure, and the Clareon PanOptix Pro trifocal.'),
    card('specialties.html#glaucoma', photo('exam-closeup.jpg', 'A slit lamp examination'), 'Glaucoma',
         'Pressure monitoring, OCT nerve fiber imaging, drops, laser treatment and surgery to protect your optic nerve for the long term.'),
    card('specialties.html#diabetic', photo('exam-slit-lamp-portrait.jpg', 'A dilated eye exam', 'object-position: 50% 30%'), 'Diabetic eye care',
         'Annual dilated exams and treatment for diabetic retinopathy, coordinated with your primary care team.'),
    card('specialties.html#dry-eye', photo('exam-phoropter.jpg', 'A refraction exam with a phoropter'), 'Dry eye, retina and urgent care',
         'Dry eye therapy, macular degeneration, floaters and flashes, red or painful eyes, and sudden changes in vision.'),
    card('specialties.html#vision', photo('exam-slit-lamp.jpg', 'An eye exam at the slit lamp'), 'Comprehensive vision care',
         'Routine and diabetic eye exams, glasses prescriptions, and the early detection that keeps small problems small.'),
])
spec = sec['Specialties']
a, b = spec.index('      <div class="cards">\n') + len('      <div class="cards">\n'), spec.index('      </div>\n    </div>\n  </section>')
spec = spec[:a] + cards + spec[b:]

teaser_ids = ['19-cataract', '17-corneal-map', '18-measuring-for-cataract-surgery', '20-glaucoma']
TEASER = f'''  <!-- Videos -->
  <section class="section tight" id="videos">
    <div class="container">
      <div class="section-head split">
        <div><span class="eyebrow">Eye education</span><h2 class="h2" style="margin-top: 12px">Short answers to the questions patients ask most.</h2></div>
        <a class="link" href="eye-education.html#educational-videos">All {len(videos)} videos {ARROW}</a>
      </div>
      <div class="vgrid four">
        {(chr(10) + "        ").join(vcard(BYID[i]) for i in teaser_ids)}
      </div>
    </div>
  </section>

'''
order = [sec['Hero'], sec['Trust panel'], sec['About'], TECH, panels, sec['Doctors'], spec, TEASER, sec['Office gallery'], sec['Insurance'], sec['Locations'], sec['CTA']]
out = head + ''.join(order) + tail
# Wording fixes from the independent review of the build
out = rep(out, 'The LenSx femtosecond laser performs the most delicate steps of cataract surgery with computer-guided accuracy, and your surgeon finishes the procedure by hand.', 'The LenSx laser can make the incisions and soften the cataract under computer guidance, and your surgeon completes the procedure by hand.')
out = rep(out, 'Complete eye care, from your first exam through surgery.', 'From laser vision correction to your yearly exam.')
out = rep(out, 'Calm rooms, modern lanes, convenient free parking.', 'Calm rooms, modern equipment, convenient free parking.')
out = rep(out, 'alt="Hallway to the exam lanes"', 'alt="Hallway to the exam rooms"')
write(os.path.join(V2, 'index.html'), out)

# =====================================================================
# doctors.html
# =====================================================================
s = common(read(os.path.join(V1, 'doctors.html')))
s = rep(s, "Sacramento's most established eye surgeons, and the optometrists who work", 'Board-certified eye surgeons, and the optometrists who work')
s = rep(s, '<dt>Hometown</dt><dd>Born and raised in Sacramento</dd>', '<dt>Service</dt><dd>U.S. Air Force veteran</dd>\n            <dt>Hometown</dt><dd>Born and raised in Sacramento</dd>')
s = rep(s, 'Home-grown in Sacramento, Dr. Chun has provided', 'Home-grown in Sacramento and a U.S. Air Force veteran, Dr. Chun has provided')
s = rep(s, 'Dr. Chun received his Doctor of Optometry degree from the Southern California College of Optometry in 2007.', 'Dr. Chun served in the U.S. Air Force before earning his Doctor of Optometry degree from the Southern California College of Optometry in 2007.')
s = rep(s, 'request an appointment with Dr. Chun', 'call either office to schedule with Dr. Chun')
s = rep(s, 'Request an appointment with any of our doctors at either office. We confirm by phone within one business day.', 'Call either office to schedule with any of our doctors.')
s = rep(s, 'Capital City Surgery Center', 'Capitol City Surgery Center', count=2)
write(os.path.join(V2, 'doctors.html'), s)

# =====================================================================
# eye-education.html
# =====================================================================
s = common(read(os.path.join(V1, 'eye-education.html')))
s = rep(s, 'Bring your questions to your visit.</p>\n    </div>\n  </section>', 'Bring your questions to your visit.</p>\n      <ul class="jump"><li><a href="#educational-videos">Educational videos</a></li><li><a href="#videos">Procedure videos</a></li></ul>\n    </div>\n  </section>')
s = rep(s, 'Treatment lowers pressure with drops, laser or surgery, and the vision you have is protected.', 'Treatment lowers pressure with drops, laser or surgery, to help protect the vision you have.')
s = rep(s, 'Bring your questions to your visit. We confirm every appointment by phone within one business day.', 'Bring your questions to your visit. Call the office you would like to visit to schedule.')
groups = ['Eye conditions', 'Tests explained', 'At your exam']
notes = {'Eye conditions': 'What they are and what we do about them', 'Tests explained': 'What each machine and chart is checking', 'At your exam': 'Why we ask what we ask'}
gh = ''
for g in groups:
    vs = [v for v in videos if v['group'] == g]
    gh += (f'      <div class="vgroup">\n        <div class="vgroup-head"><h3 class="h3">{g}</h3><span class="caption">{notes[g]} · {len(vs)} videos</span></div>\n'
           f'        <div class="vgrid">\n          ' + '\n          '.join(vcard(v) for v in vs) + '\n        </div>\n      </div>\n')
assert sum(1 for v in videos if v['group'] in groups) == len(videos)
VIDEOS = f'''    </div>
  </section>

  <section class="section surface" id="educational-videos">
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">Educational videos</span>
        <h2 class="h2">One-minute answers to what happens at the eye doctor.</h2>
        <p class="lead">Short animated explainers made by our practice. Choose a video to play it here. Each one has on-screen captions and a written transcript.</p>
      </div>
{gh}      <p class="caption mt-12">These videos are for general education. They are not medical advice and do not replace an exam.</p>
    </div>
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
# locations.html
# =====================================================================
s = common(read(os.path.join(V1, 'locations.html')))
s = rep(s, '<img src="assets/img/office-5.jpg" alt="The Light Adjustable Lens treatment device" loading="lazy" style="object-position: 50% 35%">', '<img src="assets/img/office-hall.jpg" alt="Hallway to the exam rooms" loading="lazy">')
APPT = f'''  <section class="section surface" id="appointment">
    <div class="container">
      <div class="section-head">
        <span class="eyebrow">Schedule by phone</span>
        <h2 class="h2">Call the office you would like to visit.</h2>
        <p class="lead">Appointments are scheduled by phone, so you can ask about timing, insurance and which doctor to see in one call. New patients are welcome at both offices.</p>
      </div>
      <div class="call-cards">
        <div class="call-card">
          <span class="eyebrow">Sacramento</span>
          <a class="phone" href="tel:+19164528105">916-452-8105</a>
          <p>4925 J Street, Sacramento<br>Monday to Friday, 8:00am to 5:00pm</p>
          <a class="btn btn-navy" href="tel:+19164528105">Call Sacramento</a>
        </div>
        <div class="call-card">
          <span class="eyebrow">Folsom</span>
          <a class="phone" href="tel:+19169839823">916-983-9823</a>
          <p>2160 E Bidwell Street, Folsom<br>Monday to Thursday, 8:00am to 4:30pm · Friday, 6:30am to 2:00pm</p>
          <a class="btn btn-navy" href="tel:+19169839823">Call Folsom</a>
        </div>
      </div>
      <div class="grid cols-2" style="margin-top: clamp(40px, 5vw, 64px); gap: clamp(32px, 5vw, 80px)">
        <div class="stack">
          <h3 class="h3">Have these ready</h3>
          <ul class="ready">
            <li>Your insurance card</li>
            <li>The name of your referring doctor, if you have one</li>
            <li>A list of your current medications</li>
            <li>A few days and times that work for you</li>
          </ul>
        </div>
        <div class="stack">
          <h3 class="h3">If it cannot wait</h3>
          <p>Sudden vision loss, new flashes or a shower of floaters, a curtain over part of your vision, or an eye injury should be seen the same day. Call either office during business hours. If the office is closed, go to the nearest emergency room or call 911.</p>
        </div>
      </div>
    </div>
  </section>
'''
a = s.index('  <section class="section surface" id="appointment">')
b = s.index('</main>')
s = s[:a] + APPT + s[b:]
s = rep(s, '<span class="eyebrow">Locations &amp; appointments</span>', '<span class="eyebrow">Locations &amp; scheduling</span>')
s = rep(s, 'Request an appointment online or call.', 'Call either office to schedule.')
write(os.path.join(V2, 'locations.html'), s)

# =====================================================================
# specialties.html: the body comes from a separate file
# =====================================================================
s = common(read(os.path.join(V1, 'specialties.html')), topo=True)
body = read(os.path.join(SCRATCH, 'specialties-main.html'))
body = body.replace('{{ARROW}}', ARROW).replace('{{CALL_LASIK}}', call_row('LASIK or PRK')).replace('{{CALL_CATARACT}}', call_row('cataract surgery'))
a, b = s.index('<main id="main">'), s.index('</main>') + len('</main>')
s = s[:a] + body.strip() + s[b:]
write(os.path.join(V2, 'specialties.html'), s)
print('built', len(videos), 'videos')
