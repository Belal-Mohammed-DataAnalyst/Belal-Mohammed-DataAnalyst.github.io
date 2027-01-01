# US Flight Delay Analysis

**Tooling:** Power BI, Power Query M, DAX, SQL  
**Business question:** Which origin/destination routes and departure times have the highest average delays and share of flights delayed by more than 15 minutes?

## Data

This starter uses Vega's 2,000-row `flights-2k.json` sample. It contains flight time, delay in minutes, distance, origin, and destination; it does not contain carrier, cancellation, or cause-of-delay fields. Do not generalize this sample to all US flights.

- Source: [Vega datasets](https://github.com/vega/vega-datasets/blob/main/data/flights-2k.json)
- Dataset repository license: [MIT](https://github.com/vega/vega-datasets/blob/main/LICENSE)
- The Power Query source is in [`queries/Flights.m`](queries/Flights.m).

## Initial findings

On this sample, 78.65% of flights had a recorded delay of 15 minutes or less; the average recorded delay was 6.78 minutes. These are sample-only figures from January–March 2001, not representative estimates for current US air travel.

## Model and dashboard

Load `Flights` as the fact table. Create `DimDate`, `DimOrigin`, and `DimDestination` as distinct-value reference queries and relate each dimension one-to-many to `Flights`. Keep the two airport relationships separate; do not use one ambiguous airport relationship for both origin and destination.

Suggested report pages:

1. **Operations overview:** flight count, on-time rate, average delay, and delay distribution by date.
2. **Route performance:** origin/destination matrix, average delay, and delayed-flight rate.
3. **Departure time:** delay rate by hour and weekday.

Measures are in [`measures/Flights.dax`](measures/Flights.dax); SQL table/index setup is in [`sql/create_flights_table.sql`](sql/create_flights_table.sql), and an example route-ranking query is in [`sql/route_delay_analysis.sql`](sql/route_delay_analysis.sql).

## Build status

The source model, queries, and measures are prepared. Power BI Desktop is not installed in the current build environment, so there is no validated `.pbix` file or dashboard screenshot yet.

