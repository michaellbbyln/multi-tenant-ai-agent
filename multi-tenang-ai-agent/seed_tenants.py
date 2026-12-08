import secrets
from db import get_connection

from db import get_connection

TENANTS = [
    ("toko_elektronik", "Toko Elektronik Maju Jaya", "sk_toko_elektronik_dev_01"),
    ("klinik_sehat", "Klinik Sehat Keluarga", "sk_klinik_sehat_dev_02"),
    ("agensi_properti", "Agensi Properti Rumah Idaman", "sk_agensi_properti_dev_03"),
]

def seed():
    conn = get_connection()
    cursor = conn.cursor()
    for tenant_id, tenant_name, api_key in TENANTS:
        cursor.execute("""
            INSERT INTO agent_platform.tenants (tenant_id, tenant_name, api_key)
            VALUES (%s, %s, %s)
            ON CONFLICT (tenant_id) DO UPDATE SET api_key = EXCLUDED.api_key
        """, (tenant_id, tenant_name, api_key))
        print(f"{tenant_id}: {api_key}")
    conn.commit()
    cursor.close()
    conn.close()

if __name__ == "__main__":
    seed()