# Handoff: Kueri Vital per Anggota

Pengumpulan laporan: **Senin, 14 Desember 2026 pukul 22.00 WIB**. Demo minggu ke-16: setiap anggota menjalankan Neo4j dan aplikasi di laptop sendiri, lalu menjelaskan atau mengubah kuerinya secara live.

Ketentuan dosen untuk setiap anggota: **2 kueri vital**, masing-masing menjawab satu pertanyaan bisnis/kebijakan dan menghasilkan pengetahuan yang tidak terlihat langsung dari data mentah (agregasi, pola, inferensi, rekomendasi). Laporan memuat Cypher dan screenshot hasil dari web.

---

## 1. Masalah utama: kueri di kode belum sesuai slide "Pertanyaan Kebijakan per Anggota"

Kueri yang ada di kode masih mengikuti rancangan lama: setiap anggota punya **satu kueri yang dijalankan dua kali** (SMA dan SMK). Slide PPT berisi pertanyaan yang berbeda. Yang dinilai adalah kueri milik masing-masing, jadi kode perlu disamakan dengan slide.

| Anggota (klaster) | Kueri di slide PPT | Kondisi di kode sekarang | Yang perlu dikerjakan |
|---|---|---|---|
| **Nabilah** (A) | **Q1** Kab/kota dengan murid per sekolah tertinggi dibanding rata-rata provinsi | Q1 sudah ada (murid per sekolah SMA, 10 teratas), tapi belum dibandingkan dengan rata-rata provinsi | Tambahkan kolom pembanding/selisih terhadap rata-rata provinsi |
| | **Q2** Murid SMA+SMK per 1.000 penduduk paling rendah | Q2 di kode = Q1 untuk SMK (duplikat) | **Butuh data penduduk per kab/kota** (belum ada, lihat bagian 3). Tulis ulang Q2 |
| **Jeihan** (B) | **Q3** Wilayah yang satu gurunya menangani murid paling banyak | Q3 sudah ada (murid per guru SMA) | Pertimbangkan menggabungkan SMA+SMK atau memakai parameter jenjang |
| | **Q4** Perbandingan murid SMK : SMA yang paling berbeda dari rata-rata provinsi | Q4 di kode = Q3 untuk SMK (duplikat) | Tulis ulang Q4. Datanya sudah ada (dua `ProfilLayanan` per wilayah) |
| **Angela** (C) | **Q5** Wilayah Prioritas tinjauan dan indikator pemicunya | ✅ Sudah sesuai dan jalan di Neo4j | – |
| | **Q6** Wilayah dengan murid terbanyak di sekolah mutu rendah (Bintang 1–2) atau akreditasi C/belum | ✅ Sudah sesuai slide dan jalan di Neo4j | – |
| **Callista** (D) | **Q7** Wilayah paling bergantung pada sekolah swasta, dan bagaimana mutu sekolah swastanya | Q7 sudah ada (komposisi negeri-swasta), tapi tanpa mutu | Tambahkan mutu sekolah swasta. **Butuh node `Sekolah`** |
| | **Q8** Di wilayah Prioritas tinjauan, SMA/SMK negeri mana yang muridnya paling banyak | Q8 di kode = Q7 untuk SMK (duplikat) | Tulis ulang Q8. **Butuh node `Sekolah`** |

Pemetaan klaster di kode: A = kueri 1–2, B = 3–4, C = 5–6, D = 7–8 (lihat `QUERY_SPECS` di `app.py`).

---

## 2. Node `Sekolah` di Neo4j: ✅ sudah ada

Perintah impor (bagian 4) sekarang juga memuat **3.683 sekolah** dari `data/sekolah_jatim.geojson`:
```
(:Sekolah:SekolahSMA|SekolahSMK {npsn, nama, jenjang, status, akreditasi, mutu, bintang, murid})
(:Sekolah)-[:BERADA_DI]->(:KabupatenKota)
(:Sekolah)-[:BERJENJANG]->(:Jenjang)
(:Sekolah)-[:MEMILIKI_KOORDINAT]->(:Koordinat {id, latitude, longitude, tanggalPembaruan})
```
- `bintang` diambil dari teks mutu: Waspada = 1, Perlu Penguatan = 2, Berkembang = 3, Mandiri = 4. Nilainya `null` kalau mutu "-" (62 sekolah).
- `akreditasi`: A, B, C, Belum Terakreditasi, Tidak Terakreditasi.
- Kodenya ada di `SCHOOL_IMPORT_CYPHER` (`graph_service.py`). Datanya disiapkan oleh `data_service.school_rows()`.
- Contoh pemakaiannya ada di kueri 06. Kalau butuh kategori wilayah (misalnya untuk Q8 "di wilayah Prioritas tinjauan"), tambahkan `MATCH (w)-[:MEMILIKI_PROFIL]->(p)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)`.

