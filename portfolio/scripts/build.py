"""Build only explicitly selected public content. Never copy career-notes or backups."""
import html
import json
import os
from pathlib import Path
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist'
APP_STORE_HOST = 'apps.apple.com'
APP_STORE_ICON = 'https://developer.apple.com/assets/elements/icons/app-store/app-store-96x96_2x.png'
LINK_ICONS = {
    APP_STORE_HOST: APP_STORE_ICON,
    'github.com': '/assets/icons/github.svg',
    'www.linkedin.com': '/assets/icons/linkedin.svg',
}


def esc(value):
    return html.escape(str(value), quote=True)

def image_path(key, directory='assets/projects'):
    for ext in ('webp', 'png', 'jpg', 'jpeg'):
        path = f'{directory}/{key}.{ext}'
        if (ROOT / path).is_file():
            return path
    return None


def chips(values):
    return ''.join(f'<span class="chip">{esc(x)}</span>' for x in values)


class Portfolio:
    def __init__(self, lang, site, projects, base, labels):
        self.lang = lang
        self.site = site
        self.projects = projects
        self.base = base
        self.labels = labels
        self.home_url = '/' if lang == 'ko' else f'/{lang}/'

    def t(self, label):
        return self.labels[label] if self.lang == 'en' else label

    def external_links(self, links):
        markup = []
        for link in links:
            url, label = link['url'], esc(link['label'])
            host = urlsplit(url).hostname
            icon = LINK_ICONS.get(host)
            css_class = 'icon-link' if icon else 'text-link'
            content = label
            if icon:
                size = 22
                attributes = ''
                if host == APP_STORE_HOST:
                    css_class += ' app-store-link'
                    size = 36
                    attributes = ' referrerpolicy="no-referrer"'
                content = (
                    f'<img src="{icon}" width="{size}" height="{size}" alt="" aria-hidden="true"{attributes}>'
                    f'<span class="sr-only">{label}</span>'
                )
            markup.append(
                f'<a class="{css_class}" href="{esc(url)}" title="{label}" target="_blank" rel="noopener noreferrer">'
                f'{content}<span class="sr-only">{self.t("（새 창）")}</span></a>'
            )
        return ''.join(markup)

    def status(self, project):
        if any(urlsplit(link['url']).hostname == APP_STORE_HOST for link in project['links']):
            return ''
        return f'<span class="status">{esc(project["status"])}</span>'

    def visual(self, project, detail=False):
        real = image_path(project['slug'] + '-cover')
        diagram_dir = 'assets/en' if self.lang == 'en' else 'assets'
        src = real or f'{diagram_dir}/{project["slug"]}.svg'
        name = project['name']
        diagram_alt = f'{name} concept diagram.' if self.lang == 'en' else f'{name}의 경험 구조를 설명하는 도식. 실제 앱 화면이 아닙니다.'
        alt = project['coverAlt'] if real else diagram_alt
        kind = self.t('실제 프로젝트 화면' if real else '경험 구조 도식 · 실제 앱 화면 아님')
        loading = 'fetchpriority="high"' if detail else 'loading="lazy"'
        return f'<figure class="project-visual {esc(project["slug"])}"><img src="/{esc(src)}" alt="{esc(alt)}" width="960" height="600" {loading}><figcaption>{kind}</figcaption></figure>'

    def shell(self, title, description, body, path='', article=False, not_found=False):
        other_root = '/en/' if self.lang == 'ko' else '/'
        other_url = other_root + path
        other_lang = 'en' if self.lang == 'ko' else 'ko'
        other_label = 'English' if other_lang == 'en' else '한국어'
        locale, other_locale = ('ko_KR', 'en_US') if self.lang == 'ko' else ('en_US', 'ko_KR')
        metadata = ''
        if self.base and not not_found:
            url = esc(self.base + self.home_url + path)
            ko_path, en_path = '/' + path, '/en/' + path
            metadata = (
                f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">'
                f'<link rel="alternate" hreflang="ko" href="{esc(self.base + ko_path)}">'
                f'<link rel="alternate" hreflang="en" href="{esc(self.base + en_path)}">'
                f'<link rel="alternate" hreflang="x-default" href="{esc(self.base + ko_path)}">'
            )
        brand = '<span class="brand-primary">Minjae Kwon</span>' if self.lang == 'en' else (
            '<span class="brand-primary">민재</span><span class="brand-sub" lang="en">Minjae Kwon</span>'
        )
        updated = esc(self.site['updated'])
        update_label = f'Updated {updated}' if self.lang == 'en' else f'{updated} 업데이트'
        return f'''<!doctype html>
    <html lang="{self.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#fcfcfd">
    <meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:locale" content="{locale}"><meta property="og:locale:alternate" content="{other_locale}">{metadata}
    <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/app.js" defer></script></head>
    <body><a class="skip-link" href="#main">{self.t('본문으로 이동')}</a><header class="site-header"><div class="header-inner"><a class="brand" href="{self.home_url}" aria-label="{self.t('민재 포트폴리오 홈')}">{brand}</a><nav aria-label="{self.t('주 메뉴')}"><a href="{self.home_url}#projects">{self.t('프로젝트')}</a><a href="{self.home_url}#approach">{self.t('만드는 방식')}</a><a href="{self.home_url}#about">{self.t('소개')}</a><a class="language-switch" href="{other_url}" lang="{other_lang}" hreflang="{other_lang}">{other_label}</a></nav></div></header>
    {body}<footer class="site-footer"><div><a class="footer-name" href="{self.home_url}">Minjae Kwon</a><p>{self.t('프로젝트와 회고')}</p></div><div class="footer-meta"><span>{update_label}</span><a href="#top">{self.t('맨 위로')}</a></div></footer></body></html>'''

    def card(self, project, featured=False):
        title = project.get('cardTitle', project['name'])
        summary = project.get('cardSummary', project['description'])
        link = f'projects/{project["slug"]}/'
        link_label = self.t('대표 프로젝트 읽기' if featured else '프로젝트 읽기')
        links = self.external_links(project['links'])
        resources = f'<div class="resource-links">{links}</div>' if links else ''
        name = f'<span class="platform">{esc(project["name"])}</span>' if project['name'] != title else ''
        return f'''<article class="project-card {'featured' if featured else ''}" data-category="{project['category']}">
    {self.visual(project, detail=featured)}
    <div class="card-body">
    <h3>{esc(title)}</h3>
    <div class="card-topline">{name}{self.status(project)}</div>
    <p class="card-description">{esc(summary)}</p>
    <div class="card-bottom"><a class="text-link project-link" href="{link}">{link_label}<span class="sr-only">: {esc(title)}</span></a>{resources}</div></div></article>'''

    def home(self):
        headline = '<br>'.join(esc(line) for line in self.site['headline'])
        portrait_path = image_path('profile', 'assets')
        if portrait_path:
            portrait = f"""<img class="profile-photo" src="/{esc(portrait_path)}" alt="{self.t('권민재의 프로필 사진')}" width="240" height="240" loading="lazy">"""
        else:
            portrait = '<div class="profile-photo profile-placeholder" aria-hidden="true">MK</div>'
        body = f'''<main id="main"><section class="hero container" id="top"><h1>{headline}</h1><div class="hero-copy"><p>{esc(self.site['intro'])}</p><a class="text-link hero-link" href="#projects">{self.t('프로젝트 보기')}</a></div></section>
    <section class="projects-section container" id="projects"><div class="section-heading"><h2>{self.t('프로젝트')}</h2></div>
    <div class="filters" role="group" aria-label="{self.t('프로젝트 주제 필터')}" hidden><button type="button" data-filter="all" aria-pressed="true">{self.t('전체')}</button><button type="button" data-filter="spatial" aria-pressed="false">{self.t('공간 경험')}</button><button type="button" data-filter="communication" aria-pressed="false">{self.t('소통 경험')}</button><button type="button" data-filter="data" aria-pressed="false">{self.t('데이터 경험')}</button></div><p class="sr-only" id="filter-status" aria-live="polite"></p>
    <div class="project-grid">{''.join(self.card(p, i == 0) for i, p in enumerate(self.projects))}</div></section>
    <section class="approach-section container" id="approach"><div class="approach-heading"><h2>{self.t('만들면서')}<br>{self.t('바꾼 것들')}</h2></div><div class="approach-list">
    <article><h3><a href="projects/dyno/#iteration">{self.t('움직이는 벽 때문에 어지러웠을 때')}</a></h3><p>{self.t('큰 벽이 시야를 채운 채 움직이자 어지러웠습니다. 배경을 고정하고 바위만 움직이도록 바꾼 뒤, Vision Pro를 쓰고 다시 확인했습니다.')}</p></article>
    <article><h3><a href="projects/mogapa/#iteration">{self.t('같은 말을 다시 입력해야 했을 때')}</a></h3><p>{self.t('모의 대화 중 상대가 놓친 문장을 다시 입력해야 했습니다. 최근 문구를 남겨 재생할 수 있게 시제품을 바꿨고, 팀이 출시 앱에 반영했습니다.')}</p></article>
    <article><h3><a href="projects/ovo/#verification">{self.t('손짓으로 조작하는 기능이 준비되기 전')}</a></h3><p>{self.t('캐릭터 움직임을 버튼으로 바꿔 볼 수 있는 도구를 만들었습니다. 버튼을 여러 번 눌러 오류를 재현하고, 손짓을 연결한 뒤에는 실제 기기에서도 확인했습니다.')}</p></article></div></section>
    <section class="about-section container" id="about">{portrait}<div class="about-copy"><h2>{self.t('소개')}</h2><p>{esc(self.site['about'])}</p><div class="resource-links">{self.external_links(self.site['links'])}</div></div></section></main>'''
        return self.shell(self.site['title'], self.site['description'], body)

    def section_html(self, section):
        content = ''.join(f'<p>{esc(p)}</p>' for p in section['body'])
        if section.get('callout'):
            content += f'<aside class="decision-note">{esc(section["callout"])}</aside>'
        if section.get('changes'):
            content += '<div class="changes">'
            for change in section['changes']:
                checked = change.get('checked')
                verification = f"""<div><dt>{self.t('확인한 범위')}</dt><dd>{esc(checked)}</dd></div>""" if checked else ''
                content += (
                    f'<article class="change"><h3>{esc(change["before"])}</h3><dl>'
                    f"""<div><dt>{self.t('바꾼 것')}</dt><dd>{esc(change["decision"])}</dd></div>"""
                    f'{verification}</dl></article>'
                )
            content += '</div>'
        if media := section.get('media'):
            if real := image_path(media['key']):
                content += f'<figure class="evidence-media"><img src="/{esc(real)}" alt="{esc(media["alt"])}" loading="lazy"><figcaption>{esc(media["alt"])}</figcaption></figure>'
        if section.get('ownership'):
            content += '<dl class="ownership">' + ''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a,b in section['ownership']) + '</dl>'
        if section.get('limit'):
            content += f"""<aside class="scope-note"><strong>{self.t('결과를 읽을 때')}</strong><p>{esc(section["limit"])}</p></aside>"""
        return f'<section class="story-section" id="{section["id"]}"><h2>{esc(section["title"])}</h2>{content}</section>'

    def detail(self, project, index):
        related = self.projects[(index + 1) % len(self.projects)]
        toc = ''.join(f'<a href="#{s["id"]}">{esc(s["label"])}</a>' for s in project['sections'])
        body = f'''<main id="main"><div class="case-intro container" id="top"><a class="back-link" href="{self.home_url}#projects">{self.t('전체 프로젝트')}</a><div class="case-topline"><p class="case-name">{esc(project['name'])}</p><span class="platform">{esc(project['platform'])}</span>{self.status(project)}</div><h1>{esc(project['headline']).replace(chr(10), '<br> ')}</h1><p class="case-deck">{esc(project['description'])}</p><div class="case-actions">{self.external_links(project['links'])}<button type="button" class="button secondary print-button" hidden>{self.t('인쇄 / PDF 저장')}</button></div>
    <dl class="fact-grid">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a,b in project['facts'])}</dl></div>
    <div class="case-layout container"><aside class="case-sidebar"><p class="sidebar-heading">{self.t('이 글에서')}</p><nav aria-label="{self.t('사례 목차')}"><a href="#summary">{self.t('한눈에 보기')}</a>{toc}</nav><div class="sidebar-tech"><p>{self.t('사용 기술·작업 맥락')}</p><div class="chips">{chips(project['tech'])}</div></div></aside><article class="case-story"><section class="summary-section" id="summary"><h2>{esc(project['question'])}</h2><p>{esc(project['summary'])}</p><div class="perspectives"><div><span>{self.t('PM 관점')}</span><p>{esc(project['pm'])}</p></div><div><span>{self.t('개발 관점')}</span><p>{esc(project['dev'])}</p></div></div><p class="team-note"><strong>{self.t('기여 구분')}</strong> {esc(project['teamRole'])}</p>{self.visual(project)}</section>
    {''.join(self.section_html(s) for s in project['sections'])}<section class="evidence-section"><h2 class="evidence-title">{self.t('근거와 자료')}</h2><p>{esc(project['evidence'])}</p></section></article></div>
    <section class="next-project container"><div><h2>{self.t('다음 프로젝트')}: {esc(related['name'])}</h2><p>{esc(related['question'])}</p></div><a class="button primary" href="../{related['slug']}/">{self.t('사례 읽기')}</a></section></main>'''
        return self.shell(project['name'] + ' · ' + self.site['title'], project['description'], body, f'projects/{project["slug"]}/', article=True)

    def not_found(self):
        title = self.t('페이지를 찾을 수 없습니다')
        message = self.t('주소가 바뀌었거나 존재하지 않는 페이지입니다.')
        back = self.t('홈으로 돌아가기')
        body = f'''<main id="main" class="container not-found"><div id="top"></div>
<h1>{title}</h1><p>{message}</p><a class="button primary" href="{self.home_url}">{back}</a></main>'''
        return self.shell(f'{title} · {self.site["title"]}', self.site['description'], body, not_found=True)


