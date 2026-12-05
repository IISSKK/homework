import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "9004629003:AAGmTNdGSThEaeFAwU6dizRYM4_Rwk_srB4"

bot = Bot(token=TOKEN)
dp = Dispatcher()

COURSES = {
    "python": ("🐍 Python", "Python с нуля: синтаксис, функции, ООП, работа с API. 3 месяца."),
    "web": ("🌐 Web-разработка", "HTML, CSS, JavaScript и основы backend. 4 месяца."),
    "design": ("🎨 UI/UX дизайн", "Figma, прототипирование, основы композиции и цвета. 2 месяца."),
    "data": ("📊 Анализ данных", "Pandas, визуализация, SQL и основы статистики. 3 месяца."),
}


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="🗓 Расписание", callback_data="schedule")],
        [InlineKeyboardButton(text="👨‍🏫 Преподаватели", callback_data="teachers")],
        [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
    ])


def back_to_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")],
    ])


def catalog_menu():
    rows = [
        [InlineKeyboardButton(text=title, callback_data=f"course_{key}")]
        for key, (title, _) in COURSES.items()
    ]
    rows.append([InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_courses():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ К курсам", callback_data="catalog")],
    ])


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Добро пожаловать! Выберите раздел:", reply_markup=main_menu())


@dp.callback_query(F.data == "menu")
async def show_menu(callback: CallbackQuery):
    await callback.message.edit_text("Главное меню. Выберите раздел:", reply_markup=main_menu())
    await callback.answer()


@dp.callback_query(F.data == "catalog")
async def show_catalog(callback: CallbackQuery):
    await callback.message.edit_text("📚 Каталог курсов:", reply_markup=catalog_menu())
    await callback.answer()


@dp.callback_query(F.data.startswith("course_"))
async def show_course(callback: CallbackQuery):
    key = callback.data.replace("course_", "", 1)
    if key not in COURSES:
        await callback.answer("Действие не найдено", show_alert=True)
        return
    title, description = COURSES[key]
    await callback.message.edit_text(f"{title}\n\n{description}", reply_markup=back_to_courses())
    await callback.answer()


@dp.callback_query(F.data == "schedule")
async def show_schedule(callback: CallbackQuery):
    text = (
        "🗓 Расписание\n\n"
        "Пн, Ср — Python, 18:00–20:00\n"
        "Вт, Чт — Web-разработка, 18:00–20:00\n"
        "Пт — UI/UX дизайн, 17:00–19:00\n"
        "Сб — Анализ данных, 11:00–13:00"
    )
    await callback.message.edit_text(text, reply_markup=back_to_menu())
    await callback.answer()


@dp.callback_query(F.data == "teachers")
async def show_teachers(callback: CallbackQuery):
    text = (
        "👨‍🏫 Преподаватели\n\n"
        "Алексей Иванов — Python, Data Science\n"
        "Мария Петрова — Web-разработка\n"
        "Тимур Алиев — UI/UX дизайн"
    )
    await callback.message.edit_text(text, reply_markup=back_to_menu())
    await callback.answer()


@dp.callback_query(F.data == "contacts")
async def show_contacts(callback: CallbackQuery):
    await callback.answer("Напишите нам: @memor_w, тел. +996 700 000 000", show_alert=True)


@dp.callback_query()
async def unknown_callback(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("Действие не найдено", reply_markup=back_to_menu())


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())