from typing import List, Dict


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict]:
    chunks = []
    start = 0
    length = len(text)
    chunk_id = 0
    while start < length:
        end = min(start + chunk_size, length)
        chunk_text = text[start:end]
        chunks.append({
            "chunk_id": chunk_id,
            "start": start,
            "end": end,
            "text": chunk_text,
        })
        chunk_id += 1
        start = end - overlap if end < length else end
    return chunks
