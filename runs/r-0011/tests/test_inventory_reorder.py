import subprocess, sys, textwrap, os
import pytest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "code", "inventory_reorder.py")

def run(csv_path):
    return subprocess.run(
        [sys.executable, SCRIPT, "--csv", csv_path],
        capture_output=True,
        text=True,
    )

def test_no_reorder(tmp_path):
    csv = tmp_path / "inv.csv"
    csv.write_text(
        "sku,name,qty,unit_price,reorder_point\n"
        "A1,Item A,10,5.0,5\n"
        "B2,Item B,20,2.5,15\n"
    )
    res = run(str(csv))
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 0

def test_reorder_needed(tmp_path):
    csv = tmp_path / "inv.csv"
    csv.write_text(
        "sku,name,qty,unit_price,reorder_point\n"
        "A1,Item A,2,5.0,5\n"
        "B2,Item B,3,2.5,5\n"
    )
    res = run(str(csv))
    lines = res.stdout.strip().splitlines()
    assert "A1\tItem A\t3" in lines
    assert "B2\tItem B\t2" in lines
    assert res.stderr == ""
    assert res.returncode == 0

def test_skipped_rows(tmp_path):
    csv = tmp_path / "inv.csv"
    csv.write_text(
        "sku,name,qty,unit_price,reorder_point\n"
        "A1,Item A,2,5.0,5\n"               # valid reorder
        "B2,Item B,,2.5,5\n"                # missing qty
        "C3,Item C,abc,1.0,5\n"             # non‑numeric qty
        "D4,Item D,-1,2.0,5\n"              # negative qty
        "E5,Item E,10,2.0,5\n"              # no reorder
    )
    res = run(str(csv))
    assert "A1\tItem A\t3" in res.stdout.strip().splitlines()
    assert "skipped=3" in res.stderr.strip()
    assert res.returncode == 1

def test_missing_file(tmp_path):
    missing = tmp_path / "no.csv"
    res = run(str(missing))
    assert res.returncode == 2
    assert "file not found" in res.stderr.lower()

def test_wrong_header(tmp_path):
    csv = tmp_path / "inv.csv"
    csv.write_text(
        "sku,name,qty,unit_price\n"  # missing reorder_point
        "A1,Item A,2,5.0\n"
    )
    res = run(str(csv))
    assert res.returncode == 2
    assert "header mismatch" in res.stderr.lower()

def test_malformed_csv(tmp_path):
    csv = tmp_path / "inv.csv"
    csv.write_text(
        "sku,name,qty,unit_price,reorder_point\n"
        "A1,Item A,2,5.0,5,extra\n"   # extra column ignored
        "B2,Item B,1,2.5,5\n"
    )
    res = run(str(csv))
    lines = res.stdout.strip().splitlines()
    assert "A1\tItem A\t3" in lines
    assert "B2\tItem B\t4" in lines
    assert res.returncode == 0
