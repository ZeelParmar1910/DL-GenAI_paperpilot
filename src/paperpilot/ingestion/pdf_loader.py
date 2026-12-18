
import pymupdf


def extract_text_from_pdf(pdf_path):
    extracted_pages = []

    with pymupdf.open(pdf_path) as document:
        for page_index, page in enumerate(document):
            page_text = page.get_text()

            extracted_pages.append({
                "page_number": page_index + 1,
                "text": page_text.strip()
            })

    return extracted_pages
