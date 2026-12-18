
from pathlib import Path

from paperpilot.ingestion.pdf_loader import extract_text_from_pdf


# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Locate our sample PDF
PDF_PATH = PROJECT_ROOT / "data" / "uploads" / "sample_paper.pdf"

# Extract text
pages = extract_text_from_pdf(PDF_PATH)

# Display results
print("PDF extraction successful!")
print(f"Total pages extracted: {len(pages)}")

for page in pages:
    print(f"\n--- Page {page['page_number']} ---")
    print(page["text"][:500])
