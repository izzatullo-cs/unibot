import os
from telegram import Update
from telegram.ext import ContextTypes
from services.pdf_service import merge_files_to_pdf

TEMP_DIR = "storage/temp_files"
os.makedirs(TEMP_DIR, exist_ok=True)


async def activate_files_to_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["mode"] = "files_to_pdf"
    context.user_data["files"] = []

    await update.message.reply_text(
        "📎 Send images, PDFs, or TXT files.\n"
        "When finished, send /done"
    )


async def collect_images(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("mode") != "files_to_pdf":
        return

    user_id = update.effective_user.id
    photo = update.message.photo[-1]
    file = await photo.get_file()

    user_folder = os.path.join(TEMP_DIR, str(user_id))
    os.makedirs(user_folder, exist_ok=True)

    path = os.path.join(user_folder, f"{file.file_id}.jpg")
    await file.download_to_drive(path)

    context.user_data["files"].append(path)
    await update.message.reply_text(f"✅ Image added ({len(context.user_data['files'])})")


async def collect_documents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("mode") != "files_to_pdf":
        return

    doc = update.message.document
    ext = doc.file_name.split(".")[-1].lower()

    if ext not in ["pdf", "txt", "jpg", "jpeg", "png", "webp"]:
        await update.message.reply_text("❌ Unsupported file type.")
        return

    user_id = update.effective_user.id
    file = await doc.get_file()

    user_folder = os.path.join(TEMP_DIR, str(user_id))
    os.makedirs(user_folder, exist_ok=True)

    path = os.path.join(user_folder, doc.file_name)
    await file.download_to_drive(path)

    context.user_data["files"].append(path)
    await update.message.reply_text(f"✅ File added ({len(context.user_data['files'])})")


async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("mode") != "files_to_pdf":
        await update.message.reply_text("❌ No active conversion.")
        return

    files = context.user_data.get("files")

    if not files:
        await update.message.reply_text("❌ No files received.")
        return

    user_id = update.effective_user.id
    output_pdf = merge_files_to_pdf(files, user_id)

    await update.message.reply_document(
        document=open(output_pdf, "rb"),
        filename="merged.pdf"
    )

    # cleanup
    for f in files:
        if os.path.exists(f):
            os.remove(f)

    if os.path.exists(output_pdf):
        os.remove(output_pdf)

    os.rmdir(os.path.dirname(files[0]))
    context.user_data.clear()
