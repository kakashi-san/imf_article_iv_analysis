from docling.document_converter import DocumentConverter
import pandas as pd
from pathlib import Path

def extract_pdf_content_lazy(pdf_path: str, output_dir: str):
    """
    Lazily parse a PDF with Docling and extract paragraphs + tables.
    Writes paragraphs and tables to disk progressively to avoid memory spikes.
    """
    converter = DocumentConverter()
    result = converter.convert(pdf_path)
    doc = result.document  # DoclingDocument

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    paragraph_file = output_dir / "paragraphs.txt"
    table_count = 0

    with open(paragraph_file, "w", encoding="utf-8") as pf:
        for item in doc.iter_content():  # lazy iterator
            if item.label == "paragraph":
                pf.write(item.text + "\n\n")
            elif item.label == "table":
                table_df = item.table.export_to_dataframe()
                table_path = output_dir / f"table_{table_count}.csv"
                table_df.to_csv(table_path, index=False)
                table_count += 1

    print(f"Saved paragraphs to {paragraph_file}")
    print(f"Saved {table_count} tables to {output_dir}")


def main():
    pdf_file = r"C:\Users\sarve\Desktop\projects\imf_reports_analysis\data\output\pdfs\1abwea2025001-source-pdf.pdf"
    output_dir = r"C:\Users\sarve\Desktop\projects\imf_reports_analysis\data\output\extracted"

    extract_pdf_content_lazy(pdf_file, output_dir)


if __name__ == "__main__":
    main()