#!/usr/bin/env python3
import argparse, csv, sys, os

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description='Inventory reorder tool')
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args(argv)

def main(argv=None):
    args = parse_args(argv)
    csv_path = args.csv
    if not os.path.isfile(csv_path):
        return 2
    try:
        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                return 2
    except Exception:
        return 2
    expected_header = ['sku','name','qty','unit_price','reorder_point']
    if header != expected_header:
        return 2
    skipped = 0
    out_lines = []
    for row in reader:
        if len(row) != 5:
            skipped += 1
            continue
        sku, name, qty_s, price_s, rp_s = row
        try:
            qty = int(qty_s)
            rp = int(rp_s)
            _ = float(price_s)  # validate numeric
        except Exception:
            skipped += 1
            continue
        if qty < 0:
            skipped += 1
            continue
        if qty < rp:
            needed = rp - qty
            out_lines.append(f"{sku}\t{name}\t{needed}")
    # output
    for line in out_lines:
        print(line)
    if skipped:
        print(f"skipped={skipped}", file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
