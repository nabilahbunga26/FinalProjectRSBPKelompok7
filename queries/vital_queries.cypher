// Set $period to the active education-data snapshot. For Q2 also set $population_year = 2026.

// 01. Murid per sekolah SMA dibanding rerata tertimbang provinsi.
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan {jenjang: 'SMA'})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahSekolahTotal > 0
WITH collect({wilayah: w, profil: p}) AS rows,
     sum(p.jumlahMuridTotal) AS totalMurid, sum(p.jumlahSekolahTotal) AS totalSekolah
WITH rows, CASE WHEN totalSekolah = 0 THEN 0.0 ELSE toFloat(totalMurid) / totalSekolah END AS rerataProvinsi
UNWIND rows AS row
WITH row.wilayah AS w, row.profil AS p, rerataProvinsi,
     toFloat(row.profil.jumlahMuridTotal) / row.profil.jumlahSekolahTotal AS rasio
RETURN w.nama AS nama_wilayah, p.jumlahMuridTotal AS jumlah_murid_total,
      p.jumlahSekolahTotal AS jumlah_sekolah_total, rasio AS murid_per_sekolah,
      rerataProvinsi AS rerata_provinsi_murid_per_sekolah,
      rasio - rerataProvinsi AS selisih_dari_rerata,
      CASE WHEN rerataProvinsi = 0 THEN 0.0 ELSE 100.0 * (rasio - rerataProvinsi) / rerataProvinsi END AS selisih_persen,
      p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY selisih_dari_rerata DESC;

// 02. Wilayah dengan murid SMA+SMK per 1.000 penduduk paling rendah.
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)
WHERE p.jenjang IN ['SMA', 'SMK'] AND p.periodeData = $period
WITH w,
     sum(CASE WHEN p.jenjang = 'SMA' THEN p.jumlahMuridTotal ELSE 0 END) AS muridSMA,
     sum(CASE WHEN p.jenjang = 'SMK' THEN p.jumlahMuridTotal ELSE 0 END) AS muridSMK
MATCH (w)-[:MEMILIKI_DATA_PENDUDUK]->(pop:DataPenduduk {tahun: $population_year})
WITH w, pop, muridSMA, muridSMK, muridSMA + muridSMK AS muridGabungan
RETURN w.nama AS nama_wilayah, muridSMA AS jumlah_murid_sma, muridSMK AS jumlah_murid_smk,
      muridGabungan AS jumlah_murid_sma_smk, pop.jumlahPenduduk AS jumlah_penduduk,
      1000.0 * muridGabungan / pop.jumlahPenduduk AS murid_per_1000_penduduk,
      pop.tahun AS tahun_penduduk, pop.sumber AS sumber_penduduk, pop.urlSumber AS url_sumber_penduduk
ORDER BY murid_per_1000_penduduk ASC;

// 03. Murid per guru SMA tertinggi dibanding acuan provinsi, beserta hasil penalaran dan murid di sekolah mutu rendah.
// Acuan provinsi dihitung dengan menelusuri Provinsi <-BAGIAN_DARI- KabupatenKota -MEMILIKI_PROFIL-> ProfilLayanan.
// Kategori dibaca dari HasilAnalisis (DIKLASIFIKASIKAN_SEBAGAI); murid mutu rendah dari Sekolah -BERADA_DI-> KabupatenKota.
MATCH (prov:Provinsi)<-[:BAGIAN_DARI]-(:KabupatenKota)-[:MEMILIKI_PROFIL]->(pp:ProfilLayanan {jenjang: 'SMA', periodeData: $period})
WITH prov, toFloat(sum(pp.jumlahMuridTotal)) / sum(pp.jumlahGuruTotal) AS acuan
MATCH (prov)<-[:BAGIAN_DARI]-(w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan {jenjang: 'SMA', periodeData: $period})-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:HasilAnalisis)
MATCH (s:SekolahSMA)-[:BERADA_DI]->(w)
WITH w, p, h, acuan, toFloat(p.jumlahMuridTotal) / p.jumlahGuruTotal AS rasio,
     sum(CASE WHEN s.bintang IN [1,2] OR s.akreditasi IN ['C','Belum Terakreditasi','Tidak Terakreditasi'] THEN s.murid ELSE 0 END) AS murid_mutu_rendah
RETURN w.nama AS nama_wilayah, p.jumlahMuridTotal AS jumlah_murid_total, p.jumlahGuruTotal AS jumlah_guru_total,
       rasio AS murid_per_guru, acuan AS acuan_provinsi, rasio - acuan AS selisih,
       h.kategori AS kategori_penalaran, murid_mutu_rendah
ORDER BY selisih DESC LIMIT 10;

