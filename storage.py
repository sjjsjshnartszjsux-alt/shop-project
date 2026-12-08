# storage.py----------------------
import json, csv, os, logging
from pathlib import Path
from logging_setup import maek_logger
def load_products(name_file = "products.json"):
    try:
        with open(name_file,"r",encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.decoder.JSONDecodeError:
        return {}

def save_products(products,filename= "products.json"):
    with open(filename,"w",encoding="utf-8") as f:
        json.dump(products,f,ensure_ascii=False,indent=2)

def save_store_csv(data, filename="store.csv"):
    file_is_new = not os.path.exists(filename) or os.path.getsize(filename) == 0
    with open(filename, "a", newline="", encoding="utf-8-sig") as file:
        wri = csv.DictWriter(file, fieldnames=["name","price","id","number","address"])
        if file_is_new:
            wri.writeheader()
        if isinstance(data,list):
            wri.writerows(data)
        else:
            wri.writerow(data)

def log_complete():
    folder = Path("errors_message")
    folder.mkdir(exist_ok=True)
    put = folder / "add.csv"
    file_name = folder / "error.csv"
    file_is_new_1 = not os.path.exists(put) or os.path.getsize(put) == 0
    if file_is_new_1:
        with open(put, "w", newline="", encoding="utf-8") as f:
            data_add = csv.DictWriter(f, fieldnames=["زمان", "نوع", "پیام"])
            data_add.writeheader()
    log_mass_new = maek_logger("shop_mass", put, logging.INFO)
    file_is_new_2 = not os.path.exists(file_name) or os.path.getsize(file_name) == 0
    if file_is_new_2:
        with open(file_name, "w", newline="", encoding="utf-8") as f:
            data_error = csv.DictWriter(f, fieldnames=["زمان", "نوع", "پیام"])
            data_error.writeheader()
    log_errors_new = maek_logger("shop_error", file_name, logging.ERROR)
    return log_mass_new, log_errors_new, put, file_name
