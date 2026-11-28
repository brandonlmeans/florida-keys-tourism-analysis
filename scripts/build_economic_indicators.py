"""Combine FRED series (CPI, CAD per USD, broad dollar index) into one monthly table, 2015 onward.

Usage: python build_economic_indicators.py RAW_DIR economic_indicators_monthly.csv
"""
import sys
import pandas as pd

raw = sys.argv[1]
cpi = pd.read_csv(f"{raw}/CPIAUCSL.csv", parse_dates=["observation_date"]).rename(columns={"CPIAUCSL": "cpi_all_items"})
cad = pd.read_csv(f"{raw}/fred_excause_raw.csv", parse_dates=["observation_date"]).rename(columns={"EXCAUS": "cad_per_usd"})
usd = pd.read_excel(f"{raw}/Broad_us_dollar_index.xlsx").rename(columns={"DTWEXBGS": "broad_dollar_index"})
usd["observation_date"] = pd.to_datetime(usd["observation_date"])

df = cpi.merge(cad, on="observation_date", how="outer").merge(usd, on="observation_date", how="outer")
df = df[df.observation_date >= "2015-01-01"].sort_values("observation_date")
df = df.dropna(subset=["cpi_all_items", "cad_per_usd", "broad_dollar_index"], how="all")
df.insert(0, "month_date", df.pop("observation_date").dt.strftime("%Y-%m-%d"))
df.to_csv(sys.argv[2], index=False)
print(len(df), "rows;", df.month_date.min(), "to", df.month_date.max())
print(df.tail(4).to_string(index=False))
