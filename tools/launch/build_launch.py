"""Build the copy of the V2 site that goes on the clinic's own address, hosted on Cloudflare.

Usage: python -I tools/launch/build_launch.py <project root> <output folder> [--final]

It copies site-v2/ and makes the changes that only belong on the live address:
  - the "hide from search engines" tag comes off every page, and each page names its own address
  - page addresses lose their ".html" (Cloudflare serves /doctors, not /doctors.html)
  - sitemap.xml and robots.txt
  - _redirects: every address the old Wix site used is sent to its new page, permanently
  - _headers: standard browser security settings
  - a "page not found" page
  - the two launch-day fallbacks set just below

With --final it refuses to build while anything on the launch list is still open.
To look at the result on this computer: python -I tools/launch/preview.py <output folder>
"""
import os, re, shutil, sys

# ---------- launch-day settings ----------
# The appointment form has nowhere private to send a request yet.
#   'call'  the form is replaced by "call to schedule" rows (nothing is collected from the patient)
#   'keep'  the form stays; the build then refuses --final, because the form sends nothing
FORM = 'call'
# The six "Procedure videos" links point at pages on the old Wix site, which stop working at the switch.
#   'remove'  that section and its entry in the page directory are left out
#   'keep'    they stay; the build then refuses --final
PROCEDURE_VIDEOS = 'remove'

ROOT, OUT = sys.argv[1], sys.argv[2]
FINAL = '--final' in sys.argv[3:]
SRC = os.path.join(ROOT, 'site-v2')
DOMAIN = 'https://www.eyesitemd.com'
ARROW = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(s)
def one(pattern, repl, s, what, flags=re.S):
    s, n = re.subn(pattern, repl, s, flags=flags)
    if n != 1: raise SystemExit(f'expected exactly one {what}, found {n}')
    return s

if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('_proto'))
pages = sorted(f for f in os.listdir(OUT) if f.endswith('.html'))
stems = [p[:-5] for p in pages]
assert 'index' in stems

# ---------- launch-day fallbacks ----------
if FORM == 'call':
    p = os.path.join(OUT, 'locations.html')
    s = read(p)
    old = re.search(r'<section class="section surface" id="appointment">.*?</section>', s, re.S)
    if not old: raise SystemExit('appointment section not found')
    offices = re.findall(r'<strong[^>]*>([^<]+)</strong> <a href="(tel:[^"]+)">([^<]+)</a>', old.group(0))
    if len(offices) != 2 or '<form' not in old.group(0): raise SystemExit('appointment section has changed; check the call fallback')
    rows = ''.join(f'<a href="{tel}"><span class="t">{name}<small>{num}</small></span>{ARROW}</a>' for name, tel, num in offices)
    s = s.replace(old.group(0), f'''<section class="section surface" id="appointment">
    <div class="container editorial">
      <div class="stack">
        <h2 class="h2">Schedule an appointment</h2>
        <p>Call the office you would like to visit and our staff will find a time with you.</p>
        <p>For a same-day concern such as sudden vision loss, new flashes or floaters, or an eye injury, call immediately.</p>
      </div>
      <nav class="index call" aria-label="Call to schedule">{rows}</nav>
    </div>
  </section>''')
    write(p, s)
    p = os.path.join(OUT, 'styles.css')
    write(p, read(p) + '''
/* launch: "call to schedule" rows that stand in for the appointment form */
.index.call { grid-template-columns: minmax(0, 1fr); }
.index.call .t { display: grid; gap: 4px; }
.index.call .t small { font: 400 16px/1.5 var(--font-sans); letter-spacing: 0; color: var(--mute); }
main .index.call > a { min-height: 88px; }
main .index.call > a:last-child { border-bottom: 1px solid var(--hairline); }
''')

if PROCEDURE_VIDEOS == 'remove':
    p = os.path.join(OUT, 'eye-education.html')
    s = read(p)
    s = one(r'\s*<article class="topic" id="videos">.*?</article>', '', s, 'procedure videos section')
    s = one(r'<a href="#videos">.*?</a>', '', s, 'procedure videos directory entry')
    write(p, s)

# ---------- every page: visible to search engines, named by its own address, links without ".html" ----------
NOINDEX = '<meta name="robots" content="noindex">\n'
def path_of(stem): return '/' if stem == 'index' else '/' + stem
def short(m):
    stem, frag = m.group(1), m.group(2) or ''
    return f'href="{"./" if stem == "index" else stem}{frag}"'
LINK = re.compile(r'href="(' + '|'.join(map(re.escape, stems)) + r')\.html(#[^"]*)?"')
for stem in stems:
    p = os.path.join(OUT, stem + '.html')
    s = read(p)
    if s.count(NOINDEX) != 1 or s.count('</title>\n') != 1: raise SystemExit('unexpected head in ' + stem)
    s = s.replace(NOINDEX, '').replace('</title>\n', f'</title>\n<link rel="canonical" href="{DOMAIN}{path_of(stem)}">\n')
    write(p, LINK.sub(short, s))

