# Loads documents → converts to embeddings → stores in Pinecone

import os
import uuid
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone
from pypdf import PdfReader

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))

DATA_FOLDER = "data"

def load_txt(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def load_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        t = page.extract_text()
        if t:
            text += t + "\n"
    return text

def chunk_text(text, chunk_size=500, overlap=100):
    chunks, start = [], 0
    while start < len(text):
        chunk = text[start:start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def embed_batch(texts):
    res = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [d.embedding for d in res.data]

def process_file(file_path):
    if file_path.endswith(".txt"):
        text = load_txt(file_path)
    elif file_path.endswith(".pdf"):
        text = load_pdf(file_path)
    else:
        return

    if not text.strip():
        return

    chunks = chunk_text(text)
    embeddings = embed_batch(chunks)

    vectors = []
    for i, chunk in enumerate(chunks):
        vectors.append({
            "id": str(uuid.uuid4()),
            "values": embeddings[i],
            "metadata": {"text": chunk}
        })

    index.upsert(vectors)
    print(f"Inserted {len(vectors)} chunks")

def ingest_all():
    for f in os.listdir(DATA_FOLDER):
        process_file(os.path.join(DATA_FOLDER, f))

if __name__ == "__main__":
    ingest_all()