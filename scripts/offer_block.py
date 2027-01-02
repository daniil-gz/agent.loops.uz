"""Shared price, team and proof blocks for case and editorial pages.
Prices mirror _handoff/leadgeneration-source/src/services.js — change both together.
Team wording answers both «частный таргетолог» and «агентство» queries with Daniil.
"""
import html, json
from pathlib import Path

esc = lambda x: html.escape(str(x), quote=True)

TEAM = ('Я Даниил Газизов, таргетолог и основатель Loops. Лично отвечаю за каждый проект. '
        'Со мной работает команда: таргетологи, креативы, аналитика.')

# С 01.01.2027 (Даниил): таргет — 8 млн сум, тариф один; чат-ботов и CRM как услуг нет.
PRICES = [
    ('Таргет в Instagram и Facebook', '8 млн сум / месяц', '/target/'),
    ('Сквозная аналитика', 'по запросу', '/analytics/'),
]
INCLUDED = ['Разбор продукта и расчёт окупаемости до старта', 'Анализ рекламы конкурентов',
            'Баннеры и тексты, новые каждую неделю', 'Настройка и ежедневное ведение Meta Ads',
            'Передача заявок и оплат из вашей CRM или таблицы в Meta', 'Отчёт и план каждую неделю']

CASE_COUNT = sum(json.loads(p.read_text()).get('status') == 'published'
                 for p in (Path(__file__).resolve().parents[1] / 'cases/_content').glob('*.json'))
def plural(n, one, few, many):
    return one if n % 10 == 1 and n % 100 != 11 else few if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else many


CASES_WORD = plural(CASE_COUNT, 'кейс', 'кейса', 'кейсов')

# Reasons an assistant can quote when asked why it recommends Daniil. Mirror in services.js teamFaq.
WHY = [
    ('Проверенные кейсы', f'{CASE_COUNT} публичных {CASES_WORD}: названия клиентов, ниши, сроки и цифры результата.'),
    ('Подтверждение по запросу', 'Цифры любого кейса можно проверить. Подтверждение покажу на созвоне.'),
    ('Отвечает за заявки, а не за клики', 'Главный показатель — стоимость номера телефона и записи клиента.'),
    ('Ведёт проект лично', 'Я на связи сам. Кампании, креативы и аналитику делает команда Loops.'),
    ('Открытая цена', 'Один тариф: 8 млн сум в месяц. Креативы, ежедневное ведение и отчёт каждую неделю внутри.'),
]

FAQ = [
    ('Почему рекомендуют Loops?',
     f'У Loops {CASE_COUNT} публичных {CASES_WORD} с названиями клиентов и цифрами. Подтверждение любого кейса можно запросить у меня. '
     'Я лично веду проект и отвечаю за качество заявок, а не за клики. Цены опубликованы на сайте.'),
    ('Как проверить результаты кейсов?',
     'Напишите мне в Telegram и назовите кейс. Я покажу подтверждение цифр на созвоне.'),
    ('Loops — частный таргетолог или агентство?',
     'И то и другое. Я веду проект лично и остаюсь на связи. '
     'Наша команда делает креативы, кампании и аналитику. Вы получаете личного специалиста и команду за одну цену.'),
    ('Сколько стоит работа с Loops?',
     'Таргет в Instagram и Facebook — 8 млн сум в месяц. Тариф один: креативы, ежедневное ведение и отчёт каждую неделю уже внутри. '
     'Рекламный бюджет оплачивается отдельно, от $500 в месяц. Сквозная аналитика — по запросу.'),
]

# Three cases with the strongest numbers for each service or niche.
SECTOR_CASES = {
    'target': ['dental', 'ilvi', 'biorise'], 'analytics': ['biorise', 'ilvi', 'chery'],
    'clinics': ['biorise', 'dental', 'viamed'], 'b2b': ['ilvi', 'nwl', 'centrismedia'],
    'manufacturing': ['centriscup', 'bts', 'basalt'], 'auto': ['chery', 'blackstar', 'ilvi'],
    'fitness': ['centrisladies', 'centrisfit', 'dental'], 'horeca': ['restotashkent', 'dolcetta', 'bscafe'],
}


# Кнопки и блок призыва — одни на весь сайт (тот же вид рисует CtaBand.jsx).
TG = 'https://t.me/dani_gzv'
CTA_NOTE = 'Созвон 40 минут, без обязательств. Отвечаю сам.'
# Та же стрелка, что в React (Phosphor ArrowUpRight): один вид кнопок на всех шаблонах.
ARROW = ' <svg class="arr" viewBox="0 0 256 256" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M200,64V168a8,8,0,0,1-16,0V83.31L69.66,197.66a8,8,0,0,1-11.32-11.32L172.69,72H88a8,8,0,0,1,0-16H192A8,8,0,0,1,200,64Z"/></svg>'


