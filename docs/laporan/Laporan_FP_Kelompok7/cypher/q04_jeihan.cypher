// Q4: rasio murid SMK : SMA per wilayah dibanding provinsi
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
