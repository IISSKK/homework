import asyncio
import os

import aiosqlite
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
DB_NAME = "purchases.db"

router = Router()


class AddPurchase(StatesGroup):
    name = State()
    quantity = State()


# ---------- База данных ----------
async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL
            )
            """
        )
        await db.commit()


async def add_purchase(user_id: int, name: str, quantity: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO purchases (user_id, name, quantity) VALUES (?, ?, ?)",
            (user_id, name, quantity),
        )
        await db.commit()


async def get_purchases(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT id, name, quantity FROM purchases WHERE user_id = ? ORDER BY id",
            (user_id,),
        )
        return await cursor.fetchall()


async def delete_purchase(purchase_id: int, user_id: int) -> bool:
    # user_id в условии: чужую покупку удалить нельзя
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "DELETE FROM purchases WHERE id = ? AND user_id = ?",
            (purchase_id, user_id),
        )
        await db.commit()
        return cursor.rowcount > 0


# ---------- Команды ----------
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! Я помогу записывать покупки 🛒\n\n"
        "/add — добавить покупку\n"
        "/list — показать список\n"
        "/cancel — отменить добавление"
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        await message.answer("Нечего отменять.")
        return
    await state.clear()
    await message.answer("Добавление отменено.")


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    await state.set_state(AddPurchase.name)
    await message.answer("Введите название товара.\nОтмена: /cancel")


@router.message(AddPurchase.name, F.text, ~F.text.startswith("/"))
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(AddPurchase.quantity)
    await message.answer("Введите количество (целое число).\nОтмена: /cancel")


@router.message(AddPurchase.quantity, F.text, ~F.text.startswith("/"))
async def process_quantity(message: Message, state: FSMContext):
    text = message.text.strip()
    if not text.isdigit() or int(text) <= 0:
        await message.answer("Нужно целое число больше 0. Попробуйте ещё раз.")
        return
    data = await state.get_data()
    await add_purchase(message.from_user.id, data["name"], int(text))
    await state.clear()
    await message.answer(f"✅ Добавлено: {data['name']} — {text} шт.")


@router.message(Command("list"))
async def cmd_list(message: Message, state: FSMContext):
    await state.clear()
    purchases = await get_purchases(message.from_user.id)
    if not purchases:
        await message.answer("Список пуст. Добавьте покупку: /add")
        return
    for purchase_id, name, quantity in purchases:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Удалить", callback_data=f"del:{purchase_id}")]
            ]
        )
        await message.answer(f"🛒 {name} — {quantity} шт.", reply_markup=kb)


@router.callback_query(F.data.startswith("del:"))
async def on_delete(callback: CallbackQuery):
    purchase_id = int(callback.data.split(":")[1])
    deleted = await delete_purchase(purchase_id, callback.from_user.id)
    if deleted:
        await callback.message.edit_text("🗑 Удалено")
        await callback.answer("Покупка удалена")
    else:
        await callback.message.edit_text("Покупка уже удалена")
        await callback.answer()


async def main():
    await init_db()
    bot = Bot(token=TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())