Contoh awal Q8 (Callista) untuk dikembangkan:
```cypher
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(:PrioritasTinjauan)
MATCH (s:Sekolah {status: 'Negeri', jenjang: p.jenjang})-[:BERADA_DI]->(w)
RETURN w.nama AS nama_wilayah, s.jenjang AS jenjang, s.nama AS sekolah, s.murid AS murid
ORDER BY s.murid DESC LIMIT 20
```

## 3. Data penduduk per kab/kota (untuk Q2 Nabilah): ✅ sudah ada

- File: `data/sumber/bps/penduduk_kabkota_jatim_2026.csv`, kolom `kode_wilayah,nama_wilayah,tahun,jumlah_penduduk` (jiwa, 38 kab/kota, total 42.352 ribu)
- Sumber: BPS Jawa Timur, "Jumlah Penduduk, Laju Pertumbuhan Penduduk, ... Menurut Kabupaten/Kota di Provinsi Jawa Timur, 2026" (proyeksi, BPS dan Kemendagri), diakses 13 Des 2026: https://jatim.bps.go.id/id/statistics-table/3/V1ZSbFRUY3lTbFpEYTNsVWNGcDZjek53YkhsNFFUMDkjMw%3D%3D/penduduk
- Belum dimuat ke Neo4j. Untuk Q2, tambahkan properti `jumlah_penduduk` di node `KabupatenKota` (lewat `graph_service.py`) dan versi Pandas di `data_service.py`
- Gambaran hasil Q2: rata-rata provinsi 32,0 murid SMA+SMK per 1.000 penduduk. Paling rendah: Sumenep 17,5, Sampang 21,3, Lumajang 21,7. Kota tinggi karena menampung murid dari kabupaten sekitar, jadi perlu disebut di interpretasi

---

## 4. Menyiapkan laptop masing-masing (sekali saja)

Detailnya ada di `README.md`. Ringkasnya:
1. `git pull`, lalu `python -m pip install -r requirements.txt`
2. `python scripts/build_profil_layanan.py` untuk membuat `data/profil_layanan.csv` (file ini tidak ikut git)
3. Pasang Neo4j Desktop, buat instance, lalu klik Start sampai statusnya RUNNING
4. Salin `.env.example` menjadi `.env`, lalu isi `NEO4J_URI=neo4j://localhost:7687`, `NEO4J_USERNAME=neo4j`, dan password-mu
5. Impor: `python -c "import app; print(app.graph.error or app.graph.import_profiles(app.load_profiles()[0]))"`. Hasil yang benar: `76 profil dan 3683 sekolah disinkronkan ke Neo4j.`
6. `python app.py`, buka `http://127.0.0.1:5000/kueri?id=<nomor>`. Label di atas tabel harus **Neo4j · Cypher**.

---

## 5. Cara mengubah atau menambah kueri (contoh lengkapnya: kueri 06)

Satu kueri menyentuh lima tempat. Semuanya harus diubah supaya web, laporan, dan test tetap konsisten:

| File | Yang diubah |
|---|---|
| `query_service.py` | `QUERY_CODE[n]`: Cypher yang dijalankan web. Parameter yang tersedia: `$level` (SMA/SMK, ditentukan dari nomor kueri ganjil/genap) dan `$period` (`'2025/2026'`) |
| `queries/vital_queries.cypher` | Salinan Cypher yang sama, dengan komentar, untuk laporan dan demo |
| `app.py` | `QUERY_SPECS`: judul, pertanyaan, rumus/logika, dan filter yang tampil di halaman |
| `data_service.py` | `query_results()`: versi Pandas dengan logika yang sama, dipakai kalau Neo4j mati. Nama kolomnya harus sama dengan `RETURN` di Cypher |
| `tests/test_dashboard_features.py` | Minimal satu test untuk logika baru |

Setelah itu:
- `python -m pytest tests -q` harus lolos semua
- Bandingkan hasil di Neo4j Browser dengan halaman web (jalankan dulu `:param period => '2025/2026'`)
- Screenshot untuk laporan: `python ..\laporan-anggota-C\ambil_screenshot.py` (ubah `for qid in (5, 6)` menjadi nomor kuerimu; aplikasi harus sedang berjalan). Script ini ada di luar repo, jadi minta file-nya ke Angela

