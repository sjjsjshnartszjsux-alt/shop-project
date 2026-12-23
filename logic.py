# logic.py-----------
from storage import load_products
from validators import check_identifier
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import csv, os
def add_product(data, name, price, stock, address, discount):
    if not os.path.exists("products.json") or os.path.getsize('products.json') == 0:
        ids = {}
    else:
        ids = [int(key) for key in data]
    new_id = str(max(ids, default=0) + 1)
    data[new_id] = {"name":name, "price":int(price), "stock":int(stock),"address":address, "code-discount":discount}
    return data, ""

def find_product(name_csv):
    try:
        with open("store.csv","r",newline="",encoding="utf-8-sig") as f:
            data = csv.DictReader(f)
            for data_csv in data:
                if data_csv["name"] == name_csv:
                    return True, data_csv
            return None, "در سبد خرید پیدا نشد."
    except FileNotFoundError:
        return False, "سبد خرید خالی است."

def delete_product(identifier):
    try:
        data = load_products()
        bool_1 ,corrected = check_identifier(identifier)
        if not bool_1:
            return None, corrected
        data.pop(str(corrected))
        return True, data
    except KeyError as e:
        return False, f" پبدا نشد: {e} "

def json_stock(products, name, stock_new):
    data = load_products()
    if not products in data:
        return False, "شناسه پیدا نشد."
    try:
        if data[products]["name"] == name:
            data[products].update({"stock":int(stock_new)})
            return True, data
        return None, "تعداد بروزرسانی نشد."
    except KeyError as e:
        return False, f"خطا == {e}"

def _original_price(price: int, percent: int) -> int:
    if 0 < percent < 100:
        return round(price * 100 / (100 - percent))
    return price

def parse_images(html, page_url):
    lis_src = []
    lis_alt = []
    soup = BeautifulSoup(html, 'html.parser')
    body = soup.body
    if not body:
        return False, f'{body} \n در صفحه سایت تگ پیدا نشد.'
    seen = set()
    for img in body.find_all('img'):
        src = img.get('src', '').strip()
        if not src:
            continue
        url = urljoin(page_url, src)
        if not urlparse(url).path.lower().endswith(('.jpg', '.png', '.jpeg')) or url in seen:
            continue
        if urlparse(url).path.lower().endswith(('avatar.png', 'logo-s.png')):
            continue
        seen.add(url)
        lis_src.append(url)
        lis_alt.append(img.get("alt", ""))
    if not lis_src:
        return False, 'در صفحه سایت عکسی نیست.'
    return lis_src, lis_alt
