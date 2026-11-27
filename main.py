import re
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup
from nicegui import ui


CSV_PATH = 'C:/Users/User/Desktop/data.csv'
scraped_products = []
sort_mode = 'series'
selected_product = {}
RADAR_INDICATORS = [
    {'name': 'Display', 'max': 5},
    {'name': 'Graphics', 'max': 5},
    {'name': 'Portability', 'max': 5},
    {'name': 'Connectivity', 'max': 5},
]
RADAR_SIGNALS = {
    'Display': [
        r'\boled\b', r'mini[- ]?led', r'\b(?:2\.5k|3k|4k|uhd|qhd|wqhd)\b',
        r'\b(?:120|144|165|180|240|300|360)\s?hz\b', r'\b(?:g-sync|freesync|adaptive sync)\b',
    ],
    'Graphics': [
        r'\b(?:geforce|rtx|gtx|radeon|arc graphics)\b', r'\b(?:nvidia|amd)\b',
        r'\b\d+\s?gb\s?(?:gddr\d?x?|vram)\b', r'\b(?:gpu|graphics card|graphics)\b',
        r'\b(?:tgp|total graphics power)\b',
    ],
    'Portability': [
        r'\b(?:ultra[- ]?thin|slim|thin|lightweight|portable|travel)\b',
        r'\b(?:all[- ]?day|long battery|battery life)\b', r'\b\d+(?:\.\d+)?\s?kg\b',
        r'\bcompact\b', r'\b\d{3,4}\s?g\b',
    ],
    'Connectivity': [
        r'\bwi-?fi\s?[67e]?\b', r'\bbluetooth\b', r'\busb(?:-c|\s+type-c|\s+4(?:\.0)?)?\b',
        r'\bthunderbolt\b', r'\bhdmi\b', r'\b(?:ethernet|rj-?45|lan)\b',
        r'\b(?:type-c|displayport)\b',
    ],
}


def render_info_list(items):
    with ui.element('ul').classes('rog-list w-full pl-5 text-left'):
        for item in items:
            with ui.element('li').classes('mb-2 text-sm leading-relaxed text-[#b8bbc3]'):
                ui.label(item)


def get_spec_profile(items):
    text = ' '.join(items)
    return [
        min(5, sum(bool(re.search(signal, text, re.IGNORECASE)) for signal in RADAR_SIGNALS[dimension]))
        for dimension in ('Display', 'Graphics', 'Portability', 'Connectivity')
    ]


def render_products():
    products = sorted(
        scraped_products,
        key=(lambda product: (product['title'].casefold(), product['series'].casefold()))
        if sort_mode == 'name'
        else (lambda product: (product['series'].casefold(), product['title'].casefold())),
    )
    product_grid.clear()
    result_count.set_text(f'{len(products)} PRODUCTS')

    if not products:
        with product_grid:
            with ui.element('div').classes('col-span-full rounded-xl border border-[#292b31] bg-[#111216] p-10 text-center'):
                ui.label('No products found').classes('text-xl font-bold text-white')
                ui.label('Try another ROG series.').classes('mt-2 text-sm text-[#92959e]')
        return

    with product_grid:
        for product in products:
            with ui.card().classes('rog-card group w-full cursor-pointer overflow-hidden rounded-xl border border-[#26282e] bg-[#111216] p-0 transition-all duration-300') as product_card:
                with ui.element('div').classes('flex h-52 items-center justify-center overflow-hidden bg-gradient-to-br from-[#191b20] to-[#0b0c0f] p-5'):
                    ui.image(product['images']).classes('h-full w-full object-contain transition-transform duration-300 group-hover:scale-105').props('fit=contain')
                with ui.column().classes('w-full gap-3 p-5'):
                    ui.label(product['series'].upper()).classes('w-fit rounded-sm bg-[#ff003c]/10 px-2 py-1 text-[10px] font-bold tracking-[0.16em] text-[#ff4969]')
                    ui.label(product['title']).classes('text-lg font-extrabold leading-tight tracking-wide text-white')
                    ui.label(product['sub_title']).classes('text-sm font-medium text-[#ff4969]')
                    with ui.row().classes('w-full items-center justify-between border-t border-[#292b31] pt-3'):
                        ui.label('VIEW FULL SPECS').classes('text-xs font-bold tracking-[0.18em] text-[#a7a9b0]')
                        ui.icon('north_east').classes('text-base text-[#ff003c]')
            product_card.on('click', lambda event, item=product: show_product_details(item))


def show_product_details(product):
    selected_product.clear()
    selected_product.update(product)
    detail_image.set_source(product['images'])
    detail_series.set_text(product['series'].upper())
    detail_title.set_text(product['title'])
    detail_sub_title.set_text(product['sub_title'])
    detail_chart.options['series'][0]['data'][0]['value'] = get_spec_profile(product['info_items'])
    detail_chart.update()
    detail_specs.clear()
    with detail_specs:
        if product['info_items']:
            render_info_list(product['info_items'])
        else:
            ui.label('No specifications were found for this product.').classes('text-sm text-[#92959e]')
    detail_dialog.open()


