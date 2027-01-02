"""Structured case renderer. Plain text data only; editorial fields never ship."""
import html
import json
import re
import math
from pathlib import Path
from case_graphics import flow_diagram, funnel_diagram, markets_diagram, return_diagram, repeat_visits_diagram, growth_diagram

from case_gallery import validate_gallery, gallery_markup
import offer_block

SECTION_KEYS = ('context', 'objective', 'work', 'results', 'measurement', 'takeaway')
SECTION_LABELS = ('Контекст', 'Задача', 'Что сделали', 'Результаты', 'Как считали', 'Вывод')

def esc(value):
    return html.escape(str(value), quote=True)

def validate(data, known_ids):
    validate_gallery(data)
    if data.get('schemaVersion') != 2 or data.get('status') not in ('draft', 'published'):
        raise ValueError('Case requires schemaVersion 2 and draft/published status')
    if data.get('id') not in known_ids:
        raise ValueError('Case id must exist in cases/cases.json')
    if not isinstance(data.get('coverRatio', 1), (int, float)) or not 0.25 <= data.get('coverRatio', 1) <= 4:
        raise ValueError('Cover ratio must be a number between 0.25 and 4')
    for key in ('headline', 'summary', 'client', 'industry', 'location', 'period', 'cover', 'coverAlt', 'workTitle'):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f'Missing case field: {key}')
    if data['status'] == 'published':
        for key in ('published', 'updated'):
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(data.get(key, ''))):
                raise ValueError(f'Published case needs {key}: YYYY-MM-DD')
        if data['updated'] < data['published']:
            raise ValueError('updated is earlier than published')
    if not re.fullmatch(r'/[A-Za-z0-9_./-]+', data['cover']) or '..' in data['cover']:
        raise ValueError('Cover must be a local absolute asset path')
    if not 1 <= len(data.get('metrics', [])) <= 4:
        raise ValueError('Use 1–4 defined metrics')
    for metric in data['metrics']:
        if not all(metric.get(k) for k in ('value', 'label', 'definition')):
            raise ValueError('Every metric needs a value, label and definition')
    for key in SECTION_KEYS:
        if key == 'measurement' and key not in data:
            continue
        if key == 'work':
            if not data.get(key) or not all(s.get('title') and s.get('text') for s in data[key]):
                raise ValueError('Work requires concrete steps')
        elif not data.get(key, {}).get('title') or not data[key].get('paragraphs'):
            raise ValueError(f'Missing section: {key}')
    if not data.get('editorial', {}).get('sourceFiles'):
        raise ValueError('Record source files before publication')
    if any(cid not in known_ids or cid == data['id'] for cid in data.get('related', [])):
        raise ValueError('Invalid related case')
    funnel = data.get('results', {}).get('funnel', [])
    for i, step in enumerate(funnel):
        if not isinstance(step.get('count'), int) or step['count'] <= 0 or (i and step['count'] > funnel[i-1]['count']):
            raise ValueError('Funnel requires positive, non-increasing integer counts')
        if str(step['count']) != str(step.get('value', '')).replace(' ', '').replace('\u00a0', ''):
            raise ValueError('Funnel display value must match numeric count')
    for step in data.get('flow', []):
        if not step.get('title') or not step.get('text'):
            raise ValueError('Flow steps need title and text')
    markets = data.get('markets')
    if markets is not None:
        countries = markets.get('countries', [])
        if not markets.get('origin') or not isinstance(countries, list) or not countries or not all(isinstance(c, str) and c.strip() for c in countries) or len(countries) != len(set(countries)):
            raise ValueError('Markets require an origin and distinct named countries')
    returns = data.get('results', {}).get('return')
    repeat = data.get('results', {}).get('repeatVisits')
    if repeat is not None:
        if type(repeat.get('share')) is not int or not 0 <= repeat['share'] <= 100 or type(repeat.get('median')) not in (int, float) or not math.isfinite(repeat['median']) or repeat['median'] < 1:
            raise ValueError('Repeat visits require a percentage between 0 and 100 and positive median')
    growth = data.get('results', {}).get('growth')
    if growth is not None:
        if not growth.get('title') or not 1 <= len(growth.get('items', [])) <= 6:
            raise ValueError('Growth requires a title and 1–6 items')
        for item in growth['items']:
            if not item.get('label') or type(item.get('change')) is not int or item['change'] < 0:
                raise ValueError('Growth diagram requires named non-negative integer percentage changes')
    if returns is not None:
        for key in ('revenue', 'spend'):
            value = returns.get(key)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError('Return diagram requires positive finite revenue and spend')
    for evidence in data.get('evidence', []):
        if not evidence.get('alt') or not evidence.get('caption') or not re.fullmatch(r'/[A-Za-z0-9_./-]+', evidence.get('src', '')) or '..' in evidence['src']:
            raise ValueError('Evidence requires a local image, alt and caption')

