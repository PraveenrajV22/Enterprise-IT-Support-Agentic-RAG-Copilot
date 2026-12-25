import hashlib
from pathlib import Path

from app.rag.vectorstore import add_documents
from app.services.ingestion import chunk_documents, load_file

file_path = Path("data/sample_kb/company_it_handbook.md")
docs = load_file(file_path)
chunks = chunk_documents(docs)

ids = [
    f"{file_path.stem}-{i}-{hashlib.sha256(c.page_content.encode('utf-8')).hexdigest()[:12]}"
    for i, c in enumerate(chunks)
]
add_documents(chunks, ids=ids)

