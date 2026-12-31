CREATE TABLE dbo.FactSales (
    RowID int NOT NULL,
    OrderID varchar(20) NOT NULL,
    OrderDate date NOT NULL,
    ShipDate date NOT NULL,
    ShipMode varchar(30) NOT NULL,
    CustomerID varchar(20) NOT NULL,
    Segment varchar(30) NOT NULL,
    Country varchar(60) NOT NULL,
    City varchar(100) NOT NULL,
    State varchar(100) NOT NULL,
    PostalCode varchar(20) NULL,
    Region varchar(30) NOT NULL,
    ProductID varchar(30) NOT NULL,
    Category varchar(40) NOT NULL,
    SubCategory varchar(60) NOT NULL,
    Sales decimal(12, 2) NOT NULL,
    Quantity int NOT NULL,
    Discount decimal(5, 4) NOT NULL,
    Profit decimal(12, 4) NOT NULL
);

CREATE INDEX IX_FactSales_OrderDate_Category
    ON dbo.FactSales (OrderDate, Category)
    INCLUDE (Sales, Profit, Discount, Quantity, OrderID);
