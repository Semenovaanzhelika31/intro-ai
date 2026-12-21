import os
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from dotenv import load_dotenv
from model import get_ai_response

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я подключен к локальной нейросети. Задай мне любой вопрос.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    if user_id not in user_histories:
        user_histories[user_id] = []

    await update.message.reply_text("Думаю...")
    reply = await asyncio.to_thread(get_ai_response, user_text, user_histories[user_id])
    await update.message.reply_text(reply)

if __name__ == '__main__':
    if not TOKEN or TOKEN == "your_token_here":
        print("Ошибка: Вставьте токен в файл .env")
    else:
        print("Бот запущен...")
        app = (ApplicationBuilder()
               .token(TOKEN)
               .connect_timeout(30)
               .read_timeout(30)
               .build())

        app.add_handler(CommandHandler("start", start))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

        app.run_polling()
