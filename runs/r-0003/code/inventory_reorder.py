"""Command-line tool to report inventory rows that need reordering."""

from __future__ import annotations

import argparse
import csv
import sys
from typing import List, Optional


EXPECTED_HEADER = ["sku", "name", "qty", "unit_price", "reorder_point"]


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Report inventory rows where qty < reorder_point."
    )
    parser.add_argument(
        "--csv",
        required=True,
        help="Path to the CSV file with header sku,name,qty,unit_price,reorder_point",
    )
    return parser.parse_args(argv)


def _parse_number(value: str) -> Optional[float]:
    """Parse a numeric string,