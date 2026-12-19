"""Check a public CSV and produce a clean copy plus a JSON quality report."""

import argparse
import csv
import json
from pathlib import Path


def inspect(source, clean, report, required=()):
    fields = []
    issues = []
    kept = 0
    seen = set()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        fields = [value.strip() for value in next(rows, [])]
        if not fields or "" in fields or len(set(fields)) != len(fields):
            raise ValueError("Header must have unique, nonblank column names")
        missing_columns = set(required) - set(fields)
        if missing_columns:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing_columns)))
        required_indexes = [fields.index(column) for column in required]
        with clean.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(fields)
            end = rows.line_num
            for row in rows:
                line = end + 1
                end = rows.line_num
                values = tuple(value.strip() for value in row)
                if len(values) != len(fields):
                    issues.append({"line": line, "reason": "wrong_column_count", "actual": len(values)})
                elif missing := [fields[i] for i in required_indexes if not values[i]]:
                    issues.append({"line": line, "reason": "missing_required_value", "columns": missing})
                elif values in seen:
                    issues.append({"line": line, "reason": "duplicate_row"})
                else:
                    seen.add(values)
                    writer.writerow(values)
                    kept += 1
    report.write_text(json.dumps({"columns": fields, "rows_kept": kept, "issues": issues}, indent=2) + "\n",
                      encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("clean", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--required", action="append", default=[])
    args = parser.parse_args()
    if len({path.resolve() for path in (args.source, args.clean, args.report)}) != 3:
        parser.error("source, clean, and report must be different files")
    inspect(args.source, args.clean, args.report, args.required)


if __name__ == "__main__":
    main()
