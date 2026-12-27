MATCH (p:ProfilLayanan)
WITH p.jenjang AS level, p.periodeData AS period, collect(p) AS profiles,
     sum(p.jumlahMuridTotal) AS totalMurid,
     sum(p.jumlahSekolahTotal) AS totalSekolah,
     sum(p.jumlahGuruTotal) AS totalGuru
WITH level, period, profiles,
     CASE WHEN totalSekolah = 0 THEN 0.0 ELSE toFloat(totalMurid) / totalSekolah END AS acuanSekolah,
     CASE WHEN totalGuru = 0 THEN 0.0 ELSE toFloat(totalMurid) / totalGuru END AS acuanGuru
UNWIND profiles AS p
WITH p, acuanSekolah, acuanGuru,
     CASE WHEN p.jumlahSekolahTotal = 0 THEN null ELSE toFloat(p.jumlahMuridTotal) / p.jumlahSekolahTotal END AS rasioSekolah,
     CASE WHEN p.jumlahGuruTotal = 0 THEN null ELSE toFloat(p.jumlahMuridTotal) / p.jumlahGuruTotal END AS rasioGuru
MATCH (result:HasilAnalisis {id: p.id + '-hasil'})
SET result.kategori = CASE
        WHEN rasioSekolah IS NULL OR rasioGuru IS NULL THEN 'Data belum cukup'
        WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Prioritas tinjauan'
        WHEN rasioSekolah > acuanSekolah OR rasioGuru > acuanGuru THEN 'Perlu ditinjau'
        ELSE 'Pemantauan' END,
    result.indikatorPemicu = CASE
        WHEN rasioSekolah IS NULL OR rasioGuru IS NULL THEN 'Jumlah sekolah atau guru tidak tersedia'
        WHEN rasioSekolah > acuanSekolah AND rasioGuru > acuanGuru THEN 'Murid per sekolah dan murid per guru di atas pembanding'
        WHEN rasioSekolah > acuanSekolah THEN 'Murid per sekolah di atas pembanding'
        WHEN rasioGuru > acuanGuru THEN 'Murid per guru di atas pembanding'
        ELSE 'Kedua indikator tidak melampaui pembanding' END,
    result.nilaiMuridPerSekolah = rasioSekolah,
    result.nilaiMuridPerGuru = rasioGuru,
    result.nilaiAcuanMuridPerSekolah = acuanSekolah,
    result.nilaiAcuanMuridPerGuru = acuanGuru,
    result.waktuAnalisis = datetime()
REMOVE result:PrioritasTinjauan:PerluDitinjau:Pemantauan:DataBelumCukup
FOREACH (_ IN CASE WHEN result.kategori = 'Prioritas tinjauan' THEN [1] ELSE [] END | SET result:PrioritasTinjauan)
FOREACH (_ IN CASE WHEN result.kategori = 'Perlu ditinjau' THEN [1] ELSE [] END | SET result:PerluDitinjau)
FOREACH (_ IN CASE WHEN result.kategori = 'Pemantauan' THEN [1] ELSE [] END | SET result:Pemantauan)
FOREACH (_ IN CASE WHEN result.kategori = 'Data belum cukup' THEN [1] ELSE [] END | SET result:DataBelumCukup)
