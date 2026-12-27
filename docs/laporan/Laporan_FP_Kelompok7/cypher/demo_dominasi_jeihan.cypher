// Demo: hubungkan KabupatenKota langsung ke node KategoriDominasi (SMA dominan / SMK dominan)
MATCH (prov:Provinsi)<-[:BAGIAN_DARI]-(w:KabupatenKota)<-[:BERADA_DI]-(s:Sekolah)-[:BERJENJANG]->(j:Jenjang)
WITH prov, w,
     sum(CASE j.kode WHEN 'SMK' THEN s.murid ELSE 0 END) AS murid_smk,
     sum(CASE j.kode WHEN 'SMA' THEN s.murid ELSE 0 END) AS murid_sma,
     avg(CASE WHEN j.kode = 'SMK' THEN s.bintang END) AS rata_bintang_smk
WITH prov, collect({w: w, smk: murid_smk, sma: murid_sma, bintang: rata_bintang_smk}) AS rows,
     toFloat(sum(murid_smk)) / sum(murid_sma) AS rasioProv
UNWIND rows AS r
WITH r.w AS w, r, rasioProv, toFloat(r.smk) / r.sma AS rasio
WITH w, r, rasioProv, rasio,
     abs(rasio - rasioProv) AS selisih_mutlak,
     CASE WHEN rasio > rasioProv THEN 'SMK dominan' ELSE 'SMA dominan' END AS arah
MERGE (dom:KategoriDominasi {nama: arah})
MERGE (w)-[rel:MEMILIKI_DOMINASI]->(dom)
SET rel.rasio_smk_per_sma = rasio,
    rel.rasio_provinsi = rasioProv,
    rel.selisih_mutlak = selisih_mutlak,
    rel.rata_bintang_smk = r.bintang
RETURN w, rel, dom;
