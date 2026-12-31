let
    Source = Json.Document(
        Web.Contents(
            "https://raw.githubusercontent.com/vega/vega-datasets/main/data/flights-2k.json"
        )
    ),
    Records = Table.FromRecords(Source),
    Typed = Table.TransformColumnTypes(
        Records,
        {
            {"date", type text},
            {"delay", Int64.Type},
            {"distance", Int64.Type},
            {"origin", type text},
            {"destination", type text}
        }
    ),
    AddFlightDateTime = Table.AddColumn(
        Typed,
        "flight_datetime",
        each DateTime.FromText(
            Text.Replace([date], "/", "-"),
            [Culture = "en-US"]
        ),
        type datetime
    ),
    AddFlightDate = Table.AddColumn(
        AddFlightDateTime,
        "flight_date",
        each Date.From([flight_datetime]),
        type date
    ),
    AddDepartureHour = Table.AddColumn(
        AddFlightDate,
        "departure_hour",
        each Time.Hour(DateTime.Time([flight_datetime])),
        Int64.Type
    ),
    AddOnTimeFlag = Table.AddColumn(
        AddDepartureHour,
        "on_time_15min",
        each [delay] <= 15,
        type logical
    ),
    NormalizeAirports = Table.TransformColumns(
        AddOnTimeFlag,
        {
            {"origin", Text.Upper, type text},
            {"destination", Text.Upper, type text}
        }
    )
in
    NormalizeAirports
