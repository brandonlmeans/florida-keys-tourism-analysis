-- ============================================================
-- Florida Keys Tourism 2015–2026: Decline or Shift?
-- Author: Brandon Means
-- Platform: Google BigQuery (sandbox)
-- File 01: dataset and table setup
-- All data tables are created by the load scripts 03a-03e:
--   bed_tax_monthly, key_west_arrivals_monthly, economic_indicators_monthly,
--   hotel_performance_monthly, visitor_profile
-- ============================================================

CREATE SCHEMA IF NOT EXISTS `keys-tourism-portfolio.keys_tourism` OPTIONS (location = 'US');

-- Placeholder tables from the first draft, replaced by the tables above
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.airport_arrivals`;
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.international_visitors`;
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.cpi`;

-- Placeholder tables from the first draft, replaced by hotel_performance_monthly and visitor_profile
DROP TABLE IF EXISTS `keys-tourism-portfolio.keys_tourism.hotel_performance`;
