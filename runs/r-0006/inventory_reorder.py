import argparse, csv, sys, os

def parse_args():
    parser = argparse.ArgumentParser(description='Inventory reorder tool')
    parser.add_argument('--csv', required=True, help='Path to CSV file')
    return parser.parse_args()

def is_number(value):
    try:
        float(value)
        return True
    except Exception:
        return False

def main():
    args = parse_args()
    csv_path = args.csv
    if not os.path.isfile(csv_path):
        sys.stderr.write(f"Error: file not found: {csv_path}\n")
        sys.exit(2)
    try:
        with open(csv_path, newline='') as f:
            reader = csv.DictReader(f)
            expected = ['sku', 'name', 'qty', 'unit_price', 'reorder_point']
            if reader.fieldnames != expected:
                sys.stderr.write('Error: bad header\n')
                sys.exit(2)
            skips = 0
            for row in reader:
                # validate required fields present
                if any(row.get(col, '').strip() == '' for col in expected):
                    skips += 1
                    continue
                # numeric checks
                if not (is_number(row['qty']) and is_number(row['unit_price']) and is_number(row['reorder_point'])):
                    skips += 1
                    continue
                qty = float(row['qty'])
                reorder = float(row['reorder_point'])
                if qty < 0:
                    skips += 1
                    continue
                if qty < reorder:
                    needed = reorder - qty
                    # output as integer if both are ints
                    if needed.is_integer():
                        needed = int(needed)
                    sys.stdout.write(f"{row['sku']}\t{row['name']}\t{needed}\n")
            if skips:
                sys.stderr.write(f"skipped={skips}\n")
                sys.exit(1)
            else:
                sys.exit(0)
    except Exception as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(2)

if __name__ == '__main__':
    main()
