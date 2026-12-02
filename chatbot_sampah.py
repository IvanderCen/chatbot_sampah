import json
import math
import os
import re
from collections import Counter
from datetime import datetime

FILE_DATASET = "dataset_sampah.json"
FILE_LOG_FALLBACK = "log_pertanyaan_gagal.txt"
ADMIN_PIN = "1234"  # PIN khusus pengelola Bank Sampah

DATA_DEFAULT = {
    "kamus_normalisasi": {
        "gmn": "bagaimana",
        "gimana": "bagaimana",
        "gk": "tidak",
        "gak": "tidak",
        "nggak": "tidak",
        "ga": "tidak",
        "bs": "bisa",
        "klau": "kalau",
        "klo": "kalau",
        "yg": "yang",
        "utk": "untuk",
        "brp": "berapa",
        "sekilo": "per kilo",
        "kg": "kilo",
        "kilogram": "kilo",
        "min": "admin",
        "makasih": "terima kasih",
        "thx": "terima kasih",
        "dmn": "di mana",
        "dimana": "di mana",
        "kresek": "kantong plastik",
        "beling": "botol kaca"
    },
    "database_sampah": {
        "kardus mi instan": ["Anorganik (Kertas/Karton)", "Rp1.500 - Rp2.000 / kg", "Lepas selotip plastik lalu lipat rapi."],
        "kardus": ["Anorganik (Kertas/Karton)", "Rp1.500 - Rp2.000 / kg", "Pastikan dalam kondisi kering dan dilipat."],
        "botol plastik bening": ["Anorganik (Plastik PET)", "Rp3.000 - Rp3.500 / kg", "Lepas label merek, pisahkan tutup, dan pipihkan."],
        "botol plastik": ["Anorganik (Plastik PET)", "Rp2.500 - Rp3.500 / kg", "Kosongkan isi, bilas ringan, dan pipihkan."],
        "kantong plastik": ["Anorganik (Plastik HDPE/LDPE)", "Rp1.000 - Rp1.500 / kg", "Pastikan plastik bersih dan tidak terkena minyak."],
        "kaleng bekas": ["Anorganik (Logam)", "Rp1.800 - Rp2.500 / kg", "Cuci bersih bagian dalam, keringkan, lalu setor ke Bank Sampah."],
        "kaleng sarden": ["Anorganik (Logam)", "Rp1.800 - Rp2.500 / kg", "Cuci bersih sisa saus agar tidak berbau."],
        "kaleng aluminium": ["Anorganik (Logam)", "Rp10.000 - Rp12.000 / kg", "Bilas dan remukkan agar hemat tempat."],
        "botol kaca": ["Anorganik (Kaca)", "Rp500 - Rp1.000 / kg", "Pastikan botol masih utuh (tidak pecah) dan bersih."],
        "kertas koran": ["Anorganik (Kertas)", "Rp1.500 - Rp2.000 / kg", "Tumpuk rapi dan jaga agar tidak basah."],
        "minyak jelantah": ["Limbah Cair Daur Ulang", "Rp4.000 - Rp5.000 / liter", "Saring ampasnya dan simpan dalam botol tertutup."],
        "sisa nasi": ["Organik", "Tidak ditabung (Olah Kompos)", "Olah menjadi pupuk kompos atau pakan maggot."],
        "sisa sayuran": ["Organik", "Tidak ditabung (Olah Kompos)", "Dapat dicacah untuk komposter rumah tangga."],
        "baterai bekas": ["Limbah B3 Rumah Tangga", "Tidak ditabung", "Simpan di wadah kering khusus B3, jangan dibakar."],
        "bungkus kopi sachet": ["Residu (Multilayer)", "Tidak ditabung", "Buang ke tempat sampah residu atau jadikan ecobrick."],
        "popok bekas": ["Residu", "Tidak ditabung", "Bersihkan kotoran lalu bungkus rapat ke tempat sampah residu."]
    },
    "dataset_intent": {
        "sapaan": [
            "halo", "halo admin", "hai bot", "selamat pagi", "selamat siang",
            "selamat sore", "assalamualaikum", "permisi mau tanya"
        ],
        "perpisahan": [
            "terima kasih", "terima kasih banyak infonya", "oke siap terima kasih",
            "sampai jumpa", "dadah", "cukup sekian infonya"
        ],
        "cek_kategori_sampah": [
            "kardus mi instan masuk sampah apa",
            "kalau kaleng sarden termasuk kategori sampah apa ya",
            "sampah kaleng bekas buang di mana",
            "botol kaca kecap masuk jenis sampah anorganik ya",
            "sisa nasi dan sayur masuk sampah organik bukan",
            "baterai bekas termasuk limbah b3 atau bukan",
            "bungkus kopi sachet masuk kategori sampah apa",
            "apakah popok bekas termasuk sampah residu",
            "kantong plastik masuk golongan sampah apa"
        ],
        "panduan_cara_pilah": [
            "bagaimana cara membersihkan botol plastik sebelum disetor",
            "apakah kardus perlu dilipat dulu sebelum dibawa",
            "cara menyiapkan kaleng minuman biar bisa ditabung bagaimana",
            "label merek pada botol air mineral harus dilepas tidak",
            "bagaimana cara memilah sampah dari rumah yang benar"
        ],
        "edukasi_pengolahan": [
            "sisa sayuran dapur enaknya diapain ya",
            "cara buang baterai bekas yang aman bagaimana",
            "bagaimana cara mengolah sampah organik di rumah",
            "minyak jelantah bekas gorengan dibuang ke mana biar tidak mampet",
            "cara bikin kompos dari daun kering bagaimana"
        ],
        "tanya_jenis_sampah": [
            "sampah apa saja yang bisa disetor ke bank sampah",
            "jenis sampah apa yang diterima di sini",
            "apakah minyak jelantah diterima di bank sampah",
            "barang elektronik rusak bisa disetor tidak",
            "sampah plastik dan kertas apa saja yang diterima",
            "kalau bungkus kopi sachet bisa disetor tidak"
        ],
        "harga_sampah": [
            "berapa harga kardus bekas per kilo",
            "botol plastik bening dihargai berapa per kilo sekarang",
            "daftar harga sampah terbaru berapa ya",
            "harga jual kaleng aluminium per kilo berapa",
            "per kilo kertas koran laku berapa di bank sampah",
            "berapa harga minyak jelantah per liter"
        ],
        "jadwal_operasional": [
            "bank sampah buka hari apa saja",
            "jam berapa layanan penimbangan tutup",
            "besok bank sampah buka tidak ya",
            "jadwal setor dan penimbangan sampah hari apa",
            "jam operasional pelayanan nasabah kapan"
        ],
        "lokasi_bank_sampah": [
            "alamat bank sampahnya di mana ya",
            "titik kumpul setor sampah sebelah mana",
            "lokasi penimbangan bank sampah ada di jalan apa",
            "di mana tempat menyetor sampah terpilah"
        ],
        "pendaftaran_nasabah": [
            "bagaimana cara daftar jadi nasabah",
            "syarat bikin buku tabungan sampah apa saja",
            "cara bergabung menjadi anggota bank sampah bagaimana",
            "apakah pendaftaran nasabah baru gratis"
        ],
        "cek_saldo": [
            "cara cek saldo tabungan sampah bagaimana",
            "berapa saldo saya sekarang",
            "uang hasil setor sampah saya sudah masuk belum",
            "bagaimana prosedur pencairan saldo tabungan"
        ]
    }
}

