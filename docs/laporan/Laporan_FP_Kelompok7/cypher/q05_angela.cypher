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
RETURN w.nama AS nama_wilayah, rasioSekolah AS murid_per_sekolah, acuanSekolah AS nilai_acuan_murid_per_sekolah,
       rasioGuru AS murid_per_guru, acuanGuru AS nilai_acuan_murid_per_guru,
      CASE WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Kedua rasio di atas pembanding'
          WHEN rasioSekolah > acuanSekolah THEN 'Murid per sekolah di atas pembanding'
          WHEN rasioGuru > acuanGuru THEN 'Murid per guru di atas pembanding'
          ELSE 'Kedua indikator tidak melampaui pembanding' END AS alasan,
       CASE WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Prioritas tinjauan'
            WHEN rasioSekolah > acuanSekolah OR rasioGuru > acuanGuru THEN 'Perlu ditinjau'
            ELSE 'Pemantauan' END AS kategori, p.sumber AS sumber, p.urlSumber AS url_sumber
ORDER BY rasioSekolah DESC;
