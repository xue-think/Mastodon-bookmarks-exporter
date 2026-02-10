#!/usr/bin/env python3

import json
import csv
import argparse
import sys
from pathlib import Path

def json_to_csv(input_json, output_csv):
    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "orderedItems" not in data:
        raise ValueError("Input JSON does not contain 'orderedItems'")

    urls = data["orderedItems"]

    output_csv.parent.mkdir(parents=True, exist_ok=True)

    with open(output_csv, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        for url in urls:
            writer.writerow([url])

    print(f"✓ Wrote {len(urls)} URLs to {output_csv}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert Mastodon bookmarks.json to a one-column CSV of URLs"
    )
    parser.add_argument("input_json", help="Input bookmarks.json file")
    parser.add_argument(
        "output_csv",
        nargs="?",
        help="Output CSV file (default: output/<input_name>.csv)"
    )

    args = parser.parse_args()

    try:
        input_path = Path(args.input_json)

        if args.output_csv:
            output_path = Path(args.output_csv)
        else:
            output_path = Path("output") / (input_path.stem + ".csv")

        json_to_csv(input_path, output_path)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
