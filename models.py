# models.py-----------
import html, aiohttp, asyncio
from pathlib import Path
from storage import session_data, SiteError, save_products, parse_images
from logic import _original_price

STYLE = """
.card { width: 260px; padding: 12px; border: 1px solid #ccc; border-radius: 12px; }
.card img { width: 100%; border-radius: 8px; }
"""
class ShopError(Exception):
    pass

class Product:
    def __init__(self,name:str,price:int,stock:int):
        self.stock = stock
        self.price = price
        self.name = name

    def sell(self, quantity_user:str) -> None:
        if not quantity_user.isdigit():
            raise ShopError('تعداد کالای که می خواهید را فقط به عدد وارد کنید.')
        if int(quantity_user) <= 0:
            raise ShopError("تعداد باید بیشتر از صفر باشد.")
        if int(quantity_user) > self.stock:
            raise ShopError("موجودی کالا کافی نیست.")
        if int(quantity_user) == self.stock:
            self.stock = 0
            return
        self.stock -= int(quantity_user)
        return

    def parse_discount(self, text:str) -> None:
        if len(text) > 3:
            raise ShopError('تخفیف بیشتر از 3 رقم است.')
        if not text.isdigit():
            raise ShopError('تخفیف فقط باید عدد باشد.')
        data =  int(self.price) * (100-int(text)) // 100
        if data < 0:
            raise ShopError('تخفیف نامعتبر است.')
        if len(str(data)) < 3:
            raise ShopError('قیمت کمتر از 3 رقم است.')
        self.price = data

    def calc_total(self, money, qty, dio:int) -> int:
        try:
            _ = int(money)
        except ValueError:
            raise ShopError('پول شما فقط باید عدد باشد.')
        try:
            _ = int(qty)
        except ValueError:
            raise ShopError('تعداد کالا را فقط به عدد وارد کنید.')
        if dio != 0:
            total = int(self.price) * int(qty)
            money_new = int(money) - total * (100 - dio) // 100
            if money_new < 0:
                raise ShopError(f' پول شما برای خرید کافی نیست{money_new}')
            self.parse_discount(str(dio))
            self.sell(str(qty))
            return dio
        else:
            total = int(self.price) * int(qty)
            data = int(money) - total
            if data < 0:
                raise ShopError("پول شما برای خرید کافی نیست.")
            self.sell(str(qty))
            return dio

    def to_data(self):
        data = {"name":self.name, "price":self.price, "stock":self.stock}
        return data

