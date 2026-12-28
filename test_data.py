import csv,os ,pytest, logging,json
from pathlib import Path
from openpyxl import load_workbook
from logic import json_stock, find_product
from handlers import store_option_7, store_option_8, store_option_1, store_option_10, store_option_6
from logging_data import log_complete, disco_data_1
from models import Product, parse_images
from validators import check_code
from reports import export_excel

FIELDS = ["name", "price", "id", "number", "address","Discount"]

@pytest.fixture(autouse=True)
def silence_logs():
    logging.disable(logging.CRITICAL)
    yield
    logging.disable(logging.NOTSET)

@pytest.fixture
def shop_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)            # «پوشه جاری» = پوشه موقت
    return tmp_path

def scripted(answers:list):
    it = iter(answers)
    return lambda prompt="": next(it)

@pytest.fixture
def store_csv(shop_dir):
    rows = [
        {"name": "شال", "price": 80000, "id": 2, "number": 1, "address": "","Discount":"20"},
        {"name": "پیراهن", "price": 120000, "id": 3, "number": 2, "address": "https://cdn.dayano.com/theTba-Contents/UserFiles/Products/NewTheme/33669/5643eebe-6c28-42f3-836c-1ce32826b89b.jpg","Discount":"0"},
    ]
    with open("store.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

def _check_csv_file(csv_path: Path) -> None:
    with open(csv_path, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if len(rows) == 0:
        return

    first_row = rows[0]
    if "name" in first_row and "price" in first_row:
        for r in rows:
            assert len(r["name"].strip()) >= 3
            assert int(r["price"]) > 999
            assert int(r["id"]) >= 1
            assert int(r["number"]) >= 1
    elif "کد" in first_row:
        for row in rows:
            assert len(row["کد"]) > 3
            assert len(row["تخفیف"]) < 3
            assert not "100" in row["تخفیف"]
            assert int(row["کد"]) > 1000
            assert int(row["تخفیف"]) <= 50
    else:
        for r in rows:
            assert "زمان" in r and "پیام" in r
            assert len(str(r["زمان"]).strip()) > 0
            assert len(str(r["پیام"]).strip()) > 0
            assert len(str(r["نوع"]).strip()) > 0


def _check_xlsx_file(xlsx_path: Path) -> None:
    wb = load_workbook(xlsx_path, read_only=True)
    ws = wb.active
    all_rows = list(ws.iter_rows(values_only=True))
    assert len(all_rows) >= 1

    header = all_rows[0]
    if xlsx_path.name.endswith(("3.xlsx", "4.xlsx")):
        assert header[0] == "زمان"
        assert header[1] == "نوع"
        assert header[2] == "پیام"
        for row in all_rows[1:]:
            if row and any(row):
                assert row[0] is not None
                assert row[2] is not None
    else:
        assert header[0] == "نام"
        assert header[1] == "قیمت"
        assert header[2] == "ایدی"
        assert header[3] == "تعداد"
        assert header[4] == "ادرس"
        assert header[5] == "جمع"
        for row in all_rows[1:]:
            if row and row[0] not in (None, "فروش شما در هر کالا:", "تعداد همه کالا فروخته شده:"):
                    assert row[1] * row[3] == row[5]

def test_project_outputs(shop_dir,monkeypatch,capsys,store_csv) -> None:
    data = {"1": {"name": "شال", "price": 80000, "stock": 5, "address": ""}}
    push = shop_dir / "products.json"
    push.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    ok, result = json_stock("1", "شال", 9)
    assert ok is True
    assert result["1"]["stock"] == 9
    assert result['1']['name'] == 'شال'
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(["شال",'99999']))
    store_option_7()
    assert "حذف شد" not in capsys.readouterr().out
    with open("store.csv", newline="", encoding="utf-8-sig") as f:
        names = [row["name"] for row in csv.DictReader(f)]
    assert names == ['شال',"پیراهن"]
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(["شلوار","9000000","7","بله","خیر","بله"]))
    store_option_1()
    assert "در انبار با اطلاعات ذخیره شد." in capsys.readouterr().out
    p = Product("Amir",1000000,3)
    dio = p.calc_total("900000",1,10)
    assert dio == 10
    data_new = p.to_data()
    assert data_new["name"] == "Amir"
    assert int(data_new["price"]) == 900000
    assert int(data_new["stock"]) == 2
    mind = disco_data_1()
    assert mind == 45
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(['شال']))
    store_option_10(data)
    assert "سبد خرید:" in capsys.readouterr().out
    ok_4, mess_4 = find_product("پیراهن")
    assert ok_4 == True
    assert isinstance(mess_4,dict)
    ok_5, mess_5 = check_code("798985")
    assert ok_5 == True
    monkeypatch.setattr("builtins.input",scripted(['شلوار','2',str(int(8999000 * 2)),'6304857333']))
    store_option_6()
    assert "فروخته شد." in capsys.readouterr().out
    capsys.readouterr()
    monkeypatch.setattr("builtins.input", scripted(["تایید"]))
    store_option_8()
    assert "انبار پاک شد." in capsys.readouterr().out
    ok_6, mess_6 = export_excel("store.csv")
    assert ok_6 == True
    assert mess_6 == ""


