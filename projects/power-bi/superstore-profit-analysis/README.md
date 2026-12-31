# Superstore Profit Analysis

**Tooling:** Power BI, Power Query M, DAX, SQL  
**Business question:** Which products, customer segments, and regions generate profit, and where do discounts coincide with losses?

## Data

Use the classic Tableau Sample - Superstore CSV. The project does not redistribute the source file. Download the sample data and set a Power Query text parameter named `SuperstoreFilePath` to its local path.

- Dataset description: [Tableau Sample - Superstore](https://www.tableau.com/learn/sample-data)
- CSV copy used for the initial analysis: [Sample - Superstore.csv](https://github.com/edusatyaki/Dataset/blob/main/Sample%20-%20Superstore.csv). This is a third-party mirror; verify its terms before reuse.
- Power Query preparation: [`queries/Superstore.m`](queries/Superstore.m)

## Initial findings

The analyzed sample contains 9,994 sales lines from 2014–2017, with $2.30M in sales and $286.4K in profit (12.47% overall margin). Tables had the largest sub-category loss ($17,725) and an average discount of 26%. These are descriptive results from the sample, not recommendations to change discounts without further margin and demand analysis.

## Model and dashboard

Start with the cleaned `FactSales` query. Create `DimDate`, `DimCustomer`, `DimProduct`, `DimGeography`, and `DimShipMode` as distinct-value reference queries. Relate each dimension one-to-many to the fact table; use a single-direction filter from dimensions to fact.

Suggested report pages:

1. **Profitability overview:** sales, profit, margin, orders, and loss-making sales.
2. **Product and discount analysis:** profit and margin by category/sub-category with discount bands.
3. **Customer and geography:** contribution by segment, region, and state.

Measures are in [`measures/Superstore.dax`](measures/Superstore.dax); SQL table/index setup is in [`sql/create_fact_sales_table.sql`](sql/create_fact_sales_table.sql), and an example month-over-month query is in [`sql/monthly_profit.sql`](sql/monthly_profit.sql).

## Build status

The source model, queries, and measures are prepared. Power BI Desktop is not installed in the current build environment, so there is no validated `.pbix` file or dashboard screenshot yet.

