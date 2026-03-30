import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import *
import requests

TOKEN = "8690724518:AAH9JQzLhbflK5JCyoYJxRbu0_CvmFc5vbE"
ADMIN_ID = 8708582456

API_KEY = "53dd84ebdf3a0e46fb8da4f9780c0e3f068935ff67fbbdecad0137339ce669c8"
DEPOSIT_URL = "https://api.1win.win/v1/client/deposit"
WITHDRAW_URL = "https://api.1win.win/v1/client/withdrawal"

CARD = "🏦 Душанбе Сити (Корти миллӣ)"

CARD_NUMBER = "9762000120076905"

ADMIN_USERNAME = "@oriyonpay_tj"

bot = Bot(token=TOKEN)
dp = Dispatcher()

users = {}

# ===== МЕНЮ =====
def menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📥 Пополнение"), KeyboardButton(text="📤 Вывод")]
        ],
        resize_keyboard=True
    )

def back():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 Назад")]],
        resize_keyboard=True
    )

def cancel():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отменить")]],
        resize_keyboard=True
    )

# ===== START =====
from aiogram.filters import Command
@dp.message(Command("start"))
async def start(msg: Message):
    users[msg.from_user.id] = {}
    await msg.answer("Меню", reply_markup=menu())

# ===== ❗ FIX ВЫВОД (АЛОХИДА) =====
@dp.message(F.text == "📤 Вывод")
async def withdraw_start(msg: Message):
    users[msg.from_user.id] = {"step": "wid_id"}
    await msg.answer("Лутфан 🆔️-и 1win-и худро нависед", reply_markup=back())

# ===== НАЗАД =====
@dp.message(F.text == "🔙 Назад")
@dp.message(F.text == "❌ Отменить")
async def back_menu(msg: Message):
    users[msg.from_user.id] = {}
    await msg.answer("Меню", reply_markup=menu())

# ================= ПОПОЛНЕНИЕ =================
@dp.message(F.text == "📥 Пополнение")
async def depo(msg: Message):
    users[msg.from_user.id] = {"step": "depo_id"}
    await msg.answer("Лутфан 🆔️-и 1win-и худро нависед", reply_markup=back())

@dp.message()
async def handler(msg: Message):
    if msg.text == "/start":
        return

    user_id = msg.from_user.id

    if msg.text == "Ба меню":
        users[user_id] = {}
        await msg.answer("Меню", reply_markup=menu())
        return

    data = users.get(user_id)

    if not data:
        return

    step = data.get("step")

    # ===== ПОПОЛНЕНИЕ =====
    if step == "depo_id":
        data["id"] = msg.text
        data["step"] = "depo_amount"
        await msg.answer("Лутфан маблағро ворид кунед (аз 20 - то 20000 сомонӣ)", reply_markup=cancel())
        return

    if step == "depo_amount":
        try:
            amount = int(msg.text)
        except:
            return await msg.answer("❌ Рақам нависед")

        if amount < 20 or amount > 20000:
            return await msg.answer("❌ Аз 20 то 20000")

        data["amount"] = amount
        data["step"] = "depo_pay"

        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="Пардохт кардам ✅️"), KeyboardButton(text="❌ Отменить")]
            ],
            resize_keyboard=True
        )

        # ❗ FIX КАРТА COPY
        await msg.answer(
            f"Лутфан ба ин корт маблағро пардохт кунед:\n{CARD}\n`{CARD_NUMBER}`",
            parse_mode="Markdown",
            reply_markup=kb
        )
        return

    if step == "depo_pay" and msg.text == "Пардохт кардам ✅️":
        data["step"] = "wait_check"
        await msg.answer("Лутфан чекро фиристед", reply_markup=cancel())
        return

    if step == "wait_check" and msg.photo:
        data["step"] = "wait_admin"

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="Подвердит ✅️", callback_data=f"depo_ok_{user_id}"),
                    InlineKeyboardButton(text="Отменит ❌️", callback_data=f"depo_no_{user_id}")
                ]
            ]
        )

        await bot.send_photo(
            ADMIN_ID,
            msg.photo[-1].file_id,
            caption=f"📥 ПОПОЛНЕНИЕ\n🆔 {data['id']}\n💰 {data['amount']}",
            reply_markup=kb
        )

        await msg.answer("Лутфан 5 дақиқа мунтазир шавед",
                         reply_markup=ReplyKeyboardMarkup(
                             keyboard=[[KeyboardButton(text="Ба меню")]],
                             resize_keyboard=True))
        return

    # ===== ВЫВОД =====
    if step == "wid_id":
        data["id"] = msg.text
        data["step"] = "wid_amount"
        await msg.answer("Лутфан маблағро ворид кунед (аз 80 - то 20000 сомонӣ)", reply_markup=cancel())
        return

    if step == "wid_amount":
        data["amount"] = msg.text
        data["step"] = "wid_card"
        await msg.answer("Лутфан номи бонк ва рақами бо он пайвастро бо (+992) ворид кунед", reply_markup=cancel())
        return

    if step == "wid_card":
        data["card"] = msg.text
        data["step"] = "wid_code"
        await msg.answer(f"Лутфан коди 6 рақамаро фиристед. Агар ягон савол бошад ба \n{ADMIN_USERNAME} нависед")
        return

    if step == "wid_code":
        data["code"] = msg.text

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="Подвердит ✅️", callback_data=f"wid_ok_{user_id}"),
                    InlineKeyboardButton(text="Отменит ❌️", callback_data=f"wid_no_{user_id}")
                ]
            ]
        )

        await bot.send_message(
            ADMIN_ID,
            f"📤 ВЫВОД\n🆔 {data['id']}\n💰 {data['amount']}\n💳 {data['card']}\n🔢 {data['code']}",
            reply_markup=kb
        )

        await msg.answer("⏳ Лутфан 5 дақиқа мунтазир шавед")
        return

