import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import analysis as an  # noqa: E402


class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = an.load_data()

    def test_all_datasets_load_non_empty(self):
        for k, df in self.d.items():
            self.assertGreater(len(df), 0, k)

    def test_every_source_id_exists(self):
        known = set(self.d["sources"]["source_id"])
        for key, col in [("size", "source_id"), ("series", "source_id"), ("global", "source_id"),
                         ("ua", "source_id"), ("dnssec", "source_id"), ("gov", "source_id")]:
            used = set(self.d[key][col].dropna())
            self.assertTrue(used <= known, f"{key}: unknown ids {used - known}")

    def test_per_capita(self):
        df = an.add_per_capita(self.d["size"]).set_index("tld")
        self.assertAlmostEqual(df.loc[".in", "per_1000_people"], 4_000_000 / 1_450_000_000 * 1000, places=6)
        self.assertGreater(df.loc[".au", "per_1000_people"], 100)
        self.assertLess(df.loc[".in", "per_1000_people"], 5)

    def test_cagr(self):
        self.assertAlmostEqual(an.cagr(100, 121, 2), 0.10, places=9)
        with self.assertRaises(ValueError):
            an.cagr(0, 10, 1)

    def test_in_growth_pattern(self):
        long_run = an.period_growth(self.d["series"], ".in", "2021-06-19", "2026-09-30")
        recent = an.period_growth(self.d["series"], ".in", "2024-12-31", "2026-09-30")
        self.assertGreater(long_run["cagr_pct"], 5)       # strong 2021-2026
        self.assertLess(recent["cagr_pct"], 0)            # plateau/decline since end-2024
        self.assertEqual(long_run["start_value"], 2_700_000)

    def test_scenario_and_required_growth(self):
        proj = an.scenario_projection(4_000_000, "2026-09-30", 0.10, 2030)
        self.assertAlmostEqual(proj.iloc[-1]["registrations"] / 1e6, 6.0, delta=0.1)
        g = an.required_growth_for_target(4_000_000, "2026-09-30", 6_000_000, "2030-12-31")
        self.assertAlmostEqual(g, 0.10, delta=0.005)

    def test_jp_derived_value_consistent(self):
        s = self.d["series"]
        jp = s[(s.tld == ".jp") & (s.date == "2025-01-01")].iloc[0]
        self.assertEqual(jp.registrations, 1_825_932 - 47_109)

    def test_top10_cctld_order_matches_dnib(self):
        sz = self.d["size"].sort_values("registrations", ascending=False)
        top = [t for t in sz["tld"] if t in {".cn", ".de", ".uk", ".ru", ".nl", ".br", ".fr", ".au", ".in", ".eu"}]
        self.assertEqual(top, [".cn", ".de", ".uk", ".ru", ".nl", ".br", ".fr", ".au", ".in", ".eu"])

    def test_comparability_flags(self):
        f = an.comparability_flags(self.d["size"]).set_index("tld")
        self.assertTrue(f.loc[".in", "date_comparable"])
        self.assertFalse(f.loc[".sg", "date_comparable"])   # Sep 2025 data

    def test_global_cctld_arithmetic(self):
        g = self.d["global"].set_index("quarter_end")
        self.assertAlmostEqual(g.loc["2026-09-30", "cctld_m"] - g.loc["2026-06-30", "cctld_m"], 2.8, places=6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
