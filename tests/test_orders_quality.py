"""Integration test: verify the order relationship with real dbt and SQLite."""

import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DBT = ROOT / ".venv" / "bin" / "dbt"


class OrdersQualityTest(unittest.TestCase):
    def run_case(self, orphan):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "dbt_project"
            (root / "data").mkdir()
            shutil.copytree(
                ROOT / "dbt_project",
                project,
                ignore=shutil.ignore_patterns("target", "logs", ".user.yml", "dbt_packages"),
            )
            if orphan:
                seed = project / "seeds" / "orders.csv"
                seed.write_text(
                    seed.read_text(encoding="utf-8").rstrip("\n") +
                    "\n1005,999,2026-06-05,25.00,completed\n",
                    encoding="utf-8",
                )
            result = subprocess.run(
                [str(DBT) if DBT.is_file() else "dbt", "--no-use-colors", "build",
                 "--profiles-dir", "."],
                cwd=project,
                env={**os.environ, "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"},
                capture_output=True,
                text=True,
                check=False,
            )
            log = result.stdout + result.stderr
            if orphan:
                self.assertEqual(result.returncode, 1, log)
                self.assertIn("Failure in test relationships_fct_orders_customer_id", log)
            else:
                self.assertEqual(result.returncode, 0, log)
            database = root / "data" / "db.sqlite"
            with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as conn:
                rows = conn.execute(
                    "select order_id, customer_id from fct_orders order by order_id"
                ).fetchall()
            self.assertEqual(
                rows, [(1001, 1), (1002, 2), (1003, 1), (1004, 3)] +
                ([(1005, 999)] if orphan else [])
            )

    def test_valid_orders_pass(self):
        self.run_case(orphan=False)

    def test_order_with_missing_customer_fails_without_losing_order(self):
        self.run_case(orphan=True)
