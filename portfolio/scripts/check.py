"""Check generated links, fragment targets, assets, and the publish boundary."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.refs = []
        self.h1s = 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f'Duplicate id in {self.path}: {attrs["id"]}'
            self.ids.add(attrs['id'])
        if tag == 'h1':
            self.h1s += 1
        if tag == 'img':
            assert attrs.get('alt'), f'Missing image alternative: {self.path}'
        for attr in ('href', 'src'):
            if attr in attrs:
                self.refs.append(attrs[attr])


pages = {p.resolve(): Page(p) for p in OUT.rglob('*.html')}
assert len(pages) == 6, 'Expected home, four cases and not-found page'
checked = 0
for path, page in pages.items():
    assert page.h1s == 1, f'Expected one main heading: {path}'
    for ref in page.refs:
        parts = urlsplit(ref)
        if parts.scheme or parts.netloc:
            assert parts.scheme in ('https', 'mailto'), f'Unexpected public URL: {ref}'
            continue
        target = ((OUT / unquote(parts.path).lstrip('/')) if parts.path.startswith('/') else (path.parent / unquote(parts.path))).resolve() if parts.path else path
        if target.is_dir():
            target /= 'index.html'
        assert target.is_relative_to(OUT.resolve()), f'Reference outside public site: {ref}'
        assert target.is_file(), f'Broken local reference: {path.relative_to(OUT)} -> {ref}'
        if parts.fragment:
            assert target in pages and unquote(parts.fragment) in pages[target].ids, f'Broken section link: {ref}'
        checked += 1
for svg in (OUT / 'assets').glob('*.svg'):
    ET.parse(svg)
for path in OUT.rglob('*'):
    assert path.suffix not in ('.md', '.py', '.json'), f'Unexpected source file in public output: {path}'
    assert 'career-notes' not in str(path) and 'POS_Academy_Backup' not in str(path), 'Private source in output'
print(f'Passed: {len(pages)} pages, {checked} internal links/assets, SVG parsing, image alternatives, publish boundary.')
