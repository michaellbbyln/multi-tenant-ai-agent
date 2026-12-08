import logging
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from rag_agent import answer_question
from auth import get_tenant_from_api_key
from db import get_connection

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("api.log"), logging.StreamHandler()])
logger = logging.getLogger(__name__)

app = FastAPI(title="Multi-Tenant AI Agent Platform")

class AskRequest(BaseModel):
    question: str
    channel: str = "api"  # 'telegram' / 'whatsapp' / default 'api'

def log_conversation(tenant_id, channel, question, answer, tool_called):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO agent_platform.conversations 
        (tenant_id, channel, user_question, agent_answer, tool_called)
        VALUES (%s, %s, %s, %s, %s)
    """, (tenant_id, channel, question, answer, tool_called))
    conn.commit()
    cursor.close()
    conn.close()

@app.post("/ask")
def ask(request: AskRequest, tenant_id: str = Depends(get_tenant_from_api_key)):
    try:
        logger.info(f"[{tenant_id}] question: {request.question}")
        result = answer_question(tenant_id, request.question)
        log_conversation(tenant_id, request.channel, request.question, 
                         result["answer"], result["tool_called"])
        return {"tenant_id": tenant_id, **result}
    except Exception as e:
        logger.error(f"[{tenant_id}] failed: {e}", exc_info=True)
        return {"error": "Terjadi kesalahan saat memproses pertanyaan"}