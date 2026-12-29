# handlers.py--------------------
from validators import check_price,check_identifier,check_stock,check_name,check_code,check_quantity
from storage import load_products,save_products,save_store_csv,min_suffix,SiteError
from logic import add_product,delete_product,json_stock,find_product
from models import Product,Data, ShopError, Cancel, Extraction
from reports import export_excel,export_perfect
from pathlib import Path
from logging_data import disco_data_1, disco_data_2, log_complete, disco_back
import csv, webbrowser, os, asyncio
log_mass, log_errors, address_file_mass, address_file_error = log_complete()

def store_option_1():
    print("برای بازگشت 0 را وارد کنید.")
    name = input("نام کالا: ").strip()
    if name == "0":
        return
    else:
        bool_1, name_end = check_name(name)
        if not bool_1:
            print(name_end,"\n")
            return
        price = input("قیمت کالا: ").strip()
        bool_1 , price_end = check_price(price)
        if not bool_1:
            print(price_end,"\n")
            return
        stock_commodity = input("موجودی کالا: ").strip()
        bool_3, stock_commodity_end = check_stock(stock_commodity)
        if not bool_3:
            print(stock_commodity_end)
            return
        cvb = input("این کالا کد تخفیف داشته باشد(بله/خیر): ")
        mind = 0
        if cvb == "بله" or cvb == "اره":
            mind += disco_data_1()
        new = input("برای این کالا عکس می گزارید(بله/خیر): ").strip()
        if new == "تایید" or new == "اره" or new == "بله":
            address = input("ادرس سایت عکس: ").strip()
            d = Data(address)
            try:
                ok, mass = asyncio.run(d.review())
                if not ok:
                    print(mass,"\n")
                    return
                address_end = ''
                if mass == "html":
                    try:
                        ext = Extraction(address)
                        src, alt = asyncio.run(ext.html_data())
                        if not src:
                            print('کالا به انبار اضافه نشد.')
                            print(alt,"\n")
                            return
                        for rows, (data_src, data_alt) in enumerate(zip(src,alt), start=1):
                            print('برای خروج و لغو انتخاب ادرس 0 را وارد کنید.', 'گزینه بعد Enter \t')
                            if data_alt != '':
                                print(f' این ادرس عکس شماره {rows} و {data_alt} است. ', '\n')
                            add = input(f'ادرس عکس {data_src}اگر این ادرس عکس می خواهید {rows} را وارد کنید: ').strip()
                            if add == '0':
                                break
                            elif add == str(rows):
                                address_end += str(data_src)
                                break
                            else:
                                continue
                        if address_end == '':
                            print('ادرس عکسی وارد نشد.','\n')
                            while True:
                                ok_mess = input('برای لغو عملیات 0 و برای ذخیره بدون ادرس عکس 1: ').strip()
                                if ok_mess == '0':
                                    return
                                elif ok_mess == '1':
                                    address = ''
                                    break
                        else:
                            d = Data(address_end)
                            bool_ok, message = asyncio.run(d.review())
                            if not bool_ok:
                                print('کالا به انبار اضافه نشد.')
                                print(message,'\n')
                                return
                            if message not in ('png','jpg'):
                                print(message,'\n')
                    except SiteError as e:
                        print('کالا به انبار اضافه نشد.')
                        print(e,'\n')
                        log_errors.error(e)
                        return
                elif mass == "json" or mass == "txt":
                    print("ادرس عکس نیست ادرس متن است.","\t ذخیره نشد","\n")
                    return
                if mind != 0:
                    if address_end != '':
                        data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, address_end,
                                                    "کد_تخفیف_دارد")
                    else:
                        data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, address, "کد_تخفیف_دارد")
                    if str_1 == "":
                        save_products(data_1)
                        print("در انبار ذخیره شد.","\n")
                        log_mass.info("نام:%s ; قیمت:%s ; تعداد:%s ; کالا ثبت شده و با کد تخففیف هم است.",name_end,price_end,stock_commodity_end)
                        return
                if address_end != '':
                    data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, address_end, "ندارد")
                else:
                    data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, address,
                                                "ندارد")
                if str_1 == "":
                   save_products(data_1)
                   print("در انبار ذخیره شد.", "\n")
                   log_mass.info("نام:%s ; قیمت:%s ; تعداد:%s ; کالا ثبت شده.", name_end, price_end,
                              stock_commodity_end)
                   return
            except SiteError as e:
                print(e,"\n")
                log_errors.error(e)
                return
        else:
            num = input("بدون عکس ذخیره شود؟ (بله/خیر)").strip()
            if num == "بله" or num == "اره":
                if mind != 0:
                    data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, "","کد_تخفیف_دارد")
                    if str_1 == "":
                        save_products(data_1)
                        print("در انبار با اطلاعات ذخیره شد.","\n")
                        log_mass.info("نام:%s ; قیمت:%s ; تعداد:%s ; کالا ثبت شده. و با کد تخفیف است.",name_end,price_end,stock_commodity_end)
                        return
                    else:
                        print(str_1,"\n")
                        return
                else:
                    data_1, str_1 = add_product(load_products(), name_end, price, stock_commodity_end, "",
                                                "ندارد")
                    if str_1 == "":
                        save_products(data_1)
                        print("در انبار با اطلاعات ذخیره شد.", "\n")
                        log_mass.info("نام:%s ; قیمت:%s ; تعداد:%s ; کالا ثبت شده.", name_end,
                                      price_end, stock_commodity_end)
                        return
                    else:
                        print(str_1, "\n")
                        return
            else:
                print("ذخیره نشد.","\n")
