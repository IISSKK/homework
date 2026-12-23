import asyncio 
import os 

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

from handlers import router

load_dotenv

async def main():
    token = os.getenv('BOT_TOKEN')
    if not token:
        raise RuntimeError("BOT_TOKEN не найден. Проверьте файл .env.")
    bot = Bot(token=token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(router)

    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())