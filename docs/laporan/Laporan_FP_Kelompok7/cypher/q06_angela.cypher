MATCH (s:Sekolah)-[:BERADA_DI]->(w:KabupatenKota)
WITH w, s, (s.bintang IN [1, 2] OR s.akreditasi IN ['C', 'Belum Terakreditasi', 'Tidak Terakreditasi']) AS mutuRendah
WITH w, count(s) AS jumlah_sekolah, sum(s.murid) AS murid_total,
     sum(CASE WHEN mutuRendah THEN 1 ELSE 0 END) AS sekolah_mutu_rendah,
     sum(CASE WHEN mutuRendah THEN s.murid ELSE 0 END) AS murid_mutu_rendah
RETURN w.nama AS nama_wilayah, jumlah_sekolah, sekolah_mutu_rendah, murid_total, murid_mutu_rendah,
       100.0 * murid_mutu_rendah / CASE WHEN murid_total = 0 THEN 1 ELSE murid_total END AS porsi_murid_mutu_rendah_pct
ORDER BY murid_mutu_rendah DESC, nama_wilayah;
