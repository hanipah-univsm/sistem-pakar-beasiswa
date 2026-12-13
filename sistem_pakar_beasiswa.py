"""
Sistem Pakar Penentuan Kelayakan Penerima Beasiswa (Simulasi)
Project UTS Kecerdasan Buatan (IK1303)

Strategi inferensi : forward chaining (ditulis sendiri, tanpa library sistem pakar)
Antarmuka          : konsol (bisa dijalankan di terminal atau Google Colab)

Cara menjalankan:
    python sistem_pakar_beasiswa.py          -> konsultasi interaktif
    python sistem_pakar_beasiswa.py --uji    -> menjalankan skenario uji T1-T8
Di Google Colab: tempel seluruh kode ke satu sel, lalu panggil konsultasi()
atau jalankan_pengujian() di sel berikutnya.

CATATAN: ini simulasi untuk media belajar. Hasilnya BUKAN keputusan resmi
pemberian beasiswa; keputusan tetap ada pada panitia seleksi.
"""

import sys

# =============================================================================
# 1. BASIS PENGETAHUAN (terpisah dari mesin inferensi)
# =============================================================================

# Fakta dasar: diperoleh dari jawaban pengguna
FAKTA = {
    "F01": "Terdaftar sebagai mahasiswa aktif",
    "F02": "Belum menerima beasiswa lain",
    "F03": "Berkas pendaftaran lengkap (KTM, KK, transkrip, surat keterangan penghasilan)",
    "F04": "IPK lebih dari 3,50",
    "F05": "IPK lebih dari 2,75 sampai 3,50",
    "F06": "IPK 2,75 atau kurang",
    "F07": "Memiliki prestasi non-akademik minimal tingkat provinsi",
    "F08": "Penghasilan orang tua kurang dari Rp2.000.000 per bulan",
    "F09": "Penghasilan orang tua Rp2.000.000 sampai Rp3.500.000 per bulan",
    "F10": "Penghasilan orang tua lebih dari Rp3.500.000 per bulan",
    "F11": "Jumlah tanggungan orang tua 4 orang atau lebih",
    "F12": "Orang tua tidak berpenghasilan tetap (tidak bekerja atau buruh harian)",
    "F13": "Kondisi rumah sederhana atau kurang layak",
}

# Kesimpulan antara (K) dan kesimpulan akhir (H)
KESIMPULAN = {
    "K1": "Syarat administrasi terpenuhi",
    "K2": "Kondisi akademik sangat baik",
    "K3": "Kondisi akademik cukup",
    "K4": "Kondisi akademik kurang",
    "K5": "Kondisi ekonomi sangat membutuhkan",
    "K6": "Kondisi ekonomi membutuhkan",
    "K7": "Kondisi ekonomi mampu",
    "K8": "Syarat administrasi tidak terpenuhi",
    "H1": "LAYAK menerima beasiswa",
    "H2": "DIPERTIMBANGKAN (masuk daftar cadangan)",
    "H3": "TIDAK LAYAK menerima beasiswa",
    "H4": "GUGUR pada seleksi administrasi",
}

SARAN = {
    "H1": "Diusulkan sebagai penerima beasiswa. Lanjutkan ke verifikasi berkas "
          "dan wawancara/survei oleh panitia.",
    "H2": "Masuk daftar cadangan. Panitia menilai ulang lewat wawancara atau "
          "survei bila kuota masih tersedia.",
    "H3": "Belum memenuhi kriteria beasiswa ini. Pertimbangkan beasiswa lain "
          "yang kriterianya lebih sesuai.",
    "H4": "Lengkapi syarat administrasi terlebih dahulu (status aktif, berkas, "
          "dan tidak sedang menerima beasiswa lain).",
}

