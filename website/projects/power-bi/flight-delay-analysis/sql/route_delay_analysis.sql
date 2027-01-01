-- Run after loading the sample into dbo.Flights.
-- A delay greater than 15 minutes is the project-defined late threshold.
WITH RouteMetrics AS (
    SELECT
        origin,
        destination,
        COUNT_BIG(*) AS flight_count,
        AVG(CAST(delay AS decimal(10, 2))) AS average_delay_minutes,
        SUM(CASE WHEN delay > 15 THEN 1 ELSE 0 END) AS late_flight_count,
        SUM(CASE WHEN delay > 15 THEN 1.0 ELSE 0.0 END)
            / NULLIF(COUNT_BIG(*), 0) AS late_flight_rate
    FROM dbo.Flights
    GROUP BY origin, destination
),
RankedRoutes AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY late_flight_rate DESC, flight_count DESC
        ) AS route_rank
    FROM RouteMetrics
    WHERE flight_count >= 5
)
SELECT
    origin,
    destination,
    flight_count,
    average_delay_minutes,
    late_flight_count,
    late_flight_rate,
    route_rank
FROM RankedRoutes
ORDER BY route_rank;