// 04. Rasio murid SMK : SMA per wilayah dibanding rasio provinsi.
// Murid dijumlahkan dari node Sekolah lewat Sekolah -BERJENJANG-> Jenjang dan Sekolah -BERADA_DI-> KabupatenKota -BAGIAN_DARI-> Provinsi.
// Tidak memakai parameter.
MATCH (prov:Provinsi)<-[:BAGIAN_DARI]-(w:KabupatenKota)<-[:BERADA_DI]-(s:Sekolah)-[:BERJENJANG]->(j:Jenjang)
WITH prov, w,
     sum(CASE j.kode WHEN 'SMK' THEN s.murid ELSE 0 END) AS murid_smk,
     sum(CASE j.kode WHEN 'SMA' THEN s.murid ELSE 0 END) AS murid_sma,
     avg(CASE WHEN j.kode = 'SMK' THEN s.bintang END) AS rata_bintang_smk
WITH prov, collect({w: w, smk: murid_smk, sma: murid_sma, bintang: rata_bintang_smk}) AS rows,
     toFloat(sum(murid_smk)) / sum(murid_sma) AS rasioProv
UNWIND rows AS r
WITH r, rasioProv, toFloat(r.smk) / r.sma AS rasio
RETURN r.w.nama AS nama_wilayah, r.sma AS murid_sma, r.smk AS murid_smk, rasio AS rasio_smk_per_sma,
       rasioProv AS rasio_provinsi, abs(rasio - rasioProv) AS selisih_mutlak,
       CASE WHEN rasio > rasioProv THEN 'SMK dominan' ELSE 'SMA dominan' END AS arah,
       r.bintang AS rata_bintang_smk
ORDER BY selisih_mutlak DESC LIMIT 10;

// 05. Penalaran kapasitas SMA: kedua rasio dibandingkan dengan rasio agregat provinsi tertimbang.
MATCH (p:ProfilLayanan)-[:UNTUK_JENJANG]->(:Jenjang {kode: $level})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahSekolahTotal > 0 AND p.jumlahGuruTotal > 0
WITH collect(p) AS profiles, sum(p.jumlahMuridTotal) AS totalMurid,
    sum(p.jumlahSekolahTotal) AS totalSekolah, sum(p.jumlahGuruTotal) AS totalGuru
WITH profiles, toFloat(totalMurid) / totalSekolah AS acuanSekolah,
    toFloat(totalMurid) / totalGuru AS acuanGuru
UNWIND profiles AS p
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p)
WITH w, p, acuanSekolah, acuanGuru,
    toFloat(p.jumlahMuridTotal) / p.jumlahSekolahTotal AS rasioSekolah,
    toFloat(p.jumlahMuridTotal) / p.jumlahGuruTotal AS rasioGuru
RETURN w.nama AS nama_wilayah, rasioSekolah AS murid_per_sekolah,
      acuanSekolah AS nilai_acuan_murid_per_sekolah, rasioGuru AS murid_per_guru,
      acuanGuru AS nilai_acuan_murid_per_guru,
      CASE WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Kedua rasio di atas pembanding'
          WHEN rasioSekolah > acuanSekolah THEN 'Murid per sekolah di atas pembanding'
          WHEN rasioGuru > acuanGuru THEN 'Murid per guru di atas pembanding'
          ELSE 'Kedua indikator tidak melampaui pembanding' END AS alasan,
      CASE WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Prioritas tinjauan'
          WHEN rasioSekolah > acuanSekolah OR rasioGuru > acuanGuru THEN 'Perlu ditinjau'
          ELSE 'Pemantauan' END AS kategori, p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY rasioSekolah DESC;

// 06. Murid di sekolah mutu rendah per kab/kota (SMA+SMK).
// Mutu rendah = rapor mutu Bintang 1-2 atau akreditasi C/belum/tidak terakreditasi. Tidak memakai parameter.
MATCH (s:Sekolah)-[:BERADA_DI]->(w:KabupatenKota)
WITH w, s, (s.bintang IN [1, 2] OR s.akreditasi IN ['C', 'Belum Terakreditasi', 'Tidak Terakreditasi']) AS mutuRendah
WITH w, count(s) AS jumlah_sekolah, sum(s.murid) AS murid_total,
     sum(CASE WHEN mutuRendah THEN 1 ELSE 0 END) AS sekolah_mutu_rendah,
     sum(CASE WHEN mutuRendah THEN s.murid ELSE 0 END) AS murid_mutu_rendah
RETURN w.nama AS nama_wilayah, jumlah_sekolah, sekolah_mutu_rendah, murid_total, murid_mutu_rendah,
       100.0 * murid_mutu_rendah / CASE WHEN murid_total = 0 THEN 1 ELSE murid_total END AS porsi_murid_mutu_rendah_pct
