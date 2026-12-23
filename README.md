# Supply Chain & Delivery Delay Optimization

## Business Context

This portfolio project analyzes last-mile delivery performance across five Indian metro hubs:
Bengaluru, Mumbai, Delhi, Hyderabad, and Chennai. The objective is to identify the operational
conditions that create late deliveries, quantify SLA exposure, and give operations leaders a
clear basis for carrier, hub, dispatch-hour, and weather interventions.

The project uses a reproducible synthetic dataset designed to resemble realistic metropolitan
delivery operations. It includes null values, negative and extreme times, inconsistent casing,
traffic, weather, carrier, and city effects.

## Deliverables

- Raw source data: `data/raw_deliveries.csv`
- Clean analytical dataset: `data/clean_deliveries.csv`
- Machine-readable analysis summary: `data/analysis_summary.json`
- Executive workbook: `outputs/Supply_Chain_Executive_Report.xlsx`
- PNG visualizations: `outputs/charts/`
- Reusable Python modules: `src/`

## Methodology

1. **Synthetic data generation**
   - A fixed seed (`42`) creates 25,000 deliveries.
   - Indian metro hubs, five carriers, four weather conditions, and 24 dispatch hours are sampled.
   - Weather, rush-hour, hub, carrier, and traffic effects are incorporated into actual delivery time.
   - Nulls, negative times, extreme outliers, and inconsistent text casing are intentionally injected.

2. **Cleaning and feature engineering**
   - Numeric fields are coerced and null medians are applied.
   - Text fields are trimmed and standardized.
   - Distance is capped at 2-95 km, promised time at 25-320 minutes, actual time at 25-420 minutes,
     and order value at INR 300-25,000.
   - `delay_mins = actual_mins - promised_mins`.
   - `is_late` is true when delay is positive.
   - Dispatch hours are grouped into Morning, Peak Afternoon, Evening Rush, and Night.
   - `sla_breach_cost` estimates 2% of order value per hour of positive delay, capped at 15% of order value.

3. **Root-cause and executive analysis**
   - Numeric correlations are calculated against delay minutes.
   - Hub, carrier, weather, and dispatch-hour performance are aggregated.
   - The Excel report provides KPI, hub, carrier, and bottleneck views with formatting and conditional colors.

## Data-Backed Key Insights

The end-to-end run produced the following exact results:

- **25,000** deliveries were analyzed; **23,573** were late.
- The late delivery rate was **94.292%**.
- The average delay was **36.756 minutes**.
- Estimated total SLA breach cost was **INR 486,047.30**.
- **Mumbai** had the highest hub late rate at **96.2596%**, followed by Delhi at **95.3683%**.
- Mumbai also recorded the highest SLA breach cost: **INR 117,169.89**.
- Hyderabad had the lowest hub late rate among the five cities at **91.5522%**.
- **DHL** had the best carrier on-time rate at **11.4303%**, while EcomExpress had the lowest at **2.1529%**.
- Dispatch hour **18:00** had a late rate of **99.7044%**, while 21:00 followed at **99.5160%**.
- Heavy Traffic was especially severe in Delhi: **99.6805%** late with an average delay of **58.72 minutes**.
- Heavy Traffic in Mumbai produced the highest weather/hub average delay: **60.83 minutes**.
- Dispatch hour has a positive correlation of **0.1011** with delay; actual time is the strongest
  expected operational relationship at **0.8102**.

## Chart Previews

### Late Delivery Rate by City and Weather

![Late Delivery Rate by City and Weather](outputs/charts/late_delivery_rate_city_weather.png)

### Average Delay by Dispatch Hour

![Average Delay by Dispatch Hour](outputs/charts/average_delay_dispatch_hour.png)

### Carrier On-Time Performance

![Carrier On-Time Performance](outputs/charts/carrier_on_time_performance.png)

## Operational Recommendations

1. **Protect evening capacity**
   - Allocate extra riders and dynamic carrier capacity before 17:00-21:00.
   - Pre-position inventory and active dispatch teams in Mumbai and Delhi.

2. **Use weather-triggered dispatch rules**
   - When Heavy Traffic or Fog is forecast, add route buffers, reduce promised-time risk, and
     switch to less congested pickup windows.

3. **Improve carrier assignment**
   - Prioritize DHL for high-priority and high-value orders until the scorecard gap is closed.
   - Use carrier-specific SLA targets and corrective action plans for EcomExpress and XpressBees.

4. **Apply hub-level intervention**
   - Mumbai should receive the highest immediate operational review because it combines the highest
     late rate with the largest SLA breach cost.
   - Review Delhi's heavy-traffic routing and Chennai's fog contingency plan.

5. **Create a dispatch-hour control tower**
   - Set 18:00 and 21:00 as priority monitoring windows.
   - Track lateness, rider utilization, wait time, and exception volume every hour.

6. **Control promised-time accuracy**
   - Tune ETA rules for distance, weather, hub, carrier, and dispatch-hour combinations.
   - Move poor-performing lane/time combinations to safer promises before accepting orders.

## How to Run

Create and activate the included virtual environment, install dependencies, and run the pipeline:

```powershell
cd C:\Users\Bibek\Desktop\supply-chain-delivery-optimization
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe src\generate_data.py
.venv\Scripts\python.exe src\analyze_delays.py
.venv\Scripts\python.exe src\export_excel_report.py
.venv\Scripts\python.exe src\generate_charts.py
```

## Live Preview

Open the dashboard from a local server:

```powershell
.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1
```

Then visit `http://127.0.0.1:8000`.