def store_option_2():
    data = load_products()
    if not data:
        print("{}",'\n')
    else:
        for key in data.items():
            print(key ,"\n")

def store_option_3():
    print("برای بازگشت 0 وارد کنید.")
    identifier = input("شناسه کالا خود را وارد کنید: ").strip()
    if identifier == "0":
        return
    bool_1, data_end = delete_product(identifier)
    if not bool_1:
        print(data_end,"\n")
        if isinstance(bool_1,bool):
            log_errors.error(data_end)
        return
    else:
        for row, data_json in load_products().items():
            if row == identifier:
                name = data_json["name"]
                log_mass.info(f" کالا با نام %s حذف شد. ", name)
        save_products(data_end)
        print("کالا در انبار با این شناسه حذف شد.", "\n")
        return
def store_option_4():
    print("برای بازگشت 0 را وارد کنید.")
    identifier = input("شناسه کالا: ").strip()
    if identifier == "0":
        print("\n")
        return
    bool_1 , identifier_end = check_identifier(identifier)
    if not bool_1:
        print(identifier_end,"\n")
        return
    quantity = input("تعداد الان کالا: ").strip()
    for a,row in load_products().items():
        if identifier == str(a):
            if str(row["stock"]) == quantity:
                stock = input("تعداد جدید کالا: ").strip()
                bool_4 ,stock_end = check_stock(stock)
                if not bool_4:
                    print(stock_end,"\n")
                    return
                bool_3, data_stock = json_stock(str(identifier_end),row['name'],stock_end)
                if not bool_3:
                    print(data_stock,"\n")
                    if isinstance(bool_3,bool):
                        log_errors.error(data_stock)
                    return
                save_products(data_stock)
                log_mass.info(f"کالا با نام %s تعداد آن %s تعقیر کرد. ",row["name"], stock)
                print("موجودی این کالا ذخیره شد.", "\n")
                return
            print("تعداد الان کالا نامعتبر است ذخیره نشد." ,"\n")
            return
    print("شناسه کالا پیدا نشد.","\n")
    return
