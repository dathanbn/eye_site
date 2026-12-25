"""Build the copy of the V2 site that goes on the clinic's own address.

Usage: python -I tools/launch/build_launch.py <project root> <output folder> [--final]

It copies site-v2/ and makes the changes that only belong on the live address:
  - the "hide from search engines" tag comes off every page, and each page names its own address
  - sitemap.xml, robots.txt and a CNAME file (which tells GitHub Pages the address to answer on)
  - a small forwarding page for every address the old Wix site used, so old links and Google results still land
  - a "page not found" page

With --final it refuses to build while anything on the launch list is still open. The publishing
workflow runs it that way, so an unfinished site cannot go live by accident.
"""
import os, re, shutil, sys

ROOT, OUT = sys.argv[1], sys.argv[2]
FINAL = '--final' in sys.argv[3:]
SRC = os.path.join(ROOT, 'site-v2')
DOMAIN = 'https://www.eyesitemd.com'
HOST = 'www.eyesitemd.com'

def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(s)

if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('_proto'))
pages = sorted(f for f in os.listdir(OUT) if f.endswith('.html'))
assert 'index.html' in pages

# ---------- every page: visible to search engines, and named by its own address ----------
NOINDEX = '<meta name="robots" content="noindex">\n'
def address(name): return DOMAIN + '/' + ('' if name == 'index.html' else name)
for name in pages:
    p = os.path.join(OUT, name)
    s = read(p)
    if s.count(NOINDEX) != 1 or s.count('</title>\n') != 1: raise SystemExit('unexpected head in ' + name)
    s = s.replace(NOINDEX, '').replace('</title>\n', f'</title>\n<link rel="canonical" href="{address(name)}">\n')
    write(p, s)

write(os.path.join(OUT, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{address(n)}</loc></url>\n' for n in pages) + '</urlset>\n')
write(os.path.join(OUT, 'robots.txt'), f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')
write(os.path.join(OUT, 'CNAME'), HOST + '\n')

# ---------- the old Wix addresses ----------
# GitHub Pages answers /name with name.html, so /doctors, /specialties and /locations already work.
edu = read(os.path.join(OUT, 'eye-education.html'))
VIDEOS = 'eye-education.html#videos' if 'id="videos"' in edu else 'eye-education.html#educational-videos'
OLD = {
    'about': 'index.html',
    'faq': 'eye-education.html',
    'laser-refractive-surgery': 'specialties.html#laser',
    'laser-vision-correction': 'specialties.html#laser',
    'cataract-surgery': 'specialties.html#cataract',
    'glaucoma': 'specialties.html#glaucoma',
    'macular-degeneration': 'specialties.html#macular',
    'diabetic-eye-care': 'specialties.html#diabetic',
    'cataracts-info': 'eye-education.html#cataracts',
    'glaucoma-info': 'eye-education.html#glaucoma',
    'dry-eyes': 'eye-education.html#dry-eyes',
    'floaters': 'eye-education.html#floaters',
    'richard-jones-md': 'doctors.html#jones',
    'christian-serdahl-md': 'doctors.html#serdahl',
    'david-kira-md': 'doctors.html#kira',
    'shawn-palmer-md': 'doctors.html#palmer',
    'sina-rashidi-md': 'doctors.html#rashidi',
    'andrew-chun-od': 'doctors.html#chun',
    'huda-minhas-od': 'doctors.html#minhas',
}
for v in ('cataract-surgery-video', 'laser-cataract-surgery-video', 'cataract-surgery-multifocal-lens-video', 'cataract-surgery-and-toric-lens-video',
          'monovision-cataract-surgery-video', 'yag-capsulotomy-video', 'yag-iridotomy-video', 'glaucoma-treatment-with-laser-video',
          'closed-angle-glaucoma-video', 'retinal-tear-video', 'wet-macular-degeneration-video', 'eye-drops-application-video'):
    OLD[v] = VIDEOS
for old, target in OLD.items():
    page, _, anchor = target.partition('#')
    if page not in pages: raise SystemExit('forward target missing: ' + target)
    if anchor and f'id="{anchor}"' not in read(os.path.join(OUT, page)): raise SystemExit('forward anchor missing: ' + target)
    dest = os.path.join(OUT, old + '.html')
    if os.path.exists(dest): raise SystemExit('forwarding page would overwrite a real page: ' + old)
    write(dest, f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eye Site Sacramento</title>
<link rel="canonical" href="{DOMAIN}/{'' if page == 'index.html' else page}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p>This page has moved. <a href="{target}">Continue to the new page.</a></p>
</body>
</html>
''')

# ---------- page not found ----------
a, b = edu.index('<main id="main">'), edu.index('</main>')
s = edu[:a] + '''<main id="main">
  <section class="page-head">
    <div class="bg"><img src="assets/img/exam-closeup.jpg" alt="" style="object-position: 50% 35%"></div>
    <div class="container">
      <span class="eyebrow">Page not found</span>
      <h1 class="h1" style="margin-top: 16px">That page has <em class="accent">moved.</em></h1>
      <p class="lead">Try <a href="index.html" style="color: inherit">the home page</a>, <a href="doctors.html" style="color: inherit">our doctors</a>, <a href="specialties.html" style="color: inherit">specialties</a> or <a href="locations.html" style="color: inherit">locations and appointments</a>.</p>
    </div>
  </section>
''' + edu[b:]
s, n = re.subn(r'<title>[^<]*</title>\n<link rel="canonical"[^>]*>\n', '<title>Page not found | Eye Site Sacramento</title>\n<meta name="robots" content="noindex">\n', s)
if n != 1: raise SystemExit('404 head')
# this page can be shown at any address, so its links and files are measured from the top of the site
s = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', s).replace(' aria-current="page"', '')
write(os.path.join(OUT, '404.html'), s)

# ---------- what must be settled before this may go live ----------
open_items = []
all_html = ''.join(read(os.path.join(OUT, n)) for n in pages)
dead = sorted(set(re.findall(r'<a [^>]*href="(https?://(?:www\.)?eyesitemd\.com/[^"]+)"', all_html)))
if dead: open_items.append(f'{len(dead)} links still point at pages on the old Wix site, which stops answering at the switch')
if '<form' in read(os.path.join(OUT, 'locations.html')) and 'Request received' in read(os.path.join(OUT, 'site.js')):
    open_items.append('the appointment form sends nothing but tells the patient "Request received"')
print(f'launch copy: {len(pages)} pages, {len(OLD)} forwarding pages')
for item in open_items: print('OPEN:', item)
if FINAL and open_items: raise SystemExit('Not ready to go live.')
