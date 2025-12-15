from PIL import Image
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
import os

TEMP_DIR = "storage/temp_files"


def image_to_pdf(image_path):
    img = Image.open(image_path).convert("RGB")
    pdf_path = image_path + ".pdf"
    img.save(pdf_path)
    return pdf_path


def text_to_pdf(text_path):
    pdf_path = text_path + ".pdf"
    c = canvas.Canvas(pdf_path)

    with open(text_path, "r", encoding="utf-8") as f:
        text = f.read()

    y = 800
    for line in text.split("\n"):
        c.drawString(40, y, line)
        y -= 15
        if y < 40:
            c.showPage()
            y = 800

    c.save()
    return pdf_path


def merge_files_to_pdf(files, user_id):
    writer = PdfWriter()
    temp_pdfs = []

    for f in files:
        ext = f.split(".")[-1].lower()

        if ext in ["jpg", "jpeg", "png", "webp"]:
            pdf = image_to_pdf(f)
            temp_pdfs.append(pdf)
        elif ext == "txt":
            pdf = text_to_pdf(f)
            temp_pdfs.append(pdf)
        elif ext == "pdf":
            pdf = f
        else:
            continue

        reader = PdfReader(pdf)
        for page in reader.pages:
            writer.add_page(page)

    output_path = os.path.join(TEMP_DIR, f"{user_id}_merged.pdf")
    with open(output_path, "wb") as f:
        writer.write(f)

    # cleanup temporary PDFs
    for pdf in temp_pdfs:
        if os.path.exists(pdf):
            os.remove(pdf)

    return output_path
