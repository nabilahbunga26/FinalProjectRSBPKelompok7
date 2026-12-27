from __future__ import annotations

from datetime import date
import math
import re
from pathlib import Path
from typing import Any

import pandas as pd
import numpy as np
from map_service import MAP_SOURCE_NAME, MAP_SOURCE_URL, load_school_features

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOADED_DATA = DATA_DIR / "profil_layanan.csv"
GEOJSON_SNAPSHOT = "Snapshot GeoPortal 6 Desember 2026"
PTK_SOURCE_URL = "https://data.kemendikdasmen.go.id/data-induk/ptk/050000/jumlah-per-wilayah"
POPULATION_YEAR = 2026
POPULATION_SOURCE_NAME = "BPS Provinsi Jawa Timur - Penduduk kabupaten/kota 2026"
POPULATION_SOURCE_URL = "https://jatim.bps.go.id/id/statistics-table/3/V1ZSbFRUY3lTbFpEYTNsVWNGcDZjek53YkhsNFFUMDkjMw%3D%3D/penduduk"
POPULATION_CSV = DATA_DIR / "sumber" / "bps" / "penduduk_kabkota_jatim_2026.csv"

REGIONS = [
    ("3501", "Kabupaten Pacitan"), ("3502", "Kabupaten Ponorogo"),
    ("3503", "Kabupaten Trenggalek"), ("3504", "Kabupaten Tulungagung"),
    ("3505", "Kabupaten Blitar"), ("3506", "Kabupaten Kediri"),
    ("3507", "Kabupaten Malang"), ("3508", "Kabupaten Lumajang"),
    ("3509", "Kabupaten Jember"), ("3510", "Kabupaten Banyuwangi"),
    ("3511", "Kabupaten Bondowoso"), ("3512", "Kabupaten Situbondo"),
    ("3513", "Kabupaten Probolinggo"), ("3514", "Kabupaten Pasuruan"),
    ("3515", "Kabupaten Sidoarjo"), ("3516", "Kabupaten Mojokerto"),
    ("3517", "Kabupaten Jombang"), ("3518", "Kabupaten Nganjuk"),
    ("3519", "Kabupaten Madiun"), ("3520", "Kabupaten Magetan"),
    ("3521", "Kabupaten Ngawi"), ("3522", "Kabupaten Bojonegoro"),
    ("3523", "Kabupaten Tuban"), ("3524", "Kabupaten Lamongan"),
    ("3525", "Kabupaten Gresik"), ("3526", "Kabupaten Bangkalan"),
    ("3527", "Kabupaten Sampang"), ("3528", "Kabupaten Pamekasan"),
    ("3529", "Kabupaten Sumenep"), ("3571", "Kota Kediri"),
    ("3572", "Kota Blitar"), ("3573", "Kota Malang"),
    ("3574", "Kota Probolinggo"), ("3575", "Kota Pasuruan"),
    ("3576", "Kota Mojokerto"), ("3577", "Kota Madiun"),
    ("3578", "Kota Surabaya"), ("3579", "Kota Batu"),
]

CSV_COLUMNS = [
    "kode_wilayah", "nama_wilayah", "jenjang", "periode_data",
    "jumlah_sekolah_negeri", "jumlah_sekolah_swasta",
    "jumlah_guru_negeri", "jumlah_guru_swasta",
    "jumlah_murid_negeri", "jumlah_murid_swasta",
    "sumber", "url_sumber",
]
NUMERIC_COLUMNS = CSV_COLUMNS[4:10]

SOURCES = [
    {
        "name": "Data Induk PTK Kemendikdasmen - guru SMA",
        "url": PTK_SOURCE_URL + "?bentuk=sma&jenisPtk=guru",
        "kind": "Dataset utama",
    },
    {
        "name": "Data Induk PTK Kemendikdasmen - guru SMK",
        "url": PTK_SOURCE_URL + "?bentuk=smk&jenisPtk=guru",
        "kind": "Dataset utama",
    },
    {
        "name": "Daftar induk satuan pendidikan",
        "url": "https://data.kemendikdasmen.go.id/data-induk/satpen/050000/daftar",
        "kind": "Validasi sekolah",
    },
    {
        "name": "Jumlah murid per satuan pendidikan",
        "url": "https://data.kemendikdasmen.go.id/data-induk/pd/050000/jumlah-per-satuan-pendidikan",
        "kind": "Validasi murid",
    },
    {
        "name": "GeoPortal Pendidikan Jawa Timur",
        "url": "https://dapodikjatim.online/gis/",
        "kind": "Peta, perlu validasi",
    },
    {
        "name": "GeoJSON titik pendidikan Jawa Timur",
        "url": "https://dapodikjatim.online/gis/data/pendidikan_PT.geojson",
        "kind": "Koordinat, perlu validasi",
    },
    {
        "name": "Statistik SMA tahun ajaran 2025/2026",
        "url": "https://data.kemendikdasmen.go.id/publikasi/p/buku-statistik/statistik-sekolah-menengah-atas-sma-tahun-2025-2026-2026-sma-ma-sederajat",
        "kind": "Publikasi pembanding",
    },
    {
        "name": "Statistik SMK tahun ajaran 2025/2026",
        "url": "https://data.kemendikdasmen.go.id/publikasi/p/buku-statistik/statistik-sekolah-menengah-kejuruan-smk-tahun-2025-2026-2026-smk-mak-sederajat",
        "kind": "Publikasi pembanding",
    },
    {
        "name": "Ikhtisar Data Pendidikan 2025/2026",
        "url": "https://data.kemendikdasmen.go.id/publikasi/p/buku-statistik/ikhtisar-data-pendidikan-tahun-2025-2026-2026",
        "kind": "Publikasi pembanding",
    },
    {
        "name": "Murid SMA/SMK menurut status kesiswaan",
        "url": "https://data.go.id/dataset/dataset/jumlah-siswa-sma-smk-pk-plk-berdasarkan-status-kesiswaan-menurut-kabupaten-kota1",
        "kind": "Dataset pembanding",
    },
    {
        "name": "Murid SMA/SMK per tingkat kelas",
        "url": "https://data.go.id/dataset/dataset/jumlah-siswa-sma-smk-pk-plk-per-tingkat1",
        "kind": "Dataset pembanding",
    },
    {
        "name": "Jumlah murid per wilayah",
        "url": "https://data.kemendikdasmen.go.id/data-induk/pd/050000/jumlah-per-wilayah",
        "kind": "Validasi murid",
    },
    {
        "name": "Penduduk dan kepadatan wilayah (BPS)",
        "url": "https://jatim.bps.go.id/en/statistics-table/3/V1ZSbFRUY3lTbFpEYTNsVWNGcDZjek53YkhsNFFUMDkjMw%3D%3D/penduduk",
        "kind": "Konteks wilayah",
    },
    {
        "name": "Jawa Timur Dalam Angka 2026",
        "url": "https://jatim.bps.go.id/id/publication/2026/02/27/19b010f5faca007f15a32d23/jawa-timur-province-in-figures-2026.html",
        "kind": "Publikasi pembanding",
    },
]


def geoportal_profiles() -> pd.DataFrame:
    region_lookup = _region_lookup()

    schools: dict[tuple[str, str, str], dict[str, int]] = {}
    for feature in load_school_features():
        properties = feature["properties"]
        region = region_lookup.get(properties.get("kabupaten", ""))
        if region is None:
            continue
        code, name = region
        key = (code, properties["jenjang"], properties["status"])
        schools.setdefault(key, {})[properties["npsn"]] = int(properties.get("murid") or 0)

    rows = []
    for code, name in REGIONS:
        source_name = "Kab. " + name[len("Kabupaten "):] if name.startswith("Kabupaten ") else name
        for level in ("SMA", "SMK"):
            public = schools.get((code, level, "Negeri"), {})
            private = schools.get((code, level, "Swasta"), {})
            rows.append({
                "kode_wilayah": code,
                "nama_wilayah": name,
                "jenjang": level,
                "periode_data": GEOJSON_SNAPSHOT,
                "jumlah_sekolah_negeri": len(public),
                "jumlah_sekolah_swasta": len(private),
                "jumlah_guru_negeri": 0,
                "jumlah_guru_swasta": 0,
                "jumlah_murid_negeri": sum(public.values()),
                "jumlah_murid_swasta": sum(private.values()),
                "sumber": MAP_SOURCE_NAME,
                "url_sumber": MAP_SOURCE_URL,
            })
    return pd.DataFrame(rows, columns=CSV_COLUMNS)


