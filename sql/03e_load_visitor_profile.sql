-- Load visitor_profile (generated from clean/visitor_profile.csv by scripts/make_load_sql.py)
CREATE OR REPLACE TABLE `keys-tourism-portfolio.keys_tourism.visitor_profile` AS
SELECT
  CAST(p[OFFSET(0)] AS INT64)                AS year,
  p[OFFSET(1)]                               AS district,
  CAST(p[OFFSET(2)] AS NUMERIC)              AS pct_us,
  CAST(p[OFFSET(3)] AS NUMERIC)              AS pct_canada,
  CAST(p[OFFSET(4)] AS NUMERIC)              AS pct_other_intl,
  CAST(p[OFFSET(5)] AS NUMERIC)              AS avg_nights,
  CAST(p[OFFSET(6)] AS NUMERIC)              AS spend_per_person_usd,
  CAST(p[OFFSET(7)] AS NUMERIC)              AS lodging_spend_per_person_usd
FROM (
  SELECT SPLIT(row_text, ',') AS p
  FROM UNNEST(SPLIT('2024,Islamorada,81.9,3.1,15.0,1.6,1131,492;2024,Key Largo,81.9,3.1,15.0,2.2,1195,597;2024,Keys-Wide,81.9,3.1,15.0,5.6,1376,787;2024,Marathon,86.8,1.3,11.9,2.9,1543,937;2025,Islamorada,94.5,0.0,5.5,2.3,1120,560;2025,Key Largo,96.6,1.2,2.2,2.0,979,472;2025,Keys-Wide,81.5,3.4,15.1,4.2,1112,524;2025,Marathon,78.1,4.2,17.7,2.9,967,459', ';')) AS row_text
)
ORDER BY 1;
