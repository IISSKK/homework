from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from questions import QUESTIONS


def answers_keyboard(index: int) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=option, callback_data=f"answer:{index}:{number}")]
        for number, option in enumerate(QUESTIONS[index]["options"])
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def restart_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔄 Начать заново", callback_data="restart")]]
    )