def store_option_6():
    store_option_2()
    print(" برای بازگشت 0 وارد کنید.")
    name = input("نام کالا: ").strip()
    if name == "0":
        return
    bool_1, new_name = check_name(name)
    if not bool_1:
        print(new_name,"\n")
        return
    data_json = load_products()
    if data_json == {}:
        print("سبد خرید خالی است.","\n")
        return
    for a, data in data_json.items():
        if data["name"] == new_name:
            new_dic = data.pop("address","")
            dis = data.pop("code-discount","")
            d = Product(**data)
            quantity = input("تعداد کالای که می خواهید: ").strip()
            ok, mess = check_quantity(quantity)
            if not ok:
                print('خرید انجام نشد.')
                print(mess,'\n')
                if isinstance(ok,bool):
                    log_errors.error(mess)
                return
            pol = input("پول شما چقدر است: ").strip()
            if pol == "0":
                return
            print("اگر کالا کد تخفیف ندارد یا شما کد تخفیف ندارید Enter کنید.")
            dis_code = input("کد_تخفیف: ").strip()
            ok, mass = check_code(dis_code)
            if not ok and mass != "":
                print(mass, "\n")
                return
            lev_new = 0
            if dis_code != "" and not (dis in ("ندارد", "")):
                try:
                    dat_new = disco_data_2(dis_code)
                    if int(dat_new) == 0:
                        print('کد تخفیفی اعمال نشد.')
                        while True:
                            ok_mess = input('برای ادامه تایید کنید: ').strip()
                            if ok_mess in ("تایید", "بله"):
                                break
                            elif ok_mess in ('خیر','نه'):
                                return
                    if int(dat_new) == 404:
                        print('کد تخفیفی اعمال نشد.')
                        while True:
                            ok_mess = input('برای ادامه تایید کنید: ').strip()
                            if ok_mess in ("تایید", "بله"):
                                break
                            elif ok_mess in ('خیر','نه'):
                                return
                    if int(dat_new) != 404:
                        lev_new += int(dat_new)
                except ShopError as e:
                    print(e, "\n")
                    log_errors.error(e)
                    return
            try:
                ok_int = d.calc_total(pol,quantity,lev_new)
                print(f'تخفیف: {ok_int}')
            except ShopError as e:
                print(e, "\n")
                log_errors.error(e)
                if int(lev_new) != 0:
                    ok_back = disco_back(dis_code)
                    if not ok_back:
                        print('فایل موجود نیست تعداد مصرف کم نشد!','\n')
                        log_errors.critical('فایل تخفیف کد نیست یا حجمش 0 است تعداد مصرف کم نشد!')
                return
            data_csv = d.to_data()
            new_json = data_csv.pop("stock")
            data_csv["id"] = int(a)
            data_csv["number"] = int(quantity)
            data_csv["address"] = new_dic
            data_csv["Discount"] = f"{ok_int}"
            save_store_csv(data_csv,["name","price","id","number","address","Discount"])
            log_mass.info(f" کالا %s خریداری شد. ", data["name"])
            print("فروخته شد.","\n")
            if int(d.stock) == 0:
                data_json.pop(str(a))
                save_products(data_json)
                print("\n")
                return
            else:
                data_json[str(a)]["stock"] = new_json
                data_json[str(a)]["address"] = new_dic
                if int(ok_int) > 0:
                    data_json[str(a)]["code-discount"] = "کد_تخفیف_دارد"
                elif int(ok_int) <= 0:
                    data_json[str(a)]["code-discount"] = 'ندارد'
                save_products(data_json)
                print("\n")
                return
    print("کالا خریدار نشد.")
    print("چون نام کالا پیدا نشد.", "\n")
    return
def store_option_7():
    print("برای بازگشت 0 وارد کنید.")
    name = input("نام کالا: ").strip()
    if name == "0":
        return
    id_user = input('شناسه کالا: ').strip()
    ok_1, mess_1 = check_identifier(id_user)
    if not ok_1:
        print(mess_1, '\n')
        return
    bol_1, name_new = check_name(name)
    if not bol_1:
        print(name_new,"\n")
        return
    stock = 0
    for rod, new in load_products().items():
        if name == new['name']:
            stock += int(new['stock'])
            break
    try:
        fol_name = []
        bot = False
        lis_json = []
        _id_ = 0
        with open("store.csv", "r", newline="", encoding="utf-8-sig") as fe:
            memory = list(csv.DictReader(fe))
            for r in memory:
                if id_user == r['id']:
                    _id_ += 8758478
                if r["name"] == name_new:
                    lis_json.append(r)
                    stock += int(r['number'])
                    bot = True
            if not bot:
                print("نام پیدا نشد.")
                return
            if _id_ == 0:
                print('ایدی کالا نامعتبر است عملیات لغو انجام نشد.')
                return
        can = Cancel(int(stock), name)
        try:
            ok = can.purchase(lis_json, load_products())
            if not ok:
                print('خطا مقدار تعداد کالا تعقیر نکرد.')
                log_errors.exception('خطا مقدار stock تعقیر نکرد!')
                return
        except ShopError as e:
            print(e, '\n')
            log_errors.error(e)
            return
        with open("store.csv", "w", newline="", encoding="utf-8-sig") as new_file:
            wri = csv.DictWriter(new_file,fieldnames=["name","price","id","number","address","Discount"])
            wri.writeheader()
            for row in memory:
                if row.get("Discount","") == "":
                    row["Discount"] = '0'
                if id_user != row['id']:
                    continue
                if row["name"] != name:
                    wri.writerow(row)
        with open("store.csv", "r", newline="", encoding="utf-8-sig") as file:
            memory_2 = list(csv.DictReader(file))
            for new in memory_2:
                if new["name"] == name:
                    fol_name.append(new["name"])
            if fol_name:
                print("حذف نشد.")
                return
        print(f" ردیف با نام {name_new} از سبد خرید حذف شد. ", '\n')
        log_mass.info(f"در خریدها ردیف با نام %s حذف شد.", name_new)
        return
    except FileNotFoundError:
        print("سبد خریدها خالی است.")
        return
    except KeyError as e:
        print(f"  نام:{e} پیدا نشد. ")
        return