def normalize_profiles(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [column for column in CSV_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("Kolom wajib tidak ditemukan: " + ", ".join(missing))
    result = frame[CSV_COLUMNS].copy()
    identity_columns = ["kode_wilayah", "nama_wilayah", "jenjang", "periode_data"]
    if result[identity_columns].isna().any().any():
        raise ValueError("Identitas wilayah, jenjang, dan periode tidak boleh kosong.")
    for column in identity_columns:
        result[column] = result[column].astype("string").str.strip()
    if result[identity_columns].eq("").any().any():
        raise ValueError("Identitas wilayah, jenjang, dan periode tidak boleh kosong.")
    result["jenjang"] = result["jenjang"].str.upper()
    if not result["jenjang"].isin(["SMA", "SMK"]).all():
        raise ValueError("Kolom jenjang hanya menerima SMA atau SMK.")
    if result["periode_data"].nunique() != 1:
        raise ValueError("Satu dataset harus menggunakan satu periode atau snapshot yang konsisten.")
    for column in NUMERIC_COLUMNS:
        result[column] = pd.to_numeric(result[column], errors="coerce")
    if result[NUMERIC_COLUMNS].isna().any().any():
        raise ValueError("Jumlah sekolah, guru, dan murid wajib berupa angka dan tidak boleh kosong.")
    if not np.isfinite(result[NUMERIC_COLUMNS].to_numpy(dtype="float64")).all():
        raise ValueError("Jumlah sekolah, guru, dan murid harus berupa angka terbatas.")
    if (result[NUMERIC_COLUMNS] < 0).any().any():
        raise ValueError("Nilai jumlah tidak boleh negatif.")
    if (result[NUMERIC_COLUMNS] % 1 != 0).any().any():
        raise ValueError("Jumlah sekolah, guru, dan murid harus berupa bilangan bulat.")
    keys = ["kode_wilayah", "jenjang", "periode_data"]
    if result.duplicated(keys).any():
        raise ValueError("Ada baris ganda untuk kombinasi kode wilayah, jenjang, dan tahun ajaran.")
    result["sumber"] = result["sumber"].fillna("").astype(str).str.strip()
    result["url_sumber"] = result["url_sumber"].fillna("").astype(str).str.strip()
    if (result["sumber"] == "").any() or (result["url_sumber"] == "").any():
        raise ValueError("Sumber dan URL sumber perlu diisi pada setiap baris.")
    if not result["url_sumber"].str.startswith(("http://", "https://")).all():
        raise ValueError("URL sumber harus diawali http:// atau https://.")
    for column in NUMERIC_COLUMNS:
        result[column] = result[column].astype(int)
    return result


def load_profiles() -> tuple[pd.DataFrame, str]:
    if UPLOADED_DATA.exists():
        return normalize_profiles(pd.read_csv(UPLOADED_DATA)), "csv"
    return geoportal_profiles(), "geoportal"


def load_population() -> pd.DataFrame:
    """Return the BPS population snapshot keyed to the app's regional codes."""
    population = pd.read_csv(POPULATION_CSV, dtype={"kode_wilayah": "string"})
    expected = {"kode_wilayah", "nama_wilayah", "tahun", "jumlah_penduduk"}
    if not expected.issubset(population.columns):
        raise ValueError("Berkas CSV penduduk BPS tidak memiliki kolom yang diperlukan.")
    population = population.rename(columns={"tahun": "tahun_penduduk"})
    population["kode_wilayah"] = population["kode_wilayah"].astype(str).str.strip()
    population["nama_wilayah"] = population["nama_wilayah"].astype(str).str.strip()
    population["jumlah_penduduk"] = pd.to_numeric(population["jumlah_penduduk"], errors="raise").astype(int)
    population["tahun_penduduk"] = pd.to_numeric(population["tahun_penduduk"], errors="raise").astype(int)
    if (population["tahun_penduduk"] != POPULATION_YEAR).any() or population["kode_wilayah"].nunique() != 38:
        raise ValueError("Berkas penduduk BPS harus berisi tepat 38 wilayah untuk tahun 2026.")
    population["sumber_penduduk"] = POPULATION_SOURCE_NAME
    population["url_sumber_penduduk"] = POPULATION_SOURCE_URL
    return population[["kode_wilayah", "nama_wilayah", "jumlah_penduduk", "tahun_penduduk", "sumber_penduduk", "url_sumber_penduduk"]]


def save_uploaded_profiles(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = normalize_profiles(frame)
    if cleaned.empty:
        raise ValueError("File CSV tidak berisi data.")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(UPLOADED_DATA, index=False)
    return cleaned


def enrich_profiles(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["jumlah_sekolah_total"] = result["jumlah_sekolah_negeri"] + result["jumlah_sekolah_swasta"]
    result["jumlah_guru_total"] = result["jumlah_guru_negeri"] + result["jumlah_guru_swasta"]
    result["jumlah_murid_total"] = result["jumlah_murid_negeri"] + result["jumlah_murid_swasta"]
    result["murid_per_sekolah"] = result.apply(
        lambda row: row["jumlah_murid_total"] / row["jumlah_sekolah_total"] if row["jumlah_sekolah_total"] else None,
        axis=1,
    )
    result["murid_per_guru"] = result.apply(
        lambda row: row["jumlah_murid_total"] / row["jumlah_guru_total"] if row["jumlah_guru_total"] else None,
        axis=1,
    )
    result["porsi_sekolah_swasta_pct"] = result.apply(
        lambda row: 100 * row["jumlah_sekolah_swasta"] / row["jumlah_sekolah_total"] if row["jumlah_sekolah_total"] else 0,
        axis=1,
    )
    result["porsi_murid_swasta_pct"] = result.apply(
        lambda row: 100 * row["jumlah_murid_swasta"] / row["jumlah_murid_total"] if row["jumlah_murid_total"] else 0,
        axis=1,
    )
    return result


def classify_profiles(frame: pd.DataFrame, level: str) -> tuple[pd.DataFrame, dict[str, float]]:
    selected = enrich_profiles(frame[frame["jenjang"] == level].copy())
    valid_schools = selected[selected["jumlah_sekolah_total"] > 0]
    valid_teachers = selected[selected["jumlah_guru_total"] > 0]
    school_benchmark = 0.0
    teacher_benchmark = 0.0
    if not valid_schools.empty:
        totals = valid_schools[["jumlah_murid_total", "jumlah_sekolah_total"]].sum()
        school_benchmark = float(totals["jumlah_murid_total"] / totals["jumlah_sekolah_total"])
    if not valid_teachers.empty:
        teacher_totals = valid_teachers[["jumlah_murid_total", "jumlah_guru_total"]].sum()
        teacher_benchmark = float(teacher_totals["jumlah_murid_total"] / teacher_totals["jumlah_guru_total"])
    benchmarks = {
        "murid_per_sekolah": school_benchmark,
        "murid_per_guru": teacher_benchmark,
    }
    if valid_schools.empty:
        selected["kategori"] = "Data belum cukup"
        selected["alasan"] = "Jumlah sekolah atau murid tidak tersedia."
        return selected, benchmarks
    if valid_teachers.empty:
        selected["kategori"] = "Data guru belum tersedia"
        selected["alasan"] = "Sumber data aktif tidak memuat jumlah guru."
        return selected, benchmarks

    def reason(row: pd.Series) -> tuple[str, str]:
        school_high = bool(row["murid_per_sekolah"] is not None and row["murid_per_sekolah"] > benchmarks["murid_per_sekolah"])
        teacher_high = bool(row["murid_per_guru"] is not None and row["murid_per_guru"] > benchmarks["murid_per_guru"])
        if school_high and teacher_high:
            category = "Prioritas tinjauan"
        elif school_high or teacher_high:
            category = "Perlu ditinjau"
        else:
            category = "Pemantauan"
        triggers = []
        if school_high:
            triggers.append("murid per sekolah di atas pembanding")
        if teacher_high:
            triggers.append("murid per guru di atas pembanding")
        return category, "; ".join(triggers) if triggers else "kedua indikator tidak melampaui pembanding"

    classifications = selected.apply(reason, axis=1)
    selected["kategori"] = [item[0] for item in classifications]
    selected["alasan"] = [item[1] for item in classifications]
    return selected, benchmarks


LOW_ACCREDITATION = ("C", "Belum Terakreditasi", "Tidak Terakreditasi")


def _region_lookup() -> dict[str, tuple[str, str]]:
    # nama kabupaten versi GeoPortal ("Kab. Gresik", "Kota Batu") -> (kode, nama resmi)
    return {
        ("Kab. " + name[len("Kabupaten "):] if name.startswith("Kabupaten ") else name): (code, name)
        for code, name in REGIONS
    }


def school_rows() -> list[dict[str, Any]]:
    """Baris per sekolah dari snapshot GeoPortal, untuk node Sekolah di Neo4j dan fallback kueri 06."""
    lookup = _region_lookup()
    rows = []
    for feature in load_school_features():
        props = feature["properties"]
        region = lookup.get(props.get("kabupaten", ""))
        if region is None:
            continue
        star = re.search(r"Bintang (\d)", str(props.get("mutu") or ""))
        lon, lat = feature["geometry"]["coordinates"][:2]
        rows.append({
            "npsn": str(props["npsn"]), "nama": props.get("name", ""), "jenjang": props["jenjang"],
            "status": props.get("status", ""), "akreditasi": props.get("akreditasi") or "",
            "mutu": props.get("mutu") or "", "bintang": int(star.group(1)) if star else None,
            "murid": int(props.get("murid") or 0), "kode_wilayah": region[0], "nama_wilayah": region[1],
            "latitude": float(lat), "longitude": float(lon), "sinkron_terakhir": props.get("sinkron_terakhir") or "",
        })
    return rows


def school_quality_by_region() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 06; logika sama dengan Cypher di query_service.QUERY_CODE[6]."""
    title = "Murid di sekolah mutu rendah per kabupaten/kota (SMA+SMK)"
    schools = pd.DataFrame(school_rows())
    if schools.empty:
        return pd.DataFrame(), {"title": title, "insight": "Data sekolah GeoPortal tidak tersedia.", "benchmarks": {}, "unavailable": True}
    low = schools["bintang"].isin([1, 2]) | schools["akreditasi"].isin(LOW_ACCREDITATION)
    schools["sekolah_mutu_rendah"] = low.astype(int)
    schools["murid_mutu_rendah"] = schools["murid"].where(low, 0)
    grouped = schools.groupby("nama_wilayah").agg(
        jumlah_sekolah=("npsn", "count"), sekolah_mutu_rendah=("sekolah_mutu_rendah", "sum"),
        murid_total=("murid", "sum"), murid_mutu_rendah=("murid_mutu_rendah", "sum"),
    ).reset_index()
    grouped["porsi_murid_mutu_rendah_pct"] = 100.0 * grouped["murid_mutu_rendah"] / grouped["murid_total"].replace(0, 1)
    grouped = grouped.sort_values(["murid_mutu_rendah", "nama_wilayah"], ascending=[False, True])
    return pd.DataFrame(grouped.to_dict(orient="records")), {
        "title": title,
        "insight": "Mutu rendah = rapor mutu Bintang 1–2 atau akreditasi C/belum/tidak terakreditasi. Jumlah murid terdampak menunjukkan di mana pembinaan mutu menjangkau paling banyak siswa.",
        "benchmarks": {},
    }


def teacher_load_with_context(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 03; logika sama dengan Cypher di query_service.QUERY_CODE[3]."""
    title = "Murid per guru SMA tertinggi dibanding acuan provinsi"
    insight = ("Rasio murid per guru SMA dibandingkan dengan acuan provinsi tertimbang, lalu dilengkapi kategori penalaran "
               "dan jumlah murid di sekolah mutu rendah. Wilayah dengan selisih besar, kategori Prioritas tinjauan, dan banyak murid "
               "di sekolah mutu rendah adalah kandidat utama tinjauan guru. Ini indikator agregat beban layanan, bukan ukuran kinerja guru.")
    selected, benchmarks = classify_profiles(frame, "SMA")
    if not selected["jumlah_guru_total"].gt(0).any():
        return pd.DataFrame(), {
            "title": title,
            "insight": "Data jumlah guru tidak tersedia pada GeoPortal bawaan. Gunakan CSV yang memuat jumlah guru dari Data Induk PTK Kemendikdasmen.",
            "benchmarks": benchmarks, "unavailable": True,
        }
    valid = selected[selected["jumlah_guru_total"] > 0].copy()
    acuan = benchmarks["murid_per_guru"]
    low_students = pd.Series(dtype=float)
    schools = pd.DataFrame(school_rows())
    if not schools.empty:
        sma = schools[schools["jenjang"] == "SMA"].copy()
        low = sma["bintang"].isin([1, 2]) | sma["akreditasi"].isin(LOW_ACCREDITATION)
        sma["murid_mutu_rendah"] = sma["murid"].where(low, 0)
        low_students = sma.groupby("kode_wilayah")["murid_mutu_rendah"].sum()
    valid["murid_mutu_rendah"] = valid["kode_wilayah"].map(low_students).fillna(0).astype(int)
    valid["acuan_provinsi"] = acuan
    valid["selisih"] = valid["murid_per_guru"] - acuan
    valid["kategori_penalaran"] = valid["kategori"]
    valid = valid.sort_values("selisih", ascending=False).head(10)
    columns = ["nama_wilayah", "jumlah_murid_total", "jumlah_guru_total", "murid_per_guru", "acuan_provinsi",
               "selisih", "kategori_penalaran", "murid_mutu_rendah"]
    return pd.DataFrame(valid[columns].to_dict(orient="records")), {"title": title, "insight": insight, "benchmarks": benchmarks}


def smk_sma_ratio_vs_province() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 04; logika sama dengan Cypher di query_service.QUERY_CODE[4]."""
    title = "Rasio murid SMK : SMA per kabupaten/kota dibanding provinsi"
    schools = pd.DataFrame(school_rows())
    if schools.empty:
        return pd.DataFrame(), {"title": title, "insight": "Data sekolah GeoPortal tidak tersedia.", "benchmarks": {}, "unavailable": True}
    schools["bintang"] = pd.to_numeric(schools["bintang"], errors="coerce")
    sma = schools[schools["jenjang"] == "SMA"].groupby("nama_wilayah")["murid"].sum()
    smk = schools[schools["jenjang"] == "SMK"].groupby("nama_wilayah")["murid"].sum()
    bintang_smk = schools[schools["jenjang"] == "SMK"].groupby("nama_wilayah")["bintang"].mean()
    regions = pd.DataFrame({"murid_sma": sma, "murid_smk": smk, "rata_bintang_smk": bintang_smk})
    regions[["murid_sma", "murid_smk"]] = regions[["murid_sma", "murid_smk"]].fillna(0).astype(int)
    regions = regions[regions["murid_sma"] > 0].reset_index().rename(columns={"index": "nama_wilayah"})
    province_ratio = regions["murid_smk"].sum() / regions["murid_sma"].sum()
    regions["rasio_smk_per_sma"] = regions["murid_smk"] / regions["murid_sma"]
    regions["rasio_provinsi"] = province_ratio
    regions["selisih_mutlak"] = (regions["rasio_smk_per_sma"] - province_ratio).abs()
    regions["arah"] = regions["rasio_smk_per_sma"].apply(lambda value: "SMK dominan" if value > province_ratio else "SMA dominan")
    regions = regions.sort_values("selisih_mutlak", ascending=False).head(10)
    columns = ["nama_wilayah", "murid_sma", "murid_smk", "rasio_smk_per_sma", "rasio_provinsi",
               "selisih_mutlak", "arah", "rata_bintang_smk"]
    return pd.DataFrame(regions[columns].fillna(0).to_dict(orient="records")), {
        "title": title,
        "insight": "Murid SMA dan SMK dijumlahkan dari node Sekolah per kabupaten/kota, lalu rasio SMK : SMA dibandingkan dengan rasio provinsi. "
                   "Selisih mutlak terbesar menandai komposisi jenjang yang paling berbeda dari provinsi. Ini bahan peninjauan, bukan rekomendasi menambah atau mengurangi SMK.",
        "benchmarks": {"rasio_provinsi": float(province_ratio)},
    }


def private_dependency_with_quality() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 07; logika sama dengan Cypher di query_service.QUERY_CODE[7]."""
    title = "Ketergantungan pada sekolah swasta dan mutu sekolah swasta (SMA+SMK)"
    schools = pd.DataFrame(school_rows())
    if schools.empty:
        return pd.DataFrame(), {"title": title, "insight": "Data sekolah GeoPortal tidak tersedia.", "benchmarks": {}, "unavailable": True}
    is_swasta = schools["status"] == "Swasta"
    low_quality = schools["bintang"].isin([1, 2]) | schools["akreditasi"].isin(LOW_ACCREDITATION)
    schools["is_swasta"] = is_swasta.astype(int)
    schools["murid_swasta"] = schools["murid"].where(is_swasta, 0)
    schools["swasta_mutu_rendah"] = (is_swasta & low_quality).astype(int)
    schools["bintang_swasta"] = pd.to_numeric(schools["bintang"], errors="coerce").where(is_swasta)
    grouped = schools.groupby("nama_wilayah").agg(
        jumlah_sekolah_total=("npsn", "count"),
        jumlah_sekolah_swasta=("is_swasta", "sum"),
        murid_total=("murid", "sum"),
        murid_swasta=("murid_swasta", "sum"),
        swasta_mutu_rendah=("swasta_mutu_rendah", "sum"),
        rata_bintang_swasta=("bintang_swasta", "mean"),
    ).reset_index()
    grouped["porsi_sekolah_swasta_pct"] = (
        100.0 * grouped["jumlah_sekolah_swasta"] / grouped["jumlah_sekolah_total"].replace(0, 1)
    )
    grouped["porsi_murid_swasta_pct"] = (
        100.0 * grouped["murid_swasta"] / grouped["murid_total"].replace(0, 1)
    )
    grouped["porsi_swasta_mutu_rendah_pct"] = (
        100.0 * grouped["swasta_mutu_rendah"] / grouped["jumlah_sekolah_swasta"].replace(0, 1)
    )
    grouped = grouped.sort_values(["porsi_murid_swasta_pct", "nama_wilayah"], ascending=[False, True])
    columns = [
        "nama_wilayah", "jumlah_sekolah_total", "jumlah_sekolah_swasta", "porsi_sekolah_swasta_pct",
        "murid_total", "murid_swasta", "porsi_murid_swasta_pct",
        "swasta_mutu_rendah", "porsi_swasta_mutu_rendah_pct", "rata_bintang_swasta",
    ]
    records = [
        {key: None if pd.isna(value) else value.item() if isinstance(value, np.generic) else value for key, value in row.items()}
        for row in grouped[columns].to_dict(orient="records")
    ]
    return pd.DataFrame(records), {
        "title": title,
        "insight": "Menggabungkan porsi murid/sekolah swasta dengan mutu sekolah swastanya (Bintang 1–2 atau akreditasi C/belum/tidak terakreditasi). Wilayah dengan ketergantungan swasta tinggi dan porsi swasta mutu rendah besar membutuhkan perhatian ganda: kapasitas negeri dan pembinaan mutu swasta.",
        "benchmarks": {},
    }


def crowded_public_schools_in_priority_regions(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 08; logika sama dengan Cypher di query_service.QUERY_CODE[8]."""
    title = "Sekolah negeri terpadat di wilayah Prioritas tinjauan (SMA/SMK)"
    if frame.empty or not (frame["jumlah_guru_negeri"].fillna(0) + frame["jumlah_guru_swasta"].fillna(0)).gt(0).any():
        return pd.DataFrame(), {
            "title": title,
            "insight": "Klasifikasi Prioritas tinjauan memerlukan data jumlah guru dari Data Induk PTK Kemendikdasmen.",
            "benchmarks": {},
            "unavailable": True,
        }
    schools = pd.DataFrame(school_rows())
    if schools.empty:
        return pd.DataFrame(), {"title": title, "insight": "Data sekolah GeoPortal tidak tersedia.", "benchmarks": {}, "unavailable": True}
    priority_frames = []
    for lv in ("SMA", "SMK"):
        classified, _ = classify_profiles(frame, lv)
        priority_rows = classified[classified["kategori"] == "Prioritas tinjauan"][
            ["kode_wilayah", "jenjang", "murid_per_sekolah", "kategori"]
        ]
        if not priority_rows.empty:
            priority_frames.append(priority_rows)
    if not priority_frames:
        return pd.DataFrame(columns=[
            "nama_wilayah", "jenjang", "npsn", "nama_sekolah", "murid",
            "akreditasi", "bintang", "murid_per_sekolah_wilayah", "kategori_penalaran",
        ]), {
            "title": title,
            "insight": "Tidak ada wilayah berstatus Prioritas tinjauan pada data aktif.",
            "benchmarks": {},
        }
    priority = pd.concat(priority_frames, ignore_index=True).rename(
        columns={"murid_per_sekolah": "murid_per_sekolah_wilayah", "kategori": "kategori_penalaran"}
    )
    public_schools = schools[schools["status"] == "Negeri"].merge(
        priority, on=["kode_wilayah", "jenjang"], how="inner"
    )
    public_schools = public_schools.rename(columns={"nama": "nama_sekolah"})
    public_schools = public_schools.sort_values(
        ["murid", "nama_wilayah", "nama_sekolah"], ascending=[False, True, True]
    ).head(20)
    columns = [
        "nama_wilayah", "jenjang", "npsn", "nama_sekolah", "murid",
        "akreditasi", "bintang", "murid_per_sekolah_wilayah", "kategori_penalaran",
    ]
    records = []
    for row in public_schools[columns].to_dict(orient="records"):
        cleaned = {}
        for key, value in row.items():
            if pd.isna(value):
                cleaned[key] = None
            elif key in ("murid", "bintang"):
                cleaned[key] = int(value)
            elif isinstance(value, np.generic):
                cleaned[key] = value.item()
            else:
                cleaned[key] = value
        records.append(cleaned)
    return pd.DataFrame(records), {
        "title": title,
        "insight": "Menyaring sekolah negeri pada wilayah dan jenjang yang berstatus Prioritas tinjauan (kedua rasio di atas acuan provinsi), lalu mengurutkan 20 sekolah dengan jumlah murid terbanyak sebagai kandidat utama peninjauan tambahan rombel atau guru.",
        "benchmarks": {},
    }


def crowded_public_school_relations_in_priority_regions(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 09; logika sama dengan Cypher di query_service.QUERY_CODE[9]."""
    title = "Pemetaan relasi langsung sekolah negeri terpadat ke wilayah Prioritas tinjauan (SMA/SMK)"
    df, detail = crowded_public_schools_in_priority_regions(frame)
    if detail.get("unavailable"):
        return df, detail | {"title": title}
    columns = [
        "nama_wilayah", "jenjang", "npsn", "nama_sekolah", "relasi", "murid",
        "akreditasi", "bintang", "murid_per_sekolah_wilayah", "kategori_penalaran",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns), {
            "title": title,
            "insight": detail["insight"],
            "benchmarks": {},
        }
    enriched = df.copy()
    enriched["relasi"] = "SEKOLAH_TERPADAT_DI"
    return enriched[columns], {
        "title": title,
        "insight": "Membentuk relasi langsung SEKOLAH_TERPADAT_DI berproperti jumlahMurid dari 20 sekolah negeri terpadat ke KabupatenKota pada wilayah dan jenjang berstatus Prioritas tinjauan agar mudah ditelusuri langsung dalam bentuk tabel maupun graf.",
        "benchmarks": {},
    }


def sma_schools_above_province_average(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 10; logika sama dengan Cypher di query_service.QUERY_CODE[10]."""
    title = "Sekolah SMA dengan murid di atas rerata tertimbang provinsi"
    selected, benchmarks = classify_profiles(frame, "SMA")
    benchmark = float(benchmarks.get("murid_per_sekolah", 0.0))
    schools = pd.DataFrame(school_rows())
    columns = [
        "nama_sekolah", "npsn", "status_sekolah", "akreditasi", "nama_wilayah",
        "jumlah_murid_sekolah", "murid_per_sekolah_wilayah",
        "rerata_provinsi_murid_per_sekolah", "selisih_dari_rerata", "selisih_persen",
    ]
    if schools.empty or selected.empty:
        return pd.DataFrame(columns=columns), {
            "title": title,
            "insight": "Data sekolah GeoPortal atau profil SMA tidak tersedia.",
            "benchmarks": benchmarks,
            "unavailable": True,
        }
    region_ratio = selected[selected["jumlah_sekolah_total"] > 0].set_index("kode_wilayah")["murid_per_sekolah"]
    sma = schools[schools["jenjang"] == "SMA"].copy()
    sma = sma[sma["murid"] > benchmark].copy()
    sma["murid_per_sekolah_wilayah"] = sma["kode_wilayah"].map(region_ratio)
    sma["rerata_provinsi_murid_per_sekolah"] = benchmark
    sma["selisih_dari_rerata"] = sma["murid"] - benchmark
    sma["selisih_persen"] = (
        100.0 * sma["selisih_dari_rerata"] / benchmark if benchmark else 0.0
    )
    sma = sma.rename(columns={"nama": "nama_sekolah", "status": "status_sekolah", "murid": "jumlah_murid_sekolah"})
    sma = sma.sort_values(
        ["jumlah_murid_sekolah", "nama_wilayah", "nama_sekolah"],
        ascending=[False, True, True],
    )
    records = []
    for row in sma[columns].to_dict(orient="records"):
        cleaned = {}
        for key, value in row.items():
            if pd.isna(value):
                cleaned[key] = None
            elif key == "jumlah_murid_sekolah":
                cleaned[key] = int(value)
            elif isinstance(value, np.generic):
                cleaned[key] = value.item()
            else:
                cleaned[key] = value
        records.append(cleaned)
    return pd.DataFrame(records), {
        "title": title,
        "insight": "Pengembangan dari Q1 (demo dosen Nabilah): menelusuri setiap node SekolahSMA dengan jumlah murid di atas rerata tertimbang provinsi SMA, lengkap dengan kabupaten/kota, status, akreditasi, dan rasio murid per sekolah di wilayahnya.",
        "benchmarks": benchmarks,
    }


def region_dominance_relations() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 11; logika sama dengan Cypher di query_service.QUERY_CODE[11]."""
    title = "Relasi dominasi SMA/SMK tiap kabupaten/kota"
    schools = pd.DataFrame(school_rows())
    if schools.empty:
        return pd.DataFrame(), {"title": title, "insight": "Data sekolah GeoPortal tidak tersedia.", "benchmarks": {}, "unavailable": True}
    schools["bintang"] = pd.to_numeric(schools["bintang"], errors="coerce")
    sma = schools[schools["jenjang"] == "SMA"].groupby("nama_wilayah")["murid"].sum()
    smk = schools[schools["jenjang"] == "SMK"].groupby("nama_wilayah")["murid"].sum()
    bintang_smk = schools[schools["jenjang"] == "SMK"].groupby("nama_wilayah")["bintang"].mean()
    regions = pd.DataFrame({"murid_sma": sma, "murid_smk": smk, "rata_bintang_smk": bintang_smk})
    regions[["murid_sma", "murid_smk"]] = regions[["murid_sma", "murid_smk"]].fillna(0).astype(int)
    regions = regions[regions["murid_sma"] > 0].reset_index().rename(columns={"index": "nama_wilayah"})
    province_ratio = regions["murid_smk"].sum() / regions["murid_sma"].sum()
    regions["rasio_smk_per_sma"] = regions["murid_smk"] / regions["murid_sma"]
    regions["rasio_provinsi"] = province_ratio
    regions["selisih_mutlak"] = (regions["rasio_smk_per_sma"] - province_ratio).abs()
    regions["arah"] = regions["rasio_smk_per_sma"].apply(lambda value: "SMK dominan" if value > province_ratio else "SMA dominan")
    regions["relasi"] = "MEMILIKI_DOMINASI"
    regions = regions.sort_values("selisih_mutlak", ascending=False)
    columns = [
        "nama_wilayah", "relasi", "arah", "murid_sma", "murid_smk",
        "rasio_smk_per_sma", "rasio_provinsi", "selisih_mutlak", "rata_bintang_smk",
    ]
    return pd.DataFrame(regions[columns].fillna(0).to_dict(orient="records")), {
        "title": title,
        "insight": "Pengembangan dari Q4 (demo dosen Jeihan): menghubungkan seluruh 38 kabupaten/kota langsung ke node KategoriDominasi (SMK dominan atau SMA dominan) via relasi MEMILIKI_DOMINASI dengan properti rasio dan selisih terhadap provinsi.",
        "benchmarks": {"rasio_provinsi": float(province_ratio)},
    }


def priority_profiles_with_benchmark(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Fallback Pandas untuk kueri 12; logika sama dengan Cypher di query_service.QUERY_CODE[12]."""
    title = "Profil prioritas tinjauan SMA & SMK beserta acuan"
    if frame.empty or not (frame["jumlah_guru_negeri"].fillna(0) + frame["jumlah_guru_swasta"].fillna(0)).gt(0).any():
        return pd.DataFrame(), {
            "title": title,
            "insight": "Klasifikasi Prioritas tinjauan memerlukan data jumlah guru dari Data Induk PTK Kemendikdasmen.",
            "benchmarks": {},
            "unavailable": True,
        }
    priority_frames = []
    for lv in ("SMA", "SMK"):
        classified, benchmarks = classify_profiles(frame, lv)
        rows = classified[classified["kategori"] == "Prioritas tinjauan"].copy()
        if not rows.empty:
            rows["nilai_acuan_murid_per_sekolah"] = float(benchmarks.get("murid_per_sekolah", 0.0))
            priority_frames.append(rows)
    columns = ["nama_wilayah", "jenjang", "murid_per_sekolah", "nilai_acuan_murid_per_sekolah", "alasan"]
    if not priority_frames:
        return pd.DataFrame(columns=columns), {
            "title": title,
            "insight": "Tidak ada profil berstatus Prioritas tinjauan pada data aktif.",
            "benchmarks": {},
        }
    combined = pd.concat(priority_frames, ignore_index=True).sort_values("murid_per_sekolah", ascending=False)
    return pd.DataFrame(combined[columns].fillna(0).to_dict(orient="records")), {
        "title": title,
        "insight": "Kueri tambahan Klaster C (demo dosen Angela): menampilkan seluruh profil kabupaten/kota pada jenjang SMA dan SMK berstatus Prioritas tinjauan beserta nilai murid per sekolah, acuan tertimbang provinsi masing-masing jenjang, dan indikator pemicunya.",
        "benchmarks": {},
    }


def query_results(frame: pd.DataFrame, level: str, query_id: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    if query_id == 3:
        return teacher_load_with_context(frame)
    if query_id == 4:
        return smk_sma_ratio_vs_province()
    if query_id == 6:
        return school_quality_by_region()
    if query_id == 7:
        return private_dependency_with_quality()
    if query_id == 8:
        return crowded_public_schools_in_priority_regions(frame)
    if query_id == 9:
        return crowded_public_school_relations_in_priority_regions(frame)
    if query_id == 10:
        return sma_schools_above_province_average(frame)
    if query_id == 11:
        return region_dominance_relations()
    if query_id == 12:
        return priority_profiles_with_benchmark(frame)
    selected, benchmarks = classify_profiles(frame, level)
    if query_id == 1:
        metric = "murid_per_sekolah"
        benchmark = benchmarks[metric]
        selected = selected[selected["jumlah_sekolah_total"] > 0].copy()
        selected["rerata_provinsi_murid_per_sekolah"] = benchmark
        selected["selisih_dari_rerata"] = selected[metric] - benchmark
        selected["selisih_persen"] = (
            100 * selected["selisih_dari_rerata"] / benchmark if benchmark else 0.0
        )
        selected = selected.sort_values("selisih_dari_rerata", ascending=False)
        title = "Murid per sekolah SMA dibanding rerata provinsi"
        insight = "Setiap wilayah dibandingkan dengan rerata provinsi tertimbang, yaitu total murid SMA dibagi total sekolah SMA. Nilai selisih positif berada di atas rerata."
        columns = ["nama_wilayah", "jumlah_murid_total", "jumlah_sekolah_total", metric,
                   "rerata_provinsi_murid_per_sekolah", "selisih_dari_rerata", "selisih_persen",
                   "sumber", "url_sumber"]
    elif query_id == 2:
        # The two level totals are kept separate for a transparent combined numerator.
        per_level = enrich_profiles(frame[frame["jenjang"].isin(["SMA", "SMK"])].copy())
        by_level = per_level.pivot_table(
            index=["kode_wilayah", "nama_wilayah"], columns="jenjang",
            values="jumlah_murid_total", aggfunc="sum", fill_value=0,
        ).reset_index()
        by_level.columns.name = None
        if "SMA" not in by_level:
            by_level["SMA"] = 0
        if "SMK" not in by_level:
            by_level["SMK"] = 0
        by_level = by_level.rename(columns={"SMA": "jumlah_murid_sma", "SMK": "jumlah_murid_smk"})
        population = load_population()
        combined = by_level.merge(population, on=["kode_wilayah", "nama_wilayah"], how="inner")
        combined["jumlah_murid_sma_smk"] = combined["jumlah_murid_sma"] + combined["jumlah_murid_smk"]
        combined["murid_per_1000_penduduk"] = (
            1000 * combined["jumlah_murid_sma_smk"] / combined["jumlah_penduduk"]
        )
        combined["sumber"] = "Data profil SMA/SMK aktif"
        combined["url_sumber"] = ""
        combined = combined.sort_values("murid_per_1000_penduduk", ascending=True)
        title = "Wilayah dengan murid SMA+SMK per 1.000 penduduk terendah"
        insight = f"Numerator menjumlahkan murid SMA dan SMK dari data aktif; denominator memakai jumlah penduduk BPS {POPULATION_YEAR}. Periode pendidikan dan penduduk ditampilkan terpisah karena tahun rujukannya berbeda."
        columns = ["nama_wilayah", "jumlah_murid_sma", "jumlah_murid_smk", "jumlah_murid_sma_smk",
                   "jumlah_penduduk", "murid_per_1000_penduduk", "tahun_penduduk",
                   "sumber_penduduk", "url_sumber_penduduk"]
        return combined[columns].fillna(0).reset_index(drop=True), {
            "title": title, "insight": insight, "benchmarks": benchmarks,
            "population_year": POPULATION_YEAR,
        }
    elif query_id == 5:
        title = f"Kandidat verifikasi {level} berdasarkan dua indikator"
        if not selected["jumlah_guru_total"].gt(0).any():
            return pd.DataFrame(), {
                "title": title,
                "insight": "Penalaran dua indikator memerlukan jumlah guru. Data tersebut tidak terdapat pada GeoPortal bawaan.",
                "benchmarks": benchmarks,
                "unavailable": True,
            }
        selected["nilai_acuan_murid_per_sekolah"] = benchmarks["murid_per_sekolah"]
        selected["nilai_acuan_murid_per_guru"] = benchmarks["murid_per_guru"]
        selected = selected.sort_values("murid_per_sekolah", ascending=False)
        insight = "Prioritas tinjauan berarti kedua rasio melampaui rasio provinsi tertimbang; kategori ini bukan standar resmi."
        columns = ["nama_wilayah", "murid_per_sekolah", "nilai_acuan_murid_per_sekolah", "murid_per_guru", "nilai_acuan_murid_per_guru", "alasan", "kategori", "sumber", "url_sumber"]
    else:
        selected["porsi_sekolah_negeri_pct"] = selected.apply(
            lambda row: 100 * row["jumlah_sekolah_negeri"] / row["jumlah_sekolah_total"] if row["jumlah_sekolah_total"] else 0,
            axis=1,
        )
        selected["porsi_murid_negeri_pct"] = selected.apply(
            lambda row: 100 * row["jumlah_murid_negeri"] / row["jumlah_murid_total"] if row["jumlah_murid_total"] else 0,
            axis=1,
        )
        selected = selected.sort_values("porsi_murid_negeri_pct", ascending=False)
        title = f"Komposisi negeri-swasta layanan {level}"
        insight = "Membandingkan bagian sekolah dan murid negeri terhadap total pada tiap kabupaten/kota."
        columns = ["nama_wilayah", "jumlah_sekolah_negeri", "jumlah_sekolah_swasta", "porsi_sekolah_negeri_pct", "jumlah_murid_negeri", "jumlah_murid_swasta", "porsi_murid_negeri_pct", "sumber", "url_sumber"]
    result = selected[columns].fillna(0).to_dict(orient="records")
    return pd.DataFrame(result), {"title": title, "insight": insight, "benchmarks": benchmarks}


def summary(frame: pd.DataFrame, level: str) -> dict[str, Any]:
    selected, benchmarks = classify_profiles(frame, level)
    total_schools = int(selected["jumlah_sekolah_total"].sum())
    total_pupils = int(selected["jumlah_murid_total"].sum())
    public_schools = int(selected["jumlah_sekolah_negeri"].sum())
    private_schools = int(selected["jumlah_sekolah_swasta"].sum())
    public_pupils = int(selected["jumlah_murid_negeri"].sum())
    private_pupils = int(selected["jumlah_murid_swasta"].sum())
    return {
        "regions": int(selected["kode_wilayah"].nunique()),
        "schools": total_schools,
        "pupils": total_pupils,
        "teachers": int((selected["jumlah_guru_negeri"] + selected["jumlah_guru_swasta"]).sum()),
        "teacher_data_available": bool(selected["jumlah_guru_total"].gt(0).any()),
        "priority_count": int((selected["kategori"] == "Prioritas tinjauan").sum()),
        "public_schools": public_schools,
        "private_schools": private_schools,
        "public_pupils": public_pupils,
        "private_pupils": private_pupils,
        "public_school_pct": 100 * public_schools / total_schools if total_schools else 0.0,
        "private_school_pct": 100 * private_schools / total_schools if total_schools else 0.0,
        "public_pupil_pct": 100 * public_pupils / total_pupils if total_pupils else 0.0,
        "private_pupil_pct": 100 * private_pupils / total_pupils if total_pupils else 0.0,
        "pupils_per_school": total_pupils / total_schools if total_schools else 0.0,
        "benchmarks": benchmarks,
        "profiles": int(len(selected)),
        "accessed": date.today().strftime("%d %b %Y"),
    }


def compare_levels(frame: pd.DataFrame) -> list[dict[str, Any]]:
    comparisons = [summary(frame, level) | {"level": level} for level in ("SMA", "SMK")]
    maximum_ratio = max((item["pupils_per_school"] for item in comparisons), default=0.0)
    for item in comparisons:
        item["ratio_scale_pct"] = 100 * item["pupils_per_school"] / maximum_ratio if maximum_ratio else 0.0
    return comparisons


def dashboard_insights(frame: pd.DataFrame, level: str) -> dict[str, Any]:
    selected, benchmarks = classify_profiles(frame, level)
    valid = selected[selected["jumlah_sekolah_total"] > 0].copy()
    if valid.empty:
        return {"available": False}

    ranked = valid.sort_values("murid_per_sekolah", ascending=False)
    highest = ranked.iloc[0]
    lowest = ranked.iloc[-1]
    total_pupils = int(valid["jumlah_murid_total"].sum())
    top_five_pupils = int(ranked.head(5)["jumlah_murid_total"].sum())
    return {
        "available": True,
        "highest": {
            "region": highest["nama_wilayah"],
            "ratio": float(highest["murid_per_sekolah"]),
            "pupils": int(highest["jumlah_murid_total"]),
            "schools": int(highest["jumlah_sekolah_total"]),
        },
        "lowest": {
            "region": lowest["nama_wilayah"],
            "ratio": float(lowest["murid_per_sekolah"]),
            "pupils": int(lowest["jumlah_murid_total"]),
            "schools": int(lowest["jumlah_sekolah_total"]),
        },
        "above_average_regions": int((valid["murid_per_sekolah"] > benchmarks["murid_per_sekolah"]).sum()),
        "total_regions": int(valid["kode_wilayah"].nunique()),
        "top_five_pupil_share_pct": 100 * top_five_pupils / total_pupils if total_pupils else 0.0,
    }


def filter_profiles_by_status(frame: pd.DataFrame, status: str) -> pd.DataFrame:
    if status not in {"Semua", "Negeri", "Swasta"}:
        raise ValueError("Status sekolah hanya menerima Semua, Negeri, atau Swasta.")
    if status == "Semua":
        return frame.copy()

    result = frame.copy()
    selected_suffix = "negeri" if status == "Negeri" else "swasta"
    other_suffix = "swasta" if status == "Negeri" else "negeri"
    for measure in ("sekolah", "guru", "murid"):
        result[f"jumlah_{measure}_{other_suffix}"] = 0
    return result


def _dashboard_summary(selected: pd.DataFrame, benchmarks: dict[str, float]) -> dict[str, Any]:
    total_schools = int(selected["jumlah_sekolah_total"].sum())
    total_pupils = int(selected["jumlah_murid_total"].sum())
    public_schools = int(selected["jumlah_sekolah_negeri"].sum())
    private_schools = int(selected["jumlah_sekolah_swasta"].sum())
    public_pupils = int(selected["jumlah_murid_negeri"].sum())
    private_pupils = int(selected["jumlah_murid_swasta"].sum())
    teachers = int(selected["jumlah_guru_total"].sum())
    period = str(selected["periode_data"].iloc[0]) if not selected.empty else ""
    return {
        "period": period,
        "regions": int(selected.loc[selected["jumlah_sekolah_total"] > 0, "kode_wilayah"].nunique()),
        "schools": total_schools,
        "pupils": total_pupils,
        "teachers": teachers,
        "teacher_data_available": bool(selected["jumlah_guru_total"].gt(0).any()),
        "priority_count": int((selected["kategori"] == "Prioritas tinjauan").sum()),
        "public_schools": public_schools,
        "private_schools": private_schools,
        "public_pupils": public_pupils,
        "private_pupils": private_pupils,
        "public_school_pct": 100 * public_schools / total_schools if total_schools else 0.0,
        "private_school_pct": 100 * private_schools / total_schools if total_schools else 0.0,
        "public_pupil_pct": 100 * public_pupils / total_pupils if total_pupils else 0.0,
        "private_pupil_pct": 100 * private_pupils / total_pupils if total_pupils else 0.0,
        "pupils_per_school": total_pupils / total_schools if total_schools else 0.0,
        "benchmarks": benchmarks,
        "profiles": int(len(selected)),
        "accessed": date.today().strftime("%d %b %Y"),
    }


def _dashboard_row_records(rows: pd.DataFrame) -> list[dict[str, Any]]:
    columns = [
        "kode_wilayah", "nama_wilayah", "jumlah_murid_total", "jumlah_sekolah_total",
        "jumlah_sekolah_negeri", "jumlah_sekolah_swasta", "jumlah_murid_negeri",
        "jumlah_murid_swasta", "murid_per_sekolah", "murid_per_guru", "selisih_persen",
        "selisih_murid_per_guru_persen",
        "porsi_sekolah_swasta_pct", "porsi_murid_swasta_pct", "kesenjangan_konsentrasi_pp",
    ]
    records = []
    for row in rows[columns].to_dict(orient="records"):
        records.append({
            key: None if pd.isna(value) else value.item() if isinstance(value, np.generic) else value
            for key, value in row.items()
        })
    return records


def dashboard_analysis(
    frame: pd.DataFrame,
    level: str,
    status: str = "Semua",
    region: str = "",
) -> dict[str, Any]:
    if level not in {"SMA", "SMK"}:
        raise ValueError("Jenjang hanya menerima SMA atau SMK.")
    filtered = filter_profiles_by_status(frame, status)
    analyzed, benchmarks = classify_profiles(filtered, level)
    valid = analyzed[analyzed["jumlah_sekolah_total"] > 0].copy()
    benchmark = benchmarks["murid_per_sekolah"]
    valid["selisih_persen"] = (
        100 * (valid["murid_per_sekolah"] - benchmark) / benchmark
        if benchmark > 0 else np.nan
    )
    teacher_benchmark = benchmarks["murid_per_guru"]
    valid["murid_per_guru"] = pd.to_numeric(valid["murid_per_guru"], errors="coerce")
    valid["selisih_murid_per_guru_persen"] = (
        100 * (valid["murid_per_guru"] - teacher_benchmark) / teacher_benchmark
        if teacher_benchmark > 0 else np.nan
    )

    total_schools = int(valid["jumlah_sekolah_total"].sum())
    total_pupils = int(valid["jumlah_murid_total"].sum())
    valid["porsi_murid_wilayah_pct"] = (
        100 * valid["jumlah_murid_total"] / total_pupils if total_pupils else 0.0
    )
    valid["porsi_sekolah_wilayah_pct"] = (
        100 * valid["jumlah_sekolah_total"] / total_schools if total_schools else 0.0
    )
    valid["kesenjangan_konsentrasi_pp"] = (
        valid["porsi_murid_wilayah_pct"] - valid["porsi_sekolah_wilayah_pct"]
    )
    valid["porsi_sekolah_swasta_pct"] = (
        100 * valid["jumlah_sekolah_swasta"] / valid["jumlah_sekolah_total"]
    )
    valid["porsi_murid_swasta_pct"] = valid.apply(
        lambda row: 100 * row["jumlah_murid_swasta"] / row["jumlah_murid_total"]
        if row["jumlah_murid_total"] else 0.0,
        axis=1,
    )

    region_names = sorted(analyzed["nama_wilayah"].astype(str).unique().tolist())
    if region and region not in region_names:
        raise ValueError("Wilayah yang dipilih tidak ditemukan pada data aktif.")

    scoped_analyzed = analyzed if not region else analyzed[analyzed["nama_wilayah"] == region]
    summary_data = _dashboard_summary(scoped_analyzed, benchmarks)
    scoped_rows = valid if not region else valid[valid["nama_wilayah"] == region]

    ratio_ranked = valid.sort_values(
        ["murid_per_sekolah", "nama_wilayah"], ascending=[False, True]
    ).reset_index(drop=True)
    pupil_ranked = valid.sort_values(
        ["jumlah_murid_total", "nama_wilayah"], ascending=[False, True]
    ).reset_index(drop=True)
    highest_ratio = ratio_ranked.iloc[0] if not ratio_ranked.empty else None
    highest_pupils = pupil_ranked.iloc[0] if not pupil_ranked.empty else None

    delta = valid["selisih_persen"]
    below_count = int((delta < -10).sum()) if benchmark > 0 else 0
    near_count = int(((delta >= -10) & (delta <= 10)).sum()) if benchmark > 0 else 0
    above_count = int((delta > 10).sum()) if benchmark > 0 else 0
    above_average_count = int((valid["murid_per_sekolah"] > benchmark).sum())
    all_status = enrich_profiles(frame[frame["jenjang"] == level].copy())
    all_status = all_status[all_status["jumlah_sekolah_total"] > 0].copy()
    all_schools = int(all_status["jumlah_sekolah_total"].sum())
    all_pupils = int(all_status["jumlah_murid_total"].sum())
    all_status["porsi_sekolah_swasta_pct"] = (
        100 * all_status["jumlah_sekolah_swasta"] / all_status["jumlah_sekolah_total"]
    )
    all_status["porsi_murid_wilayah_pct"] = (
        100 * all_status["jumlah_murid_total"] / all_pupils if all_pupils else 0.0
    )
    all_status["porsi_sekolah_wilayah_pct"] = (
        100 * all_status["jumlah_sekolah_total"] / all_schools if all_schools else 0.0
    )
    all_status["kesenjangan_konsentrasi_pp"] = (
        all_status["porsi_murid_wilayah_pct"] - all_status["porsi_sekolah_wilayah_pct"]
    )
    all_status["besar_kesenjangan_konsentrasi_pp"] = all_status["kesenjangan_konsentrasi_pp"].abs()
    all_private_ranked = all_status.sort_values(
        ["porsi_sekolah_swasta_pct", "nama_wilayah"], ascending=[False, True]
    )
    all_concentration_ranked = all_status.sort_values(
        ["besar_kesenjangan_konsentrasi_pp", "nama_wilayah"], ascending=[False, True]
    )

    def region_fact(row: pd.Series | None) -> dict[str, Any] | None:
        if row is None:
            return None
        return {
            "region": str(row["nama_wilayah"]),
            "value": float(row["porsi_sekolah_swasta_pct"]),
            "schools": int(row["jumlah_sekolah_total"]),
            "private_schools": int(row["jumlah_sekolah_swasta"]),
            "pupils_share": float(row["porsi_murid_wilayah_pct"]),
            "schools_share": float(row["porsi_sekolah_wilayah_pct"]),
            "gap": float(row["kesenjangan_konsentrasi_pp"]),
        }

    insights = {
        "total_regions": int(valid["kode_wilayah"].nunique()),
        "above_average_regions": above_average_count,
        "highest_ratio": {
            "region": str(highest_ratio["nama_wilayah"]),
            "ratio": float(highest_ratio["murid_per_sekolah"]),
            "pupils": int(highest_ratio["jumlah_murid_total"]),
            "schools": int(highest_ratio["jumlah_sekolah_total"]),
            "delta_pct": None if pd.isna(highest_ratio["selisih_persen"]) else float(highest_ratio["selisih_persen"]),
        } if highest_ratio is not None else None,
        "highest_pupils": {
            "region": str(highest_pupils["nama_wilayah"]),
            "pupils": int(highest_pupils["jumlah_murid_total"]),
            "schools": int(highest_pupils["jumlah_sekolah_total"]),
            "ratio": float(highest_pupils["murid_per_sekolah"]),
        } if highest_pupils is not None else None,
        "distribution": {
            "below": below_count,
            "near": near_count,
            "above": above_count,
            "total": int(valid.shape[0]),
        },
        "facts": {
            "private_share": region_fact(all_private_ranked.iloc[0] if not all_private_ranked.empty else None),
            "concentration_gap": region_fact(all_concentration_ranked.iloc[0] if not all_concentration_ranked.empty else None),
        },
    }

    comparison_regions = [str(name) for name in region_names]
    if len(ratio_ranked) > 1:
        suggested_pair = [
            str(pupil_ranked.iloc[0]["nama_wilayah"]),
            str(ratio_ranked.iloc[0]["nama_wilayah"]),
        ]
        if suggested_pair[0] == suggested_pair[1]:
            suggested_pair[1] = str(ratio_ranked.iloc[1]["nama_wilayah"])
    else:
        suggested_pair = comparison_regions[:2]

    return {
        "summary": summary_data,
        "benchmarks": benchmarks,
        "regions": comparison_regions,
        "rows": _dashboard_row_records(scoped_rows),
        "all_rows": _dashboard_row_records(valid),
        "comparison_rows": _dashboard_row_records(valid),
        "insights": insights,
        "region": region,
        "suggested_pair": suggested_pair,
    }


def compare_region_profiles(
    analysis: dict[str, Any],
    first_region: str,
    second_region: str,
) -> list[dict[str, Any]]:
    records = {row["nama_wilayah"]: row for row in analysis.get("comparison_rows", [])}
    return [records[name] for name in (first_region, second_region) if name in records]


def _compute_ratio_stats(
    valid: pd.DataFrame,
    column: str,
    weighted_mean: float,
) -> dict[str, Any] | None:
    clean = valid[valid[column].notna()].copy()
    if clean.empty:
        return None
    series = clean[column].astype(float)
    min_idx = series.idxmin()
    max_idx = series.idxmax()
    min_val = float(series.loc[min_idx])
    max_val = float(series.loc[max_idx])
    mean_val = float(series.mean())
    std_val = float(series.std(ddof=1)) if len(series) > 1 else 0.0
    return {
        "min": min_val,
        "min_region": str(clean.loc[min_idx, "nama_wilayah"]),
        "max": max_val,
        "max_region": str(clean.loc[max_idx, "nama_wilayah"]),
        "median": float(series.median()),
        "weighted_mean": float(weighted_mean),
        "std": std_val,
        "cv_pct": (100.0 * std_val / mean_val) if mean_val > 0 else 0.0,
        "max_min_ratio": (max_val / min_val) if min_val > 0 else 0.0,
        "q25": float(series.quantile(0.25)),
        "q75": float(series.quantile(0.75)),
    }


def equity_statistics(frame: pd.DataFrame, level: str) -> dict[str, Any]:
    """Compute academic inequality metrics across all valid regions for a school level."""
    if level not in {"SMA", "SMK"}:
        raise ValueError("Jenjang hanya menerima SMA atau SMK.")
    selected, benchmarks = classify_profiles(frame, level)
    valid = selected[selected["jumlah_sekolah_total"] > 0].copy()
    valid["murid_per_sekolah"] = pd.to_numeric(valid["murid_per_sekolah"], errors="coerce")
    valid["murid_per_guru"] = pd.to_numeric(valid["murid_per_guru"], errors="coerce")

    school_stats = _compute_ratio_stats(valid, "murid_per_sekolah", benchmarks["murid_per_sekolah"])
    teacher_stats = (
        _compute_ratio_stats(valid, "murid_per_guru", benchmarks["murid_per_guru"])
        if valid["jumlah_guru_total"].gt(0).any()
        else None
    )

    private_ratio_corr = None
    corr_df = valid[["porsi_sekolah_swasta_pct", "murid_per_sekolah"]].dropna()
    if (
        len(corr_df) >= 3
        and corr_df["porsi_sekolah_swasta_pct"].nunique() > 1
        and corr_df["murid_per_sekolah"].nunique() > 1
    ):
        corr_value = corr_df["porsi_sekolah_swasta_pct"].corr(corr_df["murid_per_sekolah"])
        if pd.notna(corr_value):
            private_ratio_corr = round(float(corr_value), 3)

    return {
        "level": level,
        "total_regions": int(valid["kode_wilayah"].nunique()),
        "priority_count": int((selected["kategori"] == "Prioritas tinjauan").sum()),
        "review_count": int((selected["kategori"] == "Perlu ditinjau").sum()),
        "monitor_count": int((selected["kategori"] == "Pemantauan").sum()),
        "school_ratio": school_stats,
        "teacher_ratio": teacher_stats,
        "private_ratio_corr": private_ratio_corr,
    }


def region_capacity_needs(
    row: dict[str, Any] | pd.Series,
    benchmarks: dict[str, float],
) -> dict[str, int]:
    """Return minimum additional schools and teachers required to reach provincial benchmarks."""
    schools = int(row.get("jumlah_sekolah_total") or 0)
    pupils = int(row.get("jumlah_murid_total") or 0)
    teachers = int(row.get("jumlah_guru_total") or 0)
    bench_school = float(benchmarks.get("murid_per_sekolah") or 0.0)
    bench_teacher = float(benchmarks.get("murid_per_guru") or 0.0)

    needed_schools = (
        max(0, math.ceil(pupils / bench_school) - schools)
        if bench_school > 0 and schools > 0 and (pupils / schools) > bench_school
        else 0
    )
    needed_teachers = (
        max(0, math.ceil(pupils / bench_teacher) - teachers)
        if bench_teacher > 0 and teachers > 0 and (pupils / teachers) > bench_teacher
        else 0
    )
    return {
        "needed_schools": int(needed_schools),
        "needed_teachers": int(needed_teachers),
    }
