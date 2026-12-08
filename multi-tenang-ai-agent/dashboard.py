import os
from pathlib import Path
import streamlit as st
import pandas as pd
import requests
from dotenv import load_dotenv
from db import get_connection

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

st.set_page_config(page_title="Multi-Tenant AI Agent Platform", layout="wide")

FASTAPI_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8001/ask")

SAMPLE_QUESTIONS = {
    "toko_elektronik": "Apakah TV LED 42 inch masih ada stok?",
    "klinik_sehat": "Jadwal praktik dokter gigi hari ini jam berapa?",
    "agensi_properti": "Ada rekomendasi rumah 2 lantai di Bandung?",
}

def load_active_tenants():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT tenant_id, tenant_name, api_key 
        FROM agent_platform.tenants 
        WHERE is_active = TRUE
        ORDER BY tenant_name;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {
        row[1]: {
            "tenant_id": row[0],
            "api_key": row[2],
            "sample_q": SAMPLE_QUESTIONS.get(row[0], "Halo, layanan apa saja yang tersedia?")
        }
        for row in rows
    }

try:
    TENANTS = load_active_tenants()
except Exception as e:
    st.error(f"Gagal memuat tenant dari agent_platform.tenants: {e}")
    st.stop()

if not TENANTS:
    st.warning("Belum ada tenant aktif di tabel agent_platform.tenants.")
    st.stop()

# --- SIDEBAR ---
st.sidebar.title("🏢 Tenant Control Panel")
selected_label = st.sidebar.selectbox("Pilih Tenant Aktif:", list(TENANTS.keys()))
active_tenant = TENANTS[selected_label]

st.sidebar.markdown("---")
st.sidebar.write(f"**Tenant ID:** `{active_tenant['tenant_id']}`")
st.sidebar.write(f"**API Key:** `{active_tenant['api_key'][:12]}...`")
st.sidebar.info(f"💡 Contoh pertanyaan:\n*{active_tenant['sample_q']}*")

# --- HEADER ---
st.title("🤖 Multi-Tenant AI Agent & RAG Platform")
st.caption("Isolated Vector Search (Qdrant) • Function Calling (Gemini) • Omnichannel Audit (PostgreSQL)")

tab1, tab2 = st.tabs(["💬 Live Agent Simulator", "📊 Audit Logs & Analytics"])

# --- TAB 1: LIVE CHAT SIMULATOR ---
with tab1:
    st.subheader(f"Chat Simulator — {selected_label}")

    if "messages" not in st.session_state:
        st.session_state.messages = {}
    if active_tenant["tenant_id"] not in st.session_state.messages:
        st.session_state.messages[active_tenant["tenant_id"]] = []

    for msg in st.session_state.messages[active_tenant["tenant_id"]]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input(f"Tanya sesuatu ke {selected_label}..."):
        st.session_state.messages[active_tenant["tenant_id"]].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Memproses RAG & Tool-Calling..."):
                try:
                    res = requests.post(
                        FASTAPI_URL,
                        headers={"X-API-Key": active_tenant["api_key"]},
                        json={"question": prompt, "channel": "streamlit_dashboard"},
                        timeout=30
                    )
                    if res.status_code == 200:
                        answer = res.json().get("answer", "Tidak ada jawaban.")
                    else:
                        answer = f"Error {res.status_code}: {res.text}"
                except Exception as e:
                    answer = f"Gagal terhubung ke FastAPI: {e}"

                st.markdown(answer)
                st.session_state.messages[active_tenant["tenant_id"]].append({"role": "assistant", "content": answer})

# --- TAB 2: AUDIT LOGS POSTGRESQL ---
with tab2:
    st.subheader("Riwayat Interaksi Lintas Tenant & Channel")
    if st.button("🔄 Refresh Data"):
        st.rerun()

    try:
        conn = get_connection()
        df = pd.read_sql("""
            SELECT conversation_id, tenant_id, channel, user_question, agent_answer, tool_called, created_at
            FROM agent_platform.conversations
            ORDER BY created_at DESC
            LIMIT 100;
        """, conn)
        conn.close()

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Interaksi", len(df))
        col2.metric("Tenant Aktif", df["tenant_id"].nunique() if not df.empty else 0)
        channels = [c for c in df["channel"].dropna().unique()] if not df.empty else []
        col3.metric("Channel Terdeteksi", ", ".join(channels) if channels else "-")

        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.warning(f"Error membaca tabel agent_platform.conversations: {e}")