def paragraphs(section):
    return ''.join(f'<p>{esc(p)}</p>' for p in section['paragraphs'])

MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']


def russian_date(value):
    y, m, d = (int(x) for x in value.split('-'))
    return f'{d} {MONTHS[m - 1]} {y}'


def case_h1(data):
    """H1 names the client: «BioRise: первый визит — только начало.» Headline text stays as approved."""
    head, client = data['headline'], data['client']
    if client.lower() in head.lower():
        return head
    if len(head) > 1 and head[0].isupper() and head[1].islower() and head[0].isalpha():
        head = head[0].lower() + head[1:]
    return f"{client}{' —' if ':' in head else ':'} {head}"  # no double colon


def render(data, registry, analytics):
    cid = data['id']
    url = f'https://loops.uz/cases/case-{cid}/'
    # seoTitle names the niche and service people search for; headline stays the visible H1.
    title = data.get('seoTitle') or f"{data['client']} — {data['headline']} | Loops"
    published = data['published']
    updated = data.get('updated', published)  # set by hand when the story changes
    dates = f'Опубликовано <time datetime="{published}">{russian_date(published)}</time>' + (
        f' · Обновлено <time datetime="{updated}">{russian_date(updated)}</time>' if updated != published else '')
    schema = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': case_h1(data), 'description': data['summary'],
         'author': {'@type': 'Person', 'name': 'Даниил Газизов', '@id': 'https://loops.uz/#daniil', 'url': 'https://loops.uz/about/'},
         'publisher': {'@type': 'Organization', 'name': 'Loops', 'url': 'https://loops.uz/'},
         'image': 'https://loops.uz' + data['cover'], 'mainEntityOfPage': url,
         'datePublished': published, 'dateModified': updated, 'inLanguage': 'ru'},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Главная', 'item': 'https://loops.uz/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Кейсы', 'item': 'https://loops.uz/cases.html'},
            {'@type': 'ListItem', 'position': 3, 'name': data['client'], 'item': url}]}]}
    ld = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    metrics = ''.join(f'<div><strong>{esc(m["value"])}</strong><span>{esc(m["label"])}</span></div>' for m in data['metrics'])
    public_sections = [(key, label) for key, label in zip(SECTION_KEYS, SECTION_LABELS) if key != 'measurement' or key in data]
    toc = ''.join(f'<a href="#{key}"><span>0{i+1}</span>{label}</a>' for i, (key, label) in enumerate(public_sections))
    sections = []
    before_px = []
    for i, (key, label) in enumerate(public_sections):
        heading = data['workTitle'] if key == 'work' else data[key]['title']
        if key == 'work':
            content = '<ol class="work-steps">' + ''.join(f'<li><span class="step-index" aria-hidden="true">0{index+1}</span><h3>{esc(step["title"])}</h3><p>{esc(step["text"])}</p></li>' for index, step in enumerate(data[key])) + '</ol>'
        else:
            section = data[key]
            content = paragraphs(section)
            if key == 'context':
                content += markets_diagram(data.get('markets'))
            if key == 'objective':
                content += flow_diagram(data.get('flow', []), data.get('flowTitle', 'ПУТЬ ЗАПРОСА'))
            if key == 'results':
                content = funnel_diagram(section.get('funnel', [])) + return_diagram(section.get('return')) + repeat_visits_diagram(section.get('repeatVisits')) + content + growth_diagram(section.get('growth'))
            if key == 'measurement':
                content += '<dl class="metric-notes">' + ''.join(f'<div><dt>{esc(m["label"])}</dt><dd>{esc(m["definition"])}</dd></div>' for m in data['metrics']) + '</dl>'
        content += ''.join(f'<figure class="evidence"><img src="{esc(e["src"])}" alt="{esc(e["alt"])}" loading="lazy"><figcaption>{esc(e["caption"])}</figcaption></figure>' for e in data.get('evidence', []) if e.get('section', 'results') == key)
        extra = gallery_markup(data.get('gallery')) if key == 'work' else ''
        # Длинная галерея с перепиской: призыв между креативами и диалогами.
        if 'cg-conversation-head' in extra:
            extra = extra.replace('<div class="cg-conversation-head"', offer_block.cta_band('Нужны такие заявки?') + '<div class="cg-conversation-head"')
        elif extra:
            extra = offer_block.cta_band('Нужны такие заявки?') + extra
        body_px = 140 + sum(offer_block.text_px(x) for x in (data[key].get('paragraphs', []) if key != 'work' else [s['title'] + ' ' + s['text'] for s in data[key]])) + (110 * len(data[key]) if key == 'work' else 0)
        body_px += len(re.findall(r'<figure', content + extra)) * 420
        if key == 'gallery' or extra:
            body_px += 900
        before_px.append(body_px)
        sections.append(f'<section class="story-section" id="{key}"><header class="story-heading"><span class="eyebrow">0{i+1} / {label}</span><h2>{esc(heading)}</h2></header><div class="story-body">{content}</div>{extra}</section>')
    # Блоки призыва между разделами: обязательно после результатов, в остальных местах — по объёму.
    story, acc = '', 900
    keys = [k for k, _ in public_sections]
    for i, (key, html_) in enumerate(zip(keys, sections)):
        if acc > 1800 and acc + before_px[i] > 2800 and keys[i - 1] != 'results' and not (key == 'results' and before_px[i] < 2200):
            story += offer_block.cta_band('Есть похожая задача?')
            acc = 0
        story += html_
        acc += before_px[i]
        if key == 'results':
            story += offer_block.cta_band('Хотите такой результат у себя?')
            acc = 0
    related = ''.join(f'<a href="/cases/case-{c["id"]}/"><span class="eyebrow">{esc(c["cat"])}</span><h3>{esc(c["client"])}</h3><span class="related-bottom">Открыть кейс <span aria-hidden="true">↗</span></span></a>' for rid in data.get('related', []) for c in registry if c['id'] == rid)
    sector_map = {'viamed':'clinics','biorise':'clinics','dental':'clinics','nwl':'b2b','tak':'b2b','ilvi':'b2b','bts':'manufacturing','basalt':'manufacturing','centriscup':'manufacturing','centrisprint':'manufacturing','printuz':'manufacturing','printexpress':'manufacturing','chery':'auto','blackstar':'auto','centrisfit':'fitness','centrisladies':'fitness','feedup':'horeca','bscafe':'horeca','dolcetta':'horeca','restokids':'horeca','gastromarket':'b2b'}
    sector = sector_map.get(cid, 'target')
    sector_names = {'clinics':'Таргет для клиник в Ташкенте','b2b':'B2B-лидогенерация','manufacturing':'Маркетинг для производителей','auto':'Реклама для автобизнеса','fitness':'Реклама для фитнес-клубов','horeca':'Маркетинг для ресторанов','target':'Лидогенерация'}
    service_link = f'<p class="case-service-link">Для похожего бизнеса: <a href="/{sector}/">{sector_names[sector]} ↗</a> · <a href="/articles/">Практические материалы ↗</a></p>'
    same = [x for x in offer_block.SECTOR_CASES.get(sector, offer_block.SECTOR_CASES['target']) if x != cid]
    same = (same + [x for x in offer_block.SECTOR_CASES['target'] if x != cid and x not in same])[:3]
    offer_html = offer_block.offer(same, offer_block.load_cases(), 'Похожие результаты и цены.')
    cover_image = f'<img src="{esc(data["cover"])}" alt="{esc(data["coverAlt"])}" width="640" height="640">'
    if data.get('coverBackdrop'):
        cover_image = f'<div class="cover-media" style="--cover-image:url(&quot;{esc(data["cover"])}&quot;)">{cover_image}</div>'
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title><meta name="description" content="{esc(data.get('metaDescription') or data['summary'])}"><link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Loops"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(data.get('metaDescription') or data['summary'])}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://loops.uz{esc(data['cover'])}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/leadgeneration/assets/favicon.png"><link rel="stylesheet" href="/leadgeneration/assets/fonts-v2.css"><link rel="stylesheet" href="/cases/format-v2.css"><link rel="stylesheet" href="/lead-form.css">{'<link rel="stylesheet" href="/cases/gallery.css"><script src="/cases/gallery.js" defer></script>' if data.get('gallery') else ''}<link rel="stylesheet" href="/ui.css">
<script type="application/ld+json">{ld}</script>
{analytics}
</head><body><a class="skip-link" href="#content">Перейти к кейсу</a>
<header class="wrap case-header"><a class="wordmark" href="/" aria-label="Loops — на главную">loops</a>{offer_block.NAV}<a class="button" href="#contact">Обсудить задачу{offer_block.ARROW}</a>{offer_block.MENU}</header>
<main id="content"><section class="wrap case-hero"><nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="/">Главная</a><span aria-hidden="true">/</span><a href="/cases.html">Кейсы</a><span aria-hidden="true">/</span><span>{esc(data['client'])}</span></nav>
<div class="hero-grid"><div><span class="eyebrow">КЕЙС LOOPS</span><h1>{esc(case_h1(data))}</h1><p class="case-summary">{esc(data['summary'])}</p><p class="case-dates">{dates}</p></div><figure class="cover" style="--cover-ratio:{data.get('coverRatio', 1)}">{cover_image}<figcaption>За цифрами —<br>своя история.</figcaption></figure></div>
<div class="metrics" style="--metric-count:{len(data['metrics'])}">{metrics}</div><dl class="case-meta"><div><dt>Бизнес</dt><dd>{esc(data['industry'])}</dd></div><div><dt>География</dt><dd>{esc(data['location'])}</dd></div><div><dt>Инструменты</dt><dd>{esc(' · '.join(data['services']))}</dd></div><div><dt>Период</dt><dd>{esc(data['period'])}</dd></div></dl></section>
{offer_block.cta_band('Похожая задача?', cls='wrap ')}
<div class="wrap story-layout"><aside><details class="toc-fold"><summary>На странице · {len(public_sections)} {offer_block.plural(len(public_sections), "раздел", "раздела", "разделов")}</summary><nav class="toc" aria-label="Содержание кейса"><span class="eyebrow">ВНУТРИ ИСТОРИИ</span>{toc}</nav></details><script>matchMedia('(min-width:761px)').matches&&(document.currentScript.previousElementSibling.open=true)</script></aside><article>{story}</article></div>
{offer_html}<section class="wrap case-cta lead-block" id="contact"><div><span class="eyebrow">ЕСТЬ ПОХОЖАЯ ЗАДАЧА?</span><div class="case-cta-copy"><h2>Разберём ваш<br><span>путь к продаже.</span></h2><p>Посмотрим, что происходит от первого обращения до работы менеджера.</p></div><a class="lead-alt" href="https://t.me/dani_gzv">Написать в Telegram <svg class="arr" viewBox="0 0 256 256" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M200,64V168a8,8,0,0,1-16,0V83.31L69.66,197.66a8,8,0,0,1-11.32-11.32L172.69,72H88a8,8,0,0,1,0-16H192A8,8,0,0,1,200,64Z"/></svg></a></div><div data-lead-form><p class="lf-fallback"><a href="https://t.me/dani_gzv">Написать в Telegram <svg class="arr" viewBox="0 0 256 256" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M200,64V168a8,8,0,0,1-16,0V83.31L69.66,197.66a8,8,0,0,1-11.32-11.32L172.69,72H88a8,8,0,0,1,0-16H192A8,8,0,0,1,200,64Z"/></svg></a></p></div></section>
{service_link}<section class="wrap related"><div class="section-heading"><h2>Другие истории.</h2><a href="/cases.html">Все кейсы ↗</a></div><div class="related-grid">{related}</div></section></main>
{offer_block.FOOTER}</body></html>'''
