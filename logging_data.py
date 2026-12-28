# logging_data.py---------
import os,csv,logging
from storage import save_store_csv
from pathlib import Path
from datetime import datetime
from models import ShopError
# data_disco یخش

def disco_data_1():
    mind = 0
    push = Path("arg_discount")
    push.mkdir(exist_ok=True)
    file = not os.path.exists(f"{push}/discount_data.csv") or os.path.getsize(f"{push}/discount_data.csv") == 0
    if file:
        mind += 45
        dic_data = [{"کد": 246548200, "تخفیف": 5, "تعداد_مصرف": 5},
                    {"کد": 9146217644, "تخفیف": 20, "تعداد_مصرف": 6},
                    {"کد": 5770370012, "تخفیف": 25, "تعداد_مصرف": 3},
                    {"کد": 1159858746, "تخفیف": 30, "تعداد_مصرف": 4},
                    {"کد": 6304857333, "تخفیف": 10, "تعداد_مصرف": 4},
                    {"کد": 574365738, "تخفیف": 15, "تعداد_مصرف": 7},
                    {"کد": 564679301, "تخفیف": 35, "تعداد_مصرف": 6},
                    {"کد": 45878864855, "تخفیف": 40, "تعداد_مصرف": 5},
                    {"کد": 5884893883, "تخفیف": 45, "تعداد_مصرف": 2},
                    {"کد": 85984578755, "تخفیف": 50, "تعداد_مصرف": 4}]
        save_store_csv(dic_data, ["کد", "تخفیف", "تعداد_مصرف"], f"{push}/discount_data.csv", "w")
    else:
        mind += 45
    return mind

def disco_data_2(dis_user) -> int:
    lev = 0
    lis = []
    ok = []
    push = Path("arg_discount")
    push.mkdir(exist_ok=True)
    path = push / "discount_data.csv"
    try:
        with open(path, "r", newline="", encoding="utf-8-sig") as fil:
            dis_data = list(csv.DictReader(fil))
        if len(dis_data) == 0:
            raise ShopError("کالا خریداری نشد. \t کد تخفیفی ذخیره نشده است.")
        for row in dis_data:
            if row["کد"] == dis_user:
                ok.append(row['کد'])
                lev += int(row["تخفیف"])
                cons = int(row["تعداد_مصرف"]) - 1
                row.update({"تعداد_مصرف": cons})
            if int(row["تعداد_مصرف"]) > 0:
                lis.append(row)
        save_store_csv(lis, ["کد", "تخفیف", "تعداد_مصرف"], path, "w")
        if not ok:
            raise ShopError("کد شما پیدا نشد.")
        return lev
    except FileNotFoundError:
        return 404

def disco_back(dis_user):
    push = Path("arg_discount")
    push.mkdir(exist_ok=True)
    pat = push / "discount_data.csv"
    lis = []
    file = not os.path.exists(pat) or os.path.getsize(pat) == 0

    if not file:
        with open(pat,'r',newline='',encoding='utf-8-sig') as f:
            data = list(csv.DictReader(f))
            if len(data) == 0:
                return False
        for row in data:
            if row['کد'] == dis_user:
                con = int(row["تعداد_مصرف"]) + 1
                row.update({"تعداد_مصرف":con})
            lis.append(row)
        save_store_csv(lis, ["کد", "تخفیف", "تعداد_مصرف"], pat, "w")
        return True
    else:
        return False


# logging بخش
class CsvHandler(logging.Handler):
    def __init__(self,filename):
        super().__init__()
        self.filename = filename

    def emit(self, record):
        try:
            is_new = not self.filename.exists() or self.filename.stat().st_size == 0
            with open(self.filename,"a",newline="",encoding="utf-8") as f:
                writer = csv.writer(f)
                if is_new:
                    writer.writerow(["زمان", "نوع", "پیام"])
                when = datetime.fromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([when, record.levelname, record.getMessage()])
        except Exception:
            self.handleError(record)

def maek_logger(name, file_name, level):
    log = logging.getLogger(name)
    if log.handlers:
        return log
    log.setLevel(level)
    log.addHandler(CsvHandler(file_name))
    log.propagate = False
    return log

def log_complete():
    folder = Path("errors_message")
    folder.mkdir(exist_ok=True)
    put = folder / "add.csv"
    file_name = folder / "error.csv"
    log_mass_new = maek_logger("shop_mass", put, logging.INFO)
    log_errors_new = maek_logger("shop_error", file_name, logging.ERROR)
    return log_mass_new, log_errors_new, put, file_name