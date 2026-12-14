from __future__ import annotations

import os
from typing import Any

import pandas as pd
from data_service import school_rows
from query_service import QUERY_CODE

IMPORT_CYPHER = """
MERGE (province:Wilayah:WilayahAdministratif:Provinsi {kode: '35'})
SET province.nama = 'Provinsi Jawa Timur'
WITH province, $rows AS rows
UNWIND rows AS r
MERGE (w:Wilayah:WilayahAdministratif:KabupatenKota {kode: r.kode_wilayah})
SET w.nama = r.nama_wilayah
MERGE (w)-[:BAGIAN_DARI]->(province)
MERGE (level:Jenjang:SatuanPendidikan:PendidikanMenengah {kode: r.jenjang})
SET level.nama = r.jenjang
FOREACH (_ IN CASE WHEN r.jenjang = 'SMA' THEN [1] ELSE [] END | SET level:SMA)
FOREACH (_ IN CASE WHEN r.jenjang = 'SMK' THEN [1] ELSE [] END | SET level:SMK)
MERGE (period:PeriodePendidikan:PeriodeData {periode: r.periode_data})
MERGE (source:SumberData {nama: r.sumber, url: r.url_sumber})
SET source.tanggalAkses = date(), source.statusVerifikasi = CASE WHEN r.sumber STARTS WITH 'SIMULASI' THEN 'SIMULASI' ELSE 'Belum diverifikasi' END
FOREACH (_ IN CASE WHEN r.sumber CONTAINS 'GeoPortal' THEN [1] ELSE [] END | SET source:SumberGeoPortal)
FOREACH (_ IN CASE WHEN r.sumber CONTAINS 'Data Induk PTK' THEN [1] ELSE [] END | SET source:SumberDataIndukPTK)
MERGE (source)-[:MELIPUTI_WILAYAH]->(w)
MERGE (source)-[:MEREPRESENTASIKAN_PERIODE]->(period)
MERGE (p:ProfilLayanan {id: r.kode_wilayah + '-' + r.jenjang + '-' + r.periode_data})
SET p.kodeWilayah = r.kode_wilayah, p.namaWilayah = r.nama_wilayah,
    p.jenjang = r.jenjang, p.periodeData = r.periode_data,
    p.jumlahSekolahNegeri = toInteger(r.jumlah_sekolah_negeri),
    p.jumlahSekolahSwasta = toInteger(r.jumlah_sekolah_swasta),
    p.jumlahGuruNegeri = toInteger(r.jumlah_guru_negeri),
    p.jumlahGuruSwasta = toInteger(r.jumlah_guru_swasta),
    p.jumlahMuridNegeri = toInteger(r.jumlah_murid_negeri),
    p.jumlahMuridSwasta = toInteger(r.jumlah_murid_swasta),
    p.jumlahSekolahTotal = toInteger(r.jumlah_sekolah_negeri) + toInteger(r.jumlah_sekolah_swasta),
    p.jumlahGuruTotal = toInteger(r.jumlah_guru_negeri) + toInteger(r.jumlah_guru_swasta),
    p.jumlahMuridTotal = toInteger(r.jumlah_murid_negeri) + toInteger(r.jumlah_murid_swasta),
    p.sumber = r.sumber, p.urlSumber = r.url_sumber
FOREACH (_ IN CASE WHEN r.jenjang = 'SMA' THEN [1] ELSE [] END | SET p:ProfilLayananSMA)
FOREACH (_ IN CASE WHEN r.jenjang = 'SMK' THEN [1] ELSE [] END | SET p:ProfilLayananSMK)
MERGE (w)-[:MEMILIKI_PROFIL]->(p)
MERGE (p)-[:UNTUK_JENJANG]->(level)
MERGE (p)-[:UNTUK_PERIODE]->(period)
MERGE (p)-[:SUMBER_DARI]->(source)
WITH p, r,
     toFloat(toInteger(r.jumlah_murid_negeri) + toInteger(r.jumlah_murid_swasta)) /
       CASE WHEN toInteger(r.jumlah_sekolah_negeri) + toInteger(r.jumlah_sekolah_swasta) = 0 THEN 1 ELSE toInteger(r.jumlah_sekolah_negeri) + toInteger(r.jumlah_sekolah_swasta) END AS perSchool,
     toFloat(toInteger(r.jumlah_murid_negeri) + toInteger(r.jumlah_murid_swasta)) /
       CASE WHEN toInteger(r.jumlah_guru_negeri) + toInteger(r.jumlah_guru_swasta) = 0 THEN 1 ELSE toInteger(r.jumlah_guru_negeri) + toInteger(r.jumlah_guru_swasta) END AS perTeacher
MERGE (i1:Indikator:RasioMuridPerSekolah {id: p.id + '-murid-sekolah'})
SET i1.nilai = perSchool, i1.rumus = 'jumlah murid total / jumlah sekolah total', i1.satuan = 'murid/sekolah'
MERGE (i2:Indikator:RasioMuridPerGuru {id: p.id + '-murid-guru'})
SET i2.nilai = perTeacher, i2.rumus = 'jumlah murid total / jumlah guru total', i2.satuan = 'murid/guru'
MERGE (p)-[:MEMILIKI_INDIKATOR]->(i1)
MERGE (p)-[:MEMILIKI_INDIKATOR]->(i2)
MERGE (result:HasilAnalisis {id: p.id + '-hasil'})
SET result.kategori = 'Perlu dihitung', result.waktuAnalisis = datetime(), result.nilaiAcuan = null
MERGE (p)-[:DIKLASIFIKASIKAN_SEBAGAI]->(result)
"""

