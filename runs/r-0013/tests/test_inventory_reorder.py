import subprocess
import sys
import tempfile
import textwrap
import os

SCRIPT = os.path.abspath("inventory_reorder.py")

def run_script(csv_content, csv_path=None):
    if csv_path is None:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        tmp.write(csv_content.encode())
        tmp.close()
        csv_path = tmp.name
    cmd = [sys.executable, SCRIPT, "--csv", csv_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result

def test_valid_file(tmp_path):
    csv = textwrap.dedent("""\
        sku,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,12,15.0,8
        003,Thing,3,5.0,5
    """)
    result = run_script(csv)
    assert result.returncode == 0
    assert result.stderr == ""
    expected = "001\tWidget\t5\n003\tThing\t2\n"
    assert result.stdout == expected

def test_skipped_rows(tmp_path):
    csv = textwrap.dedent("""\
        sku,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,,15.0,8
        003,Thing,3,5.0,5
        004,Bad,abc,5.0,5
        005,Neg,-1,5.0,5
    """)
    result = run_script(csv)
    assert result.returncode == 1
    assert result.stderr.strip() == "skipped=3"
    expected = "001\tWidget\t5\n003\tThing\t2\n"
    assert result.stdout == expected

def test_missing_file(tmp_path):
    result = subprocess.run([sys.executable, SCRIPT, "--csv", "nonexistent.csv"],
                            capture_output=True, text=True)
    assert result.returncode == 2
    assert "file not found" in result.stderr

def test_wrong_header(tmp_path):
    csv = textwrap.dedent("""\
        sku,name,quantity,price,reorder_point
        001,Widget,5,10.0,10
    """)
    result = run_script(csv)
    assert result.returncode == 2
    assert "wrong header" in result.stderr
