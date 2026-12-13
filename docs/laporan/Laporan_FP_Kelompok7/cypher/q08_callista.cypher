// TODO: masih versi lama, ganti sesuai pertanyaan di slide PPT
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:UNTUK_JENJANG]->(:Jenjang {kode: $level})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
RETURN w.nama AS nama_wilayah, p.jumlahSekolahNegeri AS jumlah_sekolah_negeri,
       p.jumlahSekolahSwasta AS jumlah_sekolah_swasta,
       100.0 * p.jumlahSekolahNegeri / CASE WHEN p.jumlahSekolahTotal = 0 THEN 1 ELSE p.jumlahSekolahTotal END AS porsi_sekolah_negeri_pct,
       p.jumlahMuridNegeri AS jumlah_murid_negeri, p.jumlahMuridSwasta AS jumlah_murid_swasta,
       100.0 * p.jumlahMuridNegeri / CASE WHEN p.jumlahMuridTotal = 0 THEN 1 ELSE p.jumlahMuridTotal END AS porsi_murid_negeri_pct,
       p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY porsi_murid_negeri_pct DESC;
