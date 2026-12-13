// TODO: masih versi lama, ganti sesuai pertanyaan di slide PPT
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:UNTUK_JENJANG]->(:Jenjang {kode: $level})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahSekolahTotal > 0
RETURN w.nama AS nama_wilayah, p.jumlahMuridTotal AS jumlah_murid_total, p.jumlahSekolahTotal AS jumlah_sekolah_total,
       toFloat(p.jumlahMuridTotal) / p.jumlahSekolahTotal AS murid_per_sekolah, p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY murid_per_sekolah DESC LIMIT 10;
