# bot.py
import logging
import asyncio
from aiogram import Bot, Dispatcher, BaseMiddleware
from aiogram.types import Message, CallbackQuery

import config
import database as db
import backend1
import backend2

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# --- MIDDLEWARE ДЛЯ ВЫКЛЮЧАТЕЛЯ БОТА ---
class BotStatusMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        # Теперь событие гарантированно является Message или CallbackQuery
        user_id = event.from_user.id

        # Если юзер - админ, он проходит сквозь любые выключения
        if user_id in config.ADMIN_IDS:
            return await handler(event, data)

        # Проверяем статус бота в базе
        status = db.get_bot_status()
        if status == "OFF":
            if isinstance(event, Message):
                await event.answer(
                    "⚠️ <b>Внимание!</b>\n\n"
                    "Бот учебного центра «Майнд-Про» временно находится на техническом обслуживании.\n"
                    "Пожалуйста, зайдите немного позже или свяжитесь с нашим менеджером напрямую.",
                    parse_mode="HTML"
                )
            elif isinstance(event, CallbackQuery):
                await event.answer("⚠️ Бот временно отключен на тех. работы.", show_alert=True)
            return  # Прерываем обработку для обычных пользователей

        return await handler(event, data)


bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()

# Подключаем middleware раздельно (теперь это работает безопасно и без зависаний)
dp.message.outer_middleware(BotStatusMiddleware())
dp.callback_query.outer_middleware(BotStatusMiddleware())

# Подключаем роутеры
dp.include_router(backend1.router)
dp.include_router(backend2.router)


async def main():
    logger.info("Миграция и создание базы данных...")
    db.init_db()
    db.seed_db()

    logger.info("Запуск Telegram-бота...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")