CLASSIFY_CYPHER = """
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
"""

SCHOOL_IMPORT_CYPHER = """
UNWIND $rows AS r
MATCH (w:KabupatenKota {kode: r.kode_wilayah})
MATCH (level:Jenjang {kode: r.jenjang})
MERGE (s:Sekolah {npsn: r.npsn})
SET s.nama = r.nama, s.jenjang = r.jenjang, s.status = r.status, s.akreditasi = r.akreditasi,
    s.mutu = r.mutu, s.bintang = r.bintang, s.murid = r.murid
FOREACH (_ IN CASE WHEN r.jenjang = 'SMA' THEN [1] ELSE [] END | SET s:SekolahSMA)
FOREACH (_ IN CASE WHEN r.jenjang = 'SMK' THEN [1] ELSE [] END | SET s:SekolahSMK)
MERGE (s)-[:BERADA_DI]->(w)
MERGE (s)-[:BERJENJANG]->(level)
MERGE (k:Koordinat {id: r.npsn + '-koordinat'})
SET k.latitude = r.latitude, k.longitude = r.longitude, k.tanggalPembaruan = r.sinkron_terakhir
MERGE (s)-[:MEMILIKI_KOORDINAT]->(k)
"""

COUNT_CYPHER = """
RETURN COUNT { MATCH (n) } AS nodes, COUNT { MATCH ()-[r]->() } AS relationships
"""

SCHOOL_IMPORT_BATCH_SIZE = 250

IMPORT_POPULATION_CYPHER = """
MERGE (province:Wilayah {kode: '35'})
WITH province, $rows AS rows
UNWIND rows AS r
MERGE (w:Wilayah {kode: r.kode_wilayah})
SET w.nama = r.nama_wilayah
MERGE (w)-[:BAGIAN_DARI]->(province)
MERGE (pop:DataPenduduk {id: r.kode_wilayah + '-' + toString(r.tahun_penduduk)})
SET pop.kodeWilayah = r.kode_wilayah, pop.namaWilayah = r.nama_wilayah,
    pop.jumlahPenduduk = toInteger(r.jumlah_penduduk), pop.tahun = toInteger(r.tahun_penduduk),
    pop.sumber = r.sumber_penduduk, pop.urlSumber = r.url_sumber_penduduk
MERGE (w)-[:MEMILIKI_DATA_PENDUDUK]->(pop)
"""