RESPONS_STATIS = {
    "sapaan": "Halo! Selamat datang di Asisten Virtual Bank Sampah & Pemilah Sampah. Ada yang bisa saya bantu seputar pemilahan sampah atau layanan Bank Sampah?",
    "perpisahan": "Terima kasih telah berkontribusi menjaga kebersihan lingkungan! Sampai jumpa di penyetoran sampah berikutnya.",
    "panduan_cara_pilah": (
        "Berikut panduan menyiapkan sampah sebelum disetor:\n"
        "  1. Pastikan sampah dalam keadaan bersih dan kering (bilas sisa makanan/minuman).\n"
        "  2. Lepaskan label plastik dan tutup botol jika berbeda jenis bahan.\n"
        "  3. Pipihkan botol plastik dan lipat kardus agar hemat ruang penyimpanan."
    ),
    "edukasi_pengolahan": (
        "Panduan pengelolaan limbah rumah tangga berdasarkan jenisnya:\n"
        "  - Sampah Organik (sisa sayur/buah): Dapat diolah menjadi kompos atau eco-enzyme.\n"
        "  - Minyak Jelantah: Saring dan simpan dalam botol tertutup untuk disetor ke titik pengumpulan.\n"
        "  - Limbah B3 (baterai/lampu): Pisahkan dalam wadah khusus dan jangan dicampur dengan sampah biasa."
    ),
    "tanya_jenis_sampah": (
        "Bank Sampah menerima kategori sampah terpilah berikut:\n"
        "  1. Plastik (botol PET, gelas plastik bersih, jerigen).\n"
        "  2. Kertas & Karton (kardus, koran, buku bekas, kertas HVS).\n"
        "  3. Logam (kaleng minuman, kaleng sarden bersih, besi, aluminium).\n"
        "  4. Kaca (botol kaca utuh) serta minyak jelantah.\n"
        "  *Catatan: Sampah residu seperti popok, tisu, dan kemasan sachet berlapis belum dapat ditabung."
    ),
    "jadwal_operasional": "Layanan operasional dan penimbangan Bank Sampah buka setiap hari Sabtu pukul 08.00 - 12.00 WIB (Hari Minggu dan libur nasional tutup).",
    "lokasi_bank_sampah": "Titik kumpul dan penimbangan berlokasi di Balai Warga RW setempat (sebelah Posyandu). Silakan bawa sampah yang sudah dipilah sesuai kategori.",
    "pendaftaran_nasabah": (
        "Syarat pendaftaran nasabah baru (Gratis):\n"
        "  1. Fotokopi KTP atau Kartu Keluarga (KK).\n"
        "  2. Mengisi formulir registrasi di lokasi saat jam operasional.\n"
        "  3. Membawa setoran sampah terpilah pertama untuk pembuatan buku tabungan."
    ),
    "cek_saldo": "Saldo tabungan sampah dicatat langsung oleh petugas pada buku tabungan nasabah setiap kali penimbangan. Untuk pengecekan digital, silakan tunjukkan Nomor ID Nasabah Anda kepada petugas.",
}


