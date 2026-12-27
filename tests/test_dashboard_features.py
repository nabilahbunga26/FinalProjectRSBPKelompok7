import unittest
from unittest.mock import patch

import pandas as pd

import app as web_app
from data_service import CSV_COLUMNS, dashboard_analysis, load_profiles, normalize_profiles, query_results


def sample_profiles():
    return pd.DataFrame([
        {
            "kode_wilayah": code,
            "nama_wilayah": name,
            "jenjang": "SMA",
            "periode_data": "Snapshot uji",
            "jumlah_sekolah_negeri": public_schools,
            "jumlah_sekolah_swasta": private_schools,
            "jumlah_guru_negeri": 0,
            "jumlah_guru_swasta": 0,
            "jumlah_murid_negeri": public_pupils,
            "jumlah_murid_swasta": private_pupils,
            "sumber": "Sumber uji",
            "url_sumber": "https://example.test/data",
        }
        for code, name, public_schools, private_schools, public_pupils, private_pupils in (
            ("1", "Kabupaten Alpha", 1, 0, 90, 0),
            ("2", "Kabupaten Beta", 2, 8, 200, 600),
            ("3", "Kota Gamma", 0, 1, 0, 20),
        )
    ], columns=CSV_COLUMNS)


class DashboardAnalysisTests(unittest.TestCase):
    def test_snapshot_periods_and_imported_teacher_queries(self):
        sample = sample_profiles()
        sample["periode_data"] = "Snapshot 6-7 Desember 2026"
        normalize_profiles(sample)
        sample.loc[0, "periode_data"] = "Snapshot berbeda"
        with self.assertRaises(ValueError):
            normalize_profiles(sample)

        profiles, mode = load_profiles()
        self.assertEqual(mode, "csv")
        self.assertEqual(len(profiles), 76)
        self.assertEqual(profiles["periode_data"].nunique(), 1)
        for level, expected_total, classification_id in (
            ("SMA", 34878, 5),
            ("SMK", 50622, 5),
        ):
            level_profiles = profiles[profiles["jenjang"] == level]
            teacher_total = int(
                level_profiles["jumlah_guru_negeri"].sum()
                + level_profiles["jumlah_guru_swasta"].sum()
            )
            self.assertEqual(teacher_total, expected_total)
            classifications, classification_detail = query_results(
                profiles, level, classification_id
            )
            self.assertFalse(classification_detail.get("unavailable", False))
            self.assertEqual(len(classifications), 38)
            self.assertTrue(classifications["kategori"].isin({
                "Prioritas tinjauan", "Perlu ditinjau", "Pemantauan",
            }).all())

    def test_weighted_gap_distribution_and_distinct_leaders(self):
        result = dashboard_analysis(sample_profiles(), "SMA")

        self.assertAlmostEqual(result["benchmarks"]["murid_per_sekolah"], 910 / 12)
        self.assertEqual(result["insights"]["above_average_regions"], 2)
        self.assertEqual(result["insights"]["distribution"], {
            "below": 1,
            "near": 1,
            "above": 1,
            "total": 3,
        })
        self.assertEqual(result["insights"]["highest_ratio"]["region"], "Kabupaten Alpha")
        self.assertEqual(result["insights"]["highest_pupils"]["region"], "Kabupaten Beta")

        rows = {row["nama_wilayah"]: row for row in result["rows"]}
        self.assertAlmostEqual(rows["Kabupaten Alpha"]["selisih_persen"], (90 / (910 / 12) - 1) * 100)
        self.assertAlmostEqual(rows["Kabupaten Beta"]["porsi_sekolah_swasta_pct"], 80)
        private_share = result["insights"]["facts"]["private_share"]
        self.assertEqual(private_share["region"], "Kota Gamma")
        self.assertEqual((private_share["private_schools"], private_share["schools"]), (1, 1))
        concentration_gap = result["insights"]["facts"]["concentration_gap"]
        self.assertEqual(concentration_gap["region"], "Kota Gamma")
        self.assertLess(concentration_gap["gap"], 0)

    def test_status_and_region_filters_recompute_ratios_without_changing_region_options(self):
        profiles = sample_profiles()
        all_status = dashboard_analysis(profiles, "SMA")
        private = dashboard_analysis(profiles, "SMA", "Swasta")
        one_region = dashboard_analysis(profiles, "SMA", "Semua", "Kota Gamma")

        self.assertEqual(private["summary"]["schools"], 9)
        self.assertAlmostEqual(private["benchmarks"]["murid_per_sekolah"], 620 / 9)
        self.assertEqual(len(private["rows"]), 2)
        self.assertEqual(private["regions"], all_status["regions"])
        self.assertEqual(one_region["summary"]["schools"], 1)
        self.assertEqual(one_region["summary"]["pupils"], 20)
        self.assertEqual(one_region["summary"]["regions"], 1)
        self.assertEqual([row["nama_wilayah"] for row in one_region["rows"]], ["Kota Gamma"])

    def test_teacher_gap_uses_teacher_benchmark_when_teacher_counts_exist(self):
        profiles = sample_profiles()
        profiles["jumlah_guru_negeri"] = [10, 100, 10]
        result = dashboard_analysis(profiles, "SMA")
        rows = {row["nama_wilayah"]: row for row in result["rows"]}

        self.assertAlmostEqual(result["benchmarks"]["murid_per_guru"], 910 / 120)
        self.assertAlmostEqual(
            rows["Kabupaten Alpha"]["selisih_murid_per_guru_persen"],
            (9 / (910 / 120) - 1) * 100,
        )

    def test_invalid_status_and_region_are_rejected(self):
        profiles = sample_profiles()

        with self.assertRaises(ValueError):
            dashboard_analysis(profiles, "SMA", "Campuran")
        with self.assertRaises(ValueError):
            dashboard_analysis(profiles, "SMA", region="Wilayah tidak dikenal")


