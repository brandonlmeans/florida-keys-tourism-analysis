"""Parse monthly arrivals tables from the Greater Key West Chamber of Commerce
"Statistics on Tourism" report (December 2025 edition) into one tidy CSV.

Usage: python parse_key_west_chamber.py report.txt key_west_arrivals_monthly.csv
Input is the report run through `pdftotext -layout`.

Tables used (title text -> metric):
  Cruise "Passenger Counts" monthly counts      -> cruise_passengers
  Cruise "Number of Port Calls"                 -> cruise_port_calls
  Airport "Number of Passenger Arrivals by Plane" -> air_passenger_arrivals
  Ferry "Year-to-Date Passenger Arrivals"       -> ferry_passenger_arrivals (monthly = YTD differences)
"""
import csv
import re
import sys

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
lines = open(sys.argv[1], encoding="utf-8").read().splitlines()


def read_table(title_regex, occurrence=0):
    """Return {(year, month): value} for the 12-month table that follows a title line."""
    hits = [i for i, l in enumerate(lines) if re.search(title_regex, l)]
    i = hits[occurrence]
    # header row with the years
    while not re.search(r"Month\s+2015", lines[i]):
        i += 1
    years = [int(y) for y in re.findall(r"\b(20\d{2})\b", lines[i])]
    out = {}
    for mi, mon in enumerate(MON, 1):
        while not re.match(r"^\s*%s\b" % mon, lines[i]):
            i += 1
        tokens = lines[i].split()[1:]
        for year, tok in zip(years, tokens):   # missing values are always the latest months
            out[(year, mi)] = 0 if tok == "-" else int(tok.replace(",", ""))
        i += 1
    return out


cruise_pax = read_table(r"Passenger Counts\s*$", 0)            # first table: monthly counts
port_calls = read_table(r"^\s*Number of Port Calls")
air_pax = read_table(r"Number of Passenger Arrivals by Plane")
ferry_ytd = read_table(r"Key West Ferry Data \| Passenger Counts", 2)   # YTD table

ferry = {}
for (y, m), v in ferry_ytd.items():
    ferry[(y, m)] = v if m == 1 else v - ferry_ytd[(y, m - 1)]

rows = []
for metric, data in [("cruise_passengers", cruise_pax), ("cruise_port_calls", port_calls),
                     ("air_passenger_arrivals", air_pax), ("ferry_passenger_arrivals", ferry)]:
    for (y, m), v in sorted(data.items()):
        rows.append([f"{y}-{m:02d}-01", "Key West", metric, v])

with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["month_date", "location", "metric", "value"])
    w.writerows(rows)
print(f"{len(rows)} rows written")
