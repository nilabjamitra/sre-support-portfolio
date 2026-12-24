import json
import tempfile
import unittest
from pathlib import Path
from scripts.report import plan_summary, report

class ReportTest(unittest.TestCase):
    def test_comparison(self):
        # Synthetic fixture for the parser, not a benchmark result.
        def fixture(kind, index=None):
            node = {"Node Type": kind, "Actual Rows": 17, "Shared Hit Blocks": 12}
            if index:
                node["Index Name"] = index
            return [{"Plan": node, "Planning Time": 0.2, "Execution Time": 1.3}]
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.json", Path(tmp) / "b.json"
            a.write_text(json.dumps(fixture("Seq Scan")))
            b.write_text(json.dumps(fixture("Index Scan", "orders_customer_date_idx")))
            result = report(plan_summary(a), plan_summary(b))
            self.assertIn("Index Scan (orders_customer_date_idx)", result)
            self.assertIn("Row count matches: yes", result)

    def test_mismatch_reported(self):
        node = {"execution_ms": 1.0, "planning_ms": 0.1, "rows": 1,
                "shared_hit": 2, "shared_read": 0, "nodes": []}
        self.assertIn("NO", report(node, dict(node, rows=2)))

if __name__ == "__main__":
    unittest.main()