def store_option_8():
    confirm = input("برای پاک کردن انبار تایید کنید.").strip()
    if confirm == "تایید":
        save_products({})
        log_mass.info("انبار پاک شد.")
        print("انبار پاک شد.")
    else:
        print("پاک نشد.", "\n")
def store_option_9():
    lis = []
    file_9 = not os.path.exists("store.csv") or os.path.getsize("store.csv") == 0
    if file_9:
        print("{}", "\n")
        return
    with open("store.csv", "r", newline="" ,encoding="utf-8-sig") as fold:
        data_csv = csv.DictReader(fold)
        for a in data_csv:
            lis.append(a)
            print(a, "\n")
        if not lis:
            print("{}","\n")

def store_option_10(data_json):
    print("برای خروج 0 را وارد کنید.")
    name_csv = input("نام کالا: ").strip()
    if name_csv == "0":
        return
    bool_2, new_name_csv = check_name(name_csv)
    if not bool_2:
        print(new_name_csv,"\n")
        return
    if not data_json:
        data_json = load_products()
    bool_3, json_pc_2 = find_product(new_name_csv)
    for key,json_pc_1 in data_json.items():
        if json_pc_1.get("name") == new_name_csv:
            print(f" سبد خرید: {json_pc_1} ","\n")
            return
    if not bool_3:
        print(json_pc_2,"\n")
    else:
        print(f" لیست خریداری شده: {json_pc_2}", "\n")
async def store_option_11():
    store_option_2()
    if not load_products():
        print("سبد خرید خالی است.")
        return
    print("برای خروج 0 وارد کنید.")
    name = input("نام کالا: ").strip()
    if name == "0":
        return
    ok_2, name_new = check_name(name)
    if not ok_2:
        print(name_new,"\n")
        return
    data = load_products()
    for row, json_data in data.items():
        if name_new == json_data["name"]:
            d = Data(json_data.get("address"))
            try:
                ok, masse = await d.review()
                if not ok:
                    print(masse,"\n")
                    return
                bool_1, masse_2 = await d.photo(f"new_{row}.{masse}",name_new,json_data["price"],json_data["stock"])
                if not bool_1:
                    print(masse_2,"\n")
                    return
            except SiteError as e:
                print(e,"\n")
                log_errors.error(e)
                return
            folder_min = Path("website")
            folder_min.mkdir(exist_ok=True)
            page = folder_min / Path("card.html")
            page.write_text(masse_2,encoding="utf-8")
            webbrowser.open(page.resolve().as_uri())
            print("...")
            return
    print("نام پیدا نشد.\n")
    return

