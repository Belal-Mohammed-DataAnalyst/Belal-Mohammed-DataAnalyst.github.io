-- Run after loading the sample into dbo.FactSales.
WITH MonthlyProfit AS (
    SELECT
        DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS month_start,
        SUM(Sales) AS sales,
        SUM(Profit) AS profit,
        COUNT(DISTINCT OrderID) AS order_count
    FROM dbo.FactSales
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
),
ProfitTrend AS (
    SELECT
        month_start,
        sales,
        profit,
        order_count,
        LAG(profit) OVER (ORDER BY month_start) AS prior_month_profit,
        SUM(profit) OVER (
            ORDER BY month_start
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS rolling_three_month_profit
    FROM MonthlyProfit
)
SELECT
    month_start,
    sales,
    profit,
    order_count,
    prior_month_profit,
    profit - prior_month_profit AS profit_change,
    rolling_three_month_profit
FROM ProfitTrend
ORDER BY month_start;
