import asyncio 
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

router = Router()

LINUX_COMANDS = {
    "ls": 'Показать содержимое папки(ls -ls - co скрытими файлами и подробности)',
    "cd": 'Копировать файл (cp -r - папку)',
    "mv": 'Переместить или переименовать файл',
    "rm": 'Удалить файл (rm -r - папку). Осторожно: без корзины! ',
    "cat": 'Вывести содержимое файл',
    "grep": 'Искать текст в файлах(grep -r "text")',
    "find": 'Найти файлы (find . -name "*.py")',
    "chmod": "Изменить права доступа (chmod +x script.sh)",
    "sudo": "Выполнить команду от имени администратора",
    "apt": "Менеджер пакетов (sudo apt update && sudo apt install имя)",
    "ps": "Показать процессы (ps aux)",
    "kill": "Завершить процесс по PID",
    "top": "Монитор процессов и нагрузки",
    "df": "Свободное место на дисках (df -h)",
    "curl": "Отправить HTTP-запрос из терминала",

}

class Search(StatesGroup):
    waiting_query = State()

def menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='Команды Linux',callback_data='linux')],
            [InlineKeyboardButton('О боте', callback_data='about')],
        ]
    )


def linux_kb()-> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='🔍 Найти команду', callback_data='search')],
            [InlineKeyboardButton(text='⬅️ Назад', callback_data='back')]
        ]
    )

def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад", callback_data="back")]]
    )
MENU_TEXT = "Выберите раздел:"



@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Я помогу с полезными командами Linux.",
    )
    await message.answer(MENU_TEXT, reply_markup=menu_kb())



@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    current = await state.get_state()
    if current is None:
        await message.answer("Нечего отменять.", reply_markup=menu_kb())
        return
    await state.clear()
    await message.answer("Поиск отменён.", reply_markup=menu_kb())



@router.callback_query(F.data == "linux")
async def show_linux(callback: CallbackQuery):
    text = "🐧 Команды Linux:\n\n" + "\n".join(
        f"• {name} — {desc}" for name, desc in LINUX_COMMANDS.items()
    )
    await callback.message.edit_text(text, reply_markup=linux_kb())
    await callback.answer()


@router.callback_query(F.data == "about")
async def show_about(callback: CallbackQuery):
    await callback.message.edit_text(
        "ℹ️ О боте\n\n"
        "Этот бот — справочник по командам Linux.\n"
        "Можно посмотреть список или найти команду по названию.\n"
        "Отмена поиска: /cancel",
        reply_markup=back_kb(),
    )
    await callback.answer()


@router.callback_query(F.data == "back")
async def go_back(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(MENU_TEXT, reply_markup=menu_kb())
    await callback.answer()



@router.callback_query(F.data == "search")
async def start_search(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Search.waiting_query)
    await callback.message.answer(
        "Введите название команды или слово из описания.\nОтмена: /cancel"
    )
    await callback.answer()


@router.message(Search.waiting_query, F.text)
async def process_search(message: Message, state: FSMContext):
    query = message.text.strip().lower()
    found = {
        name: desc
        for name, desc in LINUX_COMMANDS.items()
        if query in name or query in desc.lower()
    }
    await state.clear()
    if not found:
        await message.answer(
            f"По запросу «{message.text}» ничего не найдено.", reply_markup=menu_kb()
        )
        return
    text = "Найдено:\n\n" + "\n".join(f"• {n} — {d}" for n, d in found.items())
    await message.answer(text, reply_markup=menu_kb())


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())