import telebot
import requests
from telebot import types

# 🔹 Apna Telegram Bot Token yahan daalo
BOT_TOKEN = "8201023614:AAGXVUX9oN1tcz3ly5sFWqxLz07YIFRyrdQ"
bot = telebot.TeleBot(BOT_TOKEN)

# 🎬 Command start
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🎥 Welcome to Text-to-Video Bot!\nSend /video <prompt> to generate a video.\n\nExample:\n`/video bike on mountain road`", parse_mode="Markdown")

# 🎬 Video generation command
@bot.message_handler(commands=['video'])
def generate_video(message):
    try:
        prompt = message.text.replace("/video", "").strip()
        if not prompt:
            bot.reply_to(message, "⚠️ Please write something after /video.\nExample: `/video bike in rain`", parse_mode="Markdown")
            return

        bot.reply_to(message, f"🎬 Generating video for: *{prompt}*...\nPlease wait ⏳", parse_mode="Markdown")

        api_url = f"https://texttovideoapi.anshapi.workers.dev/generate?prompt={requests.utils.quote(prompt)}"
        response = requests.get(api_url, stream=True, timeout=120)

        if not response.ok:
            bot.reply_to(message, f"❌ API error: {response.status_code}")
            return

        if 'application/json' in response.headers.get('Content-Type', ''):
            bot.reply_to(message, f"⚠️ API Error: {response.text}")
            return

        # Save video temporarily
        video_path = f"video_{message.chat.id}.mp4"
        with open(video_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        # Send video
        with open(video_path, "rb") as video_file:
            bot.send_video(message.chat.id, video_file, caption=f"✅ Video generated for: *{prompt}*", parse_mode="Markdown")

    except Exception as e:
        bot.reply_to(message, f"⚠️ Error: {str(e)}")

# 🔄 Run bot forever
bot.polling(non_stop=True)
