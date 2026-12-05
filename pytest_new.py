import csv
import os
from pathlib import Path
from openpyxl import load_workbook
from storage import log_complete


def calc_total(price: int, count: int) -> int:
    return price * count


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
            assert int(r["price"]) >= 100
            assert int(r["id"]) >= 1
            assert int(r["number"]) >= 1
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
                if row[1] is not None and row[3] is not None and row[5] is not None:
                    assert calc_total(int(row[1]), int(row[3])) == int(row[5])


def test_project_outputs() -> None:
    _, _, address_file_mass, address_file_error = log_complete()
    basket_dir = Path("basket")
    basket_dir.mkdir(exist_ok=True)

    targets = [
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
            print(f"فایل {target} موجود نیست یا خالی است؛ بررسی نشد.")
            continue

        if target.suffix == ".xlsx":
            _check_xlsx_file(target)
        else:
            _check_csv_file(target)