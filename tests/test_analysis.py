import csv
import tempfile
import unittest
from pathlib import Path

from scripts.bootstrap_stats import ci, gmean

class AnalysisTests(unittest.TestCase):
    def test_geometric_mean_and_seeded_ci_are_deterministic(self):
        values = [1.0, 1.1, 0.9]
        self.assertAlmostEqual(gmean(values), 0.996654, places=5)
        self.assertEqual(ci(values), ci(values))

    def test_pending_metrics_file_is_schema_only(self):
        path = Path(__file__).parents[1] / 'results' / 'metrics.csv'
        with path.open(encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows, [])

if __name__ == '__main__':
    unittest.main()