def muat_dataset() -> dict:
    if not os.path.exists(FILE_DATASET):
        simpan_dataset(DATA_DEFAULT)
        return DATA_DEFAULT
    with open(FILE_DATASET, "r", encoding="utf-8") as f:
        return json.load(f)


def simpan_dataset(data: dict) -> None:
    with open(FILE_DATASET, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def catat_log_fallback(pertanyaan: str, confidence: float) -> None:
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(FILE_LOG_FALLBACK, "a", encoding="utf-8") as f:
        f.write(f"[{waktu}] (Confidence: {confidence:.2f}) -> {pertanyaan}\n")


def preprocess(teks: str, kamus_norm: dict) -> list[str]:
    teks = teks.lower()
    teks = re.sub(r"[^a-z0-9\s]", " ", teks)
    tokens = teks.split()
    hasil = []
    for t in tokens:
        norm = kamus_norm.get(t, t)
        hasil.extend(norm.split())
    return hasil


def ekstrak_entity(teks_normal: str, db_sampah: dict) -> str | None:
    for objek in sorted(db_sampah.keys(), key=len, reverse=True):
        if objek in teks_normal:
            return objek
    return None


class IntentClassifierNLP:
    def __init__(self, data: dict):
        self.kamus_norm = data["kamus_normalisasi"]
        self.db_sampah = data["database_sampah"]
        self.dataset_intent = data["dataset_intent"]

        self.dokumen = []
        self.df = Counter()

        for intent, kalimat_list in self.dataset_intent.items():
            for kalimat in kalimat_list:
                tokens = preprocess(kalimat, self.kamus_norm)
                self.dokumen.append((intent, tokens))
                for kata in set(tokens):
                    self.df[kata] += 1

        self.total_dok = len(self.dokumen)
        self.default_idf = math.log((self.total_dok + 1) / 1) + 1.0
        self.idf = {
            kata: math.log((self.total_dok + 1) / (freq + 1)) + 1.0
            for kata, freq in self.df.items()
        }
        self.vektor_latih = [
            (intent, self._hitung_tfidf(tokens)) for intent, tokens in self.dokumen
        ]

    def _hitung_tfidf(self, tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        panjang = len(tokens) or 1
        vektor = {}
        for kata, jumlah in tf.items():
            bobot_idf = self.idf.get(kata, self.default_idf)
            vektor[kata] = (jumlah / panjang) * bobot_idf
        return vektor

    @staticmethod
    def _cosine_similarity(v1: dict[str, float], v2: dict[str, float]) -> float:
        kata_sama = set(v1.keys()) & set(v2.keys())
        dot = sum(v1[k] * v2[k] for k in kata_sama)
        norm1 = math.sqrt(sum(val ** 2 for val in v1.values()))
        norm2 = math.sqrt(sum(val ** 2 for val in v2.values()))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def prediksi(self, teks_pengguna: str, threshold: float = 0.35) -> tuple[str, float, str | None]:
        tokens = preprocess(teks_pengguna, self.kamus_norm)
        teks_normal = " ".join(tokens)
        entity = ekstrak_entity(teks_normal, self.db_sampah)
        vektor_input = self._hitung_tfidf(tokens)

        skor_terbaik_per_intent = {}
        for intent, vek_latih in self.vektor_latih:
            skor = self._cosine_similarity(vektor_input, vek_latih)
            if skor > skor_terbaik_per_intent.get(intent, 0.0):
                skor_terbaik_per_intent[intent] = skor

        intent_terpilih = max(skor_terbaik_per_intent, key=skor_terbaik_per_intent.get)
        confidence = skor_terbaik_per_intent[intent_terpilih]

        if confidence < threshold:
            return "nlu_fallback", confidence, entity
        return intent_terpilih, confidence, entity


def hasilkan_respons(intent: str, entity: str | None, db_sampah: dict) -> str:
    if intent == "nlu_fallback":
        return (
            "Maaf, saya belum memahami pertanyaan Anda. Saya hanya dapat membantu "
            "informasi seputar cara memilah sampah, jenis sampah, harga, jadwal, dan layanan Bank Sampah."
        )

    if intent == "cek_kategori_sampah":
        if entity and entity in db_sampah:
            kategori, _, saran = db_sampah[entity]
            return f"Barang '{entity}' termasuk kategori sampah {kategori}.\n  Saran penanganan: {saran}"
        return "Silakan sebutkan nama barang spesifiknya (contoh: botol plastik, kardus, kaleng sarden, atau sisa sayur) agar saya bisa menentukan kategorinya."

    if intent == "harga_sampah":
        if entity and entity in db_sampah:
            _, harga, _ = db_sampah[entity]
            return f"Perkiraan nilai tukar '{entity}' saat ini adalah {harga} (harga dapat berubah mengikuti kondisi pasar pengepul)."
        return (
            "Daftar perkiraan harga komoditas utama Bank Sampah:\n"
            "  - Botol Plastik Bening (PET): Rp3.000 - Rp3.500 / kg\n"
            "  - Kardus Bekas Kering: Rp1.500 - Rp2.000 / kg\n"
            "  - Kaleng Aluminium: Rp10.000 - Rp12.000 / kg\n"
            "  - Kaleng Besi/Sarden: Rp1.800 - Rp2.500 / kg\n"
            "  - Botol Kaca Utuh: Rp500 - Rp1.000 / kg"
        )

    return RESPONS_STATIS[intent]


def panel_admin(data: dict) -> bool:
    pin = input("Masukkan PIN Admin Bank Sampah: ").strip()
    if pin != ADMIN_PIN:
        print("[Akses Ditolak] PIN salah. Hanya pengelola yang dapat mengubah dataset.\n")
        return False

    perubahan = False
    while True:
        print("\n=== PANEL ADMIN PENGELOLA BANK SAMPAH ===")
        print("  1. Lihat log pertanyaan pengguna yang belum terjawab (Fallback)")
        print("  2. Tambah variasi kalimat pertanyaan baru (Intent)")
        print("  3. Tambah objek barang sampah baru (Entity, Kategori & Harga)")
        print("  4. Tambah kata singkatan / sinonim baru (Normalisasi)")
        print("  5. Keluar dari Panel Admin")
        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == "1":
            print("\n--- DAFTAR PERTANYAAN GAGAL (FALLBACK LOG) ---")
            if os.path.exists(FILE_LOG_FALLBACK):
                with open(FILE_LOG_FALLBACK, "r", encoding="utf-8") as f:
                    isi = f.read().strip()
                print(isi if isi else "(Log kosong)")
            else:
                print("(Belum ada pertanyaan gagal yang tercatat)")

        elif pilihan == "2":
            teks = input("Masukkan kalimat pertanyaan tervalidasi: ").strip()
            if not teks:
                continue
            kalimat_baru = " ".join(preprocess(teks, data["kamus_normalisasi"]))
            daftar_intent = list(data["dataset_intent"].keys())
            for idx, nama_intent in enumerate(daftar_intent, start=1):
                print(f"  {idx}. {nama_intent}")
            try:
                nomor = int(input("Pilih nomor Intent tujuan: ").strip())
                intent_tujuan = daftar_intent[nomor - 1]
                if kalimat_baru not in data["dataset_intent"][intent_tujuan]:
                    data["dataset_intent"][intent_tujuan].append(kalimat_baru)
                    simpan_dataset(data)
                    perubahan = True
                    print(f"[Sukses] '{kalimat_baru}' ditambahkan ke intent '{intent_tujuan}'.")
                else:
                    print("[Info] Kalimat tersebut sudah ada di dataset.")
            except (ValueError, IndexError):
                print("[Batal] Nomor intent tidak valid.")

        elif pilihan == "3":
            nama_barang = input("Nama objek sampah (misal: 'jerigen plastik'): ").strip().lower()
            if not nama_barang:
                continue
            kategori = input("Kategori sampah (misal: 'Anorganik (Plastik HDPE)'): ").strip()
            harga = input("Perkiraan harga (misal: 'Rp2.000 / kg' atau 'Tidak ditabung'): ").strip()
            saran = input("Saran penanganan: ").strip()
            data["database_sampah"][nama_barang] = [kategori, harga, saran]
            simpan_dataset(data)
            perubahan = True
            print(f"[Sukses] Objek '{nama_barang}' tersimpan di {FILE_DATASET}.")

        elif pilihan == "4":
            singkatan = input("Kata singkatan/gaul (misal: 'brg'): ").strip().lower()
            kata_baku = input("Arti kata baku (misal: 'barang'): ").strip().lower()
            if singkatan and kata_baku:
                data["kamus_normalisasi"][singkatan] = kata_baku
                simpan_dataset(data)
                perubahan = True
                print(f"[Sukses] Normalisasi '{singkatan}' -> '{kata_baku}' tersimpan.")

        elif pilihan == "5":
            print("Keluar dari Panel Admin.\n")
            break

    return perubahan


if __name__ == "__main__":
    data_nlp = muat_dataset()
    model = IntentClassifierNLP(data_nlp)

    print("=" * 68)
    print("CHATBOT BANK SAMPAH & PEMILAH SAMPAH (NLP INTENT RECOGNITION)")
    print("Ketik pertanyaan Anda | Ketik 'keluar' untuk mengakhiri sesi")
    print("=" * 68)

    while True:
        user_input = input("\nAnda : ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"keluar", "exit", "quit"}:
            print("Bot  : Terima kasih telah menggunakan layanan Chatbot Bank Sampah!")
            break

        # Perintah khusus pengelola yang dilindungi PIN
        if user_input.lower() == "/admin":
            if panel_admin(data_nlp):
                model = IntentClassifierNLP(data_nlp)
                print("[Sistem] Model NLP berhasil diperbarui dengan data terbaru.")
            continue

        intent, skor, entity = model.prediksi(user_input)
        jawaban = hasilkan_respons(intent, entity, data_nlp["database_sampah"])

        # Catat otomatis ke file log jika chatbot tidak memahami pertanyaan
        if intent == "nlu_fallback":
            catat_log_fallback(user_input, skor)

        print(f"[NLP Debug -> Intent: {intent} | Confidence: {skor:.2f} | Entity: {entity or '-'}]")
        print(f"Bot  : {jawaban}")