import argparse, csv, sys, os

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args()

def is_number(value):
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return None

def main():
    args = parse_args()
    csv_path = args.csv
    if not os.path.isfile(csv_path):
        sys.stderr.write('File not found\n')
        sys.exit(2)
    try:
        with open(csv_path, newline='') as f:
            reader = csv.reader(f)
            header = next(reader, None)
    except Exception:
        sys.stderr.write('Unable to read file\n')
        sys.exit(2)
    required_header = ['sku','name','qty','unit_price','reorder_point']
    if header != required_header:
        sys.stderr.write('Header mismatch\n')
        sys.exit(2)
    skipped = 0
    out_lines = []
    for row in reader:
        # Treat completely empty lines as non‑skipped
        if not row or all(field.strip() == '' for field in row):
            continue
        if len(row) != 5:
            skipped += 1
            continue
        sku, name, qty_s, price_s, rp_s = row
        qty = is_number(qty_s)
        price = is_number(price_s)
        rp = is_number(rp_s)
        if qty is None or price is None or rp is None:
            skipped += 1
            continue
        try:
            qty_int = int(float(qty))
        except Exception:
            skipped += 1
            continue
        if qty_int < 0:
            skipped += 1
            continue
        try:
            rp_int = int(float(rp))
        except Exception:
            skipped += 1
            continue
        if qty_int < rp_int:
            needed = rp_int - qty_int
            out_lines.append(f"{sku}\t{name}\t{needed}\n")
    for line in out_lines:
        sys.stdout.write(line)
    if skipped:
        sys.stderr.write(f"skipped={skipped}\n")
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()
