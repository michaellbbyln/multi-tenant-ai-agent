# test_agent.py
from rag_agent import answer_question

# result = answer_question("toko_elektronik", "Apakah TV LED 42 inch masih ada stok?")
# print(result)

# result2 = answer_question("klinik_sehat", "Apa kebijakan cuti klinik ini?")
# print(result2)

# result3 = answer_question("klinik_sehat", "Dokter Budi praktik jam berapa?")
# print(result3)

result = answer_question("klinik_sehat", "Masih ada slot antrean buat dr. Budi Santoso hari ini?")
print(result)

# result4 = answer_question("agensi_properti", "Apakah Rumah Dago Asri masih tersedia?")
# print(result4)