Tips agar kueri "vital" menurut ketentuan dosen:
- Jawab satu pertanyaan kebijakan yang jelas, dan tulis pertanyaannya di `QUERY_SPECS`.
- Hasilkan sesuatu yang tidak bisa dibaca langsung dari tabel mentah: pembanding provinsi, kategori dari aturan, gabungan beberapa node atau relasi, atau rekomendasi.
- Sebisa mungkin manfaatkan relasi graph (misalnya `MEMILIKI_PROFIL`, `BAGIAN_DARI`, `DIKLASIFIKASIKAN_SEBAGAI`), bukan hanya membagi properti di satu node.

---

## 6. Kondisi yang sudah siap (per 13 Desember 2026)

- `data/sumber/ptk/`: ekspor Data Induk PTK (guru SMA/SMK per wilayah dan per sekolah, 7 Des 2026). Total cocok dengan angka resmi: SMA 34.878, SMK 50.622
- `scripts/build_profil_layanan.py`: membuat CSV 76 profil (sekolah dan murid dari GeoPortal, guru negeri/swasta dari PTK)
- Neo4j: 7.714 node, 11.697 relasi, 12 jenis relasi, 28 label (termasuk 3.683 `Sekolah` dan `Koordinat`); aturan penalaran (`CLASSIFY_CYPHER`) mengisi kategori `HasilAnalisis` saat impor
- Penalaran kelompok sesuai dokumen rancangan: **aturan berbasis rule** (dua rasio di atas rata-rata provinsi = Prioritas tinjauan)
- Ke-18 test lolos

## 7. Checklist pengumpulan kelompok

- [ ] Kueri Q1–Q8 disamakan dengan slide (bagian 1). Q5 dan Q6 (Angela) sudah selesai
- [x] Node `Sekolah` di Neo4j (bagian 2)
- [x] Data penduduk untuk Q2 (bagian 3), tinggal dimuat ke graph
- [ ] Screenshot setiap kueri dari web, dengan label "Neo4j · Cypher"
- [ ] Dump graph Neo4j (dari Neo4j Desktop: Stop instance → menu ⋯ → Dump) diunggah ke Drive
- [ ] README: daftar pustaka (4+ paper kajian tren dari PPT) dan deklarasi AI masing-masing anggota
- [ ] Laporan LaTeX → PDF (`docs/laporan/Laporan_FP_Kelompok7/`): isi semua tanda merah `\todo{}`, kueri dan screenshot setiap anggota, link Drive

---

## 8. Tugas rinci per anggota

Semua anggota mengerjakan langkah bagian 4 (setup laptop) lebih dulu. Untuk setiap kueri, ikuti 5 file di bagian 5, lalu tambahkan ke laporan:
- Cypher: `docs/laporan/Laporan_FP_Kelompok7/cypher/qXX_nama.cypher`. Ganti isi file yang masih diawali `// TODO`. Pakai karakter ASCII saja, karena listings LaTeX rusak kalau ada karakter seperti `—` atau `≥`.
- Screenshot web: `docs/laporan/Laporan_FP_Kelompok7/images/kueri-0X.png`. Kalau file ini belum ada, laporan menampilkan kotak placeholder.
- Teks: `Laporan_FP_RSBP_Kelompok7.tex`, di subbab namamu pada bagian "Kueri Vital per Anggota". Ganti `\todo{...}` dengan penjelasan cara kerja dan hasil. Bagian Angela (Klaster C) bisa dijadikan contoh.

Pembagian tugas non-kueri di bawah ini masih **usulan**. Silakan ditukar sesuai kesepakatan.

### Nabilah (Klaster A): Q1, Q2, dan web

| Tugas | File |
|---|---|
| Q1: tambahkan rata-rata provinsi dan selisih tiap wilayah. Contohnya bisa dari cara Q5 menghitung benchmark berbobot (`sum(murid)/sum(sekolah)` se-provinsi) | `query_service.py` `QUERY_CODE[1]`, `queries/vital_queries.cypher` blok `// 01.`, `app.py` `QUERY_SPECS[1]`, `data_service.py` `query_results()` |
| Q2: murid SMA+SMK per 1.000 penduduk. CSV penduduk sudah ada (bagian 3). Muat sebagai properti `jumlah_penduduk` di `KabupatenKota` lewat `IMPORT_CYPHER` di `graph_service.py`, lalu tulis ulang Q2 | sama seperti Q1, ditambah `graph_service.py` |
| Fitur web versi akhir dan screenshot halaman utama/dashboard | `templates/`, `static/`, laporan subbab "Rancangan Fitur" dan "Teknologi" |
| Test Q1/Q2 | `tests/test_dashboard_features.py` |

### Jeihan (Klaster B): Q3, Q4, dan graph

