import argparse
import csv
import sys
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser(description="Inventory reorder tool")
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args()

def main():
    args = parse_args()
    csv_path = Path(args.csv)
    if not csv_path.is_file():
        print(f"Error: file not found: {csv_path}", file=sys.stderr)
        sys.exit(2)
    try:
        with csv_path.open(newline='') as f:
            reader = csv.DictReader(f)
            expected_fields = ['sku', 'name', 'qty', 'unit_price', 'reorder_point']
            if reader.fieldnames != expected_fields:
                print("Error: header mismatch", file=sys.stderr)
                sys.exit(2)
            skipped = 0
            for row in reader:
                # Skip empty lines (DictReader returns dict with None values?)
                if row is None:
                    continue
                # Validate presence of all fields
                if any(row.get(col) is None or row.get(col) == '' for col in expected_fields):
                    skipped += 1
                    continue
                try:
                    qty = int(row['qty'])
                    reorder_point = int(row['reorder_point'])
                    # unit_price parsed but not used
                    _ = float(row['unit_price'])
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = reorder_point - qty
                    print(f"{row['sku']}\t{row['name']}\t{needed}")
            if skipped:
                print(f"skipped={skipped}", file=sys.stderr)
                sys.exit(1)
            else:
                sys.exit(0)
    except Exception as e:
        # Any unexpected error treated as file/header issue
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)

if __name__ == "__main__":
    main()
