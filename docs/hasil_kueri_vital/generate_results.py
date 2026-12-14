"""Export full Q1–Q8 result rows from the configured Neo4j database."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from app import POPULATION_YEAR, active_data, graph, sync_graph_data  # noqa: E402


OUTPUT_DIR = Path(__file__).resolve().parent
FILES = {
    1: "q01_nabilah.csv",
    2: "q02_nabilah.csv",
    3: "q03_jeihan.csv",
    4: "q04_jeihan.csv",
    5: "q05_angela.csv",
    6: "q06_angela.csv",
    7: "q07_callista.csv",
    8: "q08_callista.csv",
}


def main() -> None:
    if not graph.connected:
        raise SystemExit(f"Neo4j tidak tersambung; CSV tidak ditulis. Detail: {graph.error}")

    profiles, _dataset_mode = active_data()
    if profiles.empty:
        raise SystemExit("Profil aktif kosong; CSV tidak ditulis.")
    if not sync_graph_data(profiles):
        raise SystemExit(f"Sinkronisasi profil ke Neo4j gagal; CSV tidak ditulis. Detail: {graph.error}")

    period = str(profiles["periode_data"].iloc[0])
    exported = {}
    for query_id, filename in FILES.items():
        level = "SMK" if query_id == 4 else "SMA"
        rows = graph.run_vital_query(query_id, level, period, POPULATION_YEAR)
        if rows is None:
            raise SystemExit(f"Q{query_id} gagal dijalankan di Neo4j; CSV belum diperbarui. Detail: {graph.error}")
        if not rows:
            raise SystemExit(f"Q{query_id} tidak mengembalikan baris; CSV belum diperbarui.")
        exported[filename] = (query_id, rows)

    for filename, (query_id, rows) in exported.items():
        destination = OUTPUT_DIR / filename
        with destination.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()), extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        print(f"Q{query_id}: {len(rows)} baris -> {destination.name}")

    print(f"Selesai. Periode profil: {period}; penduduk: BPS {POPULATION_YEAR}.")


if __name__ == "__main__":
    main()
