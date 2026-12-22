import subprocess
import tempfile
import os
import textwrap
import pytest

SCRIPT = os.path.abspath("inventory_reorder.py")

def run_script(csv_content, csv_path=None):
    if csv_path is None:
        fd, csv_path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
    with open(csv_path, "w") as f:
        f.write(csv_content)
    result = subprocess.run(
        ["python", SCRIPT, "--csv", csv_path],
        capture_output=True,
        text=True,
    )
    return result

def test_valid_rows_output():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,12,15.0,10
    """)
    res = run_script(csv)
    assert res.stdout.strip() == "001\tWidget\t5"
    assert res.stderr == ""
    assert res.returncode == 0

def test_no_output_when_qty_ge_reorder():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,10,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 0

def test_missing_field_skipped():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_non_numeric_skipped():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,abc,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_negative_qty_skipped():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,-5,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_multiple_skipped_and_output():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,,15.0,10
        003,Thing,abc,20.0,10
    """)
    res = run_script(csv)
    assert res.stdout.strip() == "001\tWidget\t5"
    assert res.stderr.strip() == "skipped=2"
    assert res.returncode == 1

def test_no_skipped_no_output():
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout.strip() == "001\tWidget\t5"
    assert res.stderr == ""
    assert res.returncode == 0

def test_missing_file_exit2():
    res = subprocess.run(
        ["python", SCRIPT, "--csv", "nonexistent.csv"],
        capture_output=True,
        text=True,
    )
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 2

def test_header_mismatch_exit2():
    csv = textwrap.dedent("""\
        SKU,product,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
    """)
    res = run_script(csv)
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 2