def open_selected_product():
    if selected_product.get('url'):
        ui.navigate.to(selected_product['url'], new_tab=True)


def change_sort(event):
    global sort_mode
    sort_mode = event.value
    render_products()


def scrape_category(series, url):
    status_label.set_text('CONNECTING TO ASUS ROG…')
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    cards = soup.find_all('li', class_='productItem ProductResultItem__productItem__Wc51h')
    products = []

    for card in cards:
        image_anchor = card.div.div.a
        image = image_anchor.picture.img['src']
        product_url = urljoin(response.url, image_anchor.get('href', ''))
        title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn ProductResultItem__subTitle__NpiB7"] a span').get_text(strip=True)
        sub_title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn"]:not([class*="ProductResultItem__subTitle__NpiB7"]) a span').get_text(strip=True)
        info_list = card.select_one('div[class*="ProductResultItem__productItemWrapper__+TBGp"] div div div ul')
        info_items = [item.get_text(' ', strip=True) for item in info_list.find_all('li', recursive=False)]
        products.append({
            'series': series,
            'images': image,
            'title': title,
            'sub_title': sub_title,
            'info': '\n'.join(info_items),
            'info_items': info_items,
            'url': product_url,
        })

    scraped_products[:] = products
    render_products()
    status_label.set_text(f'{series.upper()} LOADED · {len(products)} PRODUCTS')


def scrape_flow():
    scrape_category('ROG Flow', 'https://rog.asus.com/laptops/rog-flow-series/')


def scrape_zephyrus():
    scrape_category('ROG Zephyrus', 'https://rog.asus.com/laptops/rog-zephyrus-series/')


def scrape_strix():
    scrape_category('ROG Strix', 'https://rog.asus.com/laptops/rog-strix-series/')


def export_csv(products):
    df = pd.DataFrame.from_records(products, columns=['series', 'images', 'title', 'sub_title', 'info'])
    df.to_csv(CSV_PATH, index=False)


def export_current_csv():
    if not scraped_products:
        ui.notify('Scrape a ROG series before exporting CSV.', type='warning')
        return
    export_csv(scraped_products)
    ui.notify('CSV exported to Desktop/data.csv.', type='positive')


ui.add_head_html('''
<style>
    body {
        background:
            radial-gradient(ellipse at 15% 5%, rgba(255, 0, 60, .12), transparent 34%),
            radial-gradient(ellipse at 90% 35%, rgba(75, 15, 28, .12), transparent 38%),
            #08090b;
        color: #f5f5f7;
        font-family: Inter, "Segoe UI", Arial, sans-serif;
    }
    .rog-list li::marker { color: #ff003c; }
    .rog-card:hover {
        border-color: #ff003c;
        transform: translateY(-4px);
        box-shadow: 0 16px 42px rgba(255, 0, 60, .12);
    }
</style>
''')
ui.page_title('ROG | Laptop Database')

with ui.header().classes('w-full border-b border-[#27292f] bg-[#090a0c]/95 px-5 py-4 text-white backdrop-blur md:px-10'):
    with ui.row().classes('mx-auto w-full max-w-7xl items-center justify-between'):
        with ui.row().classes('items-center gap-4'):
            ui.label('ROG').classes('rounded-md border border-[#ff003c] px-3 py-1 text-2xl font-black italic tracking-widest text-[#ff003c]')
            with ui.column().classes('gap-0'):
                ui.label('REPUBLIC OF GAMERS').classes('text-xs font-extrabold tracking-[0.22em] text-white')
                ui.label('LAPTOP DATABASE').classes('text-[10px] tracking-[0.24em] text-[#8b8e97]')
        ui.label('PERFORMANCE. PRECISION. PLAY.').classes('hidden text-[10px] font-semibold tracking-[0.2em] text-[#777a83] md:block')

