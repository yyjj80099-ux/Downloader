import os
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from pytube import YouTube
from youtubesearchpython import VideosSearch

TOKEN = os.environ.get('TELEGRAM_TOKEN')
DOWNLOAD_PATH = '/tmp'

if not os.path.exists(DOWNLOAD_PATH):
    os.makedirs(DOWNLOAD_PATH)

def start(update: Update, context: CallbackContext):
    update.message.reply_text("Send a YouTube link or video name to download!")

def handle_message(update: Update, context: CallbackContext):
    text = update.message.text.strip()
    if 'youtube.com/watch' in text or 'youtu.be/' in text:
        update.message.reply_text("Downloading video from link...")
        download_video(update, text)
    else:
        update.message.reply_text(f"Searching for '{text}' on YouTube...")
        videosSearch = VideosSearch(text, limit=1)
        result = videosSearch.result()
        if result['result']:
            video_link = result['result'][0]['link']
            update.message.reply_text(f"Found: {video_link}\nDownloading now...")
            download_video(update, video_link)
        else:
            update.message.reply_text("No video found.")

def download_video(update: Update, url: str):
    try:
        yt = YouTube(url)
        stream = yt.streams.get_highest_resolution()
        file_path = stream.download(output_path=DOWNLOAD_PATH)
        update.message.reply_text(f"Downloaded: {yt.title}")
        update.message.reply_document(open(file_path, 'rb'))
    except Exception as e:
        update.message.reply_text(f"Error: {e}")

def main():
    updater = Updater(TOKEN)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
