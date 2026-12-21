import os
import subprocess
import sys
import textwrap
import tempfile
import pytest

SCRIPT = os.path.abspath("inventory_reorder.py")

def run(csv_path):
    return subprocess.run(
        [sys.executable, SCRIPT, "--csv", csv_path],
        capture_output=True,
        text=True,
    )

def write_csv(tmpdir, content):
    path = os.path.join(tmpdir, "data.csv")
    with open(path, "w") as f:
        f.write(content)
    return path

def test_reorder_output(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,5,10.0,10
    """))
    res = run(csv)
    assert res.stdout.strip() == "Reorder widget"
    assert res.stderr == ""
    assert res.returncode == 0

def test_no_reorder_output(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,15,10.0,10
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 0

def test_missing_field(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,5,10.0,
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_non_numeric(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,abc,10.0,10
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_negative_qty(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,-5,10.0,10
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=1"
    assert res.returncode == 1

def test_multiple_skips(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,abc,10.0,10
        gadget,5,10.0,
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr.strip() == "skipped=2"
    assert res.returncode == 1

def test_exit_code_no_skips(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,5,10.0,10
    """))
    res = run(csv)
    assert res.returncode == 0

def test_exit_code_with_skips(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        item,qty,unit_price,reorder_point
        widget,abc,10.0,10
    """))
    res = run(csv)
    assert res.returncode == 1

def test_missing_file(tmp_path):
    csv = os.path.join(tmp_path, "does_not_exist.csv")
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 2

def test_wrong_header(tmp_path):
    csv = write_csv(tmp_path, textwrap.dedent("""\
        product,quantity,price,threshold
        widget,5,10.0,10
    """))
    res = run(csv)
    assert res.stdout == ""
    assert res.stderr == ""
    assert res.returncode == 2
