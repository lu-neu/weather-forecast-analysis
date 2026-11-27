
import argparse
import csv
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "--city",
    choices=["mannheim", "berlin"],
    default="mannheim",
)
args = parser.parse_args()

city = args.city
data_dir = Path("data/processed")

files = sorted(data_dir.glob(
    f"historical_{city}_gfs_era5_????-??.csv"
))

output = data_dir / (
    f"{city}_gfs_era5_2024-04_2026-10.csv"
)

if len(files) != 31:
    raise ValueError(f"Expected 31 files, found {len(files)}")

records = []

for filename in files:
    with filename.open(newline="", encoding="utf-8") as f:
        records.extend(csv.DictReader(f))

if len(records) != 67971:
    raise ValueError(f"Unexpected record count: {len(records)}")

# Mode "x" prevents overwriting existing files
with output.open("x", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print(f"City: {city}")
print(f"Combined {len(files)} files")
print(f"Saved {len(records)} records")
print(f"Output: {output}")
