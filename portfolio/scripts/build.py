"""Build only explicitly selected public content. Never copy career-notes or backups."""
import html
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist'
site = json.loads((ROOT / 'content/site.json').read_text())
projects = json.loads((ROOT / 'content/projects.json').read_text())
esc = lambda value: html.escape(str(value), quote=True)
base = os.environ.get('PORTFOLIO_BASE_URL', site['canonicalBase']).rstrip('/')


def external_links(links, cls='text-link'):
    return ''.join(f'<a class="{cls}" href="{esc(link["url"])}" target="_blank" rel="noopener noreferrer">{esc(link["label"])}<span class="sr-only">（새 창）</span></a>' for link in links)


def image_path(key, directory='assets/projects'):
    for ext in ('webp', 'png', 'jpg', 'jpeg'):
        path = f'{directory}/{key}.{ext}'
        if (ROOT / path).is_file():
            return path
    return None


def visual(project, prefix='', detail=False):
    real = image_path(project['slug'] + '-cover')
    src = real or f'assets/{project["slug"]}.svg'
    alt = project['coverAlt'] if real else f'{project["name"]}의 경험 구조를 설명하는 도식. 실제 앱 화면이 아닙니다.'
    kind = '실제 프로젝트 화면' if real else '경험 구조 도식 · 실제 앱 화면 아님'
    return f'<figure class="project-visual {esc(project["slug"])}"><img src="{prefix}{src}" alt="{esc(alt)}" width="960" height="600" {"fetchpriority=\"high\"" if detail else "loading=\"lazy\""}><figcaption>{kind}</figcaption></figure>'


def shell(title, description, body, prefix='', path='', article=False):
    canonical = f'<link rel="canonical" href="{esc(base + "/" + path)}"><meta property="og:url" content="{esc(base + "/" + path)}">' if base else ''
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#fcfcfd">
<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:locale" content="ko_KR">{canonical}
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/style.css"><script src="{prefix}assets/app.js" defer></script></head>
<body><a class="skip-link" href="#main">본문으로 이동</a><header class="site-header"><div class="header-inner"><a class="brand" href="{prefix or './'}" aria-label="민재 포트폴리오 홈"><span class="brand-korean">민재</span><span class="brand-sub">Minjae Kwon</span></a><nav aria-label="주 메뉴"><a href="{prefix}#projects">프로젝트</a><a href="{prefix}#approach">만드는 방식</a><a href="{prefix}#about">소개</a></nav></div></header>
{body}<footer class="site-footer"><div><a class="footer-name" href="{prefix or './'}">Minjae Kwon</a><p>프로젝트와 회고</p></div><div class="footer-meta"><span>{esc(site['updated'])} 업데이트</span><a href="#top">맨 위로</a></div></footer></body></html>'''


def chips(values):
    return ''.join(f'<span class="chip">{esc(x)}</span>' for x in values)


def card(project, featured=False):
    title = project.get('cardTitle', project['name'])
    summary = project.get('cardSummary', project['description'])
    link = f'projects/{project["slug"]}/'
    link_label = '대표 프로젝트 읽기' if featured else '프로젝트 읽기'
    links = external_links(project['links'])
    resources = f'<div class="resource-links">{links}</div>' if links else ''
    return f'''<article class="project-card {'featured' if featured else ''}" data-category="{project['category']}">
{visual(project, detail=featured)}
<div class="card-body">
<h3>{esc(title)}</h3>
<div class="card-topline"><span class="platform">{esc(project['name'])}</span><span class="status">{esc(project['status'])}</span></div>
<p class="card-description">{esc(summary)}</p>
<div class="card-bottom"><span>맡은 일: {esc(project['role'])}</span><a class="text-link project-link" href="{link}">{link_label}<span class="sr-only">: {esc(title)}</span></a></div>{resources}</div></article>'''


def home():
    headline = '<br>'.join(esc(line) for line in site['headline'])
    portrait_path = image_path('profile', 'assets')
    if portrait_path:
        portrait = f'<img class="profile-photo" src="{esc(portrait_path)}" alt="권민재의 프로필 사진" width="240" height="240" loading="lazy">'
    else:
        portrait = '<div class="profile-photo profile-placeholder" aria-hidden="true">MK</div>'
    body = f'''<main id="main"><section class="hero container" id="top"><h1>{headline}</h1><div class="hero-copy"><p>{esc(site['intro'])}</p><a class="text-link hero-link" href="#projects">프로젝트 보기</a></div></section>
