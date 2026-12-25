"""Look at the launch copy on this computer, behaving the way Cloudflare will serve it.

Usage: python -I tools/launch/preview.py <launch folder> [port]

Plain file servers do not know three things Cloudflare does, so this one adds them:
  - /doctors shows doctors.html, and /doctors.html is sent on to /doctors
  - the _redirects file is followed
  - an unknown address shows 404.html
"""
import http.server, os, sys

FOLDER = os.path.abspath(sys.argv[1])
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8768

def redirects():
    out = {}
    p = os.path.join(FOLDER, '_redirects')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2 and not parts[0].startswith('#'):
                    out[parts[0]] = (parts[1], int(parts[2]) if len(parts) > 2 else 302)
    return out

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=FOLDER, **k)
    def send_to(self, where, code):
        self.send_response(code); self.send_header('Location', where); self.send_header('Content-Length', '0'); self.end_headers()
    def do_GET(self):
        path, _, query = self.path.partition('?')
        rules = redirects()
        if path in rules: return self.send_to(*rules[path])
        if path.endswith('.html') and path != '/404.html':
            return self.send_to((path[:-5] if not path.endswith('/index.html') else path[:-10]) or '/', 308)
        local = os.path.join(FOLDER, path.lstrip('/'))
        if path != '/' and not os.path.exists(local):
            if os.path.isfile(local + '.html'): self.path = path + '.html' + ('?' + query if query else '')
            else:
                with open(os.path.join(FOLDER, '404.html'), 'rb') as f: body = f.read()
                self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
                return
        super().do_GET()

http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
