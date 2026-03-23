import os
import json
import asyncio
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

# التوكن الجديد الخاص بك
BOT_TOKEN = "8604194340:AAH8nkpUagc28tpFDU3p-3thJxpQiVHGN3o"
CHANNEL_LINK = "https://t.me/+HKv59jThruE2NzRi"

# مسارات السيرفر
DOWNLOAD_DIR = "downloads"
USERS_FILE = "users.json"

if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# ============================================================
# الوظائف الأساسية
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك! أرسل رابط تيك توك للتحميل 🎬")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "tiktok.com" not in url:
        await update.message.reply_text("أرسل رابط تيك توك صحيح ⚠️")
        return
    context.user_data["url"] = url
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 انضم للقناة", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ تم الاشتراك", callback_data="joined")]
    ])
    await update.message.reply_text("اشترك بالقناة أولاً للاستمرار 👇", reply_markup=keyboard)

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "joined":
        url = context.user_data.get("url")
        await query.edit_message_text("⏳ جاري التحميل... انتظر قليلاً")
        await download_and_send(query, context, url)

async def download_and_send(query, context, url):
    chat_id = query.message.chat_id
    ydl_opts = {"outtmpl": os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s"), "quiet": True}
    try:
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_opts).extract_info(url, download=True))
        file_path = os.path.join(DOWNLOAD_DIR, f"{info['id']}.mp4")
        with open(file_path, "rb") as f:
            await context.bot.send_video(chat_id=chat_id, video=f, caption="تم التحميل بنجاح ✅")
        os.remove(file_path)
    except Exception as e:
        await context.bot.send_message(chat_id=chat_id, text=f"خطأ: {str(e)}")

def main():
    print("🚀 البوت يعمل الآن...")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.run_polling()

if __name__ == "__main__":
    main()
