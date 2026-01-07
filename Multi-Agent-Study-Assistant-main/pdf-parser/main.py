"""
PDF Parser Microservice
FastAPI service for parsing PDF files and chunking text
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pypdf import PdfReader
import io
import base64
from typing import Optional

app = FastAPI(
    title="PDF Parser Service",
    description="Microservice for parsing PDF files and chunking text",
    version="1.0.0"
)


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/parse")
async def parse_pdf(file: UploadFile = File(...)):
    """
    Parse PDF file and extract text from all pages.

    Returns:
        - total_pages: Number of pages
        - pages: List of {page, content} for each page
        - full_text: All text concatenated
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    try:
        content = await file.read()
        reader = PdfReader(io.BytesIO(content))

        text_pages = []
        for i, page in enumerate(reader.pages):
            text_pages.append({
                "page": i + 1,
                "content": page.extract_text() or ""
            })

        return {
            "success": True,
            "file_name": file.filename,
            "total_pages": len(reader.pages),
            "pages": text_pages,
            "full_text": "\n\n".join(p["content"] for p in text_pages)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")


@app.post("/parse-base64")
async def parse_pdf_base64(
    file_content: str,
    file_name: str = "document.pdf"
):
    """
    Parse PDF from base64 encoded content.

    Body:
        - file_content: Base64 encoded PDF content
        - file_name: Original file name (optional)
    """
    try:
        content = base64.b64decode(file_content)
        reader = PdfReader(io.BytesIO(content))

        text_pages = []
        for i, page in enumerate(reader.pages):
            text_pages.append({
                "page": i + 1,
                "content": page.extract_text() or ""
            })

        return {
            "success": True,
            "file_name": file_name,
            "total_pages": len(reader.pages),
            "pages": text_pages,
            "full_text": "\n\n".join(p["content"] for p in text_pages)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")


@app.post("/parse-and-chunk")
async def parse_and_chunk(
    file: UploadFile = File(...),
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):
    """
    Parse PDF and split into chunks for embedding.

    Args:
        file: PDF file to parse
        chunk_size: Maximum size of each chunk (default: 1000)
        chunk_overlap: Overlap between chunks (default: 200)

    Returns:
        - total_chunks: Number of chunks created
        - chunks: List of {index, content, start, end}
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    try:
        content = await file.read()
        reader = PdfReader(io.BytesIO(content))

        # Extract all text
        full_text = "\n\n".join(
            page.extract_text() or "" for page in reader.pages
        )

        # Chunk the text
        chunks = _chunk_text(full_text, chunk_size, chunk_overlap)

        return {
            "success": True,
            "file_name": file.filename,
            "total_pages": len(reader.pages),
            "total_chunks": len(chunks),
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")


@app.post("/parse-and-chunk-base64")
async def parse_and_chunk_base64(
    file_content: str,
    file_name: str = "document.pdf",
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):
    """
    Parse PDF from base64 and split into chunks.

    Body:
        - file_content: Base64 encoded PDF content
        - file_name: Original file name
        - chunk_size: Maximum size of each chunk
        - chunk_overlap: Overlap between chunks
    """
    try:
        content = base64.b64decode(file_content)
        reader = PdfReader(io.BytesIO(content))

        # Extract all text
        full_text = "\n\n".join(
            page.extract_text() or "" for page in reader.pages
        )

        # Chunk the text
        chunks = _chunk_text(full_text, chunk_size, chunk_overlap)

        return {
            "success": True,
            "file_name": file_name,
            "total_pages": len(reader.pages),
            "total_chunks": len(chunks),
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")


@app.post("/chunk-text")
async def chunk_text_endpoint(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):
    """
    Chunk plain text (for TXT files).

    Body:
        - text: Plain text content
        - chunk_size: Maximum size of each chunk
        - chunk_overlap: Overlap between chunks
    """
    try:
        chunks = _chunk_text(text, chunk_size, chunk_overlap)

        return {
            "success": True,
            "total_chunks": len(chunks),
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to chunk text: {str(e)}")


def _chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list:
    """
    Split text into overlapping chunks.

    Uses a simple character-based chunking with sentence awareness.
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)

        # Try to find a sentence boundary near the end
        if end < text_length:
            # Look for sentence endings (.!?) within the last 100 characters
            search_start = max(end - 100, start)
            last_period = text.rfind('.', search_start, end)
            last_question = text.rfind('?', search_start, end)
            last_exclaim = text.rfind('!', search_start, end)

            best_break = max(last_period, last_question, last_exclaim)
            if best_break > start:
                end = best_break + 1

        chunk = text[start:end].strip()
        if chunk:  # Only add non-empty chunks
            chunks.append({
                "index": len(chunks),
                "content": chunk,
                "start": start,
                "end": end,
                "length": len(chunk)
            })

        # Move start, accounting for overlap
        start = end - chunk_overlap if end < text_length else text_length

    return chunks


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
