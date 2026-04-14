from pypdf import PdfReader
from io import BytesIO


def load_file(file_name: str, file_bytes: bytes):

    # =========================
    # PDF FILE
    # =========================
    if file_name.endswith(".pdf"):
        pdf = PdfReader(BytesIO(file_bytes))

        text = ""
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"

        return text

    # =========================
    # TEXT FILE
    # =========================
    elif file_name.endswith(".txt"):
        return file_bytes.decode("utf-8")

    else:
        raise ValueError("Unsupported file format")