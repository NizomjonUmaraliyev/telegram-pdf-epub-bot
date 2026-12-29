# telegram-pdf-epub-bot

A Telegram bot that converts PDF files to EPUB and EPUB files to PDF. Send it a file and it replies with the converted one.

Built with Python, [python-telegram-bot](https://python-telegram-bot.org) and the [CloudConvert API](https://cloudconvert.com/api/v2).

## Run it

You need a bot token from [@BotFather](https://t.me/BotFather) and a CloudConvert API key.

```bash
pip install -r requirements.txt
export BOT_TOKEN="your-bot-token"
export CLOUDCONVERT_API_KEY="your-cloudconvert-key"
python main.py
```

Or with Docker:

```bash
docker build -t pdf-epub-bot .
docker run -e BOT_TOKEN -e CLOUDCONVERT_API_KEY pdf-epub-bot
```

`render.yaml` is included for deploying to Render. Set both keys in the Render dashboard, never in the file.

## Limits

- Files up to 20 MB, which is Telegram's download limit for bots.
- Scanned PDFs may convert poorly, because the pages are images.

## Files

- `main.py`: the Telegram side, which receives files and sends results
- `converter.py`: the CloudConvert job
