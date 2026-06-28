"""Extract text from PDF for requirement checking."""

import sys

try:
    import fitz  # PyMuPDF
    
    pdf_path = "AN6007 Practical Assignment 2025.pdf"
    doc = fitz.open(pdf_path)
    
    full_text = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        full_text.append(f"\n{'='*60}\nPage {page_num + 1}\n{'='*60}\n{text}")
    
    output = "\n".join(full_text)
    
    # Save to file
    with open("pdf_content.txt", "w", encoding="utf-8") as f:
        f.write(output)
    
    print(f"Extracted {len(doc)} pages")
    print(f"Total characters: {len(output)}")
    
except ImportError:
    print("PyMuPDF not available, trying pdfplumber...")
    try:
        import pdfplumber
        
        with pdfplumber.open("AN6007 Practical Assignment 2025.pdf") as pdf:
            full_text = []
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                full_text.append(f"\n{'='*60}\nPage {i + 1}\n{'='*60}\n{text}")
            
            output = "\n".join(full_text)
            
            with open("pdf_content.txt", "w", encoding="utf-8") as f:
                f.write(output)
            
            print(f"Extracted {len(pdf.pages)} pages")
            print(f"Total characters: {len(output)}")
    except ImportError:
        print("No PDF library available. Please install PyMuPDF or pdfplumber.")
        sys.exit(1)