async def store_option_12():
    print("برای خروج 0 وارد کنید.")
    data = input("آدرس سایت: ").strip()
    if data == "0":
        return
    d = Data(data)
    try:
        ok, massage = await d.review()
        if not ok:
            print(massage,"\n")
            return
        folder_new = Path("website")
        folder_new.mkdir(exist_ok=True)
        res, path = await min_suffix(massage, data)
        if not res:
            print(path, "\n")
            return
        address_end = ''
        ok_1 = False
        if isinstance(res, list) and res:
            src_ok = input('اگر از این ادرس وارد شده عکس می خواهیید تایید کنید:').strip()
            if src_ok == 'تایید' or src_ok == 'بله':
                for row, (src, alt) in enumerate(zip(res,path), start=1):
                    print('برای خروج و لغو انتخاب ادرس 0 را وارد کنید.', 'گزینه بعد Enter \t')
                    if alt != '':
                        print(f' این ادرس عکس شماره {row} و {alt} است. ', '\n')
                    add = input(f'ادرس عکس {src}اگر این ادرس عکس می خواهید {row} را وارد کنید: ').strip()
                    if add == '0':
                        ok_1 = True
                        break
                    elif add == str(row):
                        address_end += str(src)
                        break
                    else:
                        continue
    except SiteError as e:
        print(e,"\n")
        log_errors.error(e)
        return
    if address_end == '' and not ok_1 and not isinstance(path,list):
        webbrowser.open(path.resolve().as_uri())
        print(f"صفحه {massage} باز شد.","\n")
        return
    if ok_1 or isinstance(path,list):
        print("عکسی انتخاب نشد.")
        webbrowser.open(data)
        print(f"صفحه {massage} باز شد.", "\n")
        return
    if address_end != '':
        de = Data(address_end)
        try:
            ok, mess = await d.review()
            if not ok:
                print(mess,'\n')
                return
            ok_2, path = await de.photo_single(f"img_src.{mess}")
            if ok_2:
                webbrowser.open(path.resolve().as_uri())
                print(f"صفحه {mess} باز شد.","\n")
                return
            else:
                print('خطا صفحه باز نشد.')
                return
        except SiteError as e:
            print(e,'\n')
            log_errors.error(e)
            return
        
def store_option_13():
    print("گزینه 4 خطا های که رخ داده را نمایش می دهد. و گزینه 3 کالا های ثبت شده مثل خرید فروش تعقیر و کالا های انبار خرید و فروش شده. ","\n")
    print("برای خروج 0 وارد کنید.")
    new = input(" 1: فقط_گزارش خریدها 2:گزارش سبد_کامل 3:گزارش ثبت ها 4:گزارش خطاها = ").strip()
    if new == "0":
        return
    elif new == "1":
        file = not os.path.exists("store.csv") or os.path.getsize("store.csv") == 0
        if file:
            print(" برای گزارش کالای خریداری نشده است.", "\n")
            return
        dit = []
        with open("store.csv","r",newline="",encoding="utf-8-sig") as fil:
            data_new = csv.DictReader(fil)
            for row in data_new:
                name = row.get("name","")
                dit.append(name)
        if not dit:
            print(" برای گزارش کالای خریداری نشده است.", "\n")
            return
        folder = Path("basket")
        folder.mkdir(exist_ok=True)
        path_1 = folder / Path(f"data_try_1.xlsx")
        ok, massage = export_excel(path_1)
        if not ok:
            print(massage)
            if isinstance(ok,bool):
                log_errors.error(massage)
            return
        print(path_1, "مسیر", "\n")
        webbrowser.open(path_1.resolve().as_uri())
    elif new == "2":
        folder_2 = Path("basket")
        folder_2.mkdir(exist_ok=True)
        path_2 = folder_2 / Path("data_try_2.xlsx")
        ok_1, massage_2 = export_perfect(path_2,"store.csv")
        if not ok_1:
            print(massage_2,"\n")
            if isinstance(ok_1,bool):
                log_errors.error(massage_2)
            return
        print(path_2, "مسیر", "\n")
        webbrowser.open(path_2.resolve().as_uri())
        print(massage_2, "\n")
    elif new == "3":
        folder_2 = Path("basket")
        folder_2.mkdir(exist_ok=True)
        path_new = folder_2 / Path("data_try_3.xlsx")
        ok, mass = export_perfect(path_new, address_file_mass)
        if not ok:
            if mass == str(address_file_mass):
                print("برای گزارش اطلاعات هنوز اطلاعاتی ثبت نشده است.","\n")
            else:
                print(mass, "\n")
            if isinstance(ok,bool):
                log_errors.error(mass)
            return
        print(path_new, "مسیر", "\n")
        webbrowser.open(path_new.resolve().as_uri())
        print(mass, "\n")
    elif new == "4":
        folder_2 = Path("basket")
        folder_2.mkdir(exist_ok=True)
        path_3 = folder_2 / Path("data_try_4.xlsx")
        ok, mass = export_perfect(path_3, address_file_error)
        if not ok:
            if mass == str(address_file_error):
                print("برای گزارش خطا هنوز خطای ثبت نشده است.","\n")
            else:
                print(mass, "\n")
            if isinstance(ok,bool):
                log_errors.error(mass)
            return
        print(path_3, "مسیر", "\n")
        webbrowser.open(path_3.resolve().as_uri())
        print(mass, "\n")