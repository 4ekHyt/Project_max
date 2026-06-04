# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Укажите ваш токен от @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "8956152414:AAHXavEu2QWtWhdyfFedI6y5KCe4zVDYVe0")

DATABASE_PATH = "mindpro_bot.db"

# Добавьте сюда ваши Telegram ID (числа), чтобы зайти в админку (/admin)
ADMIN_IDS = [1564132687]

# ID чата для отправки уведомлений о новых заявках
SPECIALIST_CHAT_ID = os.getenv("SPECIALIST_CHAT_ID", "-5207875008")