import subprocess
import sys
import textwrap
import os
import pathlib

SCRIPT = pathlib.Path(__file__).parent.parent / "inventory_reorder.py"

def run(csv_path):
    cmd = [sys.executable, str(SCRIPT), "--csv", str(csv_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result

def test_valid_csv(tmp_path):
    csv = tmp_path / "valid.csv"
    csv.write_text(textwrap.dedent("""\
        sku,name,qty,unit_price,reorder_point
        A1,Widget,5,10.0,10
        B2,Gadget,12,15.5,8
        C3,Thing,3,7.2,5
    """))
    res = run(csv)
    assert res.returncode == 0
    assert res.stderr == ""
    lines = res.stdout.strip().splitlines()
    assert lines == ["A1\tWidget\t5", "C3\tThing\t2"]

def test_bad_rows(tmp_path):
    csv = tmp_path / "bad.csv"
    csv.write_text(textwrap.dedent("""\
        sku,name,qty,unit_price,reorder_point
        A1,Widget,5,10.0,10
        B2,Gadget,abc,15.5,8
        C3,Thing,3,7.2,5
        D4,Item,-2,5.0,4
        E5,Missing,1,2.0
    """))
    res = run(csv)
    assert res.returncode == 1
    assert "skipped=3" in res.stderr
    lines = res.stdout.strip().splitlines()
    assert lines == ["A1\tWidget\t5", "C3\tThing\t2"]

def test_missing_file(tmp_path):
    csv = tmp_path / "nofile.csv"
    res = run(csv)
    assert res.returncode == 2
    assert f"file {csv} not found" in res.stderr

def test_wrong_header(tmp_path):
    csv = tmp_path / "wrong_header.csv"
    csv.write_text(textwrap.dedent("""\
        sku,name,quantity,price,reorder
        A1,Widget,5,10.0,10
    """))
    res = run(csv)
    assert res.returncode == 2
    assert "header must be sku,name,qty,unit_price,reorder_point" in res.stderr
