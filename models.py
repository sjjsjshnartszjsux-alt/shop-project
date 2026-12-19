# models.py-----------
import html, aiohttp, asyncio
from pathlib import Path
from storage import session_data

STYLE = """
.card { width: 260px; padding: 12px; border: 1px solid #ccc; border-radius: 12px; }
.card img { width: 100%; border-radius: 8px; }
"""
class Product:
    def __init__(self,name:str,price:int,stock:int):
        self.stock = stock
        self.price = price
        self.name = name

    def sell(self, quantity_user:str):
        if not quantity_user.isdigit():
            return False, "تعداد فقط باید عدد باشد."
        if int(quantity_user) <= 0:
            return False, "تعداد باید بیشتر از صفر باشد."
        if int(quantity_user) > self.stock:
            return False, "موجودی کالا کافی نیست."
        if int(quantity_user) == self.stock:
            self.stock = 0
            return True, ""
        self.stock -= int(quantity_user)
        return True, ""

    def can_afford(self, money_user,x, dio:int):
        if not money_user.isdigit():
            return False, "پول فقط باید عدد باشد."
        if int(money_user) <= 0:
            return False, "پول شما نباید 0 یا کمتر از آن باشد."
        if dio != 0:
            total = int(self.price) * int(x)
            money = int(money_user) - total * (100 - dio) // 100
            self.price = int(self.price) * (100 - dio) // 100
            if money < 0:
                return False, "پول شما برای خرید کافی نیست"
            ok, mess = self.sell(str(x))
            if not ok and mess != "":
                return False, mess
            return True, f"{dio}"
        else:
            total = int(self.price) * int(x)
            if total > int(money_user):
                return False, "پول شما برای خرید این کالا کافی نیست."
            bool_1 = int(money_user) >= total
            if not bool_1:
                return bool_1, "پول شما برای خرید کافی نیست."
            return bool_1, "0"
    def to_data(self):
        data = {"name":self.name, "price":self.price, "stock":self.stock}
        return data

class Data:
    def __init__(self, address):
        self.address = address
    async def review(self):
        sess = await session_data()
        if not self.address:
            return None, "ادرس  کالا موجود نیست."
        if not self.address.startswith("https://"):
            return None, "ادرس باید: {...//:https} شروع شود."
        try:
            async with sess as session:
                async with session.get(url=self.address,timeout=aiohttp.ClientTimeout(total=50)) as r:
                    r.raise_for_status()
                    hed = r.headers.get("Content-Type","").split(";")[0]
                    allowed = {"text/html": "html", "application/json": "json", "text/plain": "txt",
                               "image/jpeg": "jpg","image/png": "png"}
                    pas = allowed.get(hed.lower())
                    if pas is None:
                        return None, "هدر سایت مجاز نیست."
                    bit = await r.read()
                    if len(bit) > 10 * 1024 * 1024:
                        return None, "حجم فایل بیشتر از 10 مگابایت است."
                    return True, f"{pas}"
        except aiohttp.ClientResponseError as e:
            return False, f" خطا: {e.status}"
        except aiohttp.ServerTimeoutError:
            return False, "زمان تمام شد."
        except aiohttp.ClientConnectorError:
            return False, "اتصال اینترنت قطع است."
        except aiohttp.ClientError:
            return False, "اتصال قطع شد."
        except asyncio.TimeoutError:
            return False, "زمان تمام شد."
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
                    data = {"image/jpeg": "jpg", "image/png": "png"}
                    con = r.headers.get("Content-Type","").split(";")[0]
                    new = data.get(con)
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
            return False, f" خطا: {e.status}"
        except aiohttp.ServerTimeoutError:
            return False, "زمان تمام شد."
        except aiohttp.ClientConnectorError:
            return False, "اتصال اینترنت قطع است."
        except aiohttp.ClientError:
            return False, "اتصال اینترنت قطع شد."
        except asyncio.TimeoutError:
            return False, "... زمان تمام شد."