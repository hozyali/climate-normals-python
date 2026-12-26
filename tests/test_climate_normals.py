import unittest

import climate_normals as cn


class TestClimateNormals(unittest.TestCase):
    def test_dataset_shape(self):
        dests = cn.destinations()
        self.assertEqual(len(dests), 158)
        self.assertIn("paris", {d["slug"] for d in dests})

    def test_get_by_name_and_slug(self):
        by_name = cn.get("New York City", 1)
        by_slug = cn.get("new-york-city", "January")
        self.assertEqual(by_name, by_slug)
        self.assertEqual(by_name["month"], "January")
        self.assertIsInstance(by_name["avg_high_c"], float)
        self.assertIsInstance(by_name["comfort_score_1_10"], int)
        self.assertTrue(by_name["source_url"].startswith("https://worldweatherweb.com/"))

    def test_get_month_forms(self):
        self.assertEqual(cn.get("Bali", "jun")["month_number"], 6)
        self.assertEqual(cn.get("Bali", 6), cn.get("Bali", "June"))

    def test_get_errors(self):
        with self.assertRaises(KeyError):
            cn.get("Atlantis", 6)
        with self.assertRaises(ValueError):
            cn.get("Paris", 13)
        with self.assertRaises(ValueError):
            cn.get("Paris", "Smarch")

    def test_best_months_sorted_and_complete(self):
        best = cn.best_months("Paris", n=12)
        self.assertEqual(len(best), 12)
        scores = [r["comfort_score_1_10"] for r in best]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(len(cn.best_months("Paris")), 3)
        with self.assertRaises(ValueError):
            cn.best_months("Paris", n=0)

    def test_compare(self):
        rows = cn.compare("Paris", "London", month=6)
        self.assertEqual([r["destination"] for r in rows], ["Paris", "London"])
        self.assertTrue(all(r["month_number"] == 6 for r in rows))
        self.assertEqual(rows, cn.compare("Paris", "London", 6))
        with self.assertRaises(TypeError):
            cn.compare("Paris", month=6)
        with self.assertRaises(TypeError):
            cn.compare("Paris", "London")

    def test_search_and_attribution(self):
        hits = cn.search("paris")
        self.assertTrue(any(d["slug"] == "paris" for d in hits))
        self.assertIn("NASA POWER", cn.ATTRIBUTION)
        self.assertIn("Meteostat", cn.ATTRIBUTION)


if __name__ == "__main__":
    unittest.main()
