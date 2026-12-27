// Q1 Tambahan (Nabilah Bunga Sulistia - Klaster A):
// Sekolah SMA mana yang jumlah muridnya lebih tinggi daripada rerata tertimbang murid per sekolah SMA Provinsi Jawa Timur?
// Set $period ke periode data pendidikan aktif, misalnya 'Snapshot 6-7 Desember 2026' (atau '2025/2026').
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