ORDER BY murid_mutu_rendah DESC, nama_wilayah;

// 07. Ketergantungan pada sekolah swasta dan mutu sekolah swastanya (SMA+SMK).
// Mutu rendah = rapor mutu Bintang 1-2 atau akreditasi C/belum/tidak terakreditasi. Tidak memakai parameter.
MATCH (prov:Provinsi)<-[:BAGIAN_DARI]-(w:KabupatenKota)<-[:BERADA_DI]-(s:Sekolah)
WITH w, s,
     (s.status = 'Swasta') AS isSwasta,
     (s.bintang IN [1, 2] OR s.akreditasi IN ['C', 'Belum Terakreditasi', 'Tidak Terakreditasi']) AS mutuRendah
WITH w,
     count(s) AS jumlah_sekolah_total,
     sum(CASE WHEN isSwasta THEN 1 ELSE 0 END) AS jumlah_sekolah_swasta,
     sum(s.murid) AS murid_total,
     sum(CASE WHEN isSwasta THEN s.murid ELSE 0 END) AS murid_swasta,
     sum(CASE WHEN isSwasta AND mutuRendah THEN 1 ELSE 0 END) AS swasta_mutu_rendah,
     avg(CASE WHEN isSwasta THEN s.bintang END) AS rata_bintang_swasta
RETURN w.nama AS nama_wilayah,
       jumlah_sekolah_total,
       jumlah_sekolah_swasta,
       100.0 * jumlah_sekolah_swasta / CASE WHEN jumlah_sekolah_total = 0 THEN 1 ELSE jumlah_sekolah_total END AS porsi_sekolah_swasta_pct,
       murid_total,
       murid_swasta,
       100.0 * murid_swasta / CASE WHEN murid_total = 0 THEN 1 ELSE murid_total END AS porsi_murid_swasta_pct,
       swasta_mutu_rendah,
       100.0 * swasta_mutu_rendah / CASE WHEN jumlah_sekolah_swasta = 0 THEN 1 ELSE jumlah_sekolah_swasta END AS porsi_swasta_mutu_rendah_pct,
       rata_bintang_swasta
ORDER BY porsi_murid_swasta_pct DESC, nama_wilayah;

// 08. Sekolah negeri terpadat di wilayah berstatus Prioritas tinjauan (SMA/SMK).
// Menelusuri hasil penalaran ProfilLayanan -DIKLASIFIKASIKAN_SEBAGAI-> PrioritasTinjauan dan Sekolah Negeri pada jenjang terkait.
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
MATCH (s:Sekolah {status: 'Negeri'})-[:BERADA_DI]->(w)
MATCH (s)-[:BERJENJANG]->(:Jenjang {kode: p.jenjang})
RETURN w.nama AS nama_wilayah,
       s.jenjang AS jenjang,
       s.npsn AS npsn,
       s.nama AS nama_sekolah,
       s.murid AS murid,
       s.akreditasi AS akreditasi,
       s.bintang AS bintang,
       h.nilaiMuridPerSekolah AS murid_per_sekolah_wilayah,
       h.kategori AS kategori_penalaran
ORDER BY murid DESC, nama_wilayah, nama_sekolah
LIMIT 20;

// 09. Pemetaan relasi langsung sekolah negeri terpadat ke wilayah Prioritas tinjauan (kueri tambahan Klaster D).
// Membentuk relasi SEKOLAH_TERPADAT_DI berproperti jumlahMurid antara Sekolah (Negeri) dan KabupatenKota, lalu menampilkan tabel hasil.
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
MATCH (s:Sekolah {status: 'Negeri'})-[:BERADA_DI]->(w)
MATCH (s)-[:BERJENJANG]->(:Jenjang {kode: p.jenjang})
WITH w, s, h
ORDER BY s.murid DESC, w.nama, s.nama
LIMIT 20
MERGE (s)-[r:SEKOLAH_TERPADAT_DI]->(w)
SET r.jumlahMurid = s.murid,
    r.jenjang = s.jenjang
RETURN w.nama AS nama_wilayah,
       r.jenjang AS jenjang,
       s.npsn AS npsn,
       s.nama AS nama_sekolah,
       type(r) AS relasi,
       r.jumlahMurid AS murid,
       s.akreditasi AS akreditasi,
       s.bintang AS bintang,
       h.nilaiMuridPerSekolah AS murid_per_sekolah_wilayah,
       h.kategori AS kategori_penalaran
ORDER BY murid DESC, nama_wilayah, nama_sekolah;