# Aturan IF-THEN. Awalan "!" berarti BUKAN (fakta dasar itu dijawab TIDAK).
ATURAN = [
    # --- Administrasi ---
    {"id": "R01", "jika": ["F01", "F02", "F03"], "maka": "K1"},
    {"id": "R02", "jika": ["!F01"], "maka": "K8"},
    {"id": "R03", "jika": ["!F02"], "maka": "K8"},
    {"id": "R04", "jika": ["!F03"], "maka": "K8"},
    # --- Akademik ---
    {"id": "R05", "jika": ["F04"], "maka": "K2"},
    {"id": "R06", "jika": ["F05", "F07"], "maka": "K2"},
    {"id": "R07", "jika": ["F05", "!F07"], "maka": "K3"},
    {"id": "R08", "jika": ["F06"], "maka": "K4"},
    # --- Ekonomi ---
    {"id": "R09", "jika": ["F08", "F11"], "maka": "K5"},
    {"id": "R10", "jika": ["F08", "F12"], "maka": "K5"},
    {"id": "R11", "jika": ["F08", "!F11", "!F12"], "maka": "K6"},
    {"id": "R12", "jika": ["F09", "F11"], "maka": "K6"},
    {"id": "R13", "jika": ["F09", "F12"], "maka": "K6"},
    {"id": "R14", "jika": ["F09", "F13"], "maka": "K6"},
    {"id": "R15", "jika": ["F09", "!F11", "!F12", "!F13"], "maka": "K7"},
    {"id": "R16", "jika": ["F10"], "maka": "K7"},
    # --- Keputusan akhir (aturan berantai: memakai kesimpulan K) ---
    {"id": "R17", "jika": ["K1", "K2", "K5"], "maka": "H1"},
    {"id": "R18", "jika": ["K1", "K2", "K6"], "maka": "H1"},
    {"id": "R19", "jika": ["K1", "K3", "K5"], "maka": "H1"},
    {"id": "R20", "jika": ["K1", "K2", "K7"], "maka": "H2"},
    {"id": "R21", "jika": ["K1", "K3", "K6"], "maka": "H2"},
    {"id": "R22", "jika": ["K1", "K4", "K5"], "maka": "H2"},
    {"id": "R23", "jika": ["K1", "K3", "K7"], "maka": "H3"},
    {"id": "R24", "jika": ["K1", "K4", "K6"], "maka": "H3"},
    {"id": "R25", "jika": ["K1", "K4", "K7"], "maka": "H3"},
    {"id": "R26", "jika": ["K8"], "maka": "H4"},
]

# Pertanyaan ke pengguna. Jenis "yt" = ya/tidak; jenis "pilihan" = pilih satu.
PERTANYAAN = [
    {"id": "Q1", "jenis": "yt", "fakta": "F01",
     "teks": "Apakah Anda terdaftar sebagai mahasiswa aktif semester ini?"},
    {"id": "Q2", "jenis": "yt", "fakta": "F02",
     "teks": "Apakah Anda BELUM menerima beasiswa lain saat ini?"},
    {"id": "Q3", "jenis": "yt", "fakta": "F03",
     "teks": "Apakah berkas pendaftaran Anda sudah lengkap?"},
    {"id": "Q4", "jenis": "pilihan", "teks": "Berapa IPK Anda saat ini?",
     "opsi": [("Lebih dari 3,50", "F04"), ("Lebih dari 2,75 sampai 3,50", "F05"),
              ("2,75 atau kurang", "F06"), ("Tidak tahu / belum ada", None)]},
    {"id": "Q5", "jenis": "yt", "fakta": "F07",
     "teks": "Apakah Anda punya prestasi non-akademik minimal tingkat provinsi?"},
    {"id": "Q6", "jenis": "pilihan", "teks": "Berapa penghasilan orang tua per bulan?",
     "opsi": [("Kurang dari Rp2.000.000", "F08"),
              ("Rp2.000.000 sampai Rp3.500.000", "F09"),
              ("Lebih dari Rp3.500.000", "F10"), ("Tidak tahu / tidak diisi", None)]},
    {"id": "Q7", "jenis": "yt", "fakta": "F11",
     "teks": "Apakah orang tua menanggung 4 orang atau lebih?"},
    {"id": "Q8", "jenis": "yt", "fakta": "F12",
     "teks": "Apakah orang tua tidak berpenghasilan tetap (tidak bekerja/buruh harian)?"},
    {"id": "Q9", "jenis": "yt", "fakta": "F13",
     "teks": "Apakah kondisi rumah keluarga sederhana atau kurang layak?"},
]


def nama(kode):
    """Teks keterangan untuk sebuah kode fakta atau kesimpulan."""
    return FAKTA.get(kode) or KESIMPULAN.get(kode, kode)


def tulis_syarat(syarat):
    return "BUKAN " + syarat[1:] if syarat.startswith("!") else syarat


def tulis_aturan(r):
    return f"{r['id']}: JIKA {' DAN '.join(tulis_syarat(s) for s in r['jika'])} MAKA {r['maka']}"


# =============================================================================
# 2. MESIN INFERENSI (forward chaining) + FASILITAS PENJELASAN
# =============================================================================

