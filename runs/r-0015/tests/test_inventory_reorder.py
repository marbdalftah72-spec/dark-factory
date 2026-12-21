import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.abspath("inventory_reorder.py")

def run_script(csv_path):
    return subprocess.run(
        [sys.executable, SCRIPT, "--csv", csv_path],
        capture_output=True,
        text=True,
    )

class TestInventoryReorder(unittest.TestCase):
    def create_csv(self, content):
        tmp = tempfile.NamedTemporaryFile(delete=False, mode="w", newline="", suffix=".csv")
        tmp.write(content)
        tmp.close()
        return tmp.name

    def test_output_and_no_output(self):
        csv = self.create_csv(
            "sku,name,qty,unit_price,reorder_point\n"
            "A1,ItemA,5,10.0,10\n"
            "B2,ItemB,15,12.5,10\n"
        )
        result = run_script(csv)
        os.unlink(csv)
        self.assertEqual(result.returncode, 0)
        self.assertIn("A1\tItemA\t5.0", result.stdout)
        self.assertNotIn("B2", result.stdout)
        self.assertEqual(result.stderr.strip(), "")

    def test_skipped_rows(self):
        csv = self.create_csv(
            "sku,name,qty,unit_price,reorder_point\n"
            "C3,ItemC,abc,9.0,10\n"          # non-numeric qty
            "D4,ItemD,5,9.0,xyz\n"          # non-numeric reorder_point
            "E5,ItemE,-3,8.0,10\n"          # negative qty
            "F6,ItemF,5,9.0\n"              # missing field
            "G7,ItemG,5,9.0,10\n"           # valid
        )
        result = run_script(csv)
        os.unlink(csv)
        self.assertEqual(result.returncode, 1)
        self.assertIn("G7\tItemG\t5.0", result.stdout)
        self.assertEqual(result.stderr.strip(), "skipped=4")

    def test_exit_codes_and_errors(self):
        # Missing file
        missing_path = "/nonexistent/path.csv"
        result = run_script(missing_path)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

        # Wrong header
        csv = self.create_csv(
            "sku,name,quantity,price,reorder_point\n"
            "H8,ItemH,5,9.0,10\n"
        )
        result = run_script(csv)
        os.unlink(csv)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_multiple_rows_mixed(self):
        csv = self.create_csv(
            "sku,name,qty,unit_price,reorder_point\n"
            "I9,ItemI,5,9.0,10\n"   # valid
            "J10,ItemJ,15,9.0,10\n" # no output
            "K11,ItemK,abc,9.0,10\n" # skip
            "L12,ItemL,5,9.0,10\n"   # valid
        )
        result = run_script(csv)
        os.unlink(csv)
        self.assertEqual(result.returncode, 1)
        self.assertIn("I9\tItemI\t5.0", result.stdout)
        self.assertIn("L12\tItemL\t5.0", result.stdout)
        self.assertNotIn("J10", result.stdout)
        self.assertEqual(result.stderr.strip(), "skipped=1")

if __name__ == "__main__":
    unittest.main()
