import csv,os ,pytest, logging,json
from pathlib import Path
from openpyxl import load_workbook
from logic import json_stock, find_product
from handlers import store_option_7, store_option_8, store_option_1, store_option_10, store_option_6
from logging_data import log_complete, disco_data_1
from models import Product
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

def scripted(answers):
    it = iter(answers)
    return lambda prompt="": next(it)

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
    ok, result = json_stock("1", "5", 9)
    assert ok is True
    assert result["1"]["stock"] == 9
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(["شال"]))
    store_option_7()
    assert "حذف شد" in capsys.readouterr().out
    with open("store.csv", newline="", encoding="utf-8-sig") as f:
        names = [row["name"] for row in csv.DictReader(f)]
    assert names == ["پیراهن"]
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(["شلوار","9000000","7","بله","خیر","بله"]))
    store_option_1()
    assert "در انبار با اطلاعات ذخیره شد." in capsys.readouterr().out
    p = Product("Amir",1000000,1)
    ok, mess = p.sell('2')
    assert ok is False
    assert mess != ""
    ok_2, mess_2 = p.can_afford("900000",1,10)
    assert ok_2 is True
    data_new = p.to_data()
    assert data_new["name"] == "Amir"
    assert int(data_new["price"]) == 900000
    assert int(data_new["stock"]) == 0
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
    capsys.readouterr()
    monkeypatch.setattr("builtins.input",scripted(['شلوار','2','246548200','9999999999999999999999']))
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