class DashboardDownloadTests(unittest.TestCase):
    def test_csv_export_respects_level_status_and_region(self):
        client = web_app.app.test_client()
        with patch.object(web_app, "active_data", return_value=(sample_profiles(), "csv")):
            response = client.get(
                "/unduh/ringkasan.csv?jenjang=SMA&status=Swasta&wilayah=Kota%20Gamma"
            )

        self.assertEqual(response.status_code, 200)
        csv_text = response.get_data(as_text=True)
        self.assertIn("Wilayah,Jenjang,Status filter", csv_text)
        self.assertIn("Kota Gamma,SMA,Swasta,20,1", csv_text)
        self.assertNotIn("Kabupaten Alpha", csv_text)


if __name__ == "__main__":
    unittest.main()


class TeacherLoadAndSmkSmaQueryTests(unittest.TestCase):
    def test_query_3_ranks_teacher_load_against_province_benchmark(self):
        profiles, _ = load_profiles()
        results, detail = query_results(profiles, "SMA", 3)
        self.assertFalse(detail.get("unavailable", False))
        self.assertEqual(len(results), 10)
        self.assertTrue(results["murid_per_guru"].gt(0).all())
        self.assertEqual(results["acuan_provinsi"].nunique(), 1)
        self.assertTrue((results["selisih"].diff().dropna() <= 0).all())  # urut menurun
        self.assertTrue(results["kategori_penalaran"].isin({
            "Prioritas tinjauan", "Perlu ditinjau", "Pemantauan",
        }).all())
        self.assertTrue(results["murid_mutu_rendah"].ge(0).all())

    def test_query_4_compares_smk_sma_ratio_with_province(self):
        import data_service
        rows = [  # (wilayah, jenjang, bintang, murid)
            ("A", "SMA", 3, 200), ("A", "SMK", 2, 100),
            ("B", "SMA", 3, 100), ("B", "SMK", 4, 300),
        ]
        fake = [{"npsn": str(i), "nama_wilayah": w, "jenjang": j, "bintang": b, "murid": m}
                for i, (w, j, b, m) in enumerate(rows)]
        with patch.object(data_service, "school_rows", lambda: fake):
            result, _ = data_service.query_results(pd.DataFrame(), "SMK", 4)
        got = result.set_index("nama_wilayah")
        # rasio provinsi = (100 + 300) / (200 + 100)
        self.assertAlmostEqual(got.loc["A", "rasio_provinsi"], 400 / 300)
        self.assertAlmostEqual(got.loc["A", "rasio_smk_per_sma"], 0.5)
        self.assertAlmostEqual(got.loc["B", "rasio_smk_per_sma"], 3.0)
        self.assertEqual(got.loc["A", "arah"], "SMA dominan")
        self.assertEqual(got.loc["B", "arah"], "SMK dominan")
        self.assertEqual(list(got.index), ["B", "A"])  # selisih mutlak terbesar dulu
        self.assertAlmostEqual(got.loc["B", "rata_bintang_smk"], 4.0)


