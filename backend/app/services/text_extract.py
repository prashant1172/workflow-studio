import fitz  # PyMuPDF
import io

async def extract_text(file):
    content = await file.read()
    doc = fitz.open(stream=io.BytesIO(content), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text
