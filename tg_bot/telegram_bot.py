import os
import io
import httpx
import base64
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters
from config import settings

# =====================================
# НАСТРОЙКИ
# =====================================
TOKEN = settings.TG_TOKEN
API_URL = settings.API_URL

# =====================================
# HANDLERS
# =====================================

async def start(update: Update, context):
    # Удаляем предыдущее сообщение бота
    if 'last_bot_msg_id' in context.user_data:
        try:
            await context.bot.delete_message(
                chat_id=update.message.chat_id,
                message_id=context.user_data['last_bot_msg_id']
            )
        except Exception:
            pass

    msg = await update.message.reply_text(
        "👋 Привет! Я анализирую качество зерна пшеницы.\n\n"
        "📸 Просто отправь мне фото зёрен — "
        "я определю качество и скажу, принята партия или нет!"
    )
    # Сохраняем id приветствия
    context.user_data['last_bot_msg_id'] = msg.message_id


async def handle_photo(update: Update, context):
    # Удаляем предыдущее сообщение бота
    if 'last_bot_msg_id' in context.user_data:
        try:
            await context.bot.delete_message(
                chat_id=update.message.chat_id,
                message_id=context.user_data['last_bot_msg_id']
            )
        except Exception:
            pass

    # Отправляем "анализирую" и сохраняем id
    msg = await update.message.reply_text("⏳ Анализирую фото...")
    context.user_data['last_bot_msg_id'] = msg.message_id

    user_id = update.message.from_user.id
    username = update.message.from_user.username

    # Скачиваем фото из Telegram
    photo = await update.message.photo[-1].get_file()
    photo_bytes = await photo.download_as_bytearray()

    # Отправляем в FastAPI
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            API_URL,
            files={"image": ("photo.jpg", bytes(photo_bytes), "image/jpeg")},
            data={
                'user_id': str(user_id),
                'username': str(username)
            }
        )

    if response.status_code != 200:
        # Редактируем "анализирую" → ошибка
        await msg.edit_text("❌ Ошибка анализа. Попробуй ещё раз.")
        return

    data = response.json()
    counts = data['counts']
    total = data['total']

    if total == 0:
        # Редактируем "анализирую" → не найдено
        await msg.edit_text("❌ Зёрна не обнаружены на фото.")
        return

    text = (
        f"📊 *РЕЗУЛЬТАТ АНАЛИЗА*\n"
        f"{'─' * 30}\n"
        f"🌾 Всего зёрен: *{total}*\n\n"
        f"✅ Здоровые:     *{counts['healthy_seed']}* шт "
        f"({counts['healthy_seed']/total*100:.1f}%)\n"
        f"❌ Повреждённые: *{counts['bad_seed']}* шт "
        f"({counts['bad_seed']/total*100:.1f}%)\n"
        f"⚠️ Примеси:      *{counts['impurity']}* шт "
        f"({counts['impurity']/total*100:.1f}%)\n\n"
        f"🔍 Брак: *{data['bad_percent']}%*\n"
        f"{'─' * 30}\n"
        f"📋 Вердикт: *{data['verdict']}*"
    )

    # Если есть картинка — удаляем "анализирую" и отправляем фото+текст
    if data.get('image_base64'):
        img_bytes = base64.b64decode(data['image_base64'])

        # Удаляем "анализирую"
        await msg.delete()

        # Отправляем одно сообщение: фото + текст
        result_msg = await update.message.reply_photo(
            photo=io.BytesIO(img_bytes),
            caption=text,
            parse_mode='Markdown'
        )
        # Сохраняем id результата
        context.user_data['last_bot_msg_id'] = result_msg.message_id

    else:
        # Нет картинки — просто редактируем текст
        await msg.edit_text(text, parse_mode='Markdown')
        context.user_data['last_bot_msg_id'] = msg.message_id


async def handle_text(update: Update, context):
    # Удаляем предыдущее сообщение бота
    if 'last_bot_msg_id' in context.user_data:
        try:
            await context.bot.delete_message(
                chat_id=update.message.chat_id,
                message_id=context.user_data['last_bot_msg_id']
            )
        except Exception:
            pass

    msg = await update.message.reply_text(
        "📸 Отправь мне фото зёрен пшеницы для анализа!"
    )
    context.user_data['last_bot_msg_id'] = msg.message_id


# =====================================
# ЗАПУСК
# =====================================
def main():
    print("🤖 Бот запускается...")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT, handle_text))

    print("✅ Бот запущен! Ожидаю фото...")
    app.run_polling()


if __name__ == "__main__":
    main()