class SistemPakar:
    def __init__(self, jawaban_otomatis=None, tampilkan=True):
        self.memori = {}          # memori kerja: {kode: True/False}
        self.bukti = {}           # {kesimpulan: aturan yang membuktikannya}
        self.jejak = []           # urutan aturan yang dieksekusi (per siklus)
        self.jawaban_otomatis = jawaban_otomatis   # untuk pengujian otomatis
        self.tampilkan = tampilkan
        self.jumlah_pertanyaan = 0

    # ---------- akuisisi fakta dari pengguna ----------
    def jelaskan_mengapa(self, q):
        """Fasilitas 'Mengapa?': aturan mana yang memakai jawaban pertanyaan ini."""
        kode = [q["fakta"]] if q["jenis"] == "yt" else [f for _, f in q["opsi"] if f]
        print("   Jawaban ini dipakai pada aturan berikut:")
        for r in ATURAN:
            if any(s.lstrip("!") in kode for s in r["jika"]):
                print("     " + tulis_aturan(r))

    def tanya(self, q):
        self.jumlah_pertanyaan += 1
        if self.jawaban_otomatis is not None:          # mode pengujian
            return self.jawaban_otomatis[q["id"]]
        if q["jenis"] == "pilihan":
            print(q["teks"])
            for i, (teks, _) in enumerate(q["opsi"], 1):
                print(f"   {i}. {teks}")
            sah = [str(i) for i in range(1, len(q["opsi"]) + 1)]
            petunjuk = f"Pilih 1-{len(q['opsi'])} (m = mengapa ditanya?): "
        else:
            sah, petunjuk = ["y", "t"], q["teks"] + " (y/t/m) "
        while True:
            j = input(petunjuk).strip().lower()
            if j == "m":
                self.jelaskan_mengapa(q)
            elif j in sah:
                return j
            else:
                print("   Jawaban tidak dikenali, coba lagi.")

    def kumpulkan_fakta(self):
        for q in PERTANYAAN:
            j = self.tanya(q)
            if q["jenis"] == "yt":
                self.memori[q["fakta"]] = (j == "y")
            else:
                dipilih = q["opsi"][int(j) - 1][1]
                if dipilih is None:        # "tidak tahu": tidak ada fakta yang ditambahkan
                    continue
                for _, f in q["opsi"]:
                    if f:
                        self.memori[f] = (f == dipilih)

    # ---------- forward chaining ----------
    def cocok(self, syarat):
        if syarat.startswith("!"):
            return self.memori.get(syarat[1:]) is False   # harus diketahui TIDAK
        return self.memori.get(syarat) is True

    def inferensi(self):
        """Ulangi: cari aturan yang semua syaratnya terpenuhi dan belum pernah
        dieksekusi, eksekusi aturan pertama (resolusi konflik: urutan aturan),
        tambahkan kesimpulannya ke memori kerja. Berhenti jika tidak ada lagi."""
        sudah = set()
        siklus = 0
        while True:
            agenda = [r for r in ATURAN
                      if r["id"] not in sudah and all(self.cocok(s) for s in r["jika"])]
            if not agenda:
                break
            r = agenda[0]
            siklus += 1
            sudah.add(r["id"])
            if r["maka"] not in self.memori:
                self.memori[r["maka"]] = True
                self.bukti[r["maka"]] = r
            self.jejak.append((siklus, [a["id"] for a in agenda], r))

    def hasil(self):
        return [k for k in ("H1", "H2", "H3", "H4") if self.memori.get(k)]

    # ---------- fasilitas penjelasan 'Bagaimana?' ----------
    def jelaskan_bagaimana(self, kode, tingkat=0):
        jarak = "   " * tingkat
        if kode in self.bukti:
            r = self.bukti[kode]
            print(f"{jarak}{kode} ({nama(kode)}) <- {r['id']}")
            for s in r["jika"]:
                self.jelaskan_bagaimana(s, tingkat + 1)
        else:
            kode_asli = kode.lstrip("!")
            jawaban = "YA" if self.memori.get(kode_asli) else "TIDAK"
            print(f"{jarak}{kode_asli} ({nama(kode_asli)}): dijawab {jawaban} oleh pengguna")

    def tampilkan_jejak(self):
        print("\nJejak forward chaining:")
        for siklus, agenda, r in self.jejak:
            print(f"  Siklus {siklus}: aturan cocok {agenda} -> eksekusi {r['id']}, "
                  f"tambah {r['maka']} ({nama(r['maka'])})")

    def jalankan(self):
        self.kumpulkan_fakta()
        self.inferensi()
        return self.hasil()


