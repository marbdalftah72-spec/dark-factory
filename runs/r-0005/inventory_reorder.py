#!/usr/bin/env python3
import argparse, csv, sys, os

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=True, help='Path to CSV file')
    return p.parse_args()

def main():
    args = parse_args()
    csv_path = args.csv
    if not os.path.isfile(csv_path):
        print(f"File not found: {csv_path}", file=sys.stderr)
        sys.exit(2)
    try:
        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                print("Empty CSV file", file=sys.stderr)
                sys.exit(2)
            expected = ['sku','name','qty','unit_price','reorder_point']
            if header != expected:
                print("Header mismatch", file=sys.stderr)
                sys.exit(2)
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
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < rp:
                    needed = rp - qty
                    out_lines.append(f"{sku}\t{name}\t{needed}")
            for line in out_lines:
                print(line)
            if skipped:
                print(f"skipped={skipped}", file=sys.stderr)
                sys.exit(1)
            else:
                sys.exit(0)
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)

if __name__ == "__main__":
    main()