class Data:
    def __init__(self, address):
        self.address = address
    async def review(self):
        if not self.address:
            return None, "ادرس  کالا موجود نیست."
        if not self.address.startswith("https://"):
            return None, "ادرس باید: {...//:https} شروع شود."
        sess = await session_data()
        try:
            async with sess as session:
                async with session.get(url=self.address,timeout=aiohttp.ClientTimeout(total=20)) as r:
                    r.raise_for_status()
                    hed = r.headers.get("Content-Type","").split(";")[0]
                    allowed = {"text/html": "html", "application/json": "json", "text/plain": "txt",
                               "image/jpeg": "jpg","image/png": "png",'image/gif':'gif', 'image/webp':'webp'}
                    pas = allowed.get(hed.lower())
                    if pas is None:
                        return None, f" هدر سایت مجاز نیست. {hed} "
                    bit = await r.read()
                    if len(bit) > 10 * 1024 * 1024:
                        return None, "حجم فایل بیشتر از 10 مگابایت است."
                    return True, f"{pas}"
        except aiohttp.ClientResponseError as e:
            raise SiteError(f" خطا: {e.status}")
        except aiohttp.ServerTimeoutError:
            raise SiteError("زمان انتظار سایت تمام شد.")
        except aiohttp.ClientConnectorError:
            raise SiteError("اتصال اینترنت قطع است.")
        except aiohttp.ClientError:
            raise SiteError("اتصال قطع شد.")
        except asyncio.TimeoutError:
            raise SiteError("زمان تمام شد.")
    async def photo(self,image_name,name,price,x):
        if not self.address:
            return None, "ادرس وارد نشد."
        if not self.address.startswith("https://"):
            return None, "ادرس باید: {...//:https} شروع شود."
        folder_web = Path("website")
        folder_web.mkdir(exist_ok=True)
        folder = folder_web / Path("images")
        folder.mkdir(exist_ok=True)
        path = folder / f"{image_name}"
        sess = await session_data()
        try:
            async with sess as session:
                async with session.get(url=self.address, timeout=aiohttp.ClientTimeout(total=20)) as r:
                    r.raise_for_status()
                    data = {"image/jpeg": "jpg", "image/png": "png", 'image/webp':'webp'}
                    con = r.headers.get("Content-Type","").split(";")[0]
                    new = data.get(con.lower())
                    if new is None:
                        return None, "آدرس داده شده عکس نیست."
                    with open(path,"wb") as f:
                        async for bit in r.content.iter_chunked(1024 * 64):
                            f.write(bit)
                        return True, f"""<!DOCTYPE html>
                        <html lang="fa" dir="rtl">
                        <head>
                        <meta charset="utf-8">
                        <title>{html.escape(name)}</title>
                        <style>{STYLE}</style>
                        </head>
                        <body>
                        <div class="card">
                        <img src="images/{image_name}" alt="">
                        <h2>{html.escape(name)}</h2>
                        <p>قیمت: {price:,}</p>
                        <p>تعداد: {x}</p>
                        </div>
                        </body>
                        </html>"""
        except aiohttp.ClientResponseError as e:
            raise SiteError(f" خطا: {e.status}")
        except aiohttp.ServerTimeoutError:
            raise SiteError("زمان انتظار سایت تمام شد.")
        except aiohttp.ClientConnectorError:
            raise SiteError("اتصال اینترنت قطع است.")
        except aiohttp.ClientError:
            raise SiteError("اتصال قطع شد.")
        except asyncio.TimeoutError:
            raise SiteError("زمان تمام شد.")
        
    async def photo_single(self, img_name):
        folder_web = Path("website")
        folder_web.mkdir(exist_ok=True)
        folder = folder_web / Path("images")
        folder.mkdir(exist_ok=True)
        path = folder / f"{img_name}"
        sess = await session_data()
        try:
            async with sess as session:
                async with session.get(self.address, timeout=aiohttp.ClientTimeout(total=25)) as req:
                    req.raise_for_status()
                    bit = await req.read()
                    path.write_bytes(bit)
                    return True, path
        except aiohttp.ClientResponseError as e:
            raise SiteError(f" خطا: {e.status}")
        except aiohttp.ServerTimeoutError:
            raise SiteError("زمان انتظار سایت تمام شد.")
        except aiohttp.ClientConnectorError:
            raise SiteError("اتصال اینترنت قطع است.")
        except aiohttp.ClientError:
            raise SiteError("اتصال قطع شد.")
        except asyncio.TimeoutError:
            raise SiteError("زمان تمام شد.")

class Cancel:
    def __init__(self,stock_new:int,name):
        self.name = name
        self.stock = stock_new

    def purchase(self,data:list[dict],products:dict) -> bool:
        ok = False
        dic = dict()
        stock = False
        for row,data_json in products.items():
            if self.name == data_json['name']:
                ok = True
                data_json['stock'] = int(self.stock)
            dic[row] = data_json
        if ok:
            for rows, json_data in products.items():
                if int(json_data['stock']) == int(self.stock):
                    stock = True
            if not stock:
                return False
        if not ok:
            if not data:
                raise ShopError('کالا پیدا نشد.')
            scu = data[0]
            value = str(scu.get('Discount',''))
            value = value.replace('%','')
            try:
                _ = int(value)
            except ValueError:
                raise ShopError(f' خطا مقدار نامعتبر است{value}')
            price = _original_price(int(scu.get('price',0)),int(value))
            num_id = [int(k) for k in products.keys()]
            data_id = str(max(num_id, default=0) + 1)
            products[data_id] = {
                'name':self.name,
                'price':price,
                'stock': int(self.stock),
                'address':scu.get('address',''),
                "code-discount":scu.get("code-discount",'ندارد')
            }
            save_products(products)
            return True
        else:
            save_products(dic)
            return True


class Extraction:
    def __init__(self, address):
        self.address = address

    async def html_data(self):
        if not self.address:
            return None, "ادرس  کالا موجود نیست."
        if not self.address.startswith("https://"):
            return None, "ادرس باید: {...//:https} شروع شود."
        sess = await session_data()
        try:
            async with sess as session:
                async with session.get(self.address,timeout=aiohttp.ClientTimeout(total=30)) as req:
                    req.raise_for_status()
                    text = await req.text()
                    lis_src, lis_alt = parse_images(text, self.address)
                    if not lis_src:
                        return False, lis_alt
                    return lis_src, lis_alt
        except aiohttp.ClientResponseError as e:
            raise SiteError(f" خطا: {e.status}")
        except aiohttp.ServerTimeoutError:
            raise SiteError("زمان انتظار سایت تمام شد.")
        except aiohttp.ClientConnectorError:
            raise SiteError("اتصال اینترنت قطع است.")
        except aiohttp.ClientError:
            raise SiteError("اتصال قطع شد.")
        except asyncio.TimeoutError:
            raise SiteError("زمان تمام شد.")