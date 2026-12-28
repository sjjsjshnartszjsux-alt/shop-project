# storage.py----------------------
import json, csv, os, aiohttp, asyncio
from pathlib import Path
from aiohttp_socks import ProxyConnector
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

class SiteError(Exception):
    pass

async def session_data():
    proxy = os.getenv("PROXY_URL")
    con = ProxyConnector.from_url(proxy) if proxy else None
    return aiohttp.ClientSession(connector=con, timeout=aiohttp.ClientTimeout(total=20))

def load_products(name_file = "products.json"):
    try:
        with open(name_file,"r",encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.decoder.JSONDecodeError:
        return {}

def save_products(products,filename= "products.json",node="w"):
    with open(filename,node,encoding="utf-8") as f:
        json.dump(products,f,ensure_ascii=False,indent=2)

def save_store_csv(data, file_min:list ,filename="store.csv",state="a"):
    file_is_new = not os.path.exists(filename) or os.path.getsize(filename) == 0 or state == "w"
    with open(filename, state, newline="", encoding="utf-8-sig") as file:
        wri = csv.DictWriter(file, fieldnames=file_min)
        if file_is_new:
            wri.writeheader()
        if isinstance(data,list):
            wri.writerows(data)
        else:
            wri.writerow(data)

def parse_images(html, page_address):
    lis_src = []
    lis_alt = []
    soup = BeautifulSoup(html, 'html.parser')
    body = soup.body
    if not body:
        return False, 'در صفحه سایت اطلاعتی مثل عکس فیلم موسیقی نیست.'
    seen = set()
    for img in body.find_all('img'):
        src = str(img.get('src', '')).strip()
        if src == '':
            continue
        url = urljoin(page_address, src)
        if not urlparse(url).path.lower().endswith(('.jpg', '.png', '.jpeg','webp')) or url in seen:
            continue
        if urlparse(url).path.lower().endswith(('avatar.png', 'logo-s.png')):
            continue
        if img.get('alt','') == 'بنر':
            continue
        seen.add(url)
        lis_src.append(url)
        lis_alt.append(img.get("alt", ""))
    if not lis_src:
        return False, 'عکسی در سایت موجود نیست.'
    return lis_src, lis_alt

async def min_suffix(mass,address:str):
    folder_new = Path("website")
    folder_new.mkdir(exist_ok=True)
    try:
        session = await session_data()
        async with session as sess:
            async with sess.get(url=address,timeout=aiohttp.ClientTimeout(total=30)) as res:
                res.raise_for_status()
                if mass == "txt":
                    pat = folder_new / Path(f"pay_text.{mass}")
                    bit_txt = await res.text()
                    pat.write_text(bit_txt, encoding="utf-8")
                    return True, pat
                elif mass == 'html':
                    bit_txt = await res.text()
                    lis_src, lis_alt = parse_images(bit_txt, address)
                    return lis_src, lis_alt
                elif mass in ('jpg','png','webp','gif'):
                    folder_min = folder_new / Path("images")
                    folder_min.mkdir(exist_ok=True)
                    path = folder_min / Path(f"new_12_photo.{mass}")
                    bit_img = await res.read()
                    path.write_bytes(bit_img)
                    return True, path
                elif mass == "json":
                    push = folder_new / Path("data_new.json")
                    with open(push, "w", encoding="utf-8") as file_new:
                        json_bit = await res.json()
                        json.dump(json_bit, file_new, ensure_ascii=False, indent=4)
                        return True, push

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
