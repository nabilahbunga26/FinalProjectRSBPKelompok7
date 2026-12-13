"""Bangun data/profil_layanan.csv.

Sekolah & murid  : snapshot GeoPortal (data/sekolah_jatim.geojson), lewat data_service.geoportal_profiles().
Guru negeri/swasta: Data Induk PTK per satuan pendidikan (data/sumber/ptk/*-per-sekolah-*.xlsx).

Pakai: python scripts/build_profil_layanan.py
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data_service import PTK_SOURCE_URL, REGIONS, UPLOADED_DATA, geoportal_profiles, normalize_profiles  # noqa: E402
from map_service import MAP_SOURCE_NAME  # noqa: E402

PERIOD = "2025/2026"
PTK_DIR = ROOT / "data" / "sumber" / "ptk"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def xlsx_rows(path: Path) -> list[dict[str, str]]:
    """Baca sheet pertama xlsx tanpa openpyxl (cukup untuk ekspor portal data yang sederhana)."""
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
                shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
        sheet = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))[0]
        rows = []
        for row in ET.fromstring(z.read(sheet)).iter(NS + "row"):
            values = {}
            for cell in row.iter(NS + "c"):
                column = re.match(r"[A-Z]+", cell.get("r")).group()
                value = cell.find(NS + "v")
                if cell.get("t") == "inlineStr":
                    values[column] = "".join(t.text or "" for t in cell.iter(NS + "t"))
                elif value is not None:
                    values[column] = shared[int(value.text)] if cell.get("t") == "s" else value.text
            rows.append(values)
        return rows


def ptk_name(region_name: str) -> str:
    # "Kabupaten Gresik" -> "KAB. GRESIK", "Kota Batu" -> "KOTA BATU"
    return region_name.replace("Kabupaten ", "KAB. ").upper()


def teacher_counts(level: str) -> Counter:
    path = PTK_DIR / f"ptk-guru-{level.lower()}-per-sekolah-jatim-07des2026.xlsx"
    rows = [r for r in xlsx_rows(path) if r.get("A", "").isdigit()]  # baris data diawali NPSN
    counts: Counter = Counter()
    for r in rows:
        if r["D"] not in ("NEGERI", "SWASTA"):
            raise ValueError(f"Status tidak dikenal di {path.name}: {r['D']!r} (NPSN {r['A']})")
        counts[(r["J"], r["D"])] += int(r.get("F") or 0)
    return counts


def main() -> None:
    profiles = geoportal_profiles()
    known = {ptk_name(name) for _, name in REGIONS}
    for level in ("SMA", "SMK"):
        counts = teacher_counts(level)
        unknown = {region for region, _ in counts} - known
        if unknown:
            raise ValueError(f"Wilayah PTK {level} tidak cocok dengan daftar REGIONS: {sorted(unknown)}")
        mask = profiles["jenjang"] == level
        names = profiles.loc[mask, "nama_wilayah"].map(ptk_name)
        profiles.loc[mask, "jumlah_guru_negeri"] = names.map(lambda n: counts[(n, "NEGERI")]).to_numpy()
        profiles.loc[mask, "jumlah_guru_swasta"] = names.map(lambda n: counts[(n, "SWASTA")]).to_numpy()
        profiles.loc[mask, "url_sumber"] = f"{PTK_SOURCE_URL}?bentuk={level.lower()}&jenisPtk=guru"
        total = int(profiles.loc[mask, ["jumlah_guru_negeri", "jumlah_guru_swasta"]].to_numpy().sum())
        print(f"{level}: {total} guru dari {mask.sum()} wilayah")

    profiles["periode_data"] = PERIOD
    profiles["sumber"] = f"{MAP_SOURCE_NAME} + Data Induk PTK Kemendikdasmen (07 Des 2026)"
    cleaned = normalize_profiles(profiles)  # validasi yang sama dengan unggahan CSV
    cleaned.to_csv(UPLOADED_DATA, index=False)
    print(f"Tersimpan {len(cleaned)} baris ke {UPLOADED_DATA.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
