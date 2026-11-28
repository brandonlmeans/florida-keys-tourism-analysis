-- ============================================================
-- File 02: analysis queries
-- Dataset: keys-tourism-portfolio.keys_tourism
-- Business question: Is Florida Keys tourism declining, or shifting?
-- Fiscal year (FY) runs Oct–Sep, e.g. FY2026 = Oct 2025 – Sep 2026.
-- ============================================================


-- Q1. Bed tax, FY2026 year-to-date vs the same months of FY2025, by district
--     (bed tax data currently runs through June 2026, so compare Oct–Jun only)
WITH ytd AS (
  SELECT district_name, fiscal_year, SUM(bed_tax_usd) AS bed_tax
  FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly`
  WHERE fiscal_year IN (2025, 2026)
    AND EXTRACT(MONTH FROM month_date) NOT IN (7, 8, 9)
  GROUP BY district_name, fiscal_year
)
SELECT
  district_name,
  MAX(IF(fiscal_year = 2025, bed_tax, NULL)) AS fy2025_oct_jun,
  MAX(IF(fiscal_year = 2026, bed_tax, NULL)) AS fy2026_oct_jun,
  ROUND(SAFE_DIVIDE(MAX(IF(fiscal_year = 2026, bed_tax, NULL)),
                    MAX(IF(fiscal_year = 2025, bed_tax, NULL))) * 100 - 100, 1) AS pct_change
FROM ytd
GROUP BY district_name
ORDER BY pct_change DESC;


-- Q2. Month-by-month year-over-year change in bed tax, by district (window function LAG)
SELECT
  month_date,
  district_name,
  bed_tax_usd,
  LAG(bed_tax_usd, 12) OVER w AS same_month_last_year,
  ROUND(SAFE_DIVIDE(bed_tax_usd - LAG(bed_tax_usd, 12) OVER w,
                    LAG(bed_tax_usd, 12) OVER w) * 100, 1) AS yoy_pct
FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly`
WINDOW w AS (PARTITION BY district_code ORDER BY month_date)
ORDER BY district_name, month_date;


-- Q3. Is tourism spending really growing once inflation is removed?
--     Bed tax by fiscal year in constant June-2026 dollars, FY2016–FY2025 (complete years)
WITH base AS (
  SELECT cpi_all_items AS base_cpi
  FROM `keys-tourism-portfolio.keys_tourism.economic_indicators_monthly`
  WHERE month_date = '2026-06-01'
)
SELECT
  b.fiscal_year,
  ROUND(SUM(b.bed_tax_usd), 0)                                AS nominal_bed_tax,
  ROUND(SUM(b.bed_tax_usd * base.base_cpi / e.cpi_all_items), 0) AS real_bed_tax_jun2026_dollars
FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly` b
JOIN `keys-tourism-portfolio.keys_tourism.economic_indicators_monthly` e USING (month_date)
CROSS JOIN base
WHERE b.district_code = 'ALL' AND b.fiscal_year BETWEEN 2016 AND 2025
GROUP BY b.fiscal_year
ORDER BY b.fiscal_year;


-- Q4. How do visitors reach Key West? Cruise vs air vs ferry, by year
--     (2025 covers Jan–Oct for all three so the years are comparable)
SELECT
  EXTRACT(YEAR FROM month_date) AS year,
  SUM(IF(metric = 'cruise_passengers', value, 0))        AS cruise,
  SUM(IF(metric = 'air_passenger_arrivals', value, 0))   AS air,
  SUM(IF(metric = 'ferry_passenger_arrivals', value, 0)) AS ferry,
  ROUND(SAFE_DIVIDE(SUM(IF(metric = 'cruise_passengers', value, 0)),
        SUM(IF(metric != 'cruise_port_calls', value, 0))) * 100, 1) AS cruise_share_pct
FROM `keys-tourism-portfolio.keys_tourism.key_west_arrivals_monthly`
WHERE EXTRACT(MONTH FROM month_date) <= 10
GROUP BY year
ORDER BY year;


-- Q5. Do air arrivals track hotel bed tax in Key West? (monthly correlation, 2022 onward)
WITH air AS (
  SELECT month_date, value AS air_arrivals
  FROM `keys-tourism-portfolio.keys_tourism.key_west_arrivals_monthly`
  WHERE metric = 'air_passenger_arrivals'
),
cruise AS (
  SELECT month_date, value AS cruise_passengers
  FROM `keys-tourism-portfolio.keys_tourism.key_west_arrivals_monthly`
  WHERE metric = 'cruise_passengers'
)
SELECT
  ROUND(CORR(air.air_arrivals, b.bed_tax_usd), 2)          AS corr_air_vs_bed_tax,
  ROUND(CORR(cruise.cruise_passengers, b.bed_tax_usd), 2)  AS corr_cruise_vs_bed_tax,
  COUNT(*)                                                 AS months
FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly` b
JOIN air USING (month_date)
JOIN cruise USING (month_date)
WHERE b.district_code = 'I' AND b.month_date >= '2022-01-01';


-- Q6. Strong US dollar vs Canadian-season tourism (Jan–Mar)
--     Compare the CAD/USD rate with year-over-year bed tax change in peak snowbird months
WITH peak AS (
  SELECT
    EXTRACT(YEAR FROM b.month_date) AS year,
    SUM(b.bed_tax_usd)               AS jan_mar_bed_tax,
    AVG(e.cad_per_usd)               AS avg_cad_per_usd
  FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly` b
  JOIN `keys-tourism-portfolio.keys_tourism.economic_indicators_monthly` e USING (month_date)
  WHERE b.district_code = 'ALL' AND EXTRACT(MONTH FROM b.month_date) BETWEEN 1 AND 3
  GROUP BY year
)
SELECT
  year,
  ROUND(avg_cad_per_usd, 4) AS avg_cad_per_usd,
  ROUND(jan_mar_bed_tax, 0) AS jan_mar_bed_tax,
  ROUND(SAFE_DIVIDE(jan_mar_bed_tax - LAG(jan_mar_bed_tax) OVER (ORDER BY year),
                    LAG(jan_mar_bed_tax) OVER (ORDER BY year)) * 100, 1) AS yoy_pct
FROM peak
ORDER BY year;


-- Q7. Shift in where visitors stay: each district's share of county bed tax by fiscal year
SELECT
  fiscal_year,
  district_name,
  ROUND(SUM(bed_tax_usd) / SUM(SUM(bed_tax_usd)) OVER (PARTITION BY fiscal_year) * 100, 2) AS share_pct
FROM `keys-tourism-portfolio.keys_tourism.bed_tax_monthly`
WHERE district_code != 'ALL'
GROUP BY fiscal_year, district_name
ORDER BY fiscal_year, share_pct DESC;


-- Q8. Hotels, Jan–Sep 2026: average monthly year-over-year change by market (STR data)
SELECT
  market,
  ROUND(AVG(occupancy_pct), 1)      AS avg_occupancy_pct,
  ROUND(AVG(occupancy_yoy_pct), 1)  AS avg_occupancy_yoy_pct,
  ROUND(AVG(adr_usd), 0)            AS avg_daily_rate_usd,
  ROUND(AVG(adr_yoy_pct), 1)        AS avg_adr_yoy_pct,
  ROUND(AVG(revpar_yoy_pct), 1)     AS avg_revpar_yoy_pct,
  COUNTIF(occupancy_yoy_pct < 0)    AS months_occupancy_fell
FROM `keys-tourism-portfolio.keys_tourism.hotel_performance_monthly`
GROUP BY market
ORDER BY avg_revpar_yoy_pct DESC;


-- Q9. Key Largo vs Islamorada, month by month: occupancy change and room-rate change
SELECT
  month_date,
  MAX(IF(market = 'Key Largo', occupancy_yoy_pct, NULL))  AS key_largo_occ_yoy,
  MAX(IF(market = 'Islamorada', occupancy_yoy_pct, NULL)) AS islamorada_occ_yoy,
  MAX(IF(market = 'Key Largo', adr_yoy_pct, NULL))        AS key_largo_adr_yoy,
  MAX(IF(market = 'Islamorada', adr_yoy_pct, NULL))       AS islamorada_adr_yoy
FROM `keys-tourism-portfolio.keys_tourism.hotel_performance_monthly`
GROUP BY month_date
ORDER BY month_date;


-- Q10. Visitor profile 2024 vs 2025: length of stay and per-person spending by district
--      Note: the Islamorada and Key Largo reports reuse the Keys-wide 2024 origin mix
--      (81.9% US) as their 2024 baseline, so origin changes for those districts are not compared.
SELECT
  district,
  MAX(IF(year = 2024, avg_nights, NULL))           AS nights_2024,
  MAX(IF(year = 2025, avg_nights, NULL))           AS nights_2025,
  MAX(IF(year = 2024, spend_per_person_usd, NULL)) AS spend_2024,
  MAX(IF(year = 2025, spend_per_person_usd, NULL)) AS spend_2025,
  ROUND(SAFE_DIVIDE(MAX(IF(year = 2025, spend_per_person_usd, NULL)),
                    MAX(IF(year = 2024, spend_per_person_usd, NULL))) * 100 - 100, 1) AS spend_pct_change
FROM `keys-tourism-portfolio.keys_tourism.visitor_profile`
GROUP BY district
ORDER BY spend_pct_change;
