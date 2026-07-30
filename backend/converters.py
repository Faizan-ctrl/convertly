"""
Core conversion functions. Each function takes an input file path and
an output file path, does the conversion, and returns nothing (or raises
an exception on failure, which main.py turns into a proper HTTP error).
"""

import pytesseract
from PIL import Image
from pdf2docx import Converter
import fitz  # pymupdf
import img2pdf


def image_to_text(input_path: str) -> str:
    """OCR an image and return extracted text."""
    img = Image.open(input_path)
    text = pytesseract.image_to_string(img)
    return text.strip()


def pdf_to_word(input_path: str, output_path: str) -> None:
    """Convert a PDF file to a .docx file, preserving layout where possible."""
    cv = Converter(input_path)
    cv.convert(output_path)
    cv.close()


def image_to_pdf(input_path: str, output_path: str) -> None:
    """Convert a single image (jpg/png) into a PDF."""
    with open(output_path, "wb") as f:
        f.write(img2pdf.convert(input_path))


def pdf_to_images(input_path: str, output_dir: str) -> list[str]:
    """Convert each page of a PDF into a PNG image. Returns list of output paths."""
    doc = fitz.open(input_path)
    output_paths = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=200)
        out_path = f"{output_dir}/page_{i + 1}.png"
        pix.save(out_path)
        output_paths.append(out_path)
    doc.close()
    return output_paths
