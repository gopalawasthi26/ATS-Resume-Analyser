import io
import pdfplumber


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract plain text from an uploaded Streamlit PDF file object.
    Returns a single string with all page text joined by newlines.
    """
    text_parts = []

    # uploaded_file can be a BytesIO-like object from Streamlit
    pdf_bytes = uploaded_file.read()

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return "\n".join(text_parts)
