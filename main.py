import telebot
from telebot import types
import yt_dlp
import os
import time

# بيانات عباس
API_TOKEN = '8604194340:AAE1JLZwOt8x5e-qyI79YJc9L1EjSCYKo0A'
CHANNEL_ID = -1003894439808
CHANNEL_URL = "https://t.me/+HKv59jThruE2NzRi"

bot = telebot.TeleBot(API_TOKEN)

def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except:
        return True

@bot.message_handler(func=lambda message: True)
def handle_download(message):
    user_id = message.from_user.id
    url = message.text

    if not is_subscribed(user_id):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(text="📢 اشترك أولاً", url=CHANNEL_URL))
        bot.send_message(message.chat.id, "❌ قلبي، اشترك بالقناة أولاً لفتح البوت!", reply_markup=markup)
        return

    if 'tiktok.com' in url or 'instagram.com' in url:
        status = bot.reply_to(message, "⏳ جاري التحميل...")
        ydl_opts = {'format': 'best', 'outtmpl': f'vid_{user_id}.%(ext)s', 'quiet': True}

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
            with open(filename, 'rb') as f:
                bot.send_video(message.chat.id, f, caption="✅ تم التحميل!\n\nصنع بواسطة عباس")
            os.remove(filename)
            bot.delete_message(message.chat.id, status.message_id)
        except:
            bot.edit_message_text("❌ عذراً، الرابط غير مدعوم أو الحساب خاص.", message.chat.id, status.message_id)

bot.polling(none_stop=True)
