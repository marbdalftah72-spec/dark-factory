import argparse
import csv
import sys
import os

def parse_args():
    parser = argparse.ArgumentParser(description='Inventory reorder tool')
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args()

def main():
    args = parse_args()
    csv_path = args.csv
    if not os.path.isfile(csv_path):
        sys.stderr.write(f"Error: file '{csv_path}' not found\n")
        sys.exit(2)
    expected_header = ['sku', 'name', 'qty', 'unit_price', 'reorder_point']
    skipped = 0
    try:
        with open(csv_path, newline='') as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != expected_header:
                sys.stderr.write('Error: CSV header is incorrect\n')
                sys.exit(2)
            for row in reader:
                # Validate presence of all fields
                if any(row.get(col) is None for col in expected_header):
                    skipped += 1
                    continue
                try:
                    qty = int(row['qty'])
                    unit_price = float(row['unit_price'])
                    reorder_point = int(row['reorder_point'])
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = reorder_point - qty
                    sys.stdout.write(f"{row['sku']}\t{row['name']}\t{needed}\n")
    except Exception as e:
        sys.stderr.write(f"Error processing file: {e}\n")
        sys.exit(2)
    if skipped:
        sys.stderr.write(f"skipped={skipped}\n")
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()
