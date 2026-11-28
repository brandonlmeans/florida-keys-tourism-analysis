"""Parse the "Monthly Performance by Market" hotel table (STR data) from each
Monroe County TDC Monthly Summary Report into one tidy CSV.

Each report's table shows the last three months; only the report's own (latest)
month is kept, because earlier months are often revised in later reports.

Usage: python parse_hotel_reports.py RAW_DIR hotel_performance_monthly.csv
"""
import csv
import glob
import re
import sys

import pdfplumber

MARKETS = {"Florida Keys": "Florida Keys", "Islamorada+": "Islamorada", "Key Largo, FL+": "Key Largo",
           "Key West, FL": "Key West", "Marathon+": "Marathon", "Upper Florida Keys": "Upper Florida Keys"}
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], 1)}
ROW = re.compile(r"^(" + "|".join(re.escape(k) for k in MARKETS) + r") ([\d.]+)% ([+-][\d.]+)% "
                 r"\$([\d,]+) ([+-][\d.]+)% \$([\d,]+) ([+-][\d.]+)%$")

rows = []
for path in sorted(glob.glob(f"{sys.argv[1]}/Monthly Summary Report*.pdf")):
    with pdfplumber.open(path) as pdf:
        cover = pdf.pages[0].extract_text() or ""
        m = re.search(r"(%s)\s*(20\d\d)" % "|".join(MONTHS), cover.replace("\n", " "))
        month, year = MONTHS[m.group(1)], int(m.group(2))
        for page in pdf.pages[:6]:
            text = page.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
            if "Monthly Performance by Market" not in text:
                continue
            found = [ROW.match(l) for l in text.splitlines()]
            found = [f for f in found if f]
            assert len(found) == 6, f"{path}: expected 6 market rows, got {len(found)}"
            for f in found:
                num = lambda x: str(float(x.replace(",", "")))   # "+4.0" -> "4.0", "$1,104" -> "1104.0"
                rows.append([f"{year}-{month:02d}-01", MARKETS[f.group(1)]] + [num(f.group(i)) for i in range(2, 8)] + [
                             path.split("/")[-1]])
            break

rows.sort()
with open(sys.argv[2], "w", newline="") as out:
    w = csv.writer(out)
    w.writerow(["month_date", "market", "occupancy_pct", "occupancy_yoy_pct", "adr_usd", "adr_yoy_pct",
                "revpar_usd", "revpar_yoy_pct", "source_report"])
    w.writerows(rows)
print(len(rows), "rows from", len({r[0] for r in rows}), "months")
