# Florida Keys Tourism, 2015–2026: Decline or Shift?

**Author:** Brandon Means · **[Interactive Tableau dashboard](https://public.tableau.com/app/profile/brandon.means/viz/FloridaKeysTourism2015-2026DeclineorShift/FloridaKeysTourism2015-2026DeclineorShift)** · **Tools:** Python (pandas, pdfplumber), SQL (Google BigQuery), Tableau Public · **Audience:** local Keys business owners

## Business question
News reports in 2025–26 describe a Florida tourism slowdown driven by inflation and fewer Canadian visitors.
Is tourism in the Florida Keys actually declining, or is it shifting (where visitors stay, how they arrive, how much they spend)?

## Data
| Table | Rows | Source | Coverage |
|---|---|---|---|
| `bed_tax_monthly` | 774 | Monroe County TDC Four Penny Revenue Report (June 2026) | Oct 2015 – Jun 2026, 5 districts + county total |
| `key_west_arrivals_monthly` | 523 | Greater Key West Chamber of Commerce, Statistics on Tourism (Dec 2025) | Jan 2015 – Oct/Nov 2025: air, cruise, ferry, port calls |
| `economic_indicators_monthly` | 142 | FRED: CPIAUCSL, EXCAUS, DTWEXBGS | Jan 2015 – Oct 2026 |
| `hotel_performance_monthly` | 54 | TDC Monthly Summary Reports (STR hotel data) | Jan – Sep 2026, 6 markets, with year-over-year change |
| `visitor_profile` | 8 | TDC / Rockport Analytics Visitor Profile Study, 2025 top-line reports | 2024 vs 2025: Keys-wide, Key Largo, Islamorada, Marathon |

TDC districts: I = Key West, II = Lower Keys, III = Marathon / Middle Keys, IV = Islamorada, V = Key Largo.
The fiscal year runs Oct–Sep (FY2026 = Oct 2025 – Sep 2026).

## Data cleaning and validation
- PDF tables were converted to text and parsed with Python (`scripts/`). Nothing was typed by hand.
- Bed tax: the 5 districts add up to the report's county total in every month, and each fiscal-year total matches the report.
- District shares match the report's own market-share table, for example Key West at 55.89% in FY2016.
- Arrivals: every annual total matches the Chamber report. Monthly ferry counts are derived from the year-to-date table.
- After loading, row counts and column sums in BigQuery match the clean CSVs exactly.
- Hotel data: occupancy × room rate equals RevPAR to within $1 in all 54 rows, and the values match each report's written summary (for example, June: Florida Keys rate $290, +1.2%). Only each report's own month is used, because earlier months get revised.
- Visitor profiles: the Islamorada and Key Largo reports reuse the Keys-wide 2024 origin mix (81.9% US) as their 2024 baseline, so origin changes are not compared for those districts.
- Known gaps: CPI for Oct 2025 was not published, and Key West airport data stops at Oct 2025.

## Early findings (from `sql/02_analysis_queries.sql`)
1. **Flat, not falling.** FY2026 bed tax through June is up 2.5% ($52.7M vs $51.4M). Adjusted for inflation it is about 0.5% lower, so spending is essentially flat.
2. **The real decline is the post-COVID boom unwinding.** In June-2026 dollars, bed tax peaked at $79.9M in FY2022 and fell to $64.0M in FY2025, about 20% lower. It is still about 22% above pre-COVID FY2019 ($52.3M).
3. **The Upper Keys are splitting.** So far in FY2026, Islamorada is up 8.8% while Key Largo is flat (+0.1%).
4. **Key West visitors are shifting from cruise ships to planes.** Cruise passengers made up 62% of Key West arrivals in 2019 and 44% in 2025 (Jan–Oct). Air arrivals in 2025 are about 50% above 2019.
5. **Overnight spending follows air travel, not cruises.** Key West monthly bed tax correlates 0.94 with air arrivals and only 0.11 with cruise passengers (2022 onward).
6. **The Canada and strong-dollar link is weak.** Jan–Mar bed tax fell 1.6% in 2025, when the Canadian dollar was at its weakest (1.435 CAD per USD). Across all years the relationship is weak, and Canadians are only about 3% of Keys visitors.
7. **Hotels are earning more mainly by charging more.** From Jan to Sep 2026, Keys hotel revenue per available room (RevPAR) rose about 10% a month on average, driven more by room rates (+5.4%) than by occupancy (+4.3%).
8. **Key Largo is the weak spot.** Its hotel occupancy fell year over year in 5 of the 9 months, and RevPAR grew only 1.6%, compared with +21.4% in Islamorada and +11.5% in Marathon. This matches the flat bed tax.
9. **Visitors are spending less per trip.** Keys-wide per-person trip spending fell 19% from 2024 to 2025 ($1,376 to $1,112), and stays got shorter (5.6 to 4.2 nights). Spending fell 18% in Key Largo and 37% in Marathon, but held steady in Islamorada (-1%).

## Project structure
```
raw/      source files (PDF, CSV, XLSX)
clean/    tidy CSVs loaded into BigQuery
sql/      01 setup · 02 analysis (Q1–Q10) · 03a–e load scripts
scripts/  Python parsers that build clean/ from raw/
tableau/  long-format data file behind the Tableau dashboard
```

## Recommendations for Keys business owners
1. **Market to visitors who fly in, not cruise passengers.** Key West's overnight spending moves almost in step with air arrivals (correlation 0.94) and barely with cruise passengers (0.11). Air travel now brings in more visitors than cruise ships. Ad budgets, partnerships and package deals should target the fly-in, overnight guest.
2. **Key Largo: compete on value and length of stay, not price.** Key Largo hotels lost occupancy in 5 of 9 months in 2026 while still raising rates. Visitors there stay about 2 nights, and spending per person fell 18%. Midweek deals, 3-night packages and dive or fishing bundles fill rooms better than higher prices. Islamorada shows the opposite pattern, with rates and occupancy both up about 10%.
3. **Plan for shorter, cheaper trips.** Keys-wide, per-person trip spending fell 19% and stays shortened from 5.6 to 4.2 nights. Businesses should earn more per visit through bundles, add-ons and easy last-minute booking, rather than counting on longer stays.
4. **Treat growth as flat once inflation is removed.** Bed tax is up 2.5% in dollars this year but about flat after inflation, and FY2025 was about 20% below the FY2022 peak after inflation. Budget and hire as if demand is steady, not growing. Watch for price pushback: August 2026 saw both occupancy and rates fall.
5. **Don't build plans around Canadian visitors.** Canadians are about 3% of Keys visitors, and the strong-dollar link to Keys spending is weak. Domestic visitors (about 82% of Keys visitors) matter far more.

## Limitations
- FY2026 bed tax runs only through June, so year-to-date figures compare Oct–Jun of each year.
- Hotel data covers Jan–Sep 2026. Changes versus 2025 are the reports' own year-over-year figures, and averages are simple averages of the monthly changes.
- Visitor profiles are survey-based (Rockport Analytics). The Islamorada and Key Largo reports reuse the Keys-wide 2024 origin mix.
- Correlations show what moves together, not what causes what.

## Next steps
- Project 2 (Python): restaurant sales and staffing analysis
- Project 3 (R): hotel booking cancellations
