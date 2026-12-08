import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_db"))

def chunk_text(text, chunk_size=500):
    paragraphs = text.split("\n\n")
    chunks, current = [], ""
    for p in paragraphs:
        if len(current) + len(p) < chunk_size:
            current += p + "\n\n"
        else:
            if current:
                chunks.append(current.strip())
            current = p + "\n\n"
    if current:
        chunks.append(current.strip())
    return chunks

def ingest_tenant(tenant_id: str):
    collection = client.get_or_create_collection(name=f"tenant_{tenant_id}")
    tenant_folder = BASE_DIR / "data" / "tenants" / tenant_id

    for file_path in tenant_folder.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")
        chunks = chunk_text(text)
        embeddings = embed_model.encode(chunks).tolist()
        ids = [f"{file_path.stem}_{i}" for i in range(len(chunks))]
        collection.upsert(documents=chunks, embeddings=embeddings, ids=ids)

    print(f"Ingested {tenant_id}: {collection.count()} chunks")

if __name__ == "__main__":
    for tenant_id in ["toko_elektronik", "klinik_sehat", "agensi_properti"]:
        ingest_tenant(tenant_id)