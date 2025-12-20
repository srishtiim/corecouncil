import os
from typing import List, Dict
import pypdf
from docx import Document
from fastapi import UploadFile

class DocumentIngestionService:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    async def process_file(self, file: UploadFile) -> List[Dict]:
        content = ""
        filename = file.filename
        
        # Determine file type and extract text
        import io
        
        # Read content into memory to ensure seekable stream (fixes SpooledTemporaryFile issue)
        file_bytes = await file.read()
        file_stream = io.BytesIO(file_bytes)
        
        if filename.endswith(".pdf"):
            content = self._extract_text_from_pdf(file_stream)
        elif filename.endswith(".docx"):
            content = self._extract_text_from_docx(file_stream)
        elif filename.endswith(".txt") or filename.endswith(".md"):
            content = file_bytes.decode("utf-8")
        else:
            raise ValueError(f"Unsupported file type: {filename}")

        # Phase A: Paragraph Chunking
        # Split by double newline to get paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        chunks = []
        import uuid
        from datetime import datetime
        
        # Simple logic: keep paragraphs, merge if too small (<200 chars), split if too big (>2000)
        # For MVP Phase A consistency, we just treat each non-empty paragraph as a chunk if decent size,
        # or merge them up to `chunk_size` (500).
        
        current_chunk = ""
        chunk_counter = 0
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < self.chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append({
                        "id": str(uuid.uuid4()),
                        "text": current_chunk.strip(),
                        "metadata": {
                            "source_file": filename, 
                            "chunk_index": chunk_counter,
                            "timestamp": datetime.now().isoformat()
                        }
                    })
                    chunk_counter += 1
                current_chunk = para + "\n\n"
        
        # Add last chunk
        if current_chunk:
             chunks.append({
                "id": str(uuid.uuid4()),
                "text": current_chunk.strip(),
                "metadata": {
                    "source_file": filename, 
                    "chunk_index": chunk_counter,
                    "timestamp": datetime.now().isoformat()
                }
            })
        
        return chunks

    def _extract_text_from_pdf(self, file_obj) -> str:
        pdf = pypdf.PdfReader(file_obj)
        text = ""
        for page in pdf.pages:
            text += page.extract_text() + "\n"
        return text

    def _extract_text_from_docx(self, file_obj) -> str:
        doc = Document(file_obj)
        return "\n".join([para.text for para in doc.paragraphs])

    def _chunk_text(self, text: str) -> List[str]:
        # Simple character-based chunking for now
        # In a real scenario, we'd use a token splitter or semantic splitter
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap
            
        return chunks