with ui.column().classes('mx-auto w-full max-w-7xl gap-9 px-5 pb-16 pt-12 md:px-10 md:pt-16'):
    with ui.column().classes('max-w-3xl gap-4'):
        with ui.row().classes('items-center gap-3'):
            ui.element('div').classes('h-[2px] w-9 bg-[#ff003c]')
            ui.label('ASUS ROG LAPTOPS').classes('text-xs font-bold tracking-[0.24em] text-[#ff4969]')
        ui.label('CHOOSE YOUR\nWEAPON.').classes('whitespace-pre-line text-5xl font-black leading-[0.95] tracking-tight text-white md:text-7xl')
        ui.label('Explore the ROG lineup and open any product for its full details.').classes('max-w-xl text-base leading-relaxed text-[#a0a3ac] md:text-lg')

    with ui.row().classes('w-full flex-wrap items-center gap-3'):
        ui.button('ROG FLOW', icon='bolt', on_click=scrape_flow).props('unelevated').classes('h-12 rounded-md bg-[#17191e] px-5 font-bold tracking-wider text-white hover:bg-[#24262d]')
        ui.button('ROG ZEPHYRUS', icon='air', on_click=scrape_zephyrus).props('unelevated').classes('h-12 rounded-md bg-[#17191e] px-5 font-bold tracking-wider text-white hover:bg-[#24262d]')
        ui.button('ROG STRIX', icon='sports_esports', on_click=scrape_strix).props('unelevated').classes('h-12 rounded-md bg-[#17191e] px-5 font-bold tracking-wider text-white hover:bg-[#24262d]')
        ui.button('EXPORT CSV', icon='download', on_click=export_current_csv).props('unelevated').classes('h-12 rounded-md bg-[#ff003c] px-5 font-bold tracking-wider text-white hover:bg-[#d90033]')

    with ui.row().classes('w-full items-center justify-between border-y border-[#26282e] py-4'):
        with ui.row().classes('items-center gap-3'):
            ui.element('div').classes('h-2 w-2 rounded-full bg-[#ff003c]')
            status_label = ui.label('SELECT A SERIES TO BEGIN').classes('text-xs font-bold tracking-[0.16em] text-[#a6a8b0]')
        with ui.row().classes('items-center gap-4'):
            result_count = ui.label('0 PRODUCTS').classes('text-xs font-bold tracking-[0.16em] text-[#777a83]')
            ui.select(
                {'series': 'Series', 'name': 'Name'},
                value=sort_mode,
                label='SORT BY',
                on_change=change_sort,
            ).props('dark outlined dense options-dense').classes('w-40')

    product_grid = ui.element('div').classes('grid w-full grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4')

with ui.dialog() as detail_dialog:
    with ui.card().classes('w-[95vw] max-w-5xl overflow-hidden rounded-xl border border-[#34363d] bg-[#111216] p-0 text-white'):
        with ui.row().classes('w-full items-center justify-between border-b border-[#292b31] px-6 py-4'):
            with ui.column().classes('gap-1'):
                detail_series = ui.label('').classes('text-[10px] font-bold tracking-[0.2em] text-[#ff4969]')
                ui.label('PRODUCT SPECIFICATIONS').classes('text-xs font-bold tracking-[0.18em] text-[#8f929a]')
            ui.button(icon='close', on_click=detail_dialog.close).props('flat round dense').classes('text-[#a6a8b0]')
        with ui.row().classes('w-full flex-col gap-6 p-6 md:flex-row'):
            with ui.element('div').classes('flex min-h-64 w-full items-center justify-center rounded-lg bg-gradient-to-br from-[#1b1d22] to-[#0b0c0f] p-5 md:w-5/12'):
                detail_image = ui.image('').classes('max-h-80 w-full object-contain').props('fit=contain')
            with ui.column().classes('min-w-0 flex-1 gap-4'):
                detail_title = ui.label('').classes('text-2xl font-black leading-tight tracking-wide text-white md:text-3xl')
                detail_sub_title = ui.label('').classes('text-sm font-medium text-[#ff4969]')
                ui.label('SPEC RADAR').classes('border-b border-[#292b31] pb-2 text-xs font-bold tracking-[0.18em] text-[#a6a8b0]')
                detail_chart = ui.echart({
                    'backgroundColor': 'transparent',
                    'tooltip': {'trigger': 'item'},
                    'radar': {
                        'indicator': RADAR_INDICATORS,
                        'shape': 'polygon',
                        'splitNumber': 5,
                        'axisName': {'color': '#c7c9d0', 'fontSize': 11},
                        'axisLine': {'lineStyle': {'color': '#393b42'}},
                        'splitLine': {'lineStyle': {'color': '#303239'}},
                        'splitArea': {'areaStyle': {'color': ['rgba(255,255,255,.015)', 'rgba(255,255,255,.035)']}},
                    },
                    'series': [{
                        'type': 'radar',
                        'data': [{
                            'name': 'Detected spec signals',
                            'value': [0, 0, 0, 0],
                            'lineStyle': {'color': '#ff003c', 'width': 2},
                            'itemStyle': {'color': '#ff003c'},
                            'areaStyle': {'color': 'rgba(255,0,60,.22)'},
                        }],
                    }],
                }).classes('h-64 w-full')
                ui.label('0–5 feature signals detected in the scraped listing; these are not benchmark scores.').classes('text-[11px] leading-relaxed text-[#777a83]')
                ui.label('FEATURES & SPECIFICATIONS').classes('border-b border-[#292b31] pb-2 text-xs font-bold tracking-[0.18em] text-[#a6a8b0]')
                detail_specs = ui.column().classes('max-h-72 w-full gap-0 overflow-y-auto pr-3')
                ui.button('OPEN ASUS PRODUCT PAGE', icon='north_east', on_click=open_selected_product).props('unelevated').classes('mt-2 h-11 w-full rounded-md bg-[#ff003c] px-5 font-bold tracking-wider text-white hover:bg-[#d90033]')

with ui.footer().classes('border-t border-[#26282e] bg-[#090a0c] px-5 py-5 text-[#777a83]'):
    with ui.row().classes('mx-auto w-full max-w-7xl items-center justify-between'):
        ui.label('ROG SCRAPER').classes('text-xs font-bold tracking-[0.18em]')
        ui.label('UNLEASH THE GAMER WITHIN').classes('text-[10px] tracking-[0.18em]')

ui.run()
