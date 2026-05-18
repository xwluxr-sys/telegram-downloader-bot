import logging
import asyncio
import os
import threading
import time
from flask import Flask
from yt_dlp import YoutubeDL
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

# Configuration
TOKEN = "8357285234:AAHP9cBIT6-uRkPXIJydwG4mu36KX9UsJBk"
ADMIN_ID = 8405370191

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Flask app for keep-alive
app = Flask('')

@app.route('/')
def home():
    return "Bot is running 24/7!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

# Bot Logic
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    welcome_msg = (
        f"👋 أهلاً بك يا {user.first_name} في بوت التحميل الشامل!\n\n"
        "🚀 أرسل لي أي رابط من (TikTok, Instagram, YouTube, Twitter, Facebook) وسأقوم بتحميله لك بأعلى جودة.\n\n"
        "✨ ميزات البوت:\n"
        "✅ تحميل فيديوهات وصور\n"
        "✅ تحويل إلى MP3\n"
        "✅ جودة عالية جداً\n"
        "✅ سريع ومجاني 100%"
    )
    await update.message.reply_text(welcome_msg)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("فقط أرسل الرابط وسأقوم بالباقي!")

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id == ADMIN_ID:
        keyboard = [
            [InlineKeyboardButton("📊 الإحصائيات", callback_query_data='stats')],
            [InlineKeyboardButton("📢 إذاعة رسالة", callback_query_data='broadcast')],
            [InlineKeyboardButton("⚙️ الإعدادات", callback_query_data='settings')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("🛠 لوحة تحكم المسؤول:", reply_markup=reply_markup)
    else:
        await update.message.reply_text("❌ عذراً، هذا الأمر للمسؤول فقط.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    url = update.message.text
    if not url.startswith("http"):
        return

    status_msg = await update.message.reply_text("⏳ جاري معالجة الرابط، يرجى الانتظار...")
    
    try:
        ydl_opts = {
            'format': 'best',
            'outtmpl': 'downloads/%(title)s.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            
            await status_msg.edit_text("📤 جاري رفع الملف إلى تيليجرام...")
            
            with open(file_path, 'rb') as video:
                await update.message.reply_video(video=video, caption=f"✅ تم التحميل بنجاح: {info.get('title', 'فيديو')}")
            
            os.remove(file_path)
            await status_msg.delete()
            
    except Exception as e:
        logger.error(f"Error: {e}")
        await status_msg.edit_text(f"❌ عذراً، حدث خطأ أثناء التحميل. تأكد من صحة الرابط.\n\nالخطأ: {str(e)[:100]}")

def main() -> None:
    # Start Flask in a separate thread
    threading.Thread(target=run_flask, daemon=True).start()
    
    # Create the Application
    application = Application.builder().token(TOKEN).build()

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin", admin_panel))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot
    application.run_polling()

if __name__ == "__main__":
    if not os.path.exists('downloads'):
        os.makedirs('downloads')
    main()
