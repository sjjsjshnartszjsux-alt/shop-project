# validators.py------------------
def check_price(price):
    if price == "":
        return False, "قیمتی وارد نکردید."
    if price.startswith("0"):
        return False, "قیمت نباید با 0 شروع شود."
    if not price.isdigit():
        return False, "قیمت فقط باید عدد باشد."
    if not len(price) > 3:
        return False, "قیمت نباید 3 رقم یا کمتر از آن باشد."
    return True, int(price)

def check_identifier(id_num):
    if id_num == "":
        return False, "شناسه وارد نشده است."
    if not id_num.isdigit():
        return False, "شناسه فقط باید عدد و رمز باشد."
    return True, int(id_num)

def check_stock(stock):
    if stock == "":
        return False, "موجودی کالا وارد نشده است."
    if not stock.isdigit():
        return False, "موجودی کالا فقط باید عدد باشد."
    return True, int(stock)

def check_name(name):
    if name == "":
        return False ,"نام خالی است."
    if len(name) < 3:
        return False, "نام نباید کمتر از 3 کاراکتر باشد."
    return True , name

def check_code(code:str):
    if code == "":
        return None, ""
    if not code.isdigit():
        return False, "کد فقط باید عدد باشد"
    if len(code) <= 5:
        return False, "کد نباید 5 کاراکتر یا کمتر از ان باشد."
    return True, ""

def check_quantity(quantity):
    if not quantity.isdigit():
        return None, "تعداد کالا را فقط باید عدد وارد کنید"
    try:
        if int(quantity) <= 0 or int(quantity) > 100:
            return None, "تعداد کالا نباید 0 یا کمتر از ان باشد یا تعداد نباید بیشتر از 100 باشد."
        return True,''
    except ValueError:
        return False,'خطا تعداد کالا را فقط باید عدد وارد کنید'