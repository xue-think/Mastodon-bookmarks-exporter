#!/usr/bin/env python3

import csv
import json
import time
import argparse
import requests
from urllib.parse import urlparse
from pathlib import Path

def load_done_urls(path: Path):
    done = set()
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                obj = json.loads(line)
                if "url" in obj:
                    done.add(obj["url"])
    except FileNotFoundError:
        pass
    return done

def fetch_status(status_url):
    parsed = urlparse(status_url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    status_id = status_url.rstrip("/").split("/")[-1]
    api_url = f"{base}/api/v1/statuses/{status_id}"
    r = requests.get(api_url, timeout=15)
    r.raise_for_status()
    return r.json()

def main(input_csv: Path, output_jsonl: Path, sleep_sec: float):
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)

    done_urls = load_done_urls(output_jsonl)
    print(f"Resuming: {len(done_urls)} URLs already processed")

    with open(input_csv, "r", encoding="utf-8") as csvfile, \
         open(output_jsonl, "a", encoding="utf-8") as jsonlfile:

        reader = csv.reader(csvfile)
        for i, row in enumerate(reader, 1):
            if not row:
                continue

            bookmark_url = row[0].strip()
            if bookmark_url in done_urls:
                continue

            try:
                status = fetch_status(bookmark_url)

                entry = {
                    "url": status.get("url"),
                    "created_at": status.get("created_at"),
                    "content_html": status.get("content"),
                    "account": {
                        "username": status.get("account", {}).get("username"),
                        "display_name": status.get("account", {}).get("display_name"),
                    }
                }

                jsonlfile.write(json.dumps(entry, ensure_ascii=False) + "\n")
                jsonlfile.flush()

                if i % 20 == 0:
                    print(f"Processed {i}")

                time.sleep(sleep_sec)

            except Exception as e:
                jsonlfile.write(json.dumps({
                    "url": bookmark_url,
                    "error": str(e)
                }, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Fetch Mastodon statuses from a CSV of URLs and store them as JSONL"
    )
    parser.add_argument("input_csv", help="Input CSV file (one URL per row)")
    parser.add_argument(
        "output_jsonl",
        nargs="?",
        help="Output JSONL file (default: output/<input_name>.jsonl)"
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.25,
        help="Seconds to sleep between requests (default: 0.25)"
    )
    args = parser.parse_args()

    input_path = Path(args.input_csv)

    if args.output_jsonl:
        output_path = Path(args.output_jsonl)
    else:
        output_path = Path("output") / (input_path.stem + ".jsonl")

    main(input_path, output_path, args.sleep)

