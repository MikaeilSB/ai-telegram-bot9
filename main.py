import logging
import requests
import os
import threading
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from http.server import BaseHTTPRequestHandler, HTTPServer

# متغیرهای محیطی
TELEGRAM_TOKEN = "7709824108:AAHTvv3jVQpIDYvWyug8BpIq-HdnTv6rtNA"
OPENROUTER_API_KEY = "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"

# تابع پاسخ اولیه /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! من ربات هوش مصنوعی هستم. سوالی داری؟ بپرس!")

# تابع چت با هوش مصنوعی
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistral/mixtral-8x7b",
        "messages": [
            {"role": "system", "content": "شما یک ادمین تلگرام مودب و فارسی‌زبان هستید."},
            {"role": "user", "content": user_message}
        ]
    }

    try:
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
        if response.status_code == 200:
            reply = response.json()["choices"][0]["message"]["content"]
            await update.message.reply_text(reply)
        else:
            await update.message.reply_text("متأسفم، مشکلی پیش آمد.")
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("خطا در برقراری ارتباط.")

# سرور ساده برای فریب Render (روی پورت 8000)
class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Bot is running!')

def run_dummy_server():
    port = int(os.environ.get("PORT", 8000))
    server_address = ('', port)
    httpd = HTTPServer(server_address, DummyHandler)
    print(f"Listening on port {port}...")
    httpd.serve_forever()

# اجرای ربات
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)

    # اجرای سرور ساده در یک Thread جداگانه
    threading.Thread(target=run_dummy_server).start()

    # اجرای ربات تلگرام با polling
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.run_polling()