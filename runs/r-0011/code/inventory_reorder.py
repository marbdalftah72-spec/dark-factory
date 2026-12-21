#!/usr/bin/env python3
import argparse, csv, sys, os

REQUIRED_FIELDS = ["sku", "name", "qty", "unit_price", "reorder_point"]

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to inventory CSV")
    args = parser.parse_args()

    if not os.path.isfile(args.csv):
        print(f"Error: file not found: {args.csv}", file=sys.stderr)
        return 2

    skipped = 0
    try:
        with open(args.csv, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if set(reader.fieldnames or []) != set(REQUIRED_FIELDS):
                print("Error: header mismatch", file=sys.stderr)
                return 2

            for row in reader:
                # check missing fields
                if any(row.get(col, "").strip() == "" for col in REQUIRED_FIELDS):
                    skipped += 1
                    continue
                try:
                    qty = float(row["qty"])
                    unit_price = float(row["unit_price"])
                    reorder_point = float(row["reorder_point"])
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = int(reorder_point) - int(qty)
                    print(f"{row['sku']}\t{row['name']}\t{needed}")
        if skipped:
            print(f"skipped={skipped}", file=sys.stderr)
            return 1
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
