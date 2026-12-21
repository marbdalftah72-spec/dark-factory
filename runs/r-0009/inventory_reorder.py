import argparse, csv, sys, os
from code._reorder import is_number

def parse_args():
    p = argparse.ArgumentParser(description='Inventory reorder tool')
    p.add_argument('--csv', required=True, help='Path to CSV file')
    return p.parse_args()

def process(csv_path):
    if not os.path.isfile(csv_path):
        sys.stderr.write('File not found\n')
        sys.exit(2)
    try:
        with open(csv_path, newline='') as f:
            reader = csv.DictReader(f)
            req = ['sku','name','qty','unit_price','reorder_point']
            if reader.fieldnames != req:
                sys.stderr.write('Header mismatch\n')
                sys.exit(2)
            skips = 0
            for row in reader:
                if not any(row.values()):
                    continue
                if any(row.get(k) in (None, '') for k in req):
                    skips += 1
                    continue
                qty, up, rp = row['qty'], row['unit_price'], row['reorder_point']
                if not (is_number(qty) and is_number(up) and is_number(rp)):
                    skips += 1
                    continue
                q = float(qty)
                r = float(rp)
                if q < 0:
                    skips += 1
                    continue
                if q < r:
                    needed = int(r - q) if r.is_integer() and q.is_integer() else r - q
                    sys.stdout.write(f"{row['sku']}\t{row['name']}\t{needed}\n")
            if skips:
                sys.stderr.write(f"skipped={skips}\n")
                sys.exit(1)
            sys.exit(0)
    except Exception:
        sys.stderr.write('Error processing file\n')
        sys.exit(2)

if __name__ == '__main__':
    process(parse_args().csv)
