"""
Normalize ZIP code column in a CSV file to 5 digits by padding 4-digit values with a leading zero.

Usage (from project root):

    # Write to a new file (recommended):
    python -m app.utils.normalize_zip_csv --path iou_zipcodes_2023.csv --output iou_zipcodes_2023_normalized.csv

    # Overwrite the original file:
    python -m app.utils.normalize_zip_csv --path iou_zipcodes_2023.csv

Expects a column named "zip" (case-sensitive). Other columns are left unchanged.
"""

from __future__ import annotations

import argparse
import csv
import tempfile
from pathlib import Path

ZIP_COLUMN = "zip"


def normalize_zip_value(value: str) -> str:
    """
    If value is a 4-digit string, return it padded with one leading zero (5 digits).
    Otherwise return the value stripped of surrounding whitespace.
    """
    if value is None:
        return ""
    s = value.strip()
    if len(s) == 4 and s.isdigit():
        return "0" + s
    return s


def normalize_zip_codes_in_csv(
    input_path: Path,
    output_path: Path | None = None,
    zip_column: str = ZIP_COLUMN,
    encoding: str = "utf-8",
) -> Path:
    """
    Read CSV from input_path, normalize the zip column to 5 digits (pad 4-digit values),
    and write to output_path. If output_path is None, overwrites the input file safely
    using a temp file.

    Returns the path to the written file.
    """
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {input_path}")

    with input_path.open(newline="", encoding=encoding) as f:
        reader = csv.DictReader(f)
        if zip_column not in reader.fieldnames:
            raise ValueError(
                f"CSV has no column '{zip_column}'. Columns: {reader.fieldnames}"
            )
        fieldnames = list(reader.fieldnames)
        rows = list(reader)

    count_updated = 0
    for row in rows:
        old_val = row.get(zip_column, "")
        new_val = normalize_zip_value(old_val)
        if new_val != old_val:
            count_updated += 1
        row[zip_column] = new_val

    if output_path is None:
        # Write to temp file, then replace original
        import shutil

        fd, tmp_path = tempfile.mkstemp(suffix=".csv", prefix="normalize_zip_")
        try:
            with open(fd, "w", newline="", encoding=encoding) as tmp:
                writer = csv.DictWriter(tmp, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            shutil.move(tmp_path, str(input_path))
            print(f"Normalized {count_updated} ZIP code(s). Updated file: {input_path}")
            return input_path
        except Exception:
            Path(tmp_path).unlink(missing_ok=True)
            raise
    else:
        output_path = Path(output_path)
        with output_path.open("w", newline="", encoding=encoding) as out:
            writer = csv.DictWriter(out, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Normalized {count_updated} ZIP code(s). Wrote: {output_path}")
        return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Normalize ZIP codes in CSV to 5 digits (pad 4-digit with leading 0)."
    )
    parser.add_argument("--path", type=str, required=True, help="Path to the CSV file.")
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output CSV path. If omitted, the input file is updated in place.",
    )
    parser.add_argument(
        "--zip-column",
        type=str,
        default=ZIP_COLUMN,
        help=f"Name of the ZIP code column (default: {ZIP_COLUMN}).",
    )
    parser.add_argument(
        "--encoding",
        type=str,
        default="utf-8",
        help="CSV file encoding (default: utf-8).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.path)
    output_path = Path(args.output) if args.output else None
    normalize_zip_codes_in_csv(
        input_path,
        output_path=output_path,
        zip_column=args.zip_column,
        encoding=args.encoding,
    )


if __name__ == "__main__":
    main()
