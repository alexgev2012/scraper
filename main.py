import requests
from bs4 import BeautifulSoup
from nicegui import ui
import pandas as pd

scraped_products = []


def render_info_list(items):
    with ui.element('ul').classes('w-full list-disc pl-5 text-left'):
        for item in items:
            with ui.element('li').classes('mb-1'):
                ui.label(item)


def scrape_flow():
    r = requests.get('https://rog.asus.com/laptops/rog-flow-series/')
    soup = BeautifulSoup(r.text, 'html.parser')
    cards = soup.find_all('li', class_='productItem ProductResultItem__productItem__Wc51h')
    products = []
    for card in cards:
        image = card.div.div.a.picture.img['src']
        title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn ProductResultItem__subTitle__NpiB7"] a span').get_text()
        sub_title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn"]:not([class*="ProductResultItem__subTitle__NpiB7"]) a span').get_text()
        info_list = card.select_one('div[class*="ProductResultItem__productItemWrapper__+TBGp"] div div div ul')
        info_items = [item.get_text(' ', strip=True) for item in info_list.find_all('li', recursive=False)]
        info = '\n'.join(info_items)
        products.append({'images': image, 'title': title, 'sub_title': sub_title, 'info': info})
        with ui.card().classes('w-72 p-4 items-center text-center shadow-md hover:shadow-xl transition-shadow'):
            ui.image(image).classes('w-64 h-48').props('fit=contain')
            ui.label(title).classes('text-lg font-bold mt-2')
            ui.label(sub_title).classes('text-sm text-gray-500')
            render_info_list(info_items)
    scraped_products[:] = products

def scrape_zephyrus():
    r = requests.get('https://rog.asus.com/laptops/rog-zephyrus-series/')
    soup = BeautifulSoup(r.text, 'html.parser')
    cards = soup.find_all('li', class_='productItem ProductResultItem__productItem__Wc51h')
    products = []
    for card in cards:
        image = card.div.div.a.picture.img['src']
        title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn ProductResultItem__subTitle__NpiB7"] a span').get_text()
        sub_title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn"]:not([class*="ProductResultItem__subTitle__NpiB7"]) a span').get_text()
        info_list = card.select_one('div[class*="ProductResultItem__productItemWrapper__+TBGp"] div div div ul')
        info_items = [item.get_text(' ', strip=True) for item in info_list.find_all('li', recursive=False)]
        info = '\n'.join(info_items)
        products.append({'images': image, 'title': title, 'sub_title': sub_title, 'info': info})
        with ui.card().classes('w-72 p-4 items-center text-center shadow-md hover:shadow-xl transition-shadow'):
            ui.image(image).classes('w-64 h-48').props('fit=contain')
            ui.label(title).classes('text-lg font-bold mt-2')
            ui.label(sub_title).classes('text-sm text-gray-500')
            render_info_list(info_items)
    scraped_products[:] = products


def scrape_strix():
    r = requests.get('https://rog.asus.com/laptops/rog-strix-series/')
    soup = BeautifulSoup(r.text, 'html.parser')
    cards = soup.find_all('li', class_='productItem ProductResultItem__productItem__Wc51h')
    products = []
    for card in cards:
        image = card.div.div.a.picture.img['src']
        title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn ProductResultItem__subTitle__NpiB7"] a span').get_text()
        sub_title = card.select_one('div[class*="ProductResultItem__productItemTitle__75icn"]:not([class*="ProductResultItem__subTitle__NpiB7"]) a span').get_text()
        info_list = card.select_one('div[class*="ProductResultItem__productItemWrapper__+TBGp"] div div div ul')
        info_items = [item.get_text(' ', strip=True) for item in info_list.find_all('li', recursive=False)]
        info = '\n'.join(info_items)
        products.append({'images': image, 'title': title, 'sub_title': sub_title, 'info': info})
        with ui.card().classes('w-72 p-4 items-center text-center shadow-md hover:shadow-xl transition-shadow'):
            ui.image(image).classes('w-64 h-48').props('fit=contain')
            ui.label(title).classes('text-lg font-bold mt-2')
            ui.label(sub_title).classes('text-sm text-gray-500')
            render_info_list(info_items)
    scraped_products[:] = products


def exportCsv(products):
    df = pd.DataFrame.from_records(products, columns=['images', 'title', 'sub_title', 'info'])
    df.to_csv('C:/Users/User/Desktop/data.csv', index=False)


def export_current_csv():
    if not scraped_products:
        ui.notify('Scrape products before exporting CSV.', type='warning')
        return
    exportCsv(scraped_products)
    ui.notify('CSV exported to Desktop/data.csv.', type='positive')


with ui.header().classes('bg-[#18181b] text-white items-center justify-between px-8'):
    ui.label('ROG SCRAPER').classes('text-xl font-bold')
    ui.label('ASUS ROG Database')



with ui.column().classes('w-full items-center'):
    ui.label('ASUS ROG Scraper').classes('text-3xl font-bold')
    ui.button('ROG Flow', on_click=scrape_flow)
    ui.button('ROG Zephyrus', on_click=scrape_zephyrus)
    ui.button('ROG Strix', on_click=scrape_strix)
    ui.button('Export CSV', on_click=export_current_csv)

with ui.footer().classes('bg-[#18181b] text-white justify-center'):
    ui.label('ROG Scraper | Powered by Python')

ui.run()
