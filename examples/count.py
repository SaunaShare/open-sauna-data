"""Count listings per country. Run with python3 examples/count.py."""

import csv
from collections import Counter
from pathlib import Path


path = Path(__file__).resolve().parents[1] / "data" / "saunas.csv"
with path.open(encoding="utf-8-sig", newline="") as source:
    counts = Counter(row["country_code"] for row in csv.DictReader(source))

print("Country  Listings")
for country, total in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])):
    print(f"{country:7}  {total:8}")
