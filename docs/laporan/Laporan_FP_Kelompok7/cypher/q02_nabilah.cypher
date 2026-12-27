// Q2: find regions with the lowest SMA+SMK pupils per 1,000 residents.
// Set $period to the education-data period and $population_year to 2026.
MATCH (w:Wilayah)-[:MEMILIKI_PROFIL]->(p:ProfilLayanan)
WHERE p.jenjang IN ['SMA', 'SMK'] AND p.periodeData = $period
WITH w,
     sum(CASE WHEN p.jenjang = 'SMA' THEN p.jumlahMuridTotal ELSE 0 END) AS muridSMA,
     sum(CASE WHEN p.jenjang = 'SMK' THEN p.jumlahMuridTotal ELSE 0 END) AS muridSMK
MATCH (w)-[:MEMILIKI_DATA_PENDUDUK]->(pop:DataPenduduk {tahun: $population_year})
WITH w, pop, muridSMA, muridSMK, muridSMA + muridSMK AS muridGabungan
RETURN w.nama AS nama_wilayah,
       muridSMA AS jumlah_murid_sma,
       muridSMK AS jumlah_murid_smk,
       muridGabungan AS jumlah_murid_sma_smk,
       pop.jumlahPenduduk AS jumlah_penduduk,
       1000.0 * muridGabungan / pop.jumlahPenduduk AS murid_per_1000_penduduk,
       pop.tahun AS tahun_penduduk,
       pop.sumber AS sumber_penduduk,
       pop.urlSumber AS url_sumber_penduduk
ORDER BY murid_per_1000_penduduk ASC;
