import argparse
import csv
import sys
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser(description='Inventory reorder tool')
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args()

def main():
    args = parse_args()
    csv_path = Path(args.csv)
    try:
        with csv_path.open(newline='') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                sys.stderr.write('empty file\n')
                sys.exit(2)
            required = ['sku', 'name', 'qty', 'unit_price', 'reorder_point']
            if header != required:
                sys.stderr.write('invalid header\n')
                sys.exit(2)
            skipped = 0
            for row in reader:
                # Validate row length
                if len(row) != 5 or any(field == '' for field in row):
                    skipped += 1
                    continue
                sku, name, qty_s, price_s, rp_s = row
                try:
                    qty = int(qty_s)
                    price = float(price_s)
                    rp = int(rp_s)
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < rp:
                    needed = rp - qty
                    sys.stdout.write(f"{sku}\t{name}\t{needed}\n")
            if skipped:
                sys.stderr.write(f"skipped={skipped}\n")
                sys.exit(1)
            else:
                sys.exit(0)
    except FileNotFoundError:
        sys.stderr.write('file not found\n')
        sys.exit(2)
    except Exception as e:
        # Catch-all to avoid uncaught exceptions
        sys.stderr.write('error processing file\n')
        sys.exit(2)

if __name__ == '__main__':
    main()