# ===== CALLBACKS =====
@dp.callback_query(F.data.startswith("depo_ok_"))
async def depo_ok(call: CallbackQuery):
    user_id = int(call.data.split("_")[2])
    data = users.get(user_id)

    if not data:
        await call.answer("Ошибка")
        return

    r = requests.post(
        DEPOSIT_URL,
        json={
            "userId": int(data["id"]),
            "amount": data["amount"]
        },
        headers={"X-API-KEY": API_KEY}
    )

    print(r.text)

    try:
        res = r.json()
    except:
        res = {}

    if r.ok or res.get("success") is True:
        text = "Маблағи шумо пардохт карда шуд ✅"
    else:
        text = f"❌ Хатогӣ дар пардохт, ба админ {ADMIN_USERNAME} нависед"

    users[user_id] = {}

    await bot.send_message(
        user_id,
        text,
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Ба меню")]],
            resize_keyboard=True
        )
    )

    await call.answer()

@dp.callback_query(F.data.startswith("depo_no_"))
async def depo_no(call: CallbackQuery):
    user_id = int(call.data.split("_")[2])

    users[user_id] = {}

    await bot.send_message(
        user_id,
        "Шумо маблағро пардохт накардед",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Ба меню")]],
            resize_keyboard=True
        )
    )
    await call.answer()

   

@dp.callback_query(F.data.startswith("wid_ok_"))
async def wid_ok(call: CallbackQuery):
    try:
        user_id = int(call.data.split("_")[2])
        data = users.get(user_id)

        if not data:
            await call.answer("Ошибка")
            return

        r = requests.post(
            WITHDRAW_URL,
            json={
                "userId": int(data["id"]),
                "amount": int(data["amount"]),
                "code": str(data["code"])  
            },
            headers={"X-API-KEY": API_KEY},
            timeout=15
        )

        print("WITHDRAW:", r.status_code, r.text)

        try:
            res = r.json()
        except:
            res = {}

        if r.ok or res.get("success") is True:
            text = (
                f"Маблағи шумо қабул шуд ва дар муддати 5-15 дақиқа пардохт карда мешавад.\n"
                f"Агар ягон савол бошад ба админ {ADMIN_USERNAME} нависед"
            )
        else:
            text = f"❌ Хатогӣ дар вывод, ба админ {ADMIN_USERNAME} нависед"

        await bot.send_message(
            chat_id=user_id,
            text=text,
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="Ба меню")]],
                resize_keyboard=True
            )
        )

        users[user_id] = {}

        await call.answer("OK")

    except Exception as e:
        print("wid_ok ERROR:", e)
        await call.answer("Хатогӣ баромад")

@dp.callback_query(F.data.startswith("wid_no_"))
async def wid_no(call: CallbackQuery):
    user_id = int(call.data.split("_")[2])

    users[user_id] = {} 

    await bot.send_message(user_id, "Шумо чизеро нодуруст ворид кардед",
                           reply_markup=ReplyKeyboardMarkup(
                               keyboard=[[KeyboardButton(text="Ба меню")]],
                               resize_keyboard=True))
    await call.answer()

# ===== MENU BUTTON =====
@dp.message(F.text == "Ба меню")
async def menu_back(msg: Message):
    users[msg.from_user.id] = {}
    await msg.answer("Меню", reply_markup=menu())

# ===== RUN =====
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())