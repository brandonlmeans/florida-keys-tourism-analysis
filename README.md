# Florida Keys Tourism, 2015–2026: Decline or Shift?

**Author:** Brandon Means · **Tools:** Python (pandas), SQL (Google BigQuery) · **Audience:** local Keys business owners

## Business question
News reports in 2025–26 describe a Florida tourism slowdown driven by inflation and fewer Canadian visitors.
Is tourism in the Florida Keys actually declining, or is it shifting (where visitors stay, how they arrive, how much they spend)?

## Data
| Table | Rows | Source | Coverage |
|---|---|---|---|
| `bed_tax_monthly` | 774 | Monroe County TDC Four Penny Revenue Report (June 2026) | Oct 2015 – Jun 2026, 5 districts + county total |
| `key_west_arrivals_monthly` | 523 | Greater Key West Chamber of Commerce, Statistics on Tourism (Dec 2025) | Jan 2015 – Oct/Nov 2025: air, cruise, ferry, port calls |
| `economic_indicators_monthly` | 142 | FRED: CPIAUCSL, EXCAUS, DTWEXBGS | Jan 2015 – Oct 2026 |
| `hotel_performance` | pending | TDC Monthly Summary Reports (STR) | – |
| `visitor_profile` | pending | TDC / Rockport Analytics Visitor Profile Study | – |

TDC districts: I = Key West, II = Lower Keys, III = Marathon / Middle Keys, IV = Islamorada, V = Key Largo.
The fiscal year runs Oct–Sep (FY2026 = Oct 2025 – Sep 2026).

## Data cleaning and validation
- PDF tables were converted to text and parsed with Python (`scripts/`). Nothing was typed by hand.
- Bed tax: the 5 districts add up to the report's county total in every month, and each fiscal-year total matches the report.
- District shares match the report's own market-share table, for example Key West at 55.89% in FY2016.
- Arrivals: every annual total matches the Chamber report. Monthly ferry counts are derived from the year-to-date table.
- After loading, row counts and column sums in BigQuery match the clean CSVs exactly.
- Known gaps: CPI for Oct 2025 was not published, and Key West airport data stops at Oct 2025.

## Early findings (from `sql/02_analysis_queries.sql`)
1. **Flat, not falling.** FY2026 bed tax through June is up 2.5% ($52.7M vs $51.4M). Adjusted for inflation it is about 0.5% lower, so spending is essentially flat.
2. **The real decline is the post-COVID boom unwinding.** In June-2026 dollars, bed tax peaked at $79.9M in FY2022 and fell to $64.0M in FY2025, about 20% lower. It is still about 22% above pre-COVID FY2019 ($52.3M).
3. **The Upper Keys are splitting.** So far in FY2026, Islamorada is up 8.8% while Key Largo is flat (+0.1%).
4. **Key West visitors are shifting from cruise ships to planes.** Cruise passengers made up 62% of Key West arrivals in 2019 and 44% in 2025 (Jan–Oct). Air arrivals in 2025 are about 50% above 2019.
5. **Overnight spending follows air travel, not cruises.** Key West monthly bed tax correlates 0.94 with air arrivals and only 0.11 with cruise passengers (2022 onward).
6. **The Canada and strong-dollar link is weak so far.** Jan–Mar bed tax fell 1.6% in 2025, when the Canadian dollar was at its weakest (1.435 CAD per USD). Across all years the relationship is weak, and the hotel and visitor-profile data are needed to test it properly.

## Project structure
```
raw/      source files (PDF, CSV, XLSX)
clean/    tidy CSVs loaded into BigQuery
sql/      01 setup · 02 analysis · 03a–c load scripts
scripts/  Python parsers that build clean/ from raw/
```

## Next steps
- Add the TDC Monthly Summary Reports (hotel occupancy, ADR, RevPAR by town) and the 2024/2025 visitor profile studies
- Build a Tableau dashboard for business owners
- Write recommendations (for example, the Upper Keys' timing and the value of air visitors vs cruise visitors)
