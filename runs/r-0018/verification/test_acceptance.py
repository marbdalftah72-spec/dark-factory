import subprocess
import sys
import pathlib
import textwrap

# Path to the script under test (one level up from the verification folder)
SCRIPT = pathlib.Path(__file__).parents[1] / "inventory_reorder.py"


def run(csv_path):
    """Execute the inventory_reorder CLI with the given CSV path."""
    cmd = [sys.executable, str(SCRIPT), "--csv", str(csv_path)]
    return subprocess.run(
        cmd, capture_output=True, text=True, check=False
    )  # never raise, we inspect returncode ourselves


def test_valid_csv(tmp_path):
    """
    No rows are malformed, some rows need re‑ordering.
    Expected: only rows where qty < reorder_point are printed,
    needed = reorder_point - qty, exit code 0, no stderr.
    """
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text(
        textwrap.dedent(
            """\
            sku,name,qty,unit_price,reorder_point
            A1,Widget,5,10.0,10
            B2,Gadget,12,15.5,8
            C3,Thing,3,7.2,5
            """
        )
    )
    result = run(csv_file)

    # exit code 0 – no rows were skipped
    assert result.returncode == 0, f"Unexpected exit code {result.returncode}"
    # no stderr output
    assert result.stderr == "", f"Unexpected stderr: {result.stderr!r}"

    # stdout should contain only the rows that need re‑ordering,
    # with the needed quantity (reorder_point - qty)
    expected_lines = [
        "A1\tWidget\t5",
        "C3\tThing\t2",
    ]
    actual_lines = result.stdout.strip().splitlines()
    assert actual_lines == expected_lines, f"stdout lines mismatch: {actual_lines}"


def test_bad_rows(tmp_path):
    """
    CSV contains malformed rows; they should be counted and reported.
    Expected: exit code 1, stderr ends with 'skipped=N', stdout contains only valid reorder lines.
    """
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text(
        textwrap.dedent(
            """\
            sku,name,qty,unit_price,reorder_point
            A1,Widget,5,10.0,10
            B2,Gadget,abc,15.5,8          # non‑numeric qty
            C3,Thing,3,7.2,5
            D4,Item,-2,5.0,4              # negative qty
            E5,Missing,1,2.0              # missing reorder_point column
            """
        )
    )
    result = run(csv_file)

    # At least one row was skipped → exit code 1
    assert result.returncode == 1, f"Unexpected exit code {result.returncode}"
    # stderr must contain the skipped count as the last line
    stderr_lines = result.stderr.strip().splitlines()
    assert stderr_lines, "stderr should not be empty"
    assert stderr_lines[-1].startswith("skipped="), f"Last stderr line unexpected: {stderr_lines[-1]}"
    # Verify the count matches the three malformed rows (B2, D4, E5)
    skipped_value = int(stderr_lines[-1].split("=")[1])
    assert skipped_value == 3, f"Expected 3 skipped rows, got {skipped_value}"

    # stdout should contain only the valid reorder rows
    expected_stdout = [
        "A1\tWidget\t5",
        "C3\tThing\t2",
    ]
    actual_stdout = result.stdout.strip().splitlines()
    assert actual_stdout == expected_stdout, f"stdout lines mismatch: {actual_stdout}"


def test_missing_file(tmp_path):
    """
    The CSV file does not exist.
    Expected: exit code 2 and an error message on stderr.
    """
    csv_file = tmp_path / "does_not_exist.csv"
    result = run(csv_file)

    assert result.returncode == 2, f"Unexpected exit code {result.returncode}"
    assert "not found" in result.stderr.lower(), f"Expected not‑found message, got: {result.stderr!r}"


def test_wrong_header(tmp_path):
    """
    CSV header is not exactly the required one.
    Expected: exit code 2 and an error message on stderr.
    """
    csv_file = tmp_path / "bad_header.csv"
    csv_file.write_text(
        textwrap.dedent(
            """\
            SKU,product,quantity,price,reorder
            A1,Widget,5,10.0,10
            """
        )
    )
    result = run(csv_file)

    assert result.returncode == 2, f"Unexpected exit code {result.returncode}"
    assert "header" in result.stderr.lower(), f"Expected header error, got: {result.stderr!r}"