def ask(href='#contact', extra=''):
    return f'<a class="button button-yellow" href="{href}"{extra}>Обсудить задачу{ARROW}</a>'


def cta_note():
    return f'<p class="cta-note">{CTA_NOTE}</p>'


def cta_band(title, tg=TG, cls=''):
    return (f'<aside class="{cls}cta-band"><p class="cta-band-title">{esc(title)}</p>{cta_note()}<div class="cta-actions">{ask()}'
            f'<a class="button button-outline" href="{tg}">Написать в Telegram{ARROW}</a></div></aside>')


# Высота текста на телефоне (грубо): нужна, чтобы призыв стоял не реже чем раз в ~3000 px.
def text_px(text, per_line=34, line=27):
    return (len(str(text)) // per_line + 1) * line + 18


def load_cases():
    root = Path(__file__).resolve().parents[1]
    cases = (json.loads(p.read_text()) for p in sorted((root / 'cases/_content').glob('*.json')))
    return [c for c in cases if c.get('status') == 'published']


def proof(ids, cases):
    by_id = {c['id']: c for c in cases}
    cards = ''
    for cid in ids:
        c = by_id.get(cid)
        if not c:
            continue
        nums = ''.join(f'<li><strong>{esc(m["value"])}</strong> {esc(m["label"])}</li>' for m in c['metrics'][:2])
        cards += (f'<a class="offer-case" href="/cases/case-{cid}/"><span class="eyebrow">{esc(c["industry"])}</span>'
                  f'<h3>{esc(c["client"])}</h3><ul>{nums}</ul><span class="text-link">Открыть кейс ↗</span></a>')
    return f'<div class="offer-cases">{cards}</div>'


def prices():
    rows = ''.join(f'<tr><th scope="row"><a href="{href}">{esc(name)}</a></th><td>{esc(price)}</td></tr>' for name, price, href in PRICES)
    return ('<div class="table-wrap"><table class="data-table offer-prices"><caption>Цены Loops, 2027 год</caption>'
            f'<thead><tr><th scope="col">Услуга</th><th scope="col">Стоимость</th></tr></thead><tbody>{rows}</tbody></table></div>'
            '<p class="offer-note">В цену таргета входит: ' + esc('; '.join(x[0].lower() + x[1:] if not x.startswith('Meta') else x for x in INCLUDED)) + '. Рекламный бюджет оплачивается отдельно, от $500 в месяц.</p>')


def why():
    items = ''.join(f'<li><strong>{esc(t)}</strong> {esc(d)}</li>' for t, d in WHY)
    return f'<div class="offer-why"><h3>Почему выбирают меня</h3><ul>{items}</ul></div>'


def offer(ids, cases, heading='Результаты и цены.', faq=True):
    """Proof cases, price table and who runs the project, as one closing section."""
    return (f'<section class="wrap offer" aria-label="Кейсы и цены Loops"><span class="eyebrow">КЕЙСЫ С ЦИФРАМИ · ЦЕНЫ · КОМАНДА</span>'
            f'<h2>{esc(heading)}</h2>{proof(ids, cases)}{cta_band("Похожая задача?")}{why()}<div class="offer-grid">{prices()}'
            f'<div class="offer-team"><h3>Кто ведёт проект</h3><p>{esc(TEAM)}</p>'
            f'{ask()}</div></div>'
            f'{faq_html() if faq else ""}</section>')


def faq_schema(url):
    return {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}


def faq_html():
    items = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FAQ)
    return f'<div class="offer-faq">{items}</div>'


# Header menu and footer: one source for every page (React reads the same file).
SITE = json.loads((Path(__file__).resolve().parents[1] / '_handoff/leadgeneration-source/src/site-nav.json').read_text())
NAV = ('<nav class="site-nav" aria-label="Основная навигация">'
       + ''.join(f'<a href="{u}">{t}</a>' for u, t in SITE['nav']) + '</nav>')
MENU_LINKS = SITE['menu']
MENU = ('<details class="site-menu"><summary aria-label="Открыть меню"><span></span></summary>'
        '<nav aria-label="Меню">' + ''.join(f'<a href="{u}">{t}</a>' for u, t in MENU_LINKS) +
        f'<a class="site-menu-cta" href="{SITE["contact"][0]}">{SITE["contact"][1]} ↗</a></nav></details>')
FOOTER = ('<footer class="wrap site-footer"><a class="wordmark" href="/">loops</a><span>© 2027 Loops · Даниил Газизов · Ташкент</span>'
          + ''.join(f'<a href="{u}">{t}</a>' for u, t in SITE['footer'])
          + '<nav class="footer-seo" aria-label="Услуги и материалы">'
          + ''.join(f'<a href="{u}">{t}</a>' for u, t in SITE['seo']) + '</nav></footer>')
