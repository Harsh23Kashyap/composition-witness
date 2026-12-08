"""Freeze protocol and input bytes before any evaluation."""
import datetime
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
path = root / "inputs/seal.json"
if path.exists():
    raise SystemExit("Existing seal retained; refusing replacement")
files = ["PROTOCOL.md", "research/generate_inputs.py", "inputs/cohort.json"]
record = {"sealed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "files": {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}}
path.write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
