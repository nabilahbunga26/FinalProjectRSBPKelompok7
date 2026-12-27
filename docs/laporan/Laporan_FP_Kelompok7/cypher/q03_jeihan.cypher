// Q3: murid per guru SMA tertinggi, dibanding acuan provinsi (set $period = '2025/2026')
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
