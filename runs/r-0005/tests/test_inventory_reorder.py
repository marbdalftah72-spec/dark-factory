import unittest, subprocess, sys, os, tempfile
SCRIPT = os.path.abspath('inventory_reorder.py')

def run(csv_content):
    with tempfile.NamedTemporaryFile('w+', delete=False, newline='') as tf:
        tf.write(csv_content)
        tf.flush()
        path = tf.name
    result = subprocess.run([sys.executable, SCRIPT, '--csv', path],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    os.unlink(path)
    return result

class TestInventoryReorder(unittest.TestCase):
    def test_missing_file(self):
        res = subprocess.run([sys.executable, SCRIPT, '--csv', 'no.csv'],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(res.returncode, 2)
        self.assertIn('File not found', res.stderr)

    def test_header_mismatch(self):
        csv = 'sku,wrong,name,qty,unit_price,reorder_point\n'
        res = run(csv)
        self.assertEqual(res.returncode, 2)
        self.assertIn('Header mismatch', res.stderr)

    def test_no_reorder(self):
        csv = 'sku,name,qty,unit_price,reorder_point\nA,Item,10,5,5\n'
        res = run(csv)
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stdout, '')
        self.assertEqual(res.stderr, '')

    def test_reorder_output(self):
        csv = 'sku,name,qty,unit_price,reorder_point\nA,Item,2,5,5\nB,Other,0,3,1\n'
        res = run(csv)
        self.assertEqual(res.returncode, 0)
        lines = res.stdout.strip().split('\n')
        self.assertIn('A\tItem\t3', lines)
        self.assertIn('B\tOther\t1', lines)
        self.assertEqual(res.stderr, '')

    def test_skipped_rows(self):
        csv = ('sku,name,qty,unit_price,reorder_point\n'
               'A,Item,2,5,5\nbadrow\nC,Prod,notnum,5,10\nD,Prod,-1,5,5\n')
        res = run(csv)
        self.assertEqual(res.returncode, 1)
        self.assertIn('A\tItem\t3', res.stdout.strip())
        self.assertIn('skipped=3', res.stderr.strip())

    def test_empty_name_allowed(self):
        csv = 'sku,name,qty,unit_price,reorder_point\nX,,1,2,5\n'
        res = run(csv)
        self.assertEqual(res.returncode, 0)
        self.assertIn('X\t\t4', res.stdout.strip())
        self.assertEqual(res.stderr, '')

    def test_negative_qty_skipped(self):
        csv = 'sku,name,qty,unit_price,reorder_point\nY,Item,-5,2,10\n'
        res = run(csv)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stdout, '')
        self.assertIn('skipped=1', res.stderr)

if __name__ == '__main__':
    unittest.main()
