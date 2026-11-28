"""Parse the Monroe County TDC Four Penny (bed tax) report into a tidy monthly CSV.

Usage: python parse_bed_tax.py four_penny.txt bed_tax_monthly.csv
Input is the report run through `pdftotext -layout`.
"""
import csv
import re
import sys

MONTHS = ["OCTOBER", "NOVEMBER", "DECEMBER", "JANUARY", "FEBRUARY", "MARCH",
          "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER"]
MONTH_NUM = {"JANUARY": 1, "FEBRUARY": 2, "MARCH": 3, "APRIL": 4, "MAY": 5, "JUNE": 6,
             "JULY": 7, "AUGUST": 8, "SEPTEMBER": 9, "OCTOBER": 10, "NOVEMBER": 11, "DECEMBER": 12}
# Report tables appear in this order: District I-V, then the county-wide total.
BLOCKS = [("I", "Key West"), ("II", "Lower Keys"), ("III", "Marathon / Middle Keys"),
          ("IV", "Islamorada"), ("V", "Key Largo"), ("ALL", "Florida Keys total")]

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
rows, block, fiscal_years = [], -1, []

for line in lines:
    if re.match(r"^\s*5\s+FY 2016.*FY 2026", line):   # header row of each monthly table
        block += 1
        fiscal_years = [int(y) for y in re.findall(r"FY (\d{4})", line)]
        continue
    m = re.match(r"^(%s)\s+###(.*)$" % "|".join(MONTHS), line)
    if not m or block < 0:
        continue
    month = m.group(1)
    vals = [float(v.replace(",", "")) for v in re.findall(r"\$?\s*\(?(\d[\d,]*\.\d{2})(?![\d%])", m.group(2))]
    if len(vals) == len(fiscal_years) + 1:      # FY2026 reported, plus $ change column
        vals = vals[:len(fiscal_years)]
    elif len(vals) != len(fiscal_years) - 1:    # FY2026 not yet reported
        raise ValueError(f"Unexpected column count in: {line[:80]}")
    code, name = BLOCKS[block]
    for fy, v in zip(fiscal_years, vals):
        mn = MONTH_NUM[month]
        cal_year = fy - 1 if mn >= 10 else fy   # Keys fiscal year runs Oct-Sep
        rows.append([f"{cal_year}-{mn:02d}-01", code, name, fy, f"{v:.2f}"])

rows.sort(key=lambda r: (r[1], r[0]))
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["month_date", "district_code", "district_name", "fiscal_year", "bed_tax_usd"])
    w.writerows(rows)
print(f"{len(rows)} rows written, {block + 1} tables parsed")