# =============================================================================
# 3. ANTARMUKA
# =============================================================================

def konsultasi():
    print("=" * 64)
    print(" SISTEM PAKAR KELAYAKAN PENERIMA BEASISWA (SIMULASI)")
    print(" Hasil sistem ini bukan keputusan resmi pemberian beasiswa.")
    print(" Ketik 'm' saat ditanya untuk melihat alasan pertanyaan.")
    print("=" * 64)
    sp = SistemPakar()
    hasil = sp.jalankan()
    sp.tampilkan_jejak()
    print("-" * 64)
    if not hasil:
        print("Sistem TIDAK DAPAT MENYIMPULKAN dari jawaban Anda.")
        print("Penyebab: data penting (IPK atau penghasilan orang tua) belum diketahui,")
        print("sehingga tidak ada aturan keputusan yang terpenuhi.")
        diketahui = [k for k in KESIMPULAN if sp.memori.get(k)]
        if diketahui:
            print("Yang sudah dapat disimpulkan:", ", ".join(f"{k} ({nama(k)})" for k in diketahui))
        return sp
    for h in hasil:
        print(f"Hasil  : {nama(h)}")
        print(f"Saran  : {SARAN[h]}")
        print("\nBagaimana kesimpulan ini didapat?")
        sp.jelaskan_bagaimana(h)
    print("-" * 64)
    print("Catatan: simulasi untuk media belajar, bukan keputusan resmi.")
    return sp


# Skenario uji: jawaban Q1-Q9 ("y"/"t" atau nomor pilihan)
SKENARIO = [
    ("T1", "IPK > 3,50; penghasilan < 2 jt; tanggungan >= 4",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "1", "Q5": "t", "Q6": "1", "Q7": "y", "Q8": "t", "Q9": "t"}, ["H1"]),
    ("T2", "IPK 2,76-3,50; penghasilan 2-3,5 jt; tanggungan >= 4",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "2", "Q5": "t", "Q6": "2", "Q7": "y", "Q8": "t", "Q9": "t"}, ["H2"]),
    ("T3", "IPK <= 2,75; penghasilan > 3,5 jt",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "3", "Q5": "t", "Q6": "3", "Q7": "t", "Q8": "t", "Q9": "t"}, ["H3"]),
    ("T4", "Sudah menerima beasiswa lain (data lain sangat baik)",
     {"Q1": "y", "Q2": "t", "Q3": "y", "Q4": "1", "Q5": "y", "Q6": "1", "Q7": "y", "Q8": "y", "Q9": "y"}, ["H4"]),
    ("T5", "IPK 2,76-3,50 + prestasi provinsi; penghasilan < 2 jt; ortu buruh harian",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "2", "Q5": "y", "Q6": "1", "Q7": "t", "Q8": "y", "Q9": "t"}, ["H1"]),
    ("T6", "IPK <= 2,75; penghasilan < 2 jt; tanggungan >= 4",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "3", "Q5": "t", "Q6": "1", "Q7": "y", "Q8": "t", "Q9": "t"}, ["H2"]),
    ("T7", "IPK > 3,50; penghasilan > 3,5 jt",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "1", "Q5": "t", "Q6": "3", "Q7": "t", "Q8": "t", "Q9": "t"}, ["H2"]),
    ("T8", "Penghasilan orang tua tidak diketahui",
     {"Q1": "y", "Q2": "y", "Q3": "y", "Q4": "1", "Q5": "t", "Q6": "4", "Q7": "y", "Q8": "t", "Q9": "t"}, []),
]


def jalankan_pengujian():
    print(f"{'Uji':<4}{'Diharapkan':<14}{'Hasil sistem':<14}{'Aturan dieksekusi':<42}Status")
    lulus = 0
    for kode, ket, jawaban, harapan in SKENARIO:
        sp = SistemPakar(jawaban_otomatis=jawaban, tampilkan=False)
        hasil = sp.jalankan()
        sesuai = hasil == harapan
        lulus += sesuai
        tulis = lambda h: ", ".join(h) if h else "tidak ada"
        aturan = " ".join(r["id"] for _, _, r in sp.jejak)
        print(f"{kode:<4}{tulis(harapan):<14}{tulis(hasil):<14}{aturan:<42}"
              f"{'Sesuai' if sesuai else 'TIDAK sesuai'}")
    print(f"\n{lulus} dari {len(SKENARIO)} skenario sesuai.")


if __name__ == "__main__":
    if "--uji" in sys.argv:
        jalankan_pengujian()
    else:
        konsultasi()