class SchoolQualityQueryTest(unittest.TestCase):
    def test_query_6_counts_low_quality_students_per_region(self):
        import data_service
        rows = [  # (wilayah, bintang, akreditasi, murid) -> mutu rendah?
            ("A", 1, "A", 100),                     # ya: bintang 1
            ("A", 3, "C", 50),                      # ya: akreditasi C
            ("A", 4, "A", 300),                     # tidak
            ("B", None, "Belum Terakreditasi", 20), # ya: belum terakreditasi
            ("B", 3, "B", 80),                      # tidak
        ]
        fake = [{"npsn": str(i), "nama_wilayah": w, "bintang": b, "akreditasi": ak, "murid": m}
                for i, (w, b, ak, m) in enumerate(rows)]
        with patch.object(data_service, "school_rows", lambda: fake):
            result, _ = data_service.query_results(pd.DataFrame(), "SMK", 6)
        got = result.set_index("nama_wilayah")
        self.assertEqual(list(got.index), ["A", "B"])  # urut murid mutu rendah menurun
        self.assertEqual(got.loc["A", "sekolah_mutu_rendah"], 2)
        self.assertEqual(got.loc["A", "murid_mutu_rendah"], 150)
        self.assertAlmostEqual(got.loc["A", "porsi_murid_mutu_rendah_pct"], 100 * 150 / 450)
        self.assertEqual(got.loc["B", "murid_mutu_rendah"], 20)

    def test_school_rows_cover_all_regions(self):
        from data_service import school_rows
        schools = school_rows()
        self.assertEqual(len(schools), 3683)
        self.assertEqual(len({r["kode_wilayah"] for r in schools}), 38)


