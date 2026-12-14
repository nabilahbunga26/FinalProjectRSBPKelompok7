# Dokumentasi Hasil Kueri Vital

**Dibuat:** 14 Desember 2026  
**Graph:** Neo4j Aura  
**Periode profil:** Snapshot 6–7 Desember 2026  
**Sekolah:** snapshot GeoPortal Dapodik (3.683 titik)  
**Penduduk:** BPS 2026

Folder ini memuat ringkasan serta CSV berisi **seluruh baris hasil Neo4j**. Nama kolom CSV mengikuti alias hasil Cypher. Pada 14 Desember 2026, Q1–Q8 dijalankan langsung di Neo4j Aura Studio melalui editor Query, menggunakan periode profil di atas. Hasil ditampilkan sebagai tabel dan diekspor ke CSV.

| Kueri | Anggota | Pertanyaan | Baris | Hasil lengkap | Query Cypher |
|---|---|---|---:|---|---|
| Q1 | Nabilah | Murid SMA per sekolah dibanding rerata provinsi | 38 | [q01_nabilah.csv](q01_nabilah.csv) | [Q1](../laporan/Laporan_FP_Kelompok7/cypher/q01_nabilah.cypher) |
| Q2 | Nabilah | Murid SMA+SMK per 1.000 penduduk terendah | 38 | [q02_nabilah.csv](q02_nabilah.csv) | [Q2](../laporan/Laporan_FP_Kelompok7/cypher/q02_nabilah.cypher) |
| Q3 | Jeihan | Beban guru SMA tertinggi beserta konteks kategori dan mutu rendah | 10 | [q03_jeihan.csv](q03_jeihan.csv) | [Q3](../laporan/Laporan_FP_Kelompok7/cypher/q03_jeihan.cypher) |
| Q4 | Jeihan | Rasio murid SMK:SMA paling berbeda dari rasio provinsi | 10 | [q04_jeihan.csv](q04_jeihan.csv) | [Q4](../laporan/Laporan_FP_Kelompok7/cypher/q04_jeihan.cypher) |
| Q5 | Angela | Klasifikasi prioritas SMA dan indikator pemicu | 38 | [q05_angela.csv](q05_angela.csv) | [Q5](../laporan/Laporan_FP_Kelompok7/cypher/q05_angela.cypher) |
| Q6 | Angela | Murid di sekolah bermutu rendah per wilayah | 38 | [q06_angela.csv](q06_angela.csv) | [Q6](../laporan/Laporan_FP_Kelompok7/cypher/q06_angela.cypher) |
| Q7 | Callista | Ketergantungan pada sekolah swasta dan mutu terlapor | 38 | [q07_callista.csv](q07_callista.csv) | [Q7](../laporan/Laporan_FP_Kelompok7/cypher/q07_callista.cypher) |
| Q8 | Callista | 20 sekolah negeri terpadat di wilayah prioritas | 20 | [q08_callista.csv](q08_callista.csv) | [Q8](../laporan/Laporan_FP_Kelompok7/cypher/q08_callista.cypher) |

## Ringkasan hasil

### Q1 · Nabilah — Murid per sekolah

Acuan SMA provinsi tertimbang: **366,0 murid/sekolah**. Lima tertinggi: Kabupaten Kediri **652,6**, Kabupaten Madiun **637,2**, Kabupaten Nganjuk **633,5**, Kabupaten Magetan **618,7**, Kabupaten Situbondo **602,9**. Lima terbawah: Kabupaten Bangkalan **255,6**, Kabupaten Probolinggo **197,7**, Kabupaten Sumenep **168,9**, Kabupaten Pamekasan **168,1**, Kabupaten Sampang **153,4**.

### Q2 · Nabilah — Murid per 1.000 penduduk

Lima terendah: Kabupaten Sumenep **17,5**, Kabupaten Sampang **21,3**, Kabupaten Lumajang **21,7**, Kabupaten Blitar **21,9**, Kabupaten Probolinggo **22,9**. Denominator memakai data penduduk BPS 2026.

### Q3 · Jeihan — Beban guru SMA

Acuan provinsi **15,8 murid/guru**. Seluruh 10 hasil teratas:

| Wilayah | Murid/guru | Kategori | Murid di sekolah mutu rendah |
|---|---:|---|---:|
| Kabupaten Situbondo | 20,5 | Prioritas tinjauan | 1.204 |
| Kabupaten Nganjuk | 18,8 | Prioritas tinjauan | 409 |
| Kabupaten Madiun | 18,6 | Prioritas tinjauan | 0 |
| Kabupaten Tulungagung | 18,6 | Prioritas tinjauan | 154 |
| Kabupaten Magetan | 18,6 | Prioritas tinjauan | 0 |
| Kota Blitar | 18,4 | Prioritas tinjauan | 0 |
| Kota Kediri | 17,8 | Prioritas tinjauan | 130 |
| Kabupaten Trenggalek | 17,7 | Prioritas tinjauan | 87 |
| Kabupaten Kediri | 17,6 | Prioritas tinjauan | 441 |
| Kabupaten Sidoarjo | 17,6 | Prioritas tinjauan | 633 |

### Q4 · Jeihan — Rasio murid SMK:SMA

Rasio provinsi **1,45**. Lima selisih mutlak terbesar: Kabupaten Pacitan (**1,40**, SMK dominan), Kabupaten Sumenep (**0,98**, SMA dominan), Kota Blitar (**0,96**, SMK dominan), Kabupaten Ngawi (**0,73**, SMK dominan), Kabupaten Pasuruan (**0,71**, SMK dominan). Seluruh 10 hasil dan rata-rata bintang SMK ada di CSV.

### Q5 · Angela — Klasifikasi kapasitas SMA

Dari 38 wilayah: **23 Prioritas tinjauan**, **8 Perlu ditinjau**, **7 Pemantauan**. Prioritas tinjauan berarti rasio murid/sekolah dan murid/guru sama-sama di atas acuan provinsi tertimbang. CSV mencatat kedua rasio, acuannya, kategori, dan alasan untuk tiap wilayah.

### Q6 · Angela — Murid di sekolah bermutu rendah

Mutu rendah: Bintang 1–2 atau akreditasi C/belum/tidak terakreditasi. Lima murid terdampak terbanyak: Kota Surabaya **21.398**, Kabupaten Jember **13.824**, Kabupaten Malang **10.882**, Kabupaten Bangkalan **8.901**, Kabupaten Sampang **8.052**.

### Q7 · Callista — Ketergantungan pada swasta

Lima porsi murid swasta terbesar: Kabupaten Sidoarjo **70,9%** (39 sekolah swasta bermutu rendah), Kabupaten Sampang **69,8%** (95), Kabupaten Malang **69,2%** (69), Kabupaten Pamekasan **67,8%** (76), Kabupaten Jombang **60,3%** (28). CSV memuat juga porsi sekolah swasta dan rata-rata bintangnya.

### Q8 · Callista — Sekolah negeri terpadat di wilayah prioritas

Lima teratas: SMKN 1 Boyolangu, Kabupaten Tulungagung (**2.583 murid**); SMKN 5 Surabaya (**2.575**); SMKN 4 Malang (**2.559**); SMKN 2 Surabaya (**2.557**); SMKN 1 Bandung, Kabupaten Tulungagung (**2.541**). Seluruh 20 hasil beserta NPSN, jenjang, akreditasi, bintang, dan kategori ada di CSV.

## Catatan pembacaan

- Q1 memakai total murid SMA ÷ total sekolah SMA provinsi sebagai acuan tertimbang.
- Q2 menghitung (murid SMA + murid SMK) ÷ penduduk BPS × 1.000.
- Q3 dan Q4 hanya mengembalikan 10 hasil sesuai urutan kueri; Q8 hanya mengembalikan 20 sekolah. Tidak tercantum berarti di luar batas hasil, bukan otomatis nol.
- Q5 memakai jenjang **SMA**, nilai default halaman web. Klasifikasi adalah hasil aturan indikator, bukan rekomendasi kebijakan resmi.
- Q6–Q8 menggunakan data sekolah GeoPortal. Snapshot murid/guru dan peta tidak diambil pada waktu yang sama; validasi sumber tetap diperlukan.

## Menjalankan ulang di Neo4j

1. Buka Neo4j Aura Studio, pilih database yang berisi graph EduGraph.
2. Buka **Query** dan jalankan file Cypher Q1–Q8 yang ditautkan pada tabel di atas, satu per satu.
3. Untuk Q1, Q2, Q3, Q5, dan Q8, gunakan periode `Snapshot 6-7 Desember 2026`. Untuk Q2 gunakan tahun penduduk `2026`; untuk Q5 pilih jenjang `SMA`.
4. Setelah setiap hasil selesai, gunakan **Download → Download CSV**, lalu simpan dengan nama file yang tercantum di tabel.

Kueri Q1–Q8 hanya membaca graph dan menghasilkan tabel; tidak menambah atau mengubah node maupun relasi.
