# EduGraph Jatim

Aplikasi web sistem pendukung analisis pemerataan kapasitas SMA/SMK per kabupaten/kota. Backend menggunakan Python, Flask, Pandas, dan Jinja2; visualisasi menggunakan Chart.js; integrasi graph menggunakan Neo4j Python Driver dan Cypher.

## Tentang EduGraph Jatim

**Masalah.** Jawa Timur memiliki 3.683 SMA/SMK dengan sekitar 1,36 juta murid di 38 kabupaten/kota, tetapi beban layanannya tidak merata. Contohnya, rata-rata satu SMA di Kabupaten Kediri menampung 653 murid, sedangkan di Kabupaten Sampang 153 murid. Data yang dibutuhkan juga tersebar di GeoPortal/Dapodik, Kemendikdasmen, dan BPS.

**Yang dilakukan aplikasi.**
1. Menyatukan data sekolah, murid, guru, dan wilayah dalam satu *knowledge graph* Neo4j. Setiap angka terhubung ke sumber dan tahun ajarannya.
2. Menghitung murid per sekolah dan murid per guru per wilayah, untuk SMA dan SMK secara terpisah, lalu membandingkannya dengan rata-rata provinsi.
3. Menandai wilayah dengan aturan IF–THEN (*Prioritas tinjauan*, *Perlu ditinjau*, *Pemantauan*) beserta alasannya. Hasilnya disimpan sebagai node `HasilAnalisis`.
4. Menjawab 8 pertanyaan kebijakan lewat kueri Cypher (dua per anggota), dan menampilkan semuanya di web: dashboard, peringkat, peta 3.683 sekolah, kueri vital, dan skema graph.

**Pengguna:** perencana di Dinas Pendidikan Provinsi Jawa Timur. **Cakupan:** 38 kab/kota, TA 2025/2026. Hasilnya adalah daftar wilayah untuk dicek lebih lanjut, bukan keputusan resmi.

**Alur data:** GeoPortal + Data Induk PTK (+ penduduk BPS) → `scripts/build_profil_layanan.py` (Pandas) → impor ke Neo4j → aturan penalaran → Flask (`app.py`) menjalankan Cypher dan menampilkannya. Kalau Neo4j mati, hasil dihitung ulang dengan Pandas.

## Tim (Kelompok 7)

| Nama | NRP | Peran |
|---|---|---|
| Callista Fidelya Roba Gultom | 5025241086 | Data: mengumpulkan data BPS dan Dapodik, lalu memeriksanya |
| Jeihan Shawmy Prasetya | 5025241132 | Graph: merancang node dan relasi, lalu memuatnya ke Neo4j |
| Angela Vania Sugiyono | 5025241226 | Analisis: menyusun kueri Cypher dan aturan prioritas |
| Nabilah Bunga Sulistia | 5025241073 | Web: membangun dashboard, peta, dan grafik dengan Flask |

Pembagian kueri vital per klaster (sesuai slide "Pertanyaan Kebijakan per Anggota"):
- Klaster A (kueri 01–02): Nabilah Bunga Sulistia
- Klaster B (kueri 03–04): Jeihan Shawmy Prasetya
- Klaster C (kueri 05–06): Angela Vania Sugiyono
- Klaster D (kueri 07–08): Callista Fidelya Roba Gultom

### Pembagian tugas

| Anggota | Kueri vital (pertanyaan di slide) | Status kueri | Tugas lain |
|---|---|---|---|
| Nabilah (A) | Q1 murid per sekolah dibanding rata-rata provinsi; Q2 murid SMA+SMK per 1.000 penduduk | ✅ Selesai | Web versi akhir |
| Jeihan (B) | Q3 beban guru SMA dengan konteks prioritas dan mutu; Q4 rasio murid SMK : SMA dibanding provinsi | ✅ Selesai | Screenshot skema graph, dump graph Neo4j ke Drive |
| Angela (C) | Q5 wilayah Prioritas tinjauan dan pemicunya; Q6 murid di sekolah mutu rendah | ✅ Selesai | Laporan LaTeX, kajian tren, daftar pustaka |
| Callista (D) | Q7 ketergantungan pada swasta dan mutunya; Q8 sekolah negeri terpadat di wilayah prioritas | ✅ Selesai | Pemeriksaan data dan sumber |

Kedelapan kueri sudah selesai dan tampil di halaman Kueri Vital, chatbot, dan laporan. Rincian status ada di [docs/HANDOFF-kueri-vital.md](docs/HANDOFF-kueri-vital.md).