def read_content(path):
    return json.loads((ROOT / 'content' / path).read_text(encoding='utf-8'))


def build():
    site = read_content('site.json')
    projects = read_content('projects.json')
    localized_site = {**site, **read_content('en/site.json')}
    translations = {project['slug']: project for project in read_content('en/projects.json')}
    if translations.keys() != {project['slug'] for project in projects}:
        raise ValueError('Korean and English project slugs must match')

    localized_projects = []
    for project in projects:
        translated = translations[project['slug']]
        links = [
            {'url': link['url'], 'label': link['labelEn']}
            for link in project['links']
        ]
        localized_projects.append({**translated, 'category': project['category'], 'links': links})

    base = os.environ.get('PORTFOLIO_BASE_URL', site['canonicalBase']).rstrip('/')
    locales = (
        Portfolio('ko', site, projects, base, {}),
        Portfolio('en', localized_site, localized_projects, base, read_content('en/ui.json')),
    )
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / 'assets', OUT / 'assets', ignore=shutil.ignore_patterns('README.md', '.DS_Store'))
    routes = []
    for locale in locales:
        directory = OUT / locale.home_url.strip('/')
        directory.mkdir(exist_ok=True)
        (directory / 'index.html').write_text(locale.home(), encoding='utf-8')
        (directory / '404.html').write_text(locale.not_found(), encoding='utf-8')
        routes.append(locale.home_url)
        for i, project in enumerate(locale.projects):
            project_dir = directory / 'projects' / project['slug']
            project_dir.mkdir(parents=True)
            (project_dir / 'index.html').write_text(locale.detail(project, i), encoding='utf-8')
            routes.append(f'{locale.home_url}projects/{project["slug"]}/')

    (OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'Sitemap: {base}/sitemap.xml\n' if base else ''))
    if base:
        urls = ''.join(f'<url><loc>{esc(base + route)}</loc></url>' for route in routes)
        (OUT / 'sitemap.xml').write_text(
            '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + urls + '</urlset>'
        )
    print(f'Built {len(routes)} Korean and English pages: {OUT}')


if __name__ == '__main__':
    build()