<section class="projects-section container" id="projects"><div class="section-heading"><h2>프로젝트</h2></div>
<div class="filters" role="group" aria-label="프로젝트 주제 필터" hidden><button type="button" data-filter="all" aria-pressed="true">전체</button><button type="button" data-filter="spatial" aria-pressed="false">공간 경험</button><button type="button" data-filter="communication" aria-pressed="false">소통 경험</button><button type="button" data-filter="data" aria-pressed="false">데이터 경험</button></div><p class="sr-only" id="filter-status" aria-live="polite"></p>
<div class="project-grid">{''.join(card(p, i == 0) for i, p in enumerate(projects))}</div></section>
<section class="approach-section container" id="approach"><div class="approach-heading"><h2>만들면서<br>바꾼 것들</h2></div><div class="approach-list">
<article><h3><a href="projects/dyno/#iteration">움직이는 벽 때문에 어지러웠을 때</a></h3><p>큰 벽이 시야를 채운 채 움직이자 어지러웠습니다. 배경을 고정하고 바위만 움직이도록 바꾼 뒤, Vision Pro를 쓰고 다시 확인했습니다.</p></article>
<article><h3><a href="projects/mogapa/#iteration">같은 말을 다시 입력해야 했을 때</a></h3><p>모의 대화 중 상대가 놓친 문장을 다시 입력해야 했습니다. 최근 문구를 남겨 재생할 수 있게 시제품을 바꿨고, 팀이 출시 앱에 반영했습니다.</p></article>
<article><h3><a href="projects/ovo/#verification">손짓으로 조작하는 기능이 준비되기 전</a></h3><p>캐릭터 움직임을 버튼으로 바꿔 볼 수 있는 도구를 만들었습니다. 버튼을 여러 번 눌러 오류를 재현하고, 손짓을 연결한 뒤에는 실제 기기에서도 확인했습니다.</p></article></div></section>
<section class="about-section container" id="about">{portrait}<div class="about-copy"><h2>소개</h2><p>{esc(site['about'])}</p><div class="resource-links">{external_links(site['links'])}</div></div></section></main>'''
    return shell(site['title'], site['description'], body)


def section_html(section):
    content = ''.join(f'<p>{esc(p)}</p>' for p in section['body'])
    if section.get('callout'):
        content += f'<aside class="decision-note">{esc(section["callout"])}</aside>'
    if section.get('changes'):
        content += '<div class="changes">'
        for change in section['changes']:
            checked = change.get('checked')
            verification = f'<div><dt>확인한 범위</dt><dd>{esc(checked)}</dd></div>' if checked else ''
            content += (
                f'<article class="change"><h3>{esc(change["before"])}</h3><dl>'
                f'<div><dt>바꾼 것</dt><dd>{esc(change["decision"])}</dd></div>'
                f'{verification}</dl></article>'
            )
        content += '</div>'
    if media := section.get('media'):
        if real := image_path(media['key']):
            content += f'<figure class="evidence-media"><img src="../../{real}" alt="{esc(media["alt"])}" loading="lazy"><figcaption>{esc(media["alt"])}</figcaption></figure>'
    if section.get('ownership'):
        content += '<dl class="ownership">' + ''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a,b in section['ownership']) + '</dl>'
    if section.get('limit'):
        content += f'<aside class="scope-note"><strong>결과를 읽을 때</strong><p>{esc(section["limit"])}</p></aside>'
    return f'<section class="story-section" id="{section["id"]}"><h2>{esc(section["title"])}</h2>{content}</section>'


def detail(project, index):
    related = projects[(index + 1) % len(projects)]
    toc = ''.join(f'<a href="#{s["id"]}">{esc(s["label"])}</a>' for s in project['sections'])
    body = f'''<main id="main"><div class="case-intro container" id="top"><a class="back-link" href="../../#projects">전체 프로젝트</a><div class="case-topline"><span class="platform">{esc(project['platform'])}</span><span class="status">{esc(project['status'])}</span></div><p class="case-name">{esc(project['name'])}</p><h1>{esc(project['headline']).replace(chr(10), '<br> ')}</h1><p class="case-deck">{esc(project['description'])}</p><div class="case-actions">{external_links(project['links'], 'button primary')}<a class="button secondary" href="#summary">핵심만 보기</a><button type="button" class="button secondary print-button" hidden>인쇄 / PDF 저장</button></div>
