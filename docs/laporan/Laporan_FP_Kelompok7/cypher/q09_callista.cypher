// Demo: relasi langsung 20 sekolah negeri terpadat ke KabupatenKota berstatus Prioritas tinjauan
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: '2025/2026'})
MATCH (s:Sekolah {status: 'Negeri'})-[:BERADA_DI]->(w)
MATCH (s)-[:BERJENJANG]->(:Jenjang {kode: p.jenjang})
WITH w, s, h
ORDER BY s.murid DESC, w.nama, s.nama
LIMIT 20
MERGE (s)-[r:SEKOLAH_TERPADAT_DI]->(w)
SET r.jumlahMurid = s.murid,
    r.jenjang = s.jenjang
RETURN w.nama AS nama_wilayah,
       r.jenjang AS jenjang,
       s.npsn AS npsn,
       s.nama AS nama_sekolah,
       type(r) AS relasi,
       r.jumlahMurid AS murid,
       s.akreditasi AS akreditasi,
       s.bintang AS bintang,
       h.nilaiMuridPerSekolah AS murid_per_sekolah_wilayah,
       h.kategori AS kategori_penalaran
ORDER BY murid DESC, nama_wilayah, nama_sekolah;