write(os.path.join(OUT, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{DOMAIN}{path_of(st)}</loc></url>\n' for st in stems) + '</urlset>\n')
write(os.path.join(OUT, 'robots.txt'), f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')

# ---------- the old Wix addresses ----------
# /doctors, /specialties and /locations already exist as pages on the new site.
edu = read(os.path.join(OUT, 'eye-education.html'))
VIDEOS = '/eye-education#videos' if 'id="videos"' in edu else '/eye-education#educational-videos'
OLD = {
    'about': '/',
    'faq': '/eye-education',
    'laser-refractive-surgery': '/specialties#laser',
    'laser-vision-correction': '/specialties#laser',
    'cataract-surgery': '/specialties#cataract',
    'glaucoma': '/specialties#glaucoma',
    'macular-degeneration': '/specialties#macular',
    'diabetic-eye-care': '/specialties#diabetic',
    'cataracts-info': '/eye-education#cataracts',
    'glaucoma-info': '/eye-education#glaucoma',
    'dry-eyes': '/eye-education#dry-eyes',
    'floaters': '/eye-education#floaters',
    'richard-jones-md': '/doctors#jones',
    'christian-serdahl-md': '/doctors#serdahl',
    'david-kira-md': '/doctors#kira',
    'shawn-palmer-md': '/doctors#palmer',
    'sina-rashidi-md': '/doctors#rashidi',
    'andrew-chun-od': '/doctors#chun',
    'huda-minhas-od': '/doctors#minhas',
}
for v in ('cataract-surgery-video', 'laser-cataract-surgery-video', 'cataract-surgery-multifocal-lens-video', 'cataract-surgery-and-toric-lens-video',
          'monovision-cataract-surgery-video', 'yag-capsulotomy-video', 'yag-iridotomy-video', 'glaucoma-treatment-with-laser-video',
          'closed-angle-glaucoma-video', 'retinal-tear-video', 'wet-macular-degeneration-video', 'eye-drops-application-video'):
    OLD[v] = VIDEOS
if set(OLD) & set(stems): raise SystemExit('a redirect would hide a real page')
write(os.path.join(OUT, '_redirects'), '# Addresses from the old Wix site, sent permanently to their new pages.\n'
      + ''.join(f'/{old} {target} 301\n' for old, target in OLD.items()))

# ---------- browser security settings ----------
write(os.path.join(OUT, '_headers'), '''/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000

# Cloudflare's own test address for the project must stay out of search results.
https://:project.pages.dev/*
  X-Robots-Tag: noindex
''')

# ---------- page not found ----------
a, b = edu.index('<main id="main">'), edu.index('</main>')
s = edu[:a] + '''<main id="main">
  <section class="page-head">
    <div class="bg"><img src="assets/img/exam-closeup.jpg" alt="" style="object-position: 50% 35%"></div>
    <div class="container">
      <span class="eyebrow">Page not found</span>
      <h1 class="h1" style="margin-top: 16px">That page has <em class="accent">moved.</em></h1>
      <p class="lead">Try <a href="./" style="color: inherit">the home page</a>, <a href="doctors" style="color: inherit">our doctors</a>, <a href="specialties" style="color: inherit">specialties</a> or <a href="locations" style="color: inherit">locations and appointments</a>.</p>
    </div>
  </section>
''' + edu[b:]
s = one(r'<title>[^<]*</title>\n<link rel="canonical"[^>]*>\n', '<title>Page not found | Eye Site Sacramento</title>\n<meta name="robots" content="noindex">\n', s, '404 head')
# this page can be shown at any address, so its links and files are measured from the top of the site
s = s.replace('="./', '="/')
s = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', s).replace(' aria-current="page"', '')
write(os.path.join(OUT, '404.html'), s)

# ---------- checks ----------
texts = {st: read(os.path.join(OUT, st + '.html')) for st in stems + ['404']}
def target_ok(base, href):
    href = href.split('?')[0]
    path, _, frag = href.partition('#')
    path = path.lstrip('/')
    if path in ('', './'): stem = base if href.startswith('#') else 'index'
    elif path in stems: stem = path
    else: return os.path.isfile(os.path.join(OUT, path)) and not frag
    return not frag or f'id="{frag}"' in texts[stem]
bad = sorted({(st, h) for st, t in texts.items() for h in re.findall(r'(?:href|src|data-video|data-poster)="([^"]+)"', t)
              if not re.match(r'https?:|mailto:|tel:', h) and not target_ok(st, h)})
bad += [('_redirects', t) for t in OLD.values() if not target_ok('index', t)]
if bad: raise SystemExit('broken links in the launch copy: ' + repr(bad))

open_items = []
all_html = ''.join(texts[st] for st in stems)
dead = sorted(set(re.findall(r'<a [^>]*href="(https?://(?:www\.)?eyesitemd\.com/[^"]+)"', all_html)))
if dead: open_items.append(f'{len(dead)} links still point at pages on the old Wix site, which stops answering at the switch')
if '<form' in texts['locations'] and 'Request received' in read(os.path.join(OUT, 'site.js')):
    open_items.append('the appointment form sends nothing but tells the patient "Request received"')
print(f'launch copy: {len(stems)} pages, {len(OLD)} old addresses redirected, links checked')
for item in open_items: print('OPEN:', item)
if FINAL and open_items: raise SystemExit('Not ready to go live.')
