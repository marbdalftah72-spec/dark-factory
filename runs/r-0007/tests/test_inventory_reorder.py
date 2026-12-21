import unittest, subprocess, sys, os, textwrap, tempfile

SCRIPT = os.path.abspath('inventory_reorder.py')

class TestInventoryReorder(unittest.TestCase):
    def run_script(self, csv_content, expect_code):
        with tempfile.NamedTemporaryFile('w+', delete=False, newline='') as tf:
            tf.write(csv_content)
            tf.flush()
            path = tf.name
        try:
            result = subprocess.run([sys.executable, SCRIPT, '--csv', path],
                                    capture_output=True, text=True)
        finally:
            os.unlink(path)
        self.assertEqual(result.returncode, expect_code)
        return result

    def test_valid_no_skips(self):
        csv = """sku,name,qty,unit_price,reorder_point\n"""
        csv += "A,ItemA,5,10.0,10\nB,ItemB,12,5,8\n"
        res = self.run_script(csv, 0)
        self.assertEqual(res.stdout.strip(), "A\tItemA\t5")
        self.assertEqual(res.stderr, "")

    def test_qty_less_than_reorder(self):
        csv = """sku,name,qty,unit_price,reorder_point\nC,ItemC,2,3.5,5\n"""
        res = self.run_script(csv, 0)
        self.assertIn("C\tItemC\t3", res.stdout.strip())
        self.assertEqual(res.stderr, "")

    def test_missing_field(self):
        csv = """sku,name,qty,unit_price,reorder_point\nD,ItemD,4,2.0\n"""
        res = self.run_script(csv, 1)
        self.assertEqual(res.stdout, "")
        self.assertIn('skipped=1', res.stderr.strip())

    def test_non_numeric(self):
        csv = """sku,name,qty,unit_price,reorder_point\nE,ItemE,abc,1.0,5\n"""
        res = self.run_script(csv, 1)
        self.assertEqual(res.stdout, "")
        self.assertIn('skipped=1', res.stderr.strip())

    def test_negative_qty(self):
        csv = """sku,name,qty,unit_price,reorder_point\nF,ItemF,-1,2.0,5\n"""
        res = self.run_script(csv, 1)
        self.assertEqual(res.stdout, "")
        self.assertIn('skipped=1', res.stderr.strip())

    def test_wrong_header(self):
        csv = """sku,name,quantity,unit_price,reorder_point\nG,ItemG,3,1.0,5\n"""
        result = subprocess.run([sys.executable, SCRIPT, '--csv', '-'], capture_output=True, text=True)
        # Instead of file, we test missing file case for header mismatch via temp file
        with tempfile.NamedTemporaryFile('w+', delete=False) as tf:
            tf.write(csv)
            tf.flush()
            path = tf.name
        try:
            result = subprocess.run([sys.executable, SCRIPT, '--csv', path], capture_output=True, text=True)
        finally:
            os.unlink(path)
        self.assertEqual(result.returncode, 2)

    def test_missing_file(self):
        result = subprocess.run([sys.executable, SCRIPT, '--csv', 'nonexistent.csv'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_mixed_rows(self):
        csv = """sku,name,qty,unit_price,reorder_point\nH,ItemH,1,1.0,5\nI,ItemI,abc,2.0,6\nJ,ItemJ,3,1.5,2\n"""
        res = self.run_script(csv, 1)
        self.assertIn('H\tItemH\t4', res.stdout)
        self.assertNotIn('J', res.stdout)  # qty >= reorder_point, no output
        self.assertIn('skipped=1', res.stderr)

if __name__ == '__main__':
    unittest.main()
