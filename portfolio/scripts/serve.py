"""Local preview. Rebuild the static site when refreshing a page."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import build, OUT


class Preview(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?')[0].endswith(('/', '.html')):
            build()
        super().do_GET()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


if __name__ == '__main__':
    build()
    port = int(os.environ.get('PORT', '4173'))
    print(f'Local: http://127.0.0.1:{port}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), partial(Preview, directory=str(OUT))).serve_forever()
