// TODO: masih versi lama, ganti sesuai pertanyaan di slide PPT
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:UNTUK_JENJANG]->(:Jenjang {kode: $level})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahGuruTotal > 0
RETURN w.nama AS nama_wilayah, p.jumlahMuridTotal AS jumlah_murid_total, p.jumlahGuruTotal AS jumlah_guru_total,
       toFloat(p.jumlahMuridTotal) / p.jumlahGuruTotal AS murid_per_guru, p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY murid_per_guru DESC LIMIT 10;
