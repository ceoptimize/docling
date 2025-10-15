import os
from docling.document_converter import DocumentConverter

def convert_complex_pdf_to_markdown(pdf_path: str, output_path: str):
    """
    Converts a complex PDF containing tables, images, and handwriting into a 
    structured Markdown file using the Docling library.

    This function handles:
    - Text extraction.
    - Table structure preservation.
    - OCR for text in images and handwriting (using EasyOCR by default).
    - Multi-column layout understanding.

    Args:
        pdf_path (str): The file path to the input PDF.
        output_path (str): The file path where the output Markdown will be saved.
    """
    # Check if the input file exists before proceeding
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' was not found.")
        return

    print("Initializing DocumentConverter...")
    # The default DocumentConverter is configured to handle complex cases automatically.
    # It uses powerful backends like EasyOCR for OCR, which can recognize handwriting.
    converter = DocumentConverter()

    print(f"Processing PDF: '{pdf_path}'...")
    print("This may take a moment, especially for large documents or on the first run...")
    
    try:
        # 1. Convert the source PDF file into a Docling document object.
        #    Docling analyzes the layout, tables, and performs OCR automatically.
        result = converter.convert(pdf_path)
        docling_document = result.document

        print("Exporting content to Markdown format...")
        # 2. Export the structured document object to a clean Markdown string.
        #    This preserves headings, lists, tables, and text structure.
        markdown_content = docling_document.export_to_markdown()

        # 3. Save the Markdown content to the specified output file.
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        print(f"✅ Successfully converted PDF to Markdown.")
        print(f"   Output saved to: '{output_path}'")
        print("\nNote: Images are represented as placeholders like '<!-- Image -->' in the Markdown.")

    except Exception as e:
        print(f"❌ An error occurred during conversion: {e}")

if __name__ == '__main__':
    # --- USER CONFIGURATION ---
    # 1. Replace this with the actual path to your PDF file.
    input_pdf_file = "pdfs/42nd Pl SIGNED LEASE.pdf"

    # 2. Define where you want to save the output Markdown file.
    output_markdown_file = "output/converted_document.md"


    # --- SCRIPT EXECUTION ---
    # Ensure the output directory exists
    output_dir = os.path.dirname(output_markdown_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    convert_complex_pdf_to_markdown(input_pdf_file, output_markdown_file)