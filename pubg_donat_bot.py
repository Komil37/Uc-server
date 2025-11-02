import asyncio
import logging
import os
import aiosqlite
from aiogram import Bot, Dispatcher, F, Router, types
from aiogram.types import Message, CallbackQuery, LabeledPrice
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from dotenv import load_dotenv

# --- Load .env ---
load_dotenv()

# --- Config ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS_ENV = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [int(x) for x in ADMIN_IDS_ENV.split(",") if x.strip().isdigit()]

if not BOT_TOKEN:
    raise SystemExit("❌ Missing BOT_TOKEN environment variable.")

DB_PATH = os.getenv("DB_PATH", "orders.db")
PROVIDER_TOKEN = os.getenv("PROVIDER_TOKEN")
CURRENCY = os.getenv("CURRENCY", "USD")

logging.basicConfig(level=logging.INFO)

# --- Aiogram 3 setup ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

# --- FSM State ---
class OrderStates(StatesGroup):
    waiting_for_pubg_id = State()

# --- Database ---
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                option TEXT,
                amount INTEGER,
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                note TEXT
            )
        """)
        await db.commit()

async def add_order(user_id, username, option, amount, status="pending", note=None):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO orders (user_id, username, option, amount, status, note) VALUES (?,?,?,?,?,?)",
            (user_id, username, option, amount, status, note)
        )
        await db.commit()
        return cur.lastrowid

# --- Handlers ---
@router.message(Command("start"))
async def cmd_start(message: Message):
    text = (
        "Assalomu alaykum! 🎮\n"
        "PUBG donat qilish botiga xush kelibsiz.\n\n"
        "Buyurtma berish uchun quyidagilardan birini tanlang:"
    )
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Donat qilish")],
            [types.KeyboardButton(text="Buyurtmalarim")]
        ],
        resize_keyboard=True
    )
    await message.answer(text, reply_markup=keyboard)

# --- Show UC options ---
@router.message(F.text == "Donat qilish")
async def show_options(message: Message):
    text = (
        "💵 <b>UC paketlari narxlari:</b>\n\n"
        "💵 60 UC - 13,000 so‘m\n"
        "💵 120 UC - 25,000 so‘m\n"
        "💵 180 UC - 37,000 so‘m\n"
        "💵 325 UC - 55,000 so‘m (RP kupon bo‘lsa) 🔥\n"
        "💵 385 UC - 67,000 so‘m (RP kuponsiz) 🔥\n"
        "💵 660 UC - 105,000 so‘m\n"
        "💵 720 UC - 121,000 so‘m\n"
        "💵 985 UC - 160,000 so‘m (RP Elite+) ⚡️\n"
        "💵 1320 UC - 210,000 so‘m\n"
        "💵 1800 UC - 260,000 so‘m\n"
        "💵 2460 UC - 375,000 so‘m\n"
        "💵 3850 UC - 515,000 so‘m 💫\n"
        "💵 4175 UC - 580,000 so‘m\n"
        "💵 5650 UC - 810,000 so‘m\n"
        "💵 8100 UC - 1,030,000 so‘m\n"
        "💵 9900 UC - 1,280,000 so‘m\n"
        "💵 11950 UC - 1,600,000 so‘m\n"
        "💵 16200 UC - 2,060,000 so‘m\n"
        "💵 40500 UC - 5,100,000 so‘m\n\n"
        "Quyidagi tugmalardan birini tanlang 👇"
    )
    kb = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(text="💸 60 UC", callback_data="opt_60_13000"),
                types.InlineKeyboardButton(text="💸 120 UC", callback_data="opt_120_25000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 325 UC", callback_data="opt_325_55000"),
                types.InlineKeyboardButton(text="💸 385 UC", callback_data="opt_385_67000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 660 UC", callback_data="opt_660_105000"),
                types.InlineKeyboardButton(text="💸 720 UC", callback_data="opt_720_121000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 985 UC", callback_data="opt_985_160000"),
                types.InlineKeyboardButton(text="💸 1320 UC", callback_data="opt_1320_210000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 1800 UC", callback_data="opt_1800_260000"),
                types.InlineKeyboardButton(text="💸 2460 UC", callback_data="opt_2460_375000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 3850 UC", callback_data="opt_3850_515000"),
                types.InlineKeyboardButton(text="💸 4175 UC", callback_data="opt_4175_580000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 5650 UC", callback_data="opt_5650_810000"),
                types.InlineKeyboardButton(text="💸 8100 UC", callback_data="opt_8100_1030000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 9900 UC", callback_data="opt_9900_1280000"),
                types.InlineKeyboardButton(text="💸 11950 UC", callback_data="opt_11950_1600000"),
            ],
            [
                types.InlineKeyboardButton(text="💸 16200 UC", callback_data="opt_16200_2060000"),
                types.InlineKeyboardButton(text="💸 40500 UC", callback_data="opt_40500_5100000"),
            ],
            [
                types.InlineKeyboardButton(text="💳 Qo‘lda/karta orqali to‘lash", callback_data="manual_pay")
            ]
        ]
    )
    await message.answer(text, reply_markup=kb, parse_mode="HTML")
@router.message(Command("all_orders"))
async def all_orders(message: Message):
    # Faqat adminlar ishlata oladi
    if message.from_user.id not in ADMIN_IDS:
        await message.reply("Siz admin emassiz.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, username, option, amount, status, note, created_at FROM orders ORDER BY id DESC"
        )
        rows = await cur.fetchall()

    if not rows:
        await message.reply("Hozircha buyurtmalar yo‘q.")
        return

    text = "📋 Hamma buyurtmalar:\n\n"
    for r in rows:
        text += (
            f"#{r[0]} — @{r[1] or 'Noma\'lum'} — {r[3]} so‘m — {r[4]} — "
            f"{r[2]} UC — PUBG ID: {r[5] or 'kiritilmagan'} — {r[6]}\n"
        )

    # Agar ro‘yxat juda uzun bo‘lsa, qismlarga bo‘lish yoki fayl orqali yuborish mumkin
    await message.reply(text)

# --- Callback: UC tanlandi ---
@router.callback_query(F.data.startswith("opt_"))
async def process_option(call: CallbackQuery, state: FSMContext):
    await call.answer()
    parts = call.data.split("_")
    uc = parts[1]
    amount = int(parts[2])
    await state.update_data(selected_uc=uc, amount=amount)
    await call.message.answer(f"Siz {uc} UC paketini tanladingiz ✅\n\nIltimos, PUBG ID'ingizni kiriting:")
    await state.set_state(OrderStates.waiting_for_pubg_id)

# --- PUBG ID qabul qilish ---
@router.message(OrderStates.waiting_for_pubg_id)
async def process_pubg_id(message: Message, state: FSMContext):
    pubg_id = message.text.strip()
    data = await state.get_data()
    uc = data['selected_uc']
    amount = data['amount']

    order_id = await add_order(
        user_id=message.from_user.id,
        username=message.from_user.username or "",
        option=f"{uc} UC",
        amount=amount,
        status="pending",
        note=f"PUBG ID: {pubg_id}"
    )

    await message.answer(
        f"Buyurtma qabul qilindi (id: {order_id}) ✅\nPUBG ID: {pubg_id}\n\n"
        "Iltimos, quyidagi ma'lumotlar bo‘yicha to‘lovni amalga oshiring:\n"
        "- Bank karta: 9860180109192252\n"
        "- Muxbir: KOMIL BORIYEV\n\n"
        f"To‘lovni amalga oshirganingizdan so‘ng, to‘lov kvitansiyasini (chek) yuboring yoki /paid {order_id} yuboring."
    )

    for admin in ADMIN_IDS:
        try:
            await bot.send_message(
                admin,
                f"Yangi buyurtma #{order_id} by @{message.from_user.username}\n"
                f"Paket: {uc} UC\nSumma: {amount}\nPUBG ID: {pubg_id}"
            )
        except Exception:
            pass

    await state.clear()

# --- /paid handler ---
@router.message(Command("paid"))
async def cmd_paid(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or not args[1].isdigit():
        await message.reply("Foydalanish: /paid <buyurtma_id>")
        return
    order_id = int(args[1])
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT status FROM orders WHERE id=?", (order_id,))
        row = await cur.fetchone()
        if not row:
            await message.reply("Buyurtma topilmadi.")
            return
        if row[0] != "pending":
            await message.reply(f"Buyurtma holati: {row[0]}. Agar muammo bo‘lsa, admin bilan bog‘laning.")
            return
        await db.execute("UPDATE orders SET status=? WHERE id=?", ("paid_waiting", order_id))
        await db.commit()
    await message.reply("To‘lov qabul qilindi. Admin tasdiqlaydi — biroz kuting.")
    for admin in ADMIN_IDS:
        try:
            await bot.send_message(admin, f"Buyurtma #{order_id} uchun to‘lov bildirildi. Tekshirib /fulfill {order_id} yuboring.")
        except Exception:
            pass

# --- Rasm orqali to‘lov ---
@router.message(F.photo)
async def handle_payment_photo(message: Message):
    user = message.from_user
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT id FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 1", (user.id,))
        row = await cur.fetchone()
    if not row:
        await message.reply("Sizda buyurtma topilmadi. Avval 'Donat qilish' orqali buyurtma bering.")
        return

    order_id = row[0]
    await message.reply("Rasm qabul qilindi. To‘lov tekshirilmoqda 🔍")

    for admin in ADMIN_IDS:
        try:
            await bot.send_photo(
                admin,
                photo=message.photo[-1].file_id,
                caption=f"📸 @{user.username or user.id} to‘lov chekini yubordi.\nBuyurtma ID: #{order_id}"
            )
        except Exception:
            pass

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET status=? WHERE id=?", ("paid_waiting", order_id))
        await db.commit()

# --- /fulfill handler ---
@router.message(Command("fulfill"))
async def cmd_fulfill(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.reply("Siz admin emassiz.")
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or not args[1].isdigit():
        await message.reply("Foydalanish: /fulfill <order_id>")
        return
    order_id = int(args[1])
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT user_id, option, status FROM orders WHERE id=?", (order_id,))
        row = await cur.fetchone()
        if not row:
            await message.reply("Buyurtma topilmadi.")
            return
        if row[2] == "done":
            await message.reply("Buyurtma allaqachon bajarilgan.")
            return
        await db.execute("UPDATE orders SET status=? WHERE id=?", ("done", order_id))
        await db.commit()
    await message.reply(f"Buyurtma #{order_id} bajarildi.")
    try:
        await bot.send_message(row[0], f"Sizning buyurtmangiz #{order_id} bajarildi — rahmat!")
    except Exception:
        pass

# --- Buyurtmalarim handler ---
@router.message(F.text == "Buyurtmalarim")
async def my_orders(message: Message):
    user_id = message.from_user.id
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, option, amount, status, created_at, note FROM orders WHERE user_id=? ORDER BY id DESC",
            (user_id,)
        )
        rows = await cur.fetchall()
    if not rows:
        await message.reply("Sizda buyurtma yo‘q.")
        return
    text = "📋 Sizning buyurtmalaringiz:\n\n"
    for r in rows:
        text += f"#{r[0]} — {r[1]} — {r[2]} — {r[3]} — {r[4]}\nPUBG ID: {r[5]}\n\n"
    await message.reply(text)

# --- Fallback ---
@router.message()
async def fallback(message: Message):
    await message.reply("Noma’lum buyruq. /start bilan boshlang yoki 'Donat qilish' tugmasini bosing.")

# --- Main ---
async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