// 10. Sekolah SMA dengan jumlah murid di atas rerata tertimbang provinsi (kueri tambahan Klaster A).
// Pengembangan dari Q1 (demo dosen Nabilah): menampilkan nama sekolah SMA beserta kabupaten/kota, status, akreditasi, murid sekolah, dan rasio wilayah.
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan {jenjang: 'SMA'})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahSekolahTotal > 0
WITH collect({wilayah: w, profil: p}) AS rows,
     sum(p.jumlahMuridTotal) AS totalMurid,
     sum(p.jumlahSekolahTotal) AS totalSekolah
WITH rows,
     CASE WHEN totalSekolah = 0 THEN 0.0
          ELSE toFloat(totalMurid) / totalSekolah END AS rerataProvinsi
UNWIND rows AS row
WITH row.wilayah AS w, row.profil AS p, rerataProvinsi,
     toFloat(row.profil.jumlahMuridTotal) / row.profil.jumlahSekolahTotal AS muridPerSekolahWilayah
MATCH (s:SekolahSMA)-[:BERADA_DI]->(w)
WHERE s.murid > rerataProvinsi
RETURN s.nama AS nama_sekolah,
       s.npsn AS npsn,
       s.status AS status_sekolah,
       s.akreditasi AS akreditasi,
       w.nama AS nama_wilayah,
       s.murid AS jumlah_murid_sekolah,
       muridPerSekolahWilayah AS murid_per_sekolah_wilayah,
       rerataProvinsi AS rerata_provinsi_murid_per_sekolah,
       s.murid - rerataProvinsi AS selisih_dari_rerata,
       CASE WHEN rerataProvinsi = 0 THEN 0.0
            ELSE 100.0 * (s.murid - rerataProvinsi) / rerataProvinsi END AS selisih_persen
ORDER BY s.murid DESC, w.nama ASC, s.nama ASC;

// 11. Relasi dominasi SMA/SMK tiap kabupaten/kota (kueri tambahan Klaster B — demo dosen Jeihan).
// Menghubungkan 38 kabupaten/kota langsung ke node KategoriDominasi (SMK dominan / SMA dominan) melalui relasi MEMILIKI_DOMINASI.
MATCH (prov:Provinsi)<-[:BAGIAN_DARI]-(w:KabupatenKota)<-[:BERADA_DI]-(s:Sekolah)-[:BERJENJANG]->(j:Jenjang)
WITH prov, w,
     sum(CASE j.kode WHEN 'SMK' THEN s.murid ELSE 0 END) AS murid_smk,
     sum(CASE j.kode WHEN 'SMA' THEN s.murid ELSE 0 END) AS murid_sma,
     avg(CASE WHEN j.kode = 'SMK' THEN s.bintang END) AS rata_bintang_smk
WITH prov, collect({w: w, smk: murid_smk, sma: murid_sma, bintang: rata_bintang_smk}) AS rows,
     toFloat(sum(murid_smk)) / sum(murid_sma) AS rasioProv
UNWIND rows AS r
WITH r.w AS w, r, rasioProv, toFloat(r.smk) / r.sma AS rasio
WITH w, r, rasioProv, rasio,
     abs(rasio - rasioProv) AS selisih_mutlak,
     CASE WHEN rasio > rasioProv THEN 'SMK dominan' ELSE 'SMA dominan' END AS arah
MERGE (dom:KategoriDominasi {nama: arah})
MERGE (w)-[rel:MEMILIKI_DOMINASI]->(dom)
SET rel.rasio_smk_per_sma = rasio,
    rel.rasio_provinsi = rasioProv,
    rel.selisih_mutlak = selisih_mutlak,
    rel.rata_bintang_smk = r.bintang
RETURN w.nama AS nama_wilayah,
       type(rel) AS relasi,
       dom.nama AS arah,
       r.sma AS murid_sma,
       r.smk AS murid_smk,
       round(rel.rasio_smk_per_sma, 3) AS rasio_smk_per_sma,
       round(rel.rasio_provinsi, 3) AS rasio_provinsi,
       round(rel.selisih_mutlak, 3) AS selisih_mutlak,
       round(rel.rata_bintang_smk, 2) AS rata_bintang_smk
ORDER BY selisih_mutlak DESC;

// 12. Profil prioritas tinjauan SMA & SMK beserta acuan provinsi (kueri tambahan Klaster C — demo dosen Angela).
// Menampilkan seluruh profil kabupaten/kota SMA dan SMK berstatus Prioritas tinjauan beserta nilai murid per sekolah, acuan, dan indikator pemicu.
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)
MATCH (p)-[:UNTUK_JENJANG]->(j:Jenjang)
RETURN w.nama AS nama_wilayah,
       j.kode AS jenjang,
       round(h.nilaiMuridPerSekolah, 2) AS murid_per_sekolah,
       round(h.nilaiAcuanMuridPerSekolah, 2) AS nilai_acuan_murid_per_sekolah,
       h.indikatorPemicu AS alasan
ORDER BY murid_per_sekolah DESC;
