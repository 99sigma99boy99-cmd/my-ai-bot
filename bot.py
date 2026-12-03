
import os
import asyncio
from openai import OpenAI
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

bot = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

history = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я твой ИИ-помощник. Давай общаться! 🤖"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    question = update.message.text

    if user_id not in history:
        history[user_id] = []

    history[user_id].append({
        "role": "user",
        "content": question
    })

    history[user_id] = history[user_id][-20:]

    try:
        response = await asyncio.to_thread(
            bot.responses.create,
            model="gpt-4o-mini",
            instructions="Ты дружелюбный ИИ-помощник. Отвечай на русском языке.",
            input=history[user_id]
        )

        answer = response.output_text

        history[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await update.message.reply_text(answer)

    except Exception:
        await update.message.reply_text(
            "Произошла ошибка. Попробуй ещё раз."
        )

app = Application.builder().token(
    os.environ["BOT_TOKEN"]
).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

app.run_polling()
