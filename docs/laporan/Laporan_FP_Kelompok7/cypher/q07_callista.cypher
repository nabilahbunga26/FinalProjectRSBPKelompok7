// Q7: wilayah paling bergantung pada sekolah swasta dan mutu sekolah swastanya (SMA+SMK)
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