**Untuk anggota tim:** tugas rinci dan file yang perlu diubah masing-masing ada di [bagian 8 handoff](docs/HANDOFF-kueri-vital.md#8-tugas-rinci-per-anggota). Perbedaan dengan PPT progres awal ada di [bagian 9](docs/HANDOFF-kueri-vital.md#9-perbedaan-ppt-progres-awal-dengan-implementasi-sekarang). Laporan LaTeX ada di `docs/laporan/Laporan_FP_Kelompok7/`. Dump graph Neo4j dan berkas pengumpulan ada di [Google Drive kelompok](https://drive.google.com/drive/folders/1PFwDaW6Jv2peT_MTcYUQqOxWmzC-JFLR?usp=sharing).

## Status dataset

Dashboard memuat CSV profil di `data/profil_layanan.csv` (tidak ikut git; dibuat dengan `python scripts/build_profil_layanan.py`), berisi 76 profil (38 wilayah × SMA/SMK). Jumlah sekolah dan murid diagregasikan dari GeoPortal Pendidikan Jawa Timur (snapshot 6 Desember 2026); jumlah guru negeri/swasta diambil dari Data Induk PTK Kemendikdasmen (snapshot 7 Desember 2026). Data antarsumber memiliki tanggal snapshot berbeda dan ditandai pada dashboard.

GeoJSON GeoPortal Pendidikan Jawa Timur berisi titik SMA, SMK, dan SLB. Aplikasi menyimpan **3.683 titik SMA/SMK di 38 kabupaten/kota** beserta seluruh 34 atribut sumber di `data/sekolah_jatim.geojson`. Popup menampilkan identitas, alamat, status, akreditasi, mutu, jumlah murid, tanggal sinkronisasi, koordinat, dan kontak yang dipublikasikan GeoPortal. Jenjang, NPSN, nama, status, wilayah, dan koordinat diperiksa saat ekstraksi. Pencocokan silang NPSN dengan daftar induk Kemendikdasmen masih perlu dilakukan.

Untuk memperbarui salinan peta dari sumber, jalankan `python scripts/build_map_data.py` saat koneksi internet tersedia.

Jumlah guru negeri/swasta dijumlahkan per kabupaten/kota dari ekspor Data Induk PTK per satuan pendidikan (kolom Status) di `data/sumber/ptk/`; ekspor total per wilayah disimpan di folder yang sama sebagai pembanding. Data mencakup 38 wilayah; penjumlahan negeri+swasta cocok dengan total resmi masing-masing jenjang (SMA 34.878; SMK 50.622 guru). Data induk menampilkan pembaruan 7 Desember 2026. Rasio murid/guru membagi murid GeoPortal dengan guru Data Induk PTK, sehingga rasio ini merupakan gabungan dua snapshot dan bukan statistik resmi satu tabel tunggal.

Kueri vital 01 membandingkan murid per sekolah SMA di setiap wilayah dengan rasio agregat SMA provinsi. Kueri 02 merangking wilayah dengan murid SMA+SMK per 1.000 penduduk paling rendah; denominator menggunakan snapshot BPS Jawa Timur 2026 di `data/sumber/bps/penduduk_kabkota_jatim_2026.csv` dan diimpor sebagai node `DataPenduduk`. Perbedaan tahun rujukan ditampilkan di halaman kueri.

## Menjalankan lokal

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/build_profil_layanan.py   # membuat data/profil_layanan.csv
python app.py
```

Tanpa `data/profil_layanan.csv`, aplikasi memakai agregasi GeoPortal yang tidak memuat jumlah guru, sehingga kueri murid/guru dan penalaran menampilkan "Data belum cukup".

Buka `http://127.0.0.1:5000`. Untuk hosting server Flask gratis, impor repository ini ke Vercel Hobby. Flask akan otomatis dideteksi; `vercel.json` membangun data profil layanan dan menyalin aset dari `static/` ke `public/static/`, yang disajikan Vercel melalui CDN. Paket Hobby gratis memiliki batas pemakaian dan ditujukan untuk proyek pribadi/nonkomersial. Tambahkan `NEO4J_URI`, `NEO4J_USERNAME`, dan `NEO4J_PASSWORD` pada Environment Variables Vercel bila ingin menghubungkan aplikasi ke Neo4j Aura. Jangan commit kredensial.

Blueprint Render gratis sebelumnya tetap tersedia di `render.yaml`.

## Neo4j

1. Pasang [Neo4j Desktop](https://neo4j.com/download/), buat instance lokal, lalu klik Start sampai statusnya RUNNING (atau gunakan Neo4j AuraDB Free).
2. Salin `.env.example` menjadi `.env` dan isi kredensialnya. `.env` sudah ada di `.gitignore`; jangan commit rahasia.

```
NEO4J_URI=neo4j://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=<password>
FLASK_SECRET_KEY=<random-secret>
```

3. Sinkronkan profil, sekolah GeoPortal, dan penduduk BPS. Halaman `/kueri` melakukan sinkronisasi otomatis saat Neo4j aktif. Untuk impor manual:

```powershell
python -c "import app; p=app.load_profiles()[0]; print(app.graph.error or app.graph.import_profiles(p, app.load_population()))"
```

Alternatif tanpa impor: muat graph final dari `neo4j.dump` di [Google Drive kelompok](https://drive.google.com/drive/folders/1PFwDaW6Jv2peT_MTcYUQqOxWmzC-JFLR?usp=sharing) (folder `dump-neo4j`). Di Neo4j Desktop: Stop instance → menu ⋯ → load database dari file dump → pilih `neo4j.dump` → Start. Lewat terminal (instance dalam keadaan berhenti, `<folder-dump>` berisi `neo4j.dump`):

```powershell
neo4j-admin database load neo4j --from-path=<folder-dump> --overwrite-destination=true
```

Saat halaman kueri dibuka dan Neo4j aktif, aplikasi menyinkronkan 76 profil pendidikan serta 38 node data penduduk BPS dan menjalankan kueri Cypher pada graph tersebut. Bila Neo4j offline, hasil dihitung dari Pandas lokal. Berkas `queries/vital_queries.cypher` berisi kueri untuk demo dan pembahasan; `queries/count_graph.cypher` menghitung ukuran graph.

## Fitur

- Ringkasan dengan filter jenjang/status/wilayah yang tersinkron ke tabel dan peta, ranking berdasarkan rasio atau jumlah, selisih terhadap rerata tertimbang, perbandingan dua wilayah, profil wilayah/sekolah, sorotan komposisi, dan ekspor CSV. Pengelompokan "sekitar rerata" menggunakan rentang deskriptif ±10%, bukan ambang resmi.
- Halaman kueri vital `/kueri?id=1..8` (dua per anggota), termasuk benchmark provinsi SMA dan rasio murid SMA+SMK per 1.000 penduduk.
- Penalaran rule-based: dua rasio di atas rasio agregat provinsi menghasilkan `Prioritas tinjauan`; satu rasio menghasilkan `Perlu ditinjau`; selain itu `Pemantauan`.
- Murid di sekolah mutu rendah (kueri 06): menelusuri `Sekolah -[:BERADA_DI]-> KabupatenKota` dan menghitung murid di sekolah rapor mutu Bintang 1–2 atau akreditasi C/belum per wilayah.
- Skema graph, indikator status Neo4j, dan atribusi GeoPortal langsung pada peta.
- Peta Leaflet dengan cluster marker, filter jenjang/status/kabupaten, pencarian parsial/fuzzy berdasarkan nama atau lokasi, zoom dekat untuk hasil tunggal, popup semua atribut GeoPortal, dan tautan sumber.
- Agregasi dashboard bawaan menghitung lokasi sekolah, murid, dan komposisi negeri/swasta.
- Kueri murid/guru, benchmark guru, dan klasifikasi dua indikator aktif melalui data guru negeri/swasta dari Data Induk PTK.
- Asisten AI (widget chat di setiap halaman, `ai_assistant.py`). Dokumentasi pemasangan dan konfigurasinya ada di [docs/ai-assistant/](docs/ai-assistant/).
- Peta menunjukkan lokasi fasilitas, bukan jangkauan perjalanan atau rekomendasi kebutuhan sekolah baru.

## Definisi dan batas interpretasi

- Murid per sekolah = jumlah murid total / jumlah sekolah total.
- Murid per guru = jumlah murid total / jumlah guru total.
- Acuan provinsi dihitung sebagai total murid dibagi total sekolah/guru untuk jenjang yang sama; SMA dan SMK tidak dicampur.
- Kategori adalah penyaring awal kandidat wilayah untuk verifikasi, bukan standar resmi, ukuran mutu pengajaran, atau rekomendasi pembangunan.
- Akses perjalanan memerlukan data asal penduduk, jaringan jalan/moda, dan ambang jarak atau waktu yang dinyatakan.

## Sumber data yang dirujuk

Data penduduk: [BPS Jawa Timur, penduduk per kab/kota 2026](https://jatim.bps.go.id/id/statistics-table/3/V1ZSbFRUY3lTbFpEYTNsVWNGcDZjek53YkhsNFFUMDkjMw%3D%3D/penduduk), disimpan di `data/sumber/bps/penduduk_kabkota_jatim_2026.csv` (diakses 13 Desember 2026; dimuat ke graph sebagai node `DataPenduduk`). Data guru: [Data Induk PTK Kemendikdasmen](https://data.kemendikdasmen.go.id/data-induk/ptk/050000/jumlah-per-wilayah), snapshot 7 Desember 2026. GeoJSON peta diakses 6 Desember 2026. Popup mempertahankan atribut sumber termasuk kontak sekolah yang dipublikasikan GeoPortal. Data sekolah/murid dan data guru memiliki sumber serta waktu snapshot yang berbeda.

## Deklarasi penggunaan AI

GitHub Copilot digunakan untuk membantu penyusunan struktur kode, antarmuka, dan pengujian awal. Claude (Claude Code) digunakan untuk membantu menyusun kueri 06, impor node Sekolah ke Neo4j, skrip pembuatan CSV dari Data Induk PTK, perbaikan dokumentasi, dan pengecekan impor Neo4j. Dataset GeoPortal bawaan merupakan snapshot sumber publik; cakupan, pemetaan kolom, pencocokan NPSN, interpretasi kebijakan, dan penjelasan akhir wajib diperiksa serta disetujui oleh anggota kelompok.

## Daftar pustaka

1. Undang-Undang Dasar Negara Republik Indonesia Tahun 1945, Pasal 31 ayat (1).
2. GeoPortal Pendidikan Jawa Timur (Dapodik). Data titik SMA/SMK, diolah kelompok, diakses 6 Desember 2026. https://dapodikjatim.online/gis/data/pendidikan_PT.geojson
3. Kementerian Pendidikan Dasar dan Menengah. Data Induk PTK per wilayah dan per satuan pendidikan, Provinsi Jawa Timur, pembaruan 7 Desember 2026. https://data.kemendikdasmen.go.id/data-induk/ptk/050000/jumlah-per-wilayah
4. BPS Provinsi Jawa Timur. Jumlah Penduduk, Laju Pertumbuhan Penduduk, Distribusi Persentase Penduduk, Kepadatan Penduduk, Rasio Jenis Kelamin Penduduk Menurut Kabupaten/Kota di Provinsi Jawa Timur, 2026. Diakses 13 Desember 2026. https://jatim.bps.go.id/id/statistics-table/3/V1ZSbFRUY3lTbFpEYTNsVWNGcDZjek53YkhsNFFUMDkjMw%3D%3D/penduduk
5. Muhaimin dkk. (2022). The spatial justice of school distribution in Jakarta. *Heliyon*, 8(11). https://doi.org/10.1016/j.heliyon.2022.e11369
6. Pizzol, B., Giannotti, M., & Tomasiello, D. B. (2021). Qualifying accessibility to education to investigate spatial equity. *Journal of Transport Geography*, 96, 103199. https://doi.org/10.1016/j.jtrangeo.2021.103199
7. Qu, K., dkk. (2024). A Survey of Knowledge Graph Approaches and Applications in Education. *Electronics*, 13(13), 2537. https://doi.org/10.3390/electronics13132537
8. Bakari & Sidik (2025). Spatial Inequality and Accessibility of Senior High School Education in Bonebolango Regency. *Scaffolding*, 7(2). https://ejournal.insuriponorogo.ac.id/index.php/scaffolding/article/view/7526
9. Albreiki dkk. (2024). Clustering-based knowledge graphs and entity-relation representation improves the detection of at risk students. *Education and Information Technologies*, 29. https://doi.org/10.1007/s10639-023-11938-8
10. Serderidis dkk. (2024). d2kg: An integrated ontology for knowledge graph-based representation of government decisions and acts. *Semantic Web*, 15. https://doi.org/10.3233/SW-243535
11. Umri dkk. (2025). EduSearch: Web Pencarian Cerdas Berbasis Semantik untuk Mencari Data Seluruh Sekolah Formal di Kota Medan. *Jurnal Minfo Polgan*, 13(2). https://jurnal.polgan.ac.id/index.php/jmp/article/view/14597

## Lisensi dan publikasi

Ikuti syarat penggunaan dari setiap penyedia data. Jangan mengunggah kredensial Neo4j atau data yang tidak diizinkan untuk disebarluaskan.
