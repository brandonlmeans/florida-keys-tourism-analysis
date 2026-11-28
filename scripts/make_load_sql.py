"""Generate BigQuery load SQL from the clean CSVs.

The BigQuery sandbox does not allow INSERT, so each table is built with
CREATE OR REPLACE TABLE ... AS SELECT, parsing a compact packed string of rows.
(You can also load the CSVs directly: dataset > Create table > Upload.)

Usage: python make_load_sql.py CLEAN_DIR PROJECT_ID OUT_DIR
Writes one .sql file per table into OUT_DIR.
"""
import csv
import sys

clean, project, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
DS = f"{project}.keys_tourism"


def packed(table, cols):
    with open(f"{clean}/{table}.csv") as f:
        # bed tax: load the 5 districts; the county total is rebuilt as their sum below
        rows = [r for r in csv.DictReader(f) if r.get("district_code") != "ALL"]
    return ";".join(",".join(r[c] for c in cols) for r in rows)


DATE_COL = "  CAST(p[OFFSET(0)] AS DATE)                 AS month_date"
SPECS = {
    "bed_tax_monthly": (
        ["month_date", "district_code", "fiscal_year", "bed_tax_usd"],
        DATE_COL + """,
  p[OFFSET(1)]                               AS district_code,
  CASE p[OFFSET(1)]
    WHEN 'I'   THEN 'Key West'
    WHEN 'II'  THEN 'Lower Keys'
    WHEN 'III' THEN 'Marathon / Middle Keys'
    WHEN 'IV'  THEN 'Islamorada'
    WHEN 'V'   THEN 'Key Largo'
  END                                        AS district_name,
  CAST(p[OFFSET(2)] AS INT64)                AS fiscal_year,
  CAST(p[OFFSET(3)] AS NUMERIC)              AS bed_tax_usd"""),
    "key_west_arrivals_monthly": (
        ["month_date", "metric", "value"],
        DATE_COL + """,
  'Key West'                                 AS location,
  p[OFFSET(1)]                               AS metric,
  CAST(p[OFFSET(2)] AS INT64)                AS value"""),
    "economic_indicators_monthly": (
        ["month_date", "cpi_all_items", "cad_per_usd", "broad_dollar_index"],
        DATE_COL + """,
  SAFE_CAST(p[OFFSET(1)] AS NUMERIC)         AS cpi_all_items,
  SAFE_CAST(p[OFFSET(2)] AS NUMERIC)         AS cad_per_usd,
  SAFE_CAST(p[OFFSET(3)] AS NUMERIC)         AS broad_dollar_index"""),
}

# County-wide total = sum of the 5 districts (checked equal to the report's own total table)
BED_TAX_TOTAL = """
CREATE OR REPLACE TABLE `{ds}.bed_tax_monthly` AS
SELECT * FROM `{ds}.bed_tax_monthly`
UNION ALL
SELECT month_date, 'ALL', 'Florida Keys total', fiscal_year, SUM(bed_tax_usd)
FROM `{ds}.bed_tax_monthly`
GROUP BY month_date, fiscal_year;
"""

for n, (table, (cols, select)) in enumerate(SPECS.items(), 1):
    sql = (f"-- Load {table} (generated from clean/{table}.csv by scripts/make_load_sql.py)\n"
           f"CREATE OR REPLACE TABLE `{DS}.{table}` AS\n"
           f"SELECT\n{select}\n"
           f"FROM (\n  SELECT SPLIT(row_text, ',') AS p\n"
           f"  FROM UNNEST(SPLIT('{packed(table, cols)}', ';')) AS row_text\n)\n"
           f"ORDER BY 1;\n")
    if table == "bed_tax_monthly":
        sql += BED_TAX_TOTAL.format(ds=DS)
    path = f"{out_dir}/03{chr(96 + n)}_load_{table}.sql"
    open(path, "w").write(sql)
    print(path, len(sql), "chars")