| Tugas | File |
|---|---|
| Q3: murid per guru. Tentukan SMA+SMK digabung atau dipisah, lalu tulis keputusannya di `QUERY_SPECS[3]` | `query_service.py`, `queries/vital_queries.cypher` blok `// 03.`, `app.py`, `data_service.py` |
| Q4: rasio murid SMK : SMA per wilayah dibanding rasio provinsi. Data sudah ada: tiap `KabupatenKota` punya dua `ProfilLayanan` (SMA dan SMK) | sama, blok `// 04.` |
| Screenshot skema graph: jalankan `CALL db.schema.visualization()` di Neo4j Browser, lalu simpan sebagai `images/neo4j-skema.png` | laporan subbab "Label dan Hierarki" |
| Dump graph: Neo4j Desktop → Stop instance → menu ⋯ → Dump, lalu unggah ke Drive | laporan bagian "Lampiran" (link Drive) |
| Test Q3/Q4 | `tests/test_dashboard_features.py` |

### Angela (Klaster C): Q5, Q6, dan laporan

| Tugas | File |
|---|---|
| ✅ Q5 dan Q6 sudah selesai di kode, laporan, dan screenshot | – |
| Merapikan laporan, mengompilasi PDF, mengisi Kajian Tren dan Daftar Pustaka (sudah diisi dari PPT, tinggal judul/DOI Pizzol dan Qu) | `Laporan_FP_RSBP_Kelompok7.tex` |

### Callista (Klaster D): Q7, Q8, dan data

| Tugas | File |
|---|---|
| Q7: wilayah yang paling bergantung pada swasta, ditambah mutu sekolah swastanya. Pakai `(s:Sekolah {status:'SWASTA'})-[:BERADA_DI]->(w)` dan properti `bintang`/`akreditasi`, mirip Q6 | `query_service.py`, `queries/vital_queries.cypher` blok `// 07.`, `app.py`, `data_service.py` (boleh pakai ulang `school_rows()`) |
| Q8: sekolah negeri dengan murid terbanyak di wilayah Prioritas tinjauan. Contoh Cypher ada di bagian 2 | sama, blok `// 08.` |
| Test Q7/Q8 | `tests/test_dashboard_features.py` |

### Bersama

- Keputusan untuk dua baris tabel "Perubahan dari Rancangan Progres Awal" di laporan (bagian 9 di bawah): relasi node `Sekolah` dan GDS.
- Kesimpulan laporan diisi setelah semua kueri selesai.
- Deklarasi penggunaan AI masing-masing anggota di README.

---

## 9. Perbedaan PPT progres awal dengan implementasi sekarang

Perbedaan ini sudah dimasukkan ke laporan sebagai tabel "Perubahan dari Rancangan Progres Awal". Saat demo, jelaskan sebagai pembaruan dari rancangan.

| Bagian | PPT progres awal | Sekarang | Status |
|---|---|---|---|
| Sumber guru | BPS (`SumberBPS_SMA/SMK`) | Data Induk PTK Kemendikdasmen per sekolah (`SumberDataIndukPTK`). Sekolah dan murid dari GeoPortal (`SumberGeoPortal`) | Cukup dijelaskan |
| Tahun ajaran | `PeriodePendidikan > TahunAjaran` (tahunAjaran, semester) | `PeriodePendidikan:PeriodeData`, properti `periode='2025/2026'`, tanpa semester | Cukup dijelaskan |
| Lokasi sekolah | `BERLOKASI_DI` | `BERADA_DI` | Ganti nama, atau jelaskan |
| Akreditasi dan mutu | Node `Akreditasi` dan `KategoriMutu` (`TERAKREDITASI`, `MEMILIKI_MUTU`) | Properti di node `Sekolah` | **Perlu diputuskan**: dijadikan node seperti di PPT (memenuhi rancangan dan menambah relasi) atau tetap properti |
| Koordinat | `KoordinatTerverifikasi` | `Koordinat` | Cukup dijelaskan |
| Ukuran graph | ±3.800 node, ±4.000 relasi | 7.714 node, 11.697 relasi, 28 label, 41 properti | Lebih dari target |
| Penalaran | Rule IF-THEN, rencana tambahan GDS | Rule IF-THEN sudah ada. GDS belum dikerjakan | **Perlu diputuskan**: dikerjakan, atau hapus dari rencana |
| Penduduk BPS | Atribut wilayah | CSV BPS 2026 sudah ada, belum dimuat ke graph | Dimuat bersama Q2 (bagian 3) |
| Progres kueri | 4 dari 8 selesai | Q5 dan Q6 sesuai slide. Q1, Q3, dan Q7 baru sebagian. Q2, Q4, dan Q8 masih duplikat | Lihat bagian 1 |

Yang **tidak berubah**: latar belakang, tujuan, pengguna, cakupan (38 kab/kota, 3.683 sekolah, TA 2025/2026), alur kerja, 6 fitur web, 5 paper kajian tren, dan 8 pertanyaan kebijakan.