def test_file():
    _, _, address_file_mass, address_file_error = log_complete()
    basket_dir = Path("basket")
    basket_dir.mkdir(exist_ok=True)
    pus = Path("arg_discount")
    pus.mkdir(exist_ok=True)
    pus_file = pus / Path("discount_data.csv")
    targets = [
        pus_file,
        Path(address_file_mass),
        Path(address_file_error),
        Path("store.csv"),
        basket_dir / "data_try_1.xlsx",
        basket_dir / "data_try_2.xlsx",
        basket_dir / "data_try_3.xlsx",
        basket_dir / "data_try_4.xlsx",
    ]
    for target in targets:
        if not target.exists() or os.path.getsize(target) == 0:
            print("\n")
            print(f"فایل {target} موجود نیست یا خالی است؛ بررسی نشد.")
            continue
        if target.suffix == ".xlsx":
            _check_xlsx_file(target)
        else:
            _check_csv_file(target)


def test_function():
    html = """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>فروشگاه و مجله فناوری اطلس</title>
        <style>
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }
            body {
                font-family: Tahoma, Arial, sans-serif;
                background-color: #f4f6f9;
                color: #222;
                line-height: 1.8;
            }
            header {
                background: linear-gradient(135deg, #1e293b, #0f172a);
                color: #ffffff;
                padding: 24px 40px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            header h1 {
                font-size: 22px;
            }
            nav a {
                color: #cbd5e1;
                text-decoration: none;
                margin-right: 18px;
                font-size: 14px;
            }
            nav a:hover {
                color: #38bdf8;
            }
            .wrapper {
                max-width: 1100px;
                margin: 30px auto;
                padding: 0 20px;
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 24px;
            }
            .post-content, .sidebar-box, .container2 {
                background-color: #ffffff;
                border-radius: 10px;
                padding: 24px;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
                margin-bottom: 20px;
            }
            .post-content h2 {
                color: #0f172a;
                margin-bottom: 12px;
            }
            .meta-info {
                font-size: 13px;
                color: #64748b;
                margin-bottom: 18px;
                border-bottom: 1px solid #e2e8f0;
                padding-bottom: 10px;
            }
            .post-content img, .container2 img {
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                display: block;
                margin: 16px 0;
            }
            .product-card {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 16px;
                margin-top: 16px;
            }
            .price {
                color: #16a34a;
                font-weight: bold;
                font-size: 16px;
            }
            footer {
                background-color: #0f172a;
                color: #94a3b8;
                text-align: center;
                padding: 20px;
                margin-top: 40px;
                font-size: 13px;
            }
        </style>
    </head>
    <body>

        <header>
            <h1>مجله و فروشگاه فناوری اطلس</h1>
            <nav>
                <a href="/home">صفحه اصلی</a>
                <a href="/products">محصولات</a>
                <a href="/articles">مقالات</a>
                <a href="/contact">تماس با ما</a>
            </nav>
        </header>

        <main class="wrapper">
            <section>
                <article>
                    <div itemprop="articleBody" class="post-content">
                        <h2>بررسی تخصصی کیبورد مکانیکال مدل Atlas Pro 87</h2>
                        <div class="meta-info">
                            <span>نویسنده: تحریریه اطلس</span> |
                            <span>تاریخ انتشار: ۶ دی ۱۴۰۵</span> |
                            <span>دسته‌بندی: لوازم جانبی</span>
                        </div>

                        <p>
                            در این مقاله به بررسی یکی از محبوب‌ترین کیبوردهای مکانیکال بازار می‌پردازیم.
                            این کیبورد با سوئیچ‌های خطی و بدنه آلومینیومی، تجربه‌ای بسیار روان و کم‌صدا
                            برای برنامه‌نویسی طولانی‌مدت و تایپ روزمره فراهم می‌کند.
                        </p>

                        <a href="/product/42">
                            <picture>
                                <img src="/static/img/atlas-pro-87-front.jpg" alt='نمای جلوی کیبورد مکانیکال' Atlas Pro 87>
                            </picture>
                        </a>

                        <p>
                            نورپردازی RGB در این مدل کاملاً قابل شخصی‌سازی است و از طریق کابل جداشونده Type-C
                            به سیستم متصل می‌شود. عمر مفید هر کلید بیش از ۵۰ میلیون کلیک تخمین زده شده است.
                        </p>

                        <div class="product-card">
                            <h3>مشخصات فنی در یک نگاه</h3>
                            <ul>
                                <li>تعداد کلیدها: ۸۷ کلید (فرمت Tenkeyless)</li>
                                <li>نوع سوئیچ: قرمز خطی (Red Linear)</li>
                                <li>وزن: ۹۸۰ گرم</li>
                                <li>اتصال: باسیم و بلوتوث ۵.۱</li>
                            </ul>
                            <p class="price">قیمت: ۳,۸۵۰,۰۰۰ تومان</p>
                        </div>

                        <img src="https://example.com/media/atlas-pro-87-side.png" data-src="https://example.com/media/atlas-pro-87-side-hd.png" alt="نمای کناری و پورت اتصال کیبورد">
                    </div>
                </article>

                <div class="container2 active">
                    <h3>محصول پیشنهادی مشابه</h3>
                    <p>اگر به دنبال ماوس ارگونومیک هماهنگ با این کیبورد هستید، مدل زیر را ببینید:</p>
                    <a href="/product/99">
                        <img src="/static/img/atlas-mouse-x2.webp" alt="ماوس بی‌سیم اطلس مدل X2">
                    </a>
                </div>
            </section>

            <aside>
                <div class="sidebar-box">
                    <h3>آخرین نوشته‌ها</h3>
                    <ul>
                        <li><a href="/blog/python-async">راهنمای شروع aiohttp در پایتون</a></li>
                        <li><a href="/blog/telegram-bots">معماری ربات‌های مقیاس‌پذیر با aiogram</a></li>
                        <li><a href="/blog/web-scraping">نکات مهم استخراج داده با BeautifulSoup</a></li>
                    </ul>
                </div>
                <div class="sidebar-box">
                    <h3>خبرنامه</h3>
                    <p>برای دریافت جدیدترین تخفیف‌ها و کدهای هدیه در خبرنامه ما عضو شوید.</p>
                </div>
            </aside>
        </main>

        <footer>
            <p>© ۱۴۰۵ فروشگاه و مجله فناوری اطلس — تمامی حقوق محفوظ است.</p>
        </footer>

    </body>
    </html>
    """
    lis_src, lis_alt = parse_images(html,"")
    assert isinstance(lis_src,list) and isinstance(lis_alt,list)
    assert lis_src[0] == "/static/img/atlas-pro-87-front.jpg"
    assert lis_alt[0] == 'نمای جلوی کیبورد مکانیکال'
    assert lis_alt[1] == "نمای کناری و پورت اتصال کیبورد"
    assert lis_src[1] == 'https://example.com/media/atlas-pro-87-side.png'
    assert lis_src[2] == "/static/img/atlas-mouse-x2.webp"
    assert lis_alt[2] == "ماوس بی‌سیم اطلس مدل X2"