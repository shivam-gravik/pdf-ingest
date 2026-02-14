"""Generate a sample PDF fixture for testing. Run once: python tests/generate_fixture.py"""

from pathlib import Path

import fitz  # PyMuPDF


def main():
    output = Path(__file__).parent / "fixtures" / "sample.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)

    doc = fitz.open()

    # Page 1: text only
    page1 = doc.new_page()
    page1.insert_text((72, 72), "This is test page 1 with text content.", fontsize=14)
    page1.insert_text((72, 100), "It has multiple lines of text for testing the extraction pipeline.", fontsize=12)

    # Page 2: text + a simple drawn shape (acts as content for a mixed page)
    page2 = doc.new_page()
    page2.insert_text((72, 72), "Page 2 has both text and a drawn rectangle.", fontsize=12)
    rect = fitz.Rect(72, 120, 300, 250)
    page2.draw_rect(rect, color=(0, 0, 1), fill=(0.8, 0.9, 1.0))

    # Page 3: blank page
    doc.new_page()

    doc.save(str(output))
    doc.close()
    print(f"Created fixture: {output}")


if __name__ == "__main__":
    main()