class PrivateDependencyAndPriorityPublicSchoolQueryTests(unittest.TestCase):
    def test_query_7_measures_private_dependency_and_private_quality(self):
        import data_service
        rows = [  # (wilayah, status, bintang, akreditasi, murid)
            ("A", "Negeri", 4, "A", 100),
            ("A", "Swasta", 2, "B", 200),  # swasta mutu rendah (bintang 2)
            ("A", "Swasta", 4, "A", 100),  # swasta mutu baik
            ("B", "Negeri", 4, "A", 300),
            ("B", "Swasta", 3, "C", 100),  # swasta mutu rendah (akreditasi C)
        ]
        fake = [
            {"npsn": str(i), "nama_wilayah": w, "status": st, "bintang": b, "akreditasi": ak, "murid": m}
            for i, (w, st, b, ak, m) in enumerate(rows)
        ]
        with patch.object(data_service, "school_rows", lambda: fake):
            result, detail = data_service.query_results(pd.DataFrame(), "SMA", 7)
        self.assertFalse(detail.get("unavailable", False))
        got = result.set_index("nama_wilayah")
        self.assertEqual(list(got.index), ["A", "B"])  # porsi murid swasta A (75%) > B (25%)
        self.assertEqual(got.loc["A", "jumlah_sekolah_swasta"], 2)
        self.assertAlmostEqual(got.loc["A", "porsi_sekolah_swasta_pct"], 100 * 2 / 3)
        self.assertAlmostEqual(got.loc["A", "porsi_murid_swasta_pct"], 75.0)
        self.assertEqual(got.loc["A", "swasta_mutu_rendah"], 1)
        self.assertAlmostEqual(got.loc["A", "porsi_swasta_mutu_rendah_pct"], 50.0)
        self.assertAlmostEqual(got.loc["A", "rata_bintang_swasta"], 3.0)
        self.assertEqual(got.loc["B", "swasta_mutu_rendah"], 1)
        self.assertAlmostEqual(got.loc["B", "porsi_swasta_mutu_rendah_pct"], 100.0)

    def test_query_8_lists_crowded_public_schools_in_priority_regions(self):
        import data_service
        profiles = pd.DataFrame([
            # Wilayah 1 (SMA): tinggi murid/sekolah & murid/guru -> Prioritas tinjauan
            {"kode_wilayah": "1", "nama_wilayah": "Kabupaten Prioritas", "jenjang": "SMA", "periode_data": "2025/2026",
             "jumlah_sekolah_negeri": 1, "jumlah_sekolah_swasta": 0, "jumlah_guru_negeri": 20, "jumlah_guru_swasta": 0,
             "jumlah_murid_negeri": 1000, "jumlah_murid_swasta": 0, "sumber": "Uji", "url_sumber": ""},
            # Wilayah 2 (SMA): rendah -> Pemantauan
            {"kode_wilayah": "2", "nama_wilayah": "Kabupaten Aman", "jenjang": "SMA", "periode_data": "2025/2026",
             "jumlah_sekolah_negeri": 2, "jumlah_sekolah_swasta": 0, "jumlah_guru_negeri": 40, "jumlah_guru_swasta": 0,
             "jumlah_murid_negeri": 200, "jumlah_murid_swasta": 0, "sumber": "Uji", "url_sumber": ""},
        ], columns=CSV_COLUMNS)
        fake_schools = [
            {"npsn": "101", "nama": "SMAN 1 PRIORITAS", "jenjang": "SMA", "status": "Negeri",
             "akreditasi": "A", "bintang": 4, "murid": 1500, "kode_wilayah": "1", "nama_wilayah": "Kabupaten Prioritas"},
            {"npsn": "102", "nama": "SMAS SWASTA BESAR", "jenjang": "SMA", "status": "Swasta",
             "akreditasi": "A", "bintang": 4, "murid": 2000, "kode_wilayah": "1", "nama_wilayah": "Kabupaten Prioritas"},
            {"npsn": "103", "nama": "SMKN 1 PRIORITAS", "jenjang": "SMK", "status": "Negeri",
             "akreditasi": "A", "bintang": 3, "murid": 1800, "kode_wilayah": "1", "nama_wilayah": "Kabupaten Prioritas"},
            {"npsn": "201", "nama": "SMAN 1 AMAN", "jenjang": "SMA", "status": "Negeri",
             "akreditasi": "A", "bintang": 3, "murid": 1900, "kode_wilayah": "2", "nama_wilayah": "Kabupaten Aman"},
        ]
        with patch.object(data_service, "school_rows", lambda: fake_schools):
            result, detail = data_service.query_results(profiles, "SMK", 8)
        self.assertFalse(detail.get("unavailable", False))
        # Hanya SMAN 1 PRIORITAS (Negeri, SMA, wilayah Prioritas tinjauan) yang boleh muncul
        self.assertEqual(list(result["nama_sekolah"]), ["SMAN 1 PRIORITAS"])
        self.assertEqual(result.iloc[0]["kategori_penalaran"], "Prioritas tinjauan")
        self.assertEqual(int(result.iloc[0]["murid"]), 1500)

    def test_query_7_and_8_run_on_active_dataset_and_web_routes(self):
        profiles, _ = load_profiles()
        q7, d7 = query_results(profiles, "SMA", 7)
        q8, d8 = query_results(profiles, "SMK", 8)
        self.assertFalse(d7.get("unavailable", False))
        self.assertFalse(d8.get("unavailable", False))
        self.assertEqual(len(q7), 38)
        self.assertTrue((q7["porsi_murid_swasta_pct"].diff().dropna() <= 0).all())
        self.assertEqual(len(q8), 20)
        self.assertTrue((q8["murid"].diff().dropna() <= 0).all())
        self.assertTrue((q8["kategori_penalaran"] == "Prioritas tinjauan").all())

        client = web_app.app.test_client()
        for qid in (7, 8, 9):
            response = client.get(f"/kueri?id={qid}")
            self.assertEqual(response.status_code, 200)

        q9, d9 = query_results(profiles, "SMK", 9)
        self.assertFalse(d9.get("unavailable", False))
        self.assertEqual(len(q9), 20)
        self.assertTrue((q9["relasi"] == "SEKOLAH_TERPADAT_DI").all())
        self.assertEqual(list(q9["npsn"]), list(q8["npsn"]))
