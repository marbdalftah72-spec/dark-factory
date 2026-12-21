import subprocess, sys, tempfile, os, textwrap
import unittest

SCRIPT = os.path.abspath('inventory_reorder.py')

class TestInventoryReorder(unittest.TestCase):
    def run_script(self, csv_content):
        with tempfile.NamedTemporaryFile('w+', delete=False, newline='') as tf:
            tf.write(csv_content)
            tf.flush()
            path = tf.name
        try:
            result = subprocess.run([sys.executable, SCRIPT, '--csv', path],
                                    capture_output=True, text=True)
        finally:
            os.unlink(path)
        return result

    def test_missing_file(self):
        result = subprocess.run([sys.executable, SCRIPT, '--csv', 'nonexistent.csv'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('File not found', result.stderr)

    def test_header_mismatch(self):
        csv = 'sku,name,quantity,unit_price,reorder_point\n'
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Header mismatch', result.stderr)

    def test_no_reorder_needed(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A1,ItemA,10,5.0,5\n'
               'B2,ItemB,20,2.0,15\n')
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertEqual(result.stderr, '')

    def test_reorder_output(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A1,ItemA,2,5.0,5\n'
               'B2,ItemB,0,2.0,3\n')
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.strip().split('\n')
        self.assertIn('A1\tItemA\t3', lines)
        self.assertIn('B2\tItemB\t3', lines)
        self.assertEqual(result.stderr, '')

    def test_skipped_rows(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A1,ItemA,2,5.0,5\n'          # valid reorder
               'B2,ItemB,,2.0,3\n'           # missing qty
               'C3,ItemC,5,abc,10\n'         # bad price
               'D4,ItemD,-1,1.0,5\n'         # negative qty
               'E5,ItemE,1,1.0,2\n')         # valid reorder
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 1)
        out = result.stdout.strip().split('\n')
        self.assertIn('A1\tItemA\t3', out)
        self.assertIn('E5\tItemE\t1', out)
        self.assertIn('skipped=3', result.stderr.strip())

    def test_empty_name_allowed(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A1,,1,1.0,5\n')
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 0)
        self.assertIn('A1\t\t4', result.stdout.strip())
        self.assertEqual(result.stderr, '')

    def test_negative_qty_skipped(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A1,ItemA,-5,1.0,10\n')
        result = self.run_script(csv)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertIn('skipped=1', result.stderr)

if __name__ == '__main__':
    unittest.main()
