import asyncio
import os
import re

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

feedback_router = Router(name="feedback")
main_router = Router(name="main")

FEEDBACK_RE = re.compile(r"(?is)^\s*отзыв:\s*(.*)$")
THANKS_RE = re.compile(r"(?i)^\s*спасибо\s*[!.?]*\s*$")


@feedback_router.message(F.text.regexp(FEEDBACK_RE))
async def handle_feedback(message: Message) -> None:
    match = FEEDBACK_RE.match(message.text)
    feedback_text = match.group(1).strip() if match else ""

    if not feedback_text:
        await message.answer("Пожалуйста, напишите текст отзыва после «отзыв:».")
        return

    await message.answer(f"Спасибо! Ваш отзыв принят:\n\n«{feedback_text}»")


@feedback_router.message(F.text.regexp(THANKS_RE))
async def handle_thanks(message: Message) -> None:
    await message.answer("Всегда рад помочь! Если появятся вопросы — пишите.")


@main_router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Доступные команды и возможности:\n"
        "/help — справка\n"
        "отзыв: <текст> — отправить отзыв\n"
        "спасибо — быстрая реакция\n"
        "Любое другое сообщение — общий обработчик"
    )


@main_router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer("Привет! Напишите /help, чтобы посмотреть возможности бота.")


@main_router.message(F.text)
async def fallback_text_handler(message: Message) -> None:
    await message.answer(f"Принято обычное сообщение: {message.text}")


async def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

    bot = Bot(token=token)
    dp = Dispatcher()


    dp.include_router(feedback_router)
    dp.include_router(main_router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())