class GraphService:
    def __init__(self) -> None:
        self.driver = None
        self.error = ""
        self.database = os.getenv("NEO4J_DATABASE", "").strip()
        uri = os.getenv("NEO4J_URI", "").strip()
        username = os.getenv("NEO4J_USERNAME", "").strip()
        password = os.getenv("NEO4J_PASSWORD", "")
        if not (uri and username and password):
            self.error = "Kredensial Neo4j belum diatur; mode lokal aktif."
            return
        try:
            from neo4j import GraphDatabase

            self.driver = GraphDatabase.driver(uri, auth=(username, password))
            self.driver.verify_connectivity()
        except Exception as exc:  # Network or configuration issues should not block local demo mode.
            self.error = f"Neo4j tidak terhubung: {exc.__class__.__name__}"
            self.driver = None

    @property
    def connected(self) -> bool:
        return self.driver is not None

    def import_profiles(self, profiles: pd.DataFrame, population: pd.DataFrame | None = None) -> dict[str, Any]:
        if self.driver is None:
            return {"ok": False, "message": self.error}
        rows = profiles.to_dict(orient="records")
        population_rows = population.to_dict(orient="records") if population is not None else []
        try:
            with self.driver.session(database=self.database or None) as session:
                session.run("CREATE CONSTRAINT wilayah_kode IF NOT EXISTS FOR (n:Wilayah) REQUIRE n.kode IS UNIQUE")
                session.run("CREATE CONSTRAINT profil_id IF NOT EXISTS FOR (n:ProfilLayanan) REQUIRE n.id IS UNIQUE")
                session.run("CREATE CONSTRAINT indikator_id IF NOT EXISTS FOR (n:Indikator) REQUIRE n.id IS UNIQUE")
                session.run("CREATE CONSTRAINT hasil_id IF NOT EXISTS FOR (n:HasilAnalisis) REQUIRE n.id IS UNIQUE")
                session.run("CREATE CONSTRAINT sekolah_npsn IF NOT EXISTS FOR (n:Sekolah) REQUIRE n.npsn IS UNIQUE")
                session.run("CREATE CONSTRAINT koordinat_id IF NOT EXISTS FOR (n:Koordinat) REQUIRE n.id IS UNIQUE")
                session.run("CREATE CONSTRAINT data_penduduk_id IF NOT EXISTS FOR (n:DataPenduduk) REQUIRE n.id IS UNIQUE")
                session.run(IMPORT_CYPHER, rows=rows).consume()
                if population_rows:
                    session.run(IMPORT_POPULATION_CYPHER, rows=population_rows).consume()
                session.run(CLASSIFY_CYPHER).consume()
                schools = school_rows()
                for start in range(0, len(schools), SCHOOL_IMPORT_BATCH_SIZE):
                    batch = schools[start:start + SCHOOL_IMPORT_BATCH_SIZE]
                    session.run(SCHOOL_IMPORT_CYPHER, rows=batch).consume()
            return {"ok": True, "message": f"{len(rows)} profil, {len(schools)} sekolah, dan {len(population_rows)} data penduduk disinkronkan ke Neo4j."}
        except Exception as exc:
            return {"ok": False, "message": f"Impor Neo4j gagal: {exc.__class__.__name__}"}

    def run_vital_query(self, query_id: int, level: str, period: str, population_year: int = 2026) -> list[dict[str, Any]] | None:
        if self.driver is None or query_id not in QUERY_CODE:
            return None
        try:
            with self.driver.session(database=self.database or None) as session:
                result = session.run(QUERY_CODE[query_id], level=level, period=period, population_year=population_year)
                return [record.data() for record in result]
        except Exception as exc:
            self.error = f"Kueri Neo4j gagal: {exc.__class__.__name__}"
            return None

    def counts(self) -> dict[str, int] | None:
        if self.driver is None:
            return None
        try:
            with self.driver.session(database=self.database or None) as session:
                record = session.run(COUNT_CYPHER).single()
                return {"nodes": int(record["nodes"]), "relationships": int(record["relationships"])} if record else None
        except Exception:
            return None

    def close(self) -> None:
        if self.driver is not None:
            self.driver.close()
