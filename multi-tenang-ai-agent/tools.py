# Simulasi "sistem internal" tiap tenant — di real project ini manggil DB/API asli
DUMMY_DATA = {
    "toko_elektronik": {
        "stock": {"TV LED 42 inch": 12, "Kulkas 2 Pintu": 3, "AC 1 PK": 0},
    },
    "klinik_sehat": {
        "schedule": {
        "dr. Budi Santoso": "Senin, Rabu, Jumat (08.00 - 14.00 WIB)",
        "dr. Ratna Wijaya": "Selasa, Kamis, Sabtu (14.00 - 21.00 WIB)",
        "dr. Hendra Kusuma": "Minggu (09.00 - 17.00 WIB)",
        "drg. Amanda Putri": "Senin - Kamis (10.00 - 18.00 WIB)",
        "drg. Dimas Pratama": "Jumat - Sabtu (13.00 - 20.00 WIB)",
    },
    },
    "agensi_properti": {
        "listing_status": {"Rumah Dago Asri": "Tersedia", "Apartemen Setiabudi": "Sudah terjual"},
    },
}

import random
from datetime import date

def check_today_availability(tenant_id: str, doctor_name: str) -> str:
    # Simulasi: slot tersisa hari ini (random, simulasi data real-time)
    random.seed(f"{doctor_name}{date.today()}")  # biar konsisten dalam 1 hari
    data = DUMMY_DATA.get(tenant_id, {}).get("schedule", {})
    for name in data:
        if doctor_name.lower() in name.lower():
            slots_left = random.randint(0, 8)
            if slots_left == 0:
                return f"{name}: slot hari ini sudah penuh"
            return f"{name}: tersisa {slots_left} slot antrean hari ini"
    return f"Dokter '{doctor_name}' tidak ditemukan"

def check_stock(tenant_id: str, item_name: str) -> str:
    data = DUMMY_DATA.get(tenant_id, {}).get("stock", {})
    for name, qty in data.items():
        if item_name.lower() in name.lower():
            return f"{name}: stok {qty} unit" if qty > 0 else f"{name}: stok habis"
    return f"Produk '{item_name}' tidak ditemukan"

def check_schedule(tenant_id: str, doctor_name: str) -> str:
    data = DUMMY_DATA.get(tenant_id, {}).get("schedule", {})
    for name, hours in data.items():
        if doctor_name.lower() in name.lower():
            return f"{name}: {hours}"
    return f"Dokter '{doctor_name}' tidak ditemukan"

def check_listing_status(tenant_id: str, property_name: str) -> str:
    data = DUMMY_DATA.get(tenant_id, {}).get("listing_status", {})
    for name, status in data.items():
        if property_name.lower() in name.lower():
            return f"{name}: {status}"
    return f"Properti '{property_name}' tidak ditemukan"

# Daftar tools per tenant - tenant mana dapet tool apa
TENANT_TOOLS = {
    "toko_elektronik": [check_stock],
    "klinik_sehat": [check_schedule],
    "agensi_properti": [check_listing_status],
}