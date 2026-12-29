"""Download the official SciTLDR Abstract test split and verify its checksum."""
import argparse
import hashlib
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/allenai/scitldr/master/SciTLDR-Data/SciTLDR-A/test.jsonl"
EXPECTED_SHA256 = "fb42dd6cd4f4a1928ae8a01a189456fbfe994a07e938bd49f68653933f6503c9"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/scitldr_abstract_test.jsonl"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(URL, headers={"User-Agent": "NoteWise-Academic-Evaluation/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"SciTLDR checksum mismatch: expected {EXPECTED_SHA256}, got {digest}")
    args.output.write_bytes(payload)
    records = sum(1 for line in payload.splitlines() if line.strip())
    print(f"Downloaded {records} SciTLDR Abstract test records.")
    print(f"SHA-256: {digest}")
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()
