// Q8: sekolah negeri terpadat di wilayah Prioritas tinjauan (set $period = '2025/2026')
MATCH (w:KabupatenKota)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)-[:DIKLASIFIKASIKAN_SEBAGAI]->(h:PrioritasTinjauan)
MATCH (p)-[:UNTUK_PERIODE]->(:PeriodeData {periode: $period})
MATCH (s:Sekolah {status: 'Negeri'})-[:BERADA_DI]->(w)
MATCH (s)-[:BERJENJANG]->(:Jenjang {kode: p.jenjang})
RETURN w.nama AS nama_wilayah,
       s.jenjang AS jenjang,
       s.npsn AS npsn,
       s.nama AS nama_sekolah,
       s.murid AS murid,
       s.akreditasi AS akreditasi,
       s.bintang AS bintang,
       h.nilaiMuridPerSekolah AS murid_per_sekolah_wilayah,
       h.kategori AS kategori_penalaran
ORDER BY murid DESC, nama_wilayah, nama_sekolah
LIMIT 20;
