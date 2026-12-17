# logic.py-----------
from storage import load_products
from validators import check_identifier
import csv, aiohttp, os
from aiohttp_socks import ProxyConnector
def add_product(data, name, price, stock, address, discount):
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

def json_stock(products, quantity, stock_new, data= load_products()):
    if not products in data:
        return False, "شناسه پیدا نشد."
    try:
        if int(data[products]["stock"]) == int(quantity):
            data[products].update({"stock":int(stock_new)})
            return True, data
        return None, "تعداد بروزرسانی نشد."
    except KeyError as e:
        return False, f"خطا == {e}"

async def session_data(proxy= os.getenv("PROXY_URL")):
    con = ProxyConnector.from_url(proxy) if proxy else None
    return aiohttp.ClientSession(connector=con, timeout=aiohttp.ClientTimeout(total=20))