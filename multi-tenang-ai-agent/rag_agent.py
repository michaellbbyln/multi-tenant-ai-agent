import os
import chromadb
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sentence_transformers import SentenceTransformer
from tools import TENANT_TOOLS, check_stock, check_schedule, check_listing_status

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

client_genai = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_db"))

FUNCTION_MAP = {
    "check_stock": check_stock,
    "check_schedule": check_schedule,
    "check_listing_status": check_listing_status,
}

def retrieve_context(tenant_id: str, question: str, n_results=3) -> str:
    collection = chroma_client.get_collection(name=f"tenant_{tenant_id}")
    query_embedding = embed_model.encode([question]).tolist()
    results = collection.query(query_embeddings=query_embedding, n_results=n_results)
    return "\n\n---\n\n".join(results["documents"][0])

def answer_question(tenant_id: str, question: str) -> dict:
    context = retrieve_context(tenant_id, question)
    tools = TENANT_TOOLS.get(tenant_id, [])

    prompt = f"""Kamu adalah asisten AI untuk bisnis ini. Jawab berdasarkan konteks 
di bawah. Jika pertanyaan butuh data real-time (stok, jadwal, status) yang tidak 
ada di konteks, gunakan tool yang tersedia.

Konteks:
{context}

Pertanyaan: {question}"""

    config = (
        types.GenerateContentConfig(
            tools=tools,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        if tools
        else None
    )

    response = client_genai.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=config,
    )

    # Cek apakah Gemini minta panggil function
    tool_called = None
    for part in response.candidates[0].content.parts:
        if part.function_call:
            fn_name = part.function_call.name
            fn_args = dict(part.function_call.args)
            fn_args["tenant_id"] = tenant_id
            tool_called = fn_name
            result = FUNCTION_MAP[fn_name](**fn_args)
            # Kirim hasil function balik ke Gemini buat disusun jadi jawaban natural
            follow_up = client_genai.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Pertanyaan: {question}\nHasil pengecekan: {result}\nBuat jawaban natural dalam Bahasa Indonesia.",
            )
            return {"answer": follow_up.text, "tool_called": tool_called}

    return {"answer": response.text, "tool_called": None}