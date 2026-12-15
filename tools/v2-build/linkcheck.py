import os, re, sys
root = sys.argv[1]; bad = []; n = 0
for f in sorted(os.listdir(root)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(root, f), encoding='utf-8').read()
    ids = set(re.findall(r'\bid="([^"]+)"', s))
    for attr, url in re.findall(r'\b(href|src|data-captions|data-transcript|poster)="([^"]+)"', s):
        if url.startswith(('http', 'tel:', 'mailto:', 'data:')): continue
        n += 1
        path, _, frag = url.partition('#'); path = path.split('?')[0]
        if path and not os.path.exists(os.path.join(root, path)): bad.append((f, url)); continue
        if frag:
            target = open(os.path.join(root, path), encoding='utf-8').read() if path else s
            if not re.search(r'\bid="%s"' % re.escape(frag), target): bad.append((f, url))
print('checked', n, 'bad', bad)
