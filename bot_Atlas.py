# bot_Atlas.py--------
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, Message, CallbackQuery, FSInputFile
from models import Data
from storage import SiteError, min_suffix
from dotenv import load_dotenv
from aiogram.utils.keyboard import InlineKeyboardBuilder
from pathlib import Path
import asyncio, logging, aiogram, os

load_dotenv()
TOKEN = str(os.getenv('BOT_TOKEN'))
router = Router()

class SiteImageState(StatesGroup):
    web = State()
    request = State()

@router.message(CommandStart())
async def start(message: Message):
    name = message.from_user.full_name if message.from_user else 'دوست من'
    await message.answer(f"سلام {name}! 👋\nبرای راهنما /help را بزن.")


@router.message(Command('help'))
async def help_command(message: Message):
    await message.answer("دستورها: \n/site نمایش سایت \n/start شروع\n/help راهنما\n/id شناسه تلگرام تو \n/Opinion نظرت درمورد من")

@router.message(Command('Opinion'))
async def _kb_(message:Message):
    kb = InlineKeyboardBuilder()
    kb.button(text='خوب',callback_data='ok')
    kb.button(text='بد',callback_data='not')
    await message.answer('عملکرد من چتور است؟',reply_markup=kb.as_markup())

@router.callback_query(F.data == 'ok')
async def ok_(call:CallbackQuery):
    await call.answer('ممنون')
    return

@router.callback_query(F.data == 'not')
async def not_(call:CallbackQuery):
    await call.answer('خودم را بهبود می دهم.')
    return

@router.message(Command('id'))
async def user_id(message: Message):
    uid = message.from_user.id if message.from_user else 'نامشخص'
    await message.answer(f"آیدی من: {uid}\nآیدی چت: {message.chat.id}")

@router.message(Command('site'))
async def data_site(message: Message, state:FSMContext):
    await state.set_state(SiteImageState.web)
    await message.answer('برای لغو 0 را وارد کنید ادرس سایت: ')

@router.message(SiteImageState.web, F.text)
async def _site_(message:Message, state:FSMContext):
    address = message.text.strip()
    if address == '0':
        await state.clear()
        await message.answer('عملیات لغو شد.')
        return
    if not address.startswith(('http://','https://')):
        await message.answer('ادرس سایت نامعتبر است.')
        return
    d = Data(address)
    lis_data = []
    try:
        ok, mess = await d.review()
        if not ok:
            print(mess, '\n')
            await message.answer(f'{mess} \n')
            return
        if mess == 'html':
            src_data, alt_data= await min_suffix(mess,address)
            if not src_data:
                await state.clear()
                await message.answer(f'{alt_data} \n')
                print(alt_data)
                return
            await message.answer('در حال پردازش اطلاعات')
            print('در حال پردازش اطلاعات')
            cou = 0
            for row, (src, alt) in enumerate(zip(src_data, alt_data), start=1):
                cou += int(row)
                if alt == '':
                    lis_data.append(f'{src}  | {row} نام ان موجود نیست. | شماره ')
                elif alt != '':
                    lis_data.append(f'{src} | {row} | شماره {alt}')
            if lis_data:
                folder = Path('website')
                folder.mkdir(exist_ok=True)
                path = folder / Path('data_str.txt')
                path.write_text("\n\n".join(lis_data), encoding='utf-8')
                data_end = FSInputFile(path)
                await message.answer_document(data_end, caption="فایل ارسال شد هر کدام از عکس ها را خواستید عدد مربوط به ان را ارسال کنید.")
                await state.update_data(data_new=src_data)
                await state.set_state(SiteImageState.request)
                await message.answer('برای خروج و لغو از انتخابات 0 را ارسال کنید.')
                await message.answer(' عدد عکس: ')
                return
            elif not lis_data:
                print(lis_data)
                await state.clear()
                await message.answer('در صفحه سایت عکسی پیدا نشد.')
                return
        ok_2, mess_2 = await d.photo_single(f'bot_{message.chat.id}.{mess}')
        if not ok_2:
            await message.answer(f'{mess_2} \n')
            print(mess_2, '\n')
            return
        if mess not in ("png", "jpg", 'webp', 'gif'):
            await message.answer(f'ادرس برسی شد عکس نیست! {mess}')
            print(mess)
            return
        if os.path.getsize(mess_2) == 0:
            await message.answer('ادرس سایت عکس نیست نامعتبر')
            print(mess)
            return
        data_bit = mess_2.read_bytes()
        photo = BufferedInputFile(data_bit, filename=mess_2.name)
        print(mess_2.name, '\n')
        await message.answer_photo(photo=photo, caption=f' نوع عکس شما: {mess} ')
        await state.clear()
        print(f'عکس نوع {mess} ارسال شد. ')
    except SiteError as e:
        await message.answer(f'{e} \n')
        print(e, '\n')
        return

@router.message(SiteImageState.request, F.text)
async def handle(message: Message, state:FSMContext):
    ans = message.text.strip()
    try:
        _ = int(ans)
    except ValueError:
        await message.answer('لطفا برای انتخاب گزینه فقط عدد ارسال کنید.')
        return
    if int(ans) == 0:
        await message.answer('از انتخاب عکس خارج شدید.')
        await state.clear()
        return
    address_end = ''
    data = await state.get_data()
    for row ,src in enumerate(data['data_new'], start=1):
        if int(ans) == int(row):
            address_end += str(src)
            break
    if address_end != '':
        try:
            d = Data(address_end)
            ok, mess = await d.review()
            if not ok:
                await message.answer(f'{mess} \n')
                print(mess, '\n')
                return
            if mess not in ("png", "jpg", "webp", 'gif'):
                await message.answer('ادرس عکس نیست خطا')
                print(mess)
                return
            await message.answer('در حال بارگیری عکس')
            print('در حال بار گیری')
            ok_2, mess_2 = await d.photo_single(f'bot_{message.chat.id}.{mess}')
            if not ok_2:
                print(mess_2)
                await message.answer(f'{mess_2} \n')
                return
            if os.path.getsize(mess_2) == 0:
                await message.answer(f'خطا عکس بارگیری نشد')
                print(mess_2,'\n', mess)
                return
            bit = mess_2.read_bytes()
            photo = BufferedInputFile(bit,filename= mess_2.name)
            await message.answer_photo(photo=photo, caption=f'نوع عکس شما: {mess}')
            print(f" عکس باز شد نوع {mess} است. ")
        except SiteError as e:
            await message.answer(f'{e} \n')
            print(e , '\n')
            return
    else:
        await message.answer('شماره این عکس موجود نیست.')
        print(ans, '\n')

async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    bot = Bot(TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('پایان ربات')
    except aiogram.exceptions.TelegramNetworkError as e:
        print('اتصال اینترنت مشکل دارد.')
        print(e)