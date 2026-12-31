CREATE TABLE dbo.Flights (
    flight_datetime datetime2(0) NOT NULL,
    delay int NOT NULL,
    distance int NOT NULL,
    origin char(3) NOT NULL,
    destination char(3) NOT NULL
);

CREATE INDEX IX_Flights_Route_Date
    ON dbo.Flights (origin, destination, flight_datetime)
    INCLUDE (delay, distance);
