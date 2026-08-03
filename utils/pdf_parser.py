import os
import fitz  # PyMuPDF
import docx
import math
from datetime import datetime

def parse_document(file_path):
    """
    Parses a PDF, DOCX, or TXT file and returns detailed document data:
    - raw_text: complete extracted text
    - pages: array of page text dicts [{"page": 1, "text": "..."}, ...]
    - page_count: total pages
    - word_count: total word count
    - reading_time: estimated reading time in minutes
    - metadata: dict of extracted document metadata (author, title, date, etc.)
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == '.pdf':
        return parse_pdf(file_path)
    elif ext == '.docx':
        return parse_docx(file_path)
    elif ext in ['.txt', '.md']:
        return parse_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

def parse_pdf(file_path):
    doc = fitz.open(file_path)
    pages = []
    full_text_list = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        full_text_list.append(text)
        pages.append({
            "page": page_num + 1,
            "text": text.strip()
        })
    
    full_text = "\n\n".join(full_text_list)
    word_count = len(full_text.split())
    reading_time = max(1, math.ceil(word_count / 200)) # ~200 wpm average reading speed
    
    meta = doc.metadata or {}
    title = meta.get("title") or os.path.basename(file_path)
    author = meta.get("author") or "Unknown Author"
    creation_date = meta.get("creationDate") or datetime.now().strftime("%Y-%m-%d")

    parsed_metadata = {
        "title": title if title.strip() else os.path.basename(file_path),
        "author": author if author.strip() else "Unknown Author",
        "date": creation_date,
        "keywords": meta.get("keywords", ""),
        "subject": meta.get("subject", ""),
        "format": "PDF"
    }

    doc.close()
    
    return {
        "raw_text": full_text,
        "pages": pages,
        "page_count": len(pages),
        "word_count": word_count,
        "reading_time": reading_time,
        "metadata": parsed_metadata
    }

def parse_docx(file_path):
    doc = docx.Document(file_path)
    full_text_list = [para.text for para in doc.paragraphs if para.text.strip()]
    full_text = "\n\n".join(full_text_list)
    word_count = len(full_text.split())
    reading_time = max(1, math.ceil(word_count / 200))

    # Split roughly into page equivalents (~400 words per page)
    words = full_text.split()
    chunk_size = 400
    pages = []
    page_num = 1
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        pages.append({
            "page": page_num,
            "text": chunk
        })
        page_num += 1
        
    if not pages:
        pages = [{"page": 1, "text": full_text}]

    parsed_metadata = {
        "title": os.path.splitext(os.path.basename(file_path))[0],
        "author": "Document Author",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "keywords": "",
        "format": "DOCX"
    }

    return {
        "raw_text": full_text,
        "pages": pages,
        "page_count": len(pages),
        "word_count": word_count,
        "reading_time": reading_time,
        "metadata": parsed_metadata
    }

def parse_txt(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        full_text = f.read()

    word_count = len(full_text.split())
    reading_time = max(1, math.ceil(word_count / 200))

    words = full_text.split()
    chunk_size = 400
    pages = []
    page_num = 1
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        pages.append({
            "page": page_num,
            "text": chunk
        })
        page_num += 1

    if not pages:
        pages = [{"page": 1, "text": full_text}]

    parsed_metadata = {
        "title": os.path.splitext(os.path.basename(file_path))[0],
        "author": "Text File Author",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "keywords": "",
        "format": "TXT"
    }

    return {
        "raw_text": full_text,
        "pages": pages,
        "page_count": len(pages),
        "word_count": word_count,
        "reading_time": reading_time,
        "metadata": parsed_metadata
    }
