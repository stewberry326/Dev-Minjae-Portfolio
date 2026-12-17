"""Check generated links, fragment targets, assets, and the publish boundary."""
from html.parser import HTMLParser
import json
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
        self.project_links = []
        self.status_count = 0
        self.in_hero = False
        self.hero_text = []
        self.hero_links = []
        self.feed(path.read_text())

    def handle_endtag(self, tag):
        if tag == 'section':
            self.in_hero = False

    def handle_data(self, data):
        if self.in_hero:
            self.hero_text.append(data)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        assert 'read-link' not in classes, f'Redundant card action: {self.path}'
        if tag == 'section' and 'hero' in classes:
            self.in_hero = True
        if 'status' in classes:
            self.status_count += 1
        if tag == 'a' and self.in_hero:
            self.hero_links.append(attrs['href'])
        if tag == 'a' and 'project-link' in classes:
            self.project_links.append(attrs['href'])
        if tag == 'html':
            self.lang = attrs.get('lang')
        if tag == 'a' and 'language-switch' in classes:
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
content = ROOT / 'content'
projects = json.loads((content / 'projects.json').read_text())
site = json.loads((content / 'site.json').read_text())
screens = json.loads((content / 'screens.json').read_text())
assert set(screens) <= {p['slug'] for p in projects}, 'Unknown project in screens.json'
assert len(pages) == 2 * (len(projects) + 2), 'Expected home, cases and 404 in both languages'
for locale in ('', 'en'):
    home = pages[OUT / locale / 'index.html']
    name = json.loads((content / locale / 'site.json').read_text())['displayName']
    intro = ' '.join(home.hero_text).casefold()
    assert name.casefold() in intro, f'Missing personal introduction: {home.path}'
    for item in json.loads((content / locale / 'projects.json').read_text()):
        assert item['name'].casefold() not in intro, f'Project name before context: {item["name"]}'
    assert not any('projects/' in ref for ref in home.hero_links), f'Project index in intro: {home.path}'
    for ref in ['mailto:' + site['email'], *(link['url'] for link in site['links'])]:
        assert home.hero_links.count(ref) == 1, f'Check contact link: {home.path} {ref}'
    expected = [f'projects/{p["slug"]}/' for p in projects]
    assert home.project_links == expected, f'Check project order and count: {home.path}'
    for ref in expected:
        assert home.refs.count(ref) == 1, f'Duplicate case link: {home.path} {ref}'
    statuses = 0
    for project in projects:
        case = pages[OUT / locale / 'projects' / project['slug'] / 'index.html']
        for screen in screens.get(project['slug'], []):
            root = '/assets/projects/' + screen['key'] + '.'
            assert sum(ref.startswith(root) for ref in case.refs) == 2, f'Check image and full view: {case.path} {root}'
            assert screen[case.lang]['caption'].strip(), f'Missing caption: {case.path} {root}'
        urls = [link['url'] for link in project['links']]
        for url in urls:
            assert home.refs.count(url) == case.refs.count(url) == 1, f'Check resource: {case.path} {url}'
        show_status = not any(urlsplit(url).hostname == 'apps.apple.com' for url in urls)
        assert case.status_count == int(show_status), f'Check project status: {case.path}'
        statuses += show_status
    assert home.status_count == statuses, f'Check status labels: {home.path}'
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
