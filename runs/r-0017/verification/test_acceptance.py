import subprocess
import tempfile
import os
import textwrap
import pytest

SCRIPT = os.path.abspath("inventory_reorder.py")

def run_script(csv_content, csv_path=None):
    """Create a temporary CSV file (or use provided path) and run the inventory_reorder script."""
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

def test_missing_file():
    """Script should exit with code 2 and no output when the CSV file does not exist."""
    non_existent = "/tmp/nonexistent_file_12345.csv"
    result = subprocess.run(
        ["python", SCRIPT, "--csv", non_existent],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr == ""

def test_header_mismatch():
    """Script should exit with code 2 and no output when the header is wrong."""
    csv = textwrap.dedent("""\
        SKU,name,quantity,unit_price,reorder_point
        001,Widget,5,10.0,10
    """)
    result = run_script(csv)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr == ""

def test_valid_rows_output():
    """Rows with qty < reorder_point should produce the correct output line."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,12,15.0,10
    """)
    result = run_script(csv)
    assert result.stdout.strip() == "001\tWidget\t5"
    assert result.stderr == ""
    assert result.returncode == 0

def test_no_output_when_qty_ge_reorder():
    """Rows with qty >= reorder_point should produce no output."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,10,10.0,10
    """)
    result = run_script(csv)
    assert result.stdout == ""
    assert result.stderr == ""
    assert result.returncode == 0

def test_missing_field_skipped():
    """Rows with a missing field should be counted as skipped."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,,10.0,10
    """)
    result = run_script(csv)
    assert result.stdout == ""
    assert result.stderr.strip() == "skipped=1"
    assert result.returncode == 1

def test_non_numeric_skipped():
    """Rows with non-numeric qty should be counted as skipped."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,abc,10.0,10
    """)
    result = run_script(csv)
    assert result.stdout == ""
    assert result.stderr.strip() == "skipped=1"
    assert result.returncode == 1

def test_negative_qty_skipped():
    """Rows with negative qty should be counted as skipped."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,-5,10.0,10
    """)
    result = run_script(csv)
    assert result.stdout == ""
    assert result.stderr.strip() == "skipped=1"
    assert result.returncode == 1

def test_multiple_skipped_and_valid():
    """Mix of valid and skipped rows should produce correct output and skip count."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,abc,15.0,10
        003,Thing,12,20.0,10
        004,Item,,5.0,10
    """)
    result = run_script(csv)
    # Only the first row needs reorder
    assert result.stdout.strip() == "001\tWidget\t5"
    assert result.stderr.strip() == "skipped=2"
    assert result.returncode == 1

def test_all_valid_no_skips():
    """All rows valid and needing reorder should produce output and exit 0."""
    csv = textwrap.dedent("""\
        SKU,name,qty,unit_price,reorder_point
        001,Widget,5,10.0,10
        002,Gadget,3,15.0,10
    """)
    result = run_script(csv)
    expected = "001\tWidget\t5\n002\tGadget\t3"
    assert result.stdout.strip() == expected
    assert result.stderr == ""
    assert result.returncode == 0

