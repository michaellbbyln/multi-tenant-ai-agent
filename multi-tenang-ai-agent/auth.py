from fastapi import HTTPException, Header
from db import get_connection

def get_tenant_from_api_key(x_api_key: str = Header(...)) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT tenant_id FROM agent_platform.tenants WHERE api_key = %s AND is_active = TRUE",
        (x_api_key,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid or inactive API key")
    return row[0]