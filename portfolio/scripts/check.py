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
        self.lang = None
        self.language_links = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html':
            self.lang = attrs.get('lang')
        if tag == 'a' and 'language-switch' in attrs.get('class', '').split():
            self.language_links.append(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f'Duplicate id in {self.path}: {attrs["id"]}'
            self.ids.add(attrs['id'])
        if tag == 'h1':
            self.h1s += 1
        if tag == 'img':
            decorative = attrs.get('aria-hidden') == 'true' and attrs.get('alt') == ''
            assert decorative or attrs.get('alt'), f'Missing image alternative: {self.path}'
        for attr in ('href', 'src'):
            if attr in attrs:
                self.refs.append(attrs[attr])


pages = {p.resolve(): Page(p) for p in OUT.rglob('*.html')}
assert len(pages) == 12, 'Expected home, four cases and not-found page for both languages'
checked = 0
for path, page in pages.items():
    assert page.h1s == 1, f'Expected one main heading: {path}'
    relative = path.relative_to(OUT)
    is_english = relative.parts[0] == 'en'
    localized_path = relative.relative_to('en') if is_english else Path('en') / relative
    counterpart = pages[OUT / localized_path]
    assert page.lang == ('en' if is_english else 'ko'), f'Unexpected page language: {path}'
    assert page.ids == counterpart.ids, f'Translations must share section IDs: {path}'
    switch_path = '/' + localized_path.as_posix().removesuffix('index.html')
    if relative.name == '404.html':
        switch_path = '/' if is_english else '/en/'
    assert len(page.language_links) == 1, f'Expected a single language switch: {path}'
    switch = page.language_links[0]
    assert switch['href'] == switch_path and switch['hreflang'] == counterpart.lang, f'Wrong language target: {path}'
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
for svg in (OUT / 'assets').rglob('*.svg'):
    ET.parse(svg)
for path in OUT.rglob('*'):
    assert path.suffix not in ('.md', '.py', '.json'), f'Unexpected source file in public output: {path}'
    assert 'career-notes' not in str(path) and 'POS_Academy_Backup' not in str(path), 'Private source in output'
print(f'Passed: {len(pages)} pages, {checked} internal links/assets, SVG parsing, image alternatives, publish boundary.')
