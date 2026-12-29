"""Download and validate the official SciTLDR Abstract test split."""
import argparse
import json
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/allenai/scitldr/master/SciTLDR-Data/SciTLDR-A/test.jsonl"
EXPECTED_RECORDS = 618


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/scitldr_abstract_test.jsonl"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(URL, headers={"User-Agent": "NoteWise-Academic-Evaluation/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read()
    lines = [line for line in payload.decode("utf-8").splitlines() if line.strip()]
    if len(lines) != EXPECTED_RECORDS:
        raise SystemExit(f"Unexpected SciTLDR test record count: expected {EXPECTED_RECORDS}, got {len(lines)}")
    for number, line in enumerate(lines, start=1):
        record = json.loads(line)
        if not isinstance(record.get("source"), list) or not record.get("source"):
            raise SystemExit(f"Record {number} has no source sentence list.")
        if not isinstance(record.get("target"), list) or not record.get("target"):
            raise SystemExit(f"Record {number} has no human reference target list.")
    args.output.write_bytes(payload)
    print(f"Downloaded and validated {len(lines)} SciTLDR Abstract test records.")
    print(f"Source: {URL}")
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()
