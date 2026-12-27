// Q1: compare SMA pupils per school with the weighted provincial average.
// Set $period to the education-data period, for example '2025/2026'.
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan {jenjang: 'SMA'})
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
WHERE p.jumlahSekolahTotal > 0
WITH collect({wilayah: w, profil: p}) AS rows,
     sum(p.jumlahMuridTotal) AS totalMurid,
     sum(p.jumlahSekolahTotal) AS totalSekolah
WITH rows, toFloat(totalMurid) / totalSekolah AS rerataProvinsi
UNWIND rows AS row
WITH row.wilayah AS w, row.profil AS p, rerataProvinsi,
     toFloat(row.profil.jumlahMuridTotal) / row.profil.jumlahSekolahTotal AS rasio
RETURN w.nama AS nama_wilayah,
       p.jumlahMuridTotal AS jumlah_murid_total,
       p.jumlahSekolahTotal AS jumlah_sekolah_total,
       rasio AS murid_per_sekolah,
       rerataProvinsi AS rerata_provinsi_murid_per_sekolah,
       rasio - rerataProvinsi AS selisih_dari_rerata,
       CASE WHEN rerataProvinsi = 0 THEN 0.0
            ELSE 100.0 * (rasio - rerataProvinsi) / rerataProvinsi END AS selisih_persen,
       p.sumber AS sumber,
       p.urlSumber AS url_sumber
ORDER BY selisih_dari_rerata DESC;
