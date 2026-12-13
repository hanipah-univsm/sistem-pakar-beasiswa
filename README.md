# Sistem Pakar Penentuan Kelayakan Penerima Beasiswa (Simulasi)

Project UTS mata kuliah **Kecerdasan Buatan (IK1303)**, Program Studi S1 Ilmu Komputer, Universitas Sapta Mandiri.

**Kelompok 2**

| Nama | NIM |
|---|---|
| Erma Yanti | 240111069 |
| Hanifah | 240111089 |
| Ifendi | 240111333 |

> Sistem ini adalah simulasi untuk media belajar. Hasilnya bukan keputusan resmi pemberian beasiswa.

## Ringkasan

- **Strategi inferensi:** forward chaining, ditulis sendiri tanpa library sistem pakar.
- **Basis pengetahuan:** 13 fakta dasar, 12 kesimpulan (8 antara, 4 akhir), 26 aturan JIKA–MAKA (10 aturan berantai), disusun dari enam artikel jurnal tentang seleksi penerima beasiswa.
- **Hasil akhir:** Layak, Dipertimbangkan, Tidak layak, atau Gugur administrasi. Jika data penting tidak diketahui, sistem menyatakan tidak dapat menyimpulkan.
- **Fasilitas penjelasan:** "Mengapa?" (ketik `m` saat ditanya), "Bagaimana?" (pohon pembuktian), dan jejak setiap siklus inferensi.

## Cara menjalankan

Butuh Python 3, tanpa library tambahan.

```bash
python sistem_pakar_beasiswa.py          # konsultasi interaktif
python sistem_pakar_beasiswa.py --uji    # menjalankan skenario uji T1–T8
```

Di Google Colab: tempel isi `sistem_pakar_beasiswa.py` ke satu sel dan jalankan, lalu panggil `konsultasi()` atau `jalankan_pengujian()` di sel berikutnya.

## Hasil pengujian

| Uji | Diharapkan | Hasil sistem | Status |
|---|---|---|---|
| T1 | Layak | Layak | Sesuai |
| T2 | Dipertimbangkan | Dipertimbangkan | Sesuai |
| T3 | Tidak layak | Tidak layak | Sesuai |
| T4 | Gugur administrasi | Gugur administrasi | Sesuai |
| T5 | Layak | Layak | Sesuai |
| T6 | Dipertimbangkan | Dipertimbangkan | Sesuai |
| T7 | Dipertimbangkan | Dipertimbangkan | Sesuai |
| T8 | Tidak dapat menyimpulkan | Tidak dapat menyimpulkan | Sesuai |

## Sumber pengetahuan

1. Suryanto, A. A., Gernowo, R., & Widodo, A. (2017). Implementasi Metode MADM dan SAW dalam Pendukung Keputusan Seleksi Beasiswa Bantuan Biaya Pendidikan. *Prosiding Seminar Nasional Inovasi Teknologi*, UN PGRI Kediri, 251–259.
2. Andani, S. R., & Wibowo, S. (2018). Sistem Pendukung Keputusan dalam Menentukan Penerima Beasiswa dengan Fuzzy Sugeno. *TECHSI*, 10(1), 64–79. https://doi.org/10.29103/techsi.v10i1.580
3. Farma, T. A., Yuhandri, & Nurcahyo, G. W. (2023). Sistem Pakar Menggunakan Metode Forward Chaining untuk Identifikasi Penerimaan Beasiswa. *RJoCS*, 9(2), 143–153.
4. Ramli, N. R., Derta, S., Ilmi, D., & Musril, H. A. (2026). Perancangan Sistem Pakar Beasiswa di SMKN 4 Payakumbuh Menggunakan Metode Forward Chaining. *Jurnal MISI*, 9(1), 11–19.
5. Laura, & Lizar, Y. (2026). Sistem Pendukung Keputusan Seleksi Penerima Beasiswa KIP Kuliah Menggunakan Metode SAW. *JITC*, 2(1).
6. Bustami. (2013). Sistem Pendukung Keputusan Pemilihan Mahasiswa Penerima Beasiswa Menggunakan Metode TOPSIS. *TECHSI*, 5(1). https://doi.org/10.29103/techsi.v5i1.141
