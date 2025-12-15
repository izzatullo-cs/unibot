from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters
)

import config
from handlers.start import start
from handlers.menu import menu
from handlers.files_to_pdf import (
    activate_files_to_pdf,
    collect_images,
    collect_documents,
    done
)

app = ApplicationBuilder().token(config.BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("menu", menu))

app.add_handler(
    MessageHandler(filters.Regex("📎 Files → PDF"), activate_files_to_pdf)
)

app.add_handler(MessageHandler(filters.PHOTO, collect_images))
app.add_handler(MessageHandler(filters.Document.ALL, collect_documents))
app.add_handler(CommandHandler("done", done))

print("Bot running...")
app.run_polling()
