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

    def video_id(self, slug):
        if not (ROOT / f'assets/projects/{slug}-cover.mp4').is_file():
            return self.site['videos'].get(slug)

    def playback_example(self):
        return f"""<figure class="playback-example" data-demo>
            <figcaption>{self.t('빠른 말하기 · 동작 예시')}</figcaption>
            <div class="sample-entry">
                <p data-message>{self.t('창가에 앉아도 될까요?')}</p>
                <button type="button" data-speak hidden>{self.t('소리 내 읽기')}</button>
            </div>
            <div class="sample-history" hidden>
                <div class="sample-tools"><span>{self.t('최근 문구')}</span>
                    <button type="button" data-reset>{self.t('처음부터')}</button>
                </div>
                <button type="button" data-replay>
                    <span>{self.t('창가에 앉아도 될까요?')}</span>
                    <strong>{self.t('다시 듣기')}</strong>
                </button>
            </div>
            <p class="sample-status" role="status">{self.t('재생한 문장은 최근 문구에 남습니다.')}</p>
        </figure>"""

    def visual(self, project, detail=False, priority=False):
        slug = project['slug']
        cover = image_path(slug + '-cover')
        local_video = f'assets/projects/{slug}-cover.mp4'
        youtube = self.video_id(slug)
        label = esc(project.get('videoLabel', self.t('프로젝트 영상')))
        if detail and (ROOT / local_video).is_file():
            poster = f' poster="/{cover}"' if cover else ''
            return f'<video class="project-video" src="/{local_video}" controls playsinline preload="metadata" aria-label="{label}"{poster}></video>'
        if detail and youtube:
            caption = esc(project['videoCaption'])
            return f"""<figure class="video-frame">
                <iframe src="https://www.youtube-nocookie.com/embed/{youtube}?playsinline=1"
                    title="{esc(project['name'])} · {label}" allowfullscreen
                    referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture"></iframe>
                <figcaption><a href="https://youtu.be/{youtube}" target="_blank" rel="noopener noreferrer">{label} ↗</a> {caption}</figcaption>
            </figure>"""
        if detail and slug == 'mogapa':
            return self.playback_example()
        if cover:
            src = '/' + cover
            alt = project['coverAlt']
        elif youtube:
            src = f'https://i.ytimg.com/vi/{youtube}/maxresdefault.jpg'
            alt = project['name'] + ' · ' + project['videoLabel']
        else:
            src = '/assets/' + ('en/' if self.lang == 'en' else '') + slug + '.svg'
            alt = project['name'] + ' · ' + self.t('개념도')
        loading = 'fetchpriority="high"' if priority or detail else 'loading="lazy"'
        caption = ''
        if detail and cover and project.get('coverCaption'):
            caption = f'<figcaption>{esc(project["coverCaption"])}</figcaption>'
        elif detail and not cover and not youtube:
            caption = f'<figcaption>{self.t("개념도")}</figcaption>'
        return f'<figure class="project-visual {slug}"><img src="{src}" alt="{esc(alt)}" width="960" height="540" {loading}>{caption}</figure>'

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
        brand = (
            f'<span class="brand-name">{esc(self.site["displayName"])}</span>'
            f'<span class="brand-label">{self.t("포트폴리오")}</span>'
        )
        updated = esc(self.site['updated'])
        update_label = f'Updated {updated}' if self.lang == 'en' else f'{updated} 업데이트'
        return f'''<!doctype html>
    <html lang="{self.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#fbfaf6">
    <meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:locale" content="{locale}"><meta property="og:locale:alternate" content="{other_locale}">{metadata}
    <link rel="icon" href="/assets/favicon.svg?v=2" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/app.js" defer></script></head>
    <body><a class="skip-link" href="#main">{self.t('본문으로 이동')}</a><header class="site-header"><div class="header-inner"><a class="brand" href="{self.home_url}" aria-label="{self.t('권민재 포트폴리오 홈')}">{brand}</a><nav aria-label="{self.t('주 메뉴')}"><a href="{self.home_url}#projects">{self.t('프로젝트')}</a><a href="{self.home_url}#about">{self.t('소개')}</a><a class="language-switch" href="{other_url}" lang="{other_lang}" hreflang="{other_lang}">{other_label}</a></nav></div></header>
    {body}<footer class="site-footer"><div><a class="footer-name" href="{self.home_url}">Minjae Kwon</a><p>{self.t('프로젝트와 회고')}</p></div><div class="footer-meta"><span>{update_label}</span><a href="#top">{self.t('맨 위로')}</a></div></footer></body></html>'''

    def card(self, project, featured=False):
        title = esc(project['cardTitle'])
        name = esc(project['name'])
        meta = [name] if name != title else []
        if not self.video_id(project['slug']) and not image_path(project['slug'] + '-cover'):
            meta.append(self.t('개념도'))
        link = f'projects/{project["slug"]}/'
        return f"""<article id="project-{project['slug']}" class="project-card {'featured' if featured else ''}">
            {self.visual(project, priority=featured)}
            <div class="card-body">
                <div class="card-topline">{' · '.join(meta)} {self.status(project)}</div>
                <h3><a class="project-link" href="{link}">{title}<span aria-hidden="true">&nbsp;›</span></a></h3>
                <p class="card-description">{esc(project['cardSummary'])}</p>
                <p class="tech-line">{esc(' · '.join(project['tech']))}</p>
                <div class="resource-links">{self.external_links(project['links'])}</div>
            </div>
        </article>"""

    def home(self):
        headline = '<br>'.join(esc(line) for line in self.site['headline'])
        portrait = ''
        if photo := image_path('profile', 'assets'):
            portrait = f"""<img class="profile-photo" src="/{photo}" alt="{self.t('권민재의 프로필 사진')}" width="240" height="240">"""
        resume = ''
        if (ROOT / 'assets/resume.pdf').is_file():
            resume = f"""<a class="text-link" href="/assets/resume.pdf">{self.t('이력서')} ↗</a>"""
        activities = ''.join(f'<li><time>{esc(date)}</time>{esc(event)}</li>' for date, event in self.site['activities'])
        email = esc(self.site['email'])
        body = f"""<main id="main">
        <section class="hero container" id="top">
            <div class="hero-copy">
                <p class="eyebrow">{self.t('서비스 기획 · 개발')}</p>
                <h1>{headline}</h1>
            </div>
            <div class="hero-description" id="approach">
                <p class="intro">{esc(self.site['intro'])}</p>
                <div class="resource-links">
                    <a class="text-link" href="mailto:{email}">{email}</a>
                    {self.external_links(self.site['links'])}{resume}
                </div>
            </div>
        </section>
        <section class="projects-section container" id="projects">
            <h2>{self.t('프로젝트와 회고')}</h2>
            <div class="project-grid">{''.join(self.card(p, i == 0) for i, p in enumerate(self.projects))}</div>
        </section>
        <section class="about-section container" id="about">
            <div>{portrait}<h2>{self.t('소개')}</h2><p>{esc(self.site['about'])}</p></div>
            <div><h2>{self.t('활동')}</h2><ul>{activities}</ul>
            </div>
        </section></main>"""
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
            key = media['key']
            alt = esc(media['alt'])
            if (ROOT / f'assets/projects/{key}.mp4').is_file():
                content += f'<video class="evidence-media" controls playsinline preload="metadata" aria-label="{alt}" src="/assets/projects/{key}.mp4"></video>'
            elif real := image_path(key):
                content += f'<figure class="evidence-media"><img src="/{esc(real)}" alt="{alt}" loading="lazy"></figure>'
        if screens := section.get('screens'):
            label = '크게 보기' if self.lang == 'ko' else 'View full image'
            content += '<div class="screen-gallery">'
            for screen in screens:
                src = esc(screen['src'])
                caption = esc(screen['caption'])
                content += f"""<figure class="product-screen">
                    <img src="/{src}" width="{screen['width']}" height="{screen['height']}"
                         alt="{esc(screen['alt'])}" loading="lazy">
                    <figcaption>{caption} <a href="/{src}" aria-label="{caption} · {label}">{label}</a></figcaption>
                </figure>"""
            content += '</div>'
        if section.get('ownership'):
            content += '<dl class="ownership">' + ''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a,b in section['ownership']) + '</dl>'
        if section.get('limit'):
            content += f"""<aside class="scope-note"><strong>{self.t('결과를 읽을 때')}</strong><p>{esc(section["limit"])}</p></aside>"""
        return f'<section class="story-section" id="{section["id"]}"><h2>{esc(section["title"])}</h2>{content}</section>'

    def detail(self, project, index):
        related = self.projects[(index + 1) % len(self.projects)]
        toc = ''.join(f'<a href="#{s["id"]}">{esc(s["label"])}</a>' for s in project['sections'])
        facts = ''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in project['facts'])
        body = f"""<main id="main"><div class="case-intro container" id="top">
            <a class="back-link" href="{self.home_url}#project-{project['slug']}">← {self.t('전체 프로젝트')}</a>
            <div class="case-hero" id="summary">
                <div>
                    <div class="case-topline"><span class="case-name">{esc(project['name'])}</span>
                        <span class="platform">{esc(project['platform'])}</span>{self.status(project)}
                    </div>
                    <h1>{esc(project['headline'])}</h1>
                    <p class="case-deck">{esc(project['description'])}</p>
                    <div class="case-actions">{self.external_links(project['links'])}
                    <button type="button" class="button secondary print-button" hidden>{self.t('인쇄 / PDF 저장')}</button></div>
                </div>
                {self.visual(project, detail=True)}
            </div>
        </div>
        <div class="case-layout container">
            <aside class="case-sidebar">
                <nav aria-label="{self.t('사례 목차')}">{toc}</nav>
                <dl class="fact-grid">{facts}</dl>
                <div class="chips">{chips(project['tech'])}</div>
            </aside>
            <article class="case-story">{''.join(self.section_html(section) for section in project['sections'])}</article>
        </div>
        <section class="next-project container"><div><h2>{self.t('다음 프로젝트')} · {esc(related['name'])}</h2>
        <p>{esc(related['headline'])}</p></div>
        <a class="button primary" href="../{related['slug']}/">{self.t('회고 읽기')} →</a></section></main>"""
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
        localized_projects.append({**translated, 'links': links})

    base = os.environ.get('PORTFOLIO_BASE_URL', site['canonicalBase']).rstrip('/')
    locales = (
        Portfolio('ko', site, projects, base, {}),
        Portfolio('en', localized_site, localized_projects, base, read_content('en/ui.json')),
    )
    screens = read_content('screens.json')
    for locale in locales:
        for project in locale.projects:
            sections = {s['id']: s for s in project['sections']}
            for screen in screens.get(project['slug'], []):
                source = image_path(screen['key'])
                section = sections.get(screen['section'])
                if not source or section is None:
                    raise ValueError(f"Missing project image or section: {screen['key']} ({locale.lang})")
                section.setdefault('screens', []).append({**screen, **screen[locale.lang], 'src': source})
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
