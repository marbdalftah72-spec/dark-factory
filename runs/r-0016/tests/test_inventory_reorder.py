import os, subprocess, tempfile, textwrap, unittest

SCRIPT = os.path.abspath("code/inventory_reorder.py")

def run(csv_path=None, args=None):
    cmd = ["python3", SCRIPT]
    if csv_path:
        cmd += ["--csv", csv_path]
    if args:
        cmd += args
    return subprocess.run(cmd, capture_output=True, text=True)

class TestInventoryReorder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.csv = os.path.join(self.tmp.name, "data.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def write_csv(self, content):
        with open(self.csv, "w") as f:
            f.write(content)

    def test_normal_no_skips(self):
        self.write_csv(textwrap.dedent("""\
            sku,name,qty,reorder_point
            A1,ItemA,5,10
            B2,ItemB,15,10
            C3,ItemC,8,8
            """))
        res = run(self.csv)
        self.assertEqual(res.returncode, 0)
        self.assertIn("A1\tItemA\t5", res.stdout)
        self.assertNotIn("B2", res.stdout)
        self.assertNotIn("C3", res.stdout)
        self.assertEqual(res.stderr, "")

    def test_skipped_rows(self):
        self.write_csv(textwrap.dedent("""\
            sku,name,qty,reorder_point
            A1,ItemA,5,10
            B2,ItemB,abc,10
            C3,ItemC,8,8
            D4,ItemD,-1,5
            """))
        res = run(self.csv)
        self.assertEqual(res.returncode, 1)
        self.assertIn("A1\tItemA\t5", res.stdout)
        self.assertEqual(res.stderr.strip(), "skipped=2")

    def test_header_mismatch(self):
        self.write_csv(textwrap.dedent("""\
            sku,name,quantity,reorder_point
            A1,ItemA,5,10
            """))
        res = run(self.csv)
        self.assertEqual(res.returncode, 2)
        self.assertIn("header mismatch", res.stderr)

    def test_missing_file(self):
        res = run("nonexistent.csv")
        self.assertEqual(res.returncode, 2)
        self.assertIn("file missing", res.stderr)

    def test_missing_argument(self):
        res = subprocess.run(["python3", SCRIPT], capture_output=True, text=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("usage", res.stderr)

    def test_skipped_print_once(self):
        self.write_csv(textwrap.dedent("""\
            sku,name,qty,reorder_point
            A1,ItemA,5,10
            B2,ItemB,abc,10
            C3,ItemC,def,8
            """))
        res = run(self.csv)
        self.assertEqual(res.returncode, 1)
        self.assertEqual(res.stderr.count("skipped="), 1)

    def test_tab_separated(self):
        self.write_csv(textwrap.dedent("""\
            sku,name,qty,reorder_point
            A1,ItemA,5,10
            """))
        res = run(self.csv)
        self.assertIn("\t", res.stdout)
        self.assertNotIn(",", res.stdout)

    def test_large_file(self):
        rows = ["sku,name,qty,reorder_point\n"]
        for i in range(1000):
            rows.append(f"{i},Item{i},{i%20},{i%15}\n")
        self.write_csv("".join(rows))
        res = run(self.csv)
        self.assertEqual(res.returncode, 0)
        self.assertTrue(res.stdout)

if __name__ == "__main__":
    unittest.main()
