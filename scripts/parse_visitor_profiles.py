"""Parse 2024 vs 2025 comparison tables from the Rockport Analytics / TDC
Visitor Profile Study (VPS) top-line reports into one tidy CSV.

Pulled per district: visitor origin (US / Canada / other international),
average nights stayed, and per-person trip spending (total and lodging).

Usage: python parse_visitor_profiles.py RAW_DIR visitor_profile.csv
"""
import csv
import glob
import re
import sys

import pdfplumber

DISTRICTS = {"Keys-Wide": "Keys-Wide", "Key Largo": "Key Largo", "Islamorada": "Islamorada", "Marathon": "Marathon"}
PCT2 = r"([\d.]+)% ([\d.]+)%"
MONEY2 = r"\$([\d,]+) \$([\d,]+)"


def first(pattern, pages):
    for t in pages:
        for line in t.splitlines():
            m = re.match(pattern, line.strip())
            if m:
                return m.groups()
    raise ValueError(pattern)


rows = []
for path in sorted(glob.glob(f"{sys.argv[1]}/Monroe County TDC-Rockport*.pdf")):
    district = next(v for k, v in DISTRICTS.items() if k in path)
    with pdfplumber.open(path) as pdf:
        pages = [p.extract_text(x_tolerance=1.5, y_tolerance=3) or "" for p in pdf.pages]
    origin_pages = [t for t in pages if "What country do you currently live in" in t or "Where in the U.S." in t]
    nights_pages = [t for t in pages if "How many nights will you stay" in t]
    spend_pages = [t for t in pages if "Thinking only about the part of your trip" in t]
    us = first(r"^United States " + PCT2, origin_pages)
    ca = first(r"^Canada " + PCT2, origin_pages)
    other = first(r"^All Other " + PCT2, origin_pages)
    nights = first(r"^Average ([\d.]+) ([\d.]+)", nights_pages)      # first = whole-Keys / district total
    lodging = first(r"^(?:.*\s)?Lodging " + MONEY2, spend_pages)
    total = first(r"^Total " + MONEY2, spend_pages)
    for i, year in enumerate([2024, 2025]):
        rows.append([year, district, us[i], ca[i], other[i], nights[i],
                     total[i].replace(",", ""), lodging[i].replace(",", "")])

with open(sys.argv[2], "w", newline="") as out:
    w = csv.writer(out)
    w.writerow(["year", "district", "pct_us", "pct_canada", "pct_other_intl", "avg_nights",
                "spend_per_person_usd", "lodging_spend_per_person_usd"])
    w.writerows(sorted(rows))
print(len(rows), "rows")