<dl class="fact-grid">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a,b in project['facts'])}</dl></div>
<div class="case-layout container"><aside class="case-sidebar"><p class="sidebar-heading">이 글에서</p><nav aria-label="사례 목차"><a href="#summary">한눈에 보기</a>{toc}</nav><div class="sidebar-tech"><p>사용 기술·작업 맥락</p><div class="chips">{chips(project['tech'])}</div></div></aside><article class="case-story"><section class="summary-section" id="summary"><h2>{esc(project['question'])}</h2><p>{esc(project['summary'])}</p><div class="perspectives"><div><span>PM 관점</span><p>{esc(project['pm'])}</p></div><div><span>개발 관점</span><p>{esc(project['dev'])}</p></div></div><p class="team-note"><strong>기여 구분</strong> {esc(project['teamRole'])}</p>{visual(project, '../../')}</section>
{''.join(section_html(s) for s in project['sections'])}<section class="evidence-section"><h2 class="evidence-title">근거와 자료</h2><p>{esc(project['evidence'])}</p>{external_links(project['links'])}</section></article></div>
<section class="next-project container"><div><h2>다음 프로젝트: {esc(related['name'])}</h2><p>{esc(related['question'])}</p></div><a class="button primary" href="../{related['slug']}/">사례 읽기</a></section></main>'''
    return shell(project['name'] + ' · ' + site['title'], project['description'], body, '../../', f'projects/{project["slug"]}/', True)


def build():
    global site, projects, base
    site = json.loads((ROOT / 'content/site.json').read_text())
    projects = json.loads((ROOT / 'content/projects.json').read_text())
    base = os.environ.get('PORTFOLIO_BASE_URL', site['canonicalBase']).rstrip('/')
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / 'assets', OUT / 'assets', ignore=shutil.ignore_patterns('README.md', '.DS_Store'))
    (OUT / 'index.html').write_text(home())
    for i, p in enumerate(projects):
        directory = OUT / 'projects' / p['slug']
        directory.mkdir(parents=True)
        (directory / 'index.html').write_text(detail(p, i))
    (OUT / '404.html').write_text(shell('페이지를 찾을 수 없습니다 · 민재', '민재 포트폴리오', '<main id="main" class="container not-found"><div id="top"></div><h1>페이지를 찾을 수 없습니다.</h1><p>주소가 바뀌었거나 존재하지 않는 페이지입니다.</p><a class="button primary" href="/">홈으로 돌아가기</a></main>', prefix='/'))
    (OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'Sitemap: {base}/sitemap.xml\n' if base else ''))
    if base:
        urls = [base + '/'] + [base + '/projects/' + p['slug'] + '/' for p in projects]
        (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{esc(u)}</loc></url>' for u in urls) + '</urlset>')
    print(f'Built home + {len(projects)} project pages: {OUT}')


if __name__ == '__main__':
    build()
