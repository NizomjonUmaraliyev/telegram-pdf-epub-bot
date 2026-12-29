"""Telegram bot: send a PDF, get an EPUB back, and the other way round."""
import asyncio
import logging
import os
import tempfile
from pathlib import Path

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from converter import convert_file

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # httpx logs URLs that contain the bot token
log = logging.getLogger(__name__)

TARGETS = {".pdf": "epub", ".epub": "pdf"}
MAX_BYTES = 20 * 1024 * 1024  # Telegram's download limit for bots


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send me a PDF or EPUB file and I'll convert it to the other format.")


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    name = Path(document.file_name or "")
    output_format = TARGETS.get(name.suffix.lower())

    if output_format is None:
        await update.message.reply_text("Only PDF or EPUB files are supported.")
        return
    if (document.file_size or 0) > MAX_BYTES:
        await update.message.reply_text("This file is too big. The limit is 20 MB.")
        return

    await update.message.reply_text("Converting your file, please wait...")

    with tempfile.TemporaryDirectory() as folder:
        input_path = os.path.join(folder, "input" + name.suffix.lower())
        try:
            file = await context.bot.get_file(document.file_id)
            await file.download_to_drive(input_path)
            # The CloudConvert client blocks, so it runs in a thread to keep the bot responsive.
            output_path = await asyncio.to_thread(convert_file, input_path, output_format, folder)
            with open(output_path, "rb") as result:
                await update.message.reply_document(document=result, filename=f"{name.stem}.{output_format}")
        except Exception:
            log.exception("Conversion failed")
            await update.message.reply_text("Sorry, the conversion failed. Please try again later.")


def main():
    app = ApplicationBuilder().token(os.environ["BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    log.info("Bot is running")
    app.run_polling()


if __name__ == "__main__":
    main()
