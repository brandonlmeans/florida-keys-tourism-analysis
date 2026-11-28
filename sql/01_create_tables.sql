-- ============================================================
-- Florida Keys Tourism 2015–2026: Decline or Shift?
-- Author: Brandon Means
-- Platform: Google BigQuery (sandbox)
-- File 01: dataset and table setup
-- Tables loaded from CSV are created in 03_load_data.sql:
--   bed_tax_monthly, key_west_arrivals_monthly, economic_indicators_monthly
-- Tables below are waiting on source PDFs.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS `keys-tourism-portfolio.keys_tourism` OPTIONS (location = 'US');

-- Placeholder tables from the first draft, replaced by the tables above
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.airport_arrivals`;
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.international_visitors`;
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.cpi`;

-- Monthly hotel performance by Keys market (TDC Monthly Summary Reports) -- pending
CREATE TABLE IF NOT EXISTS `keys-tourism-portfolio.keys_tourism.hotel_performance` (
  month_date      DATE   NOT NULL,  -- first day of month
  market          STRING NOT NULL,  -- 'Key Largo', 'Islamorada', 'Marathon', 'Key West', 'Florida Keys'
  occupancy_pct   NUMERIC,
  adr_usd         NUMERIC,          -- average daily rate
  revpar_usd      NUMERIC           -- revenue per available room
);

-- Annual visitor profile by district (Rockport Analytics VPS) -- pending
CREATE TABLE IF NOT EXISTS `keys-tourism-portfolio.keys_tourism.visitor_profile` (
  year            INT64  NOT NULL,
  district        STRING NOT NULL,
  avg_nights      NUMERIC,
  pct_domestic    NUMERIC,
  pct_canadian    NUMERIC,
  pct_other_intl  NUMERIC,
  avg_age         NUMERIC
);
