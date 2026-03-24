import os
from sqlalchemy import create_engine, text

DB_PATH = "northwind.db"


def get_database():
    """Return a SQLAlchemy engine connected to the Northwind SQLite DB."""
    engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
    return engine


def init_db():
    """
    If northwind.db doesn't exist, seed it with sample Northwind data
    so the app works out of the box without any manual setup.
    """
    if os.path.exists(DB_PATH):
        return

    engine = create_engine(f"sqlite:///{DB_PATH}")

    with engine.connect() as conn:
        # ── CREATE TABLES ──
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Categories (
            CategoryID INTEGER PRIMARY KEY,
            CategoryName TEXT NOT NULL,
            Description TEXT
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Suppliers (
            SupplierID INTEGER PRIMARY KEY,
            CompanyName TEXT NOT NULL,
            ContactName TEXT,
            Country TEXT,
            Phone TEXT
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Customers (
            CustomerID TEXT PRIMARY KEY,
            CompanyName TEXT NOT NULL,
            ContactName TEXT,
            ContactTitle TEXT,
            Country TEXT,
            City TEXT,
            Phone TEXT
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Employees (
            EmployeeID INTEGER PRIMARY KEY,
            FirstName TEXT NOT NULL,
            LastName TEXT NOT NULL,
            Title TEXT,
            HireDate TEXT,
            Country TEXT,
            ReportsTo INTEGER
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Products (
            ProductID INTEGER PRIMARY KEY,
            ProductName TEXT NOT NULL,
            SupplierID INTEGER,
            CategoryID INTEGER,
            UnitPrice REAL DEFAULT 0,
            UnitsInStock INTEGER DEFAULT 0,
            UnitsOnOrder INTEGER DEFAULT 0,
            ReorderLevel INTEGER DEFAULT 0,
            Discontinued INTEGER DEFAULT 0,
            FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID),
            FOREIGN KEY (CategoryID) REFERENCES Categories(CategoryID)
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS Orders (
            OrderID INTEGER PRIMARY KEY,
            CustomerID TEXT,
            EmployeeID INTEGER,
            OrderDate TEXT,
            RequiredDate TEXT,
            ShippedDate TEXT,
            Freight REAL DEFAULT 0,
            ShipName TEXT,
            ShipCountry TEXT,
            FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID),
            FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
        )"""))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS OrderDetails (
            OrderID INTEGER,
            ProductID INTEGER,
            UnitPrice REAL DEFAULT 0,
            Quantity INTEGER DEFAULT 1,
            Discount REAL DEFAULT 0,
            PRIMARY KEY (OrderID, ProductID),
            FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
            FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
        )"""))

        # ── SEED DATA ──

        # Categories
        conn.execute(text("""INSERT INTO Categories VALUES
            (1,'Beverages','Soft drinks, coffees, teas, beers, and ales'),
            (2,'Condiments','Sweet and savory sauces, relishes, spreads, and seasonings'),
            (3,'Confections','Desserts, candies, and sweet breads'),
            (4,'Dairy Products','Cheeses'),
            (5,'Grains/Cereals','Breads, crackers, pasta, and cereal'),
            (6,'Meat/Poultry','Prepared meats'),
            (7,'Produce','Dried fruit and bean curd'),
            (8,'Seafood','Seaweed and fish')
        """))

        # Suppliers
        conn.execute(text("""INSERT INTO Suppliers VALUES
            (1,'Exotic Liquids','Charlotte Cooper','UK','(171) 555-2222'),
            (2,'New Orleans Cajun Delights','Shelley Burke','USA','(100) 555-4822'),
            (3,'Grandma Kellys Homestead','Regina Murphy','USA','(313) 555-5735'),
            (4,'Tokyo Traders','Yoshi Nagase','Japan','(03) 3555-5011'),
            (5,'Cooperativa de Quesos Las Cabras','Antonio del Valle Saavedra','Spain','(98) 598 76 54')
        """))

        # Customers
        conn.execute(text("""INSERT INTO Customers VALUES
            ('ALFKI','Alfreds Futterkiste','Maria Anders','Sales Representative','Germany','Berlin','030-0074321'),
            ('ANATR','Ana Trujillo Emparedados','Ana Trujillo','Owner','Mexico','Mexico D.F.','(5) 555-4729'),
            ('ANTON','Antonio Moreno Taquería','Antonio Moreno','Owner','Mexico','Mexico D.F.','(5) 555-3932'),
            ('AROUT','Around the Horn','Thomas Hardy','Sales Representative','UK','London','(171) 555-7788'),
            ('BERGS','Berglunds snabbköp','Christina Berglund','Order Administrator','Sweden','Luleå','0921-12 34 65'),
            ('BLAUS','Blauer See Delikatessen','Hanna Moos','Sales Representative','Germany','Mannheim','0621-08460'),
            ('BONAP','Bon app''','Laurence Lebihan','Owner','France','Marseille','91.24.45.40'),
            ('BOTTM','Bottom-Dollar Markets','Elizabeth Lincoln','Accounting Manager','Canada','Tsawwassen','(604) 555-4729'),
            ('BSBEV','B''s Beverages','Victoria Ashworth','Sales Representative','UK','London','(171) 555-1212'),
            ('CACTU','Cactus Comidas para llevar','Patricio Simpson','Sales Agent','Argentina','Buenos Aires','(1) 135-5555'),
            ('CENTC','Centro comercial Moctezuma','Francisco Chang','Marketing Manager','Mexico','Mexico D.F.','(5) 555-3392'),
            ('CHOPS','Chop-suey Chinese','Yang Wang','Owner','Switzerland','Bern','0452-076545'),
            ('COMMI','Comércio Mineiro','Pedro Afonso','Sales Associate','Brazil','Sao Paulo','(11) 555-7647'),
            ('CONSH','Consolidated Holdings','Elizabeth Brown','Sales Representative','UK','London','(171) 555-2282'),
            ('DRACD','Drachenblut Delikatessen','Sven Ottlieb','Order Administrator','Germany','Aachen','0241-039123'),
            ('DUMON','Du monde entier','Janine Labrune','Owner','France','Nantes','40.67.88.88'),
            ('EASTC','Eastern Connection','Ann Devon','Sales Agent','UK','London','(171) 555-0297'),
            ('ERNSH','Ernst Handel','Roland Mendel','Sales Manager','Austria','Graz','7675-3425'),
            ('FAMIA','Familia Arquibaldo','Aria Cruz','Marketing Assistant','Brazil','Sao Paulo','(11) 555-9857'),
            ('FOLKO','Folk och fä HB','Maria Larsson','Owner','Sweden','Bräcke','0695-34 67 21')
        """))

        # Employees
        conn.execute(text("""INSERT INTO Employees VALUES
            (1,'Nancy','Davolio','Sales Representative','1992-05-01','USA',2),
            (2,'Andrew','Fuller','Vice President Sales','1992-08-14','USA',NULL),
            (3,'Janet','Leverling','Sales Representative','1992-04-01','USA',2),
            (4,'Margaret','Peacock','Sales Representative','1993-05-03','USA',2),
            (5,'Steven','Buchanan','Sales Manager','1993-10-17','UK',2),
            (6,'Michael','Suyama','Sales Representative','1993-10-17','UK',5),
            (7,'Robert','King','Sales Representative','1994-01-02','UK',5),
            (8,'Laura','Callahan','Inside Sales Coordinator','1994-03-05','USA',2),
            (9,'Anne','Dodsworth','Sales Representative','1994-11-15','UK',5)
        """))

        # Products
        conn.execute(text("""INSERT INTO Products VALUES
            (1,'Chai',1,1,18.00,39,0,10,0),
            (2,'Chang',1,1,19.00,17,40,25,0),
            (3,'Aniseed Syrup',1,2,10.00,13,70,25,0),
            (4,'Chef Anton''s Cajun Seasoning',2,2,22.00,53,0,0,0),
            (5,'Chef Anton''s Gumbo Mix',2,2,21.35,0,0,0,1),
            (6,'Grandma''s Boysenberry Spread',3,2,25.00,120,0,25,0),
            (7,'Uncle Bob''s Organic Dried Pears',3,7,30.00,15,0,10,0),
            (8,'Northwoods Cranberry Sauce',3,2,40.00,6,0,0,0),
            (9,'Mishi Kobe Niku',4,6,97.00,29,0,0,1),
            (10,'Ikura',4,8,31.00,31,0,0,0),
            (11,'Queso Cabrales',5,4,21.00,22,30,30,0),
            (12,'Queso Manchego La Pastora',5,4,38.00,86,0,0,0),
            (13,'Konbu',4,8,6.00,24,0,5,0),
            (14,'Tofu',4,7,23.25,35,0,0,0),
            (15,'Genen Shouyu',4,2,15.50,39,0,5,0),
            (16,'Pavlova',3,3,17.45,29,0,10,0),
            (17,'Alice Mutton',3,6,39.00,0,0,0,1),
            (18,'Carnarvon Tigers',3,8,62.50,42,0,0,0),
            (19,'Teatime Chocolate Biscuits',3,3,9.20,25,0,5,0),
            (20,'Sir Rodney''s Marmalade',3,3,81.00,40,0,0,0)
        """))

        # Orders (1996-1998)
        conn.execute(text("""INSERT INTO Orders VALUES
            (10248,'VINET',5,'1996-07-04','1996-08-01','1996-07-16',32.38,'Vins et alcools Chevalier','France'),
            (10249,'TOMSP',6,'1996-07-05','1996-08-16','1996-07-10',11.61,'Toms Spezialitäten','Germany'),
            (10250,'HANAR',4,'1996-07-08','1996-08-05','1996-07-12',65.83,'Hanari Carnes','Brazil'),
            (10251,'VICTE',3,'1996-07-08','1996-08-05','1996-07-15',41.34,'Victuailles en stock','France'),
            (10252,'SUPRD',4,'1996-07-09','1996-08-06','1996-07-11',51.30,'Suprêmes délices','Belgium'),
            (10253,'HANAR',3,'1996-07-10','1996-07-24','1996-07-16',58.17,'Hanari Carnes','Brazil'),
            (10254,'CHOPS',5,'1996-07-11','1996-08-08','1996-07-23',22.98,'Chop-suey Chinese','Switzerland'),
            (10255,'RICSU',9,'1996-07-12','1996-08-09','1996-07-15',148.33,'Richter Supermarkt','Switzerland'),
            (10256,'WELLI',3,'1996-07-15','1996-08-12','1996-07-17',13.97,'Wellington Importadora','Brazil'),
            (10257,'HILAA',4,'1996-07-16','1996-08-13','1996-07-22',81.91,'HILARION-Abastos','Venezuela'),
            (10258,'ERNSH',1,'1996-07-17','1996-08-14','1996-07-23',140.51,'Ernst Handel','Austria'),
            (10259,'CENTC',4,'1996-07-18','1996-08-15','1996-07-25',3.25,'Centro comercial Moctezuma','Mexico'),
            (10260,'OTTIK',4,'1996-07-19','1996-08-16','1996-07-29',55.09,'Ottilies Käseladen','Germany'),
            (10261,'QUEDE',4,'1996-07-19','1996-08-16','1996-07-30',3.05,'Que Delícia','Brazil'),
            (10262,'RATTC',8,'1996-07-22','1996-08-19','1996-07-25',48.29,'Rattlesnake Canyon Grocery','USA'),
            (10263,'ERNSH',9,'1996-07-23','1996-08-20','1996-07-31',146.06,'Ernst Handel','Austria'),
            (10264,'FOLKO',6,'1996-07-24','1996-08-21','1996-08-23',3.67,'Folk och fä HB','Sweden'),
            (10265,'BLONP',2,'1996-07-25','1996-08-22','1996-08-12',55.28,'Blondel père et fils','France'),
            (10266,'WARTH',3,'1996-07-26','1996-09-06','1996-07-31',25.73,'Wartian Herkku','Finland'),
            (10267,'FRANK',4,'1996-07-29','1996-08-26','1996-08-06',208.58,'Frankenversand','Germany'),
            (10268,'GROSR',8,'1996-07-30','1996-08-27','1996-08-02',66.29,'GROSELLA-Restaurante','Venezuela'),
            (10269,'WHITC',5,'1996-07-31','1996-08-14','1996-08-09',4.56,'White Clover Markets','USA'),
            (10270,'WARTH',1,'1996-08-01','1996-08-29','1996-08-02',136.54,'Wartian Herkku','Finland'),
            (10271,'SPLIR',6,'1996-08-01','1996-08-29','1996-08-30',4.54,'Split Rail Beer & Ale','USA'),
            (10272,'RATTC',6,'1996-08-02','1996-08-30','1996-08-06',98.03,'Rattlesnake Canyon Grocery','USA'),
            (10273,'QUICK',3,'1996-08-05','1996-09-02','1996-08-12',76.07,'QUICK-Stop','Germany'),
            (10274,'VINET',6,'1996-08-06','1996-09-03','1996-08-16',6.01,'Vins et alcools Chevalier','France'),
            (10275,'MAGAA',1,'1996-08-07','1996-09-04','1996-08-09',26.93,'Magazzini Alimentari Riuniti','Italy'),
            (10276,'TORTU',8,'1996-08-08','1996-08-22','1996-08-14',13.84,'Tortuga Restaurante','Mexico'),
            (10277,'MORGK',2,'1996-08-09','1996-09-06','1996-08-13',125.77,'Morgenstern Gesundkost','Germany'),
            (10301,'WANDK',8,'1996-09-09','1996-10-07','1996-09-17',45.08,'Die Wandernde Kuh','Germany'),
            (10302,'SUPRD',4,'1996-09-10','1996-10-08','1996-10-09',6.27,'Suprêmes délices','Belgium'),
            (10303,'GODOS',7,'1996-09-11','1996-10-09','1996-09-18',107.83,'Godos Cocina Típica','Spain'),
            (10304,'TORTU',1,'1996-09-12','1996-10-10','1996-09-17',63.79,'Tortuga Restaurante','Mexico'),
            (10305,'OLDWO',8,'1996-09-13','1996-10-11','1996-09-09',257.62,'Old World Delicatessen','USA'),
            (10400,'EASTC',1,'1997-01-01','1997-01-29','1997-01-16',83.93,'Eastern Connection','UK'),
            (10401,'RATTC',1,'1997-01-01','1997-01-29','1997-01-10',12.51,'Rattlesnake Canyon Grocery','USA'),
            (10402,'ERNSH',8,'1997-01-02','1997-02-13','1997-01-10',67.88,'Ernst Handel','Austria'),
            (10403,'ERNSH',4,'1997-01-03','1997-01-31','1997-01-09',73.79,'Ernst Handel','Austria'),
            (10404,'MAGAA',2,'1997-01-03','1997-01-31','1997-01-08',155.97,'Magazzini Alimentari Riuniti','Italy'),
            (10500,'LAMAI',6,'1997-04-15','1997-05-13','1997-04-17',42.68,'La maison d''Asie','France'),
            (10501,'BLAUS',9,'1997-04-15','1997-05-13','1997-04-16',8.85,'Blauer See Delikatessen','Germany'),
            (10502,'PERIC',2,'1997-04-16','1997-05-14','1997-04-29',69.32,'Pericles Comidas clásicas','Mexico'),
            (10503,'HUNGO',6,'1997-04-17','1997-05-15','1997-04-24',16.74,'Hungry Owl All-Night Grocers','Ireland'),
            (10504,'WHITC',4,'1997-04-17','1997-05-15','1997-04-28',59.13,'White Clover Markets','USA'),
            (10600,'HUNGC',4,'1997-07-16','1997-08-13','1997-07-21',45.13,'Hungry Coyote Import Store','USA'),
            (10601,'HILAA',7,'1997-07-16','1997-08-27','1997-07-22',58.30,'HILARION-Abastos','Venezuela'),
            (10700,'SAVEA',3,'1997-10-10','1997-11-07','1997-10-16',65.10,'Save-a-lot Markets','USA'),
            (10701,'HUNGO',6,'1997-10-13','1997-10-27','1997-10-15',220.31,'Hungry Owl All-Night Grocers','Ireland'),
            (10800,'SEVES',1,'1998-01-05','1998-02-02','1998-01-09',137.44,'Seven Seas Imports','UK'),
            (10801,'BOLID',4,'1998-01-05','1998-02-02','1998-01-09',97.09,'Bólido Comidas preparadas','Spain'),
            (10900,'WELLI',1,'1998-02-20','1998-03-20','1998-03-04',1.66,'Wellington Importadora','Brazil'),
            (10901,'WELLI',4,'1998-02-26','1998-03-26','1998-03-04',62.09,'Wellington Importadora','Brazil'),
            (10950,'MAGAA',1,'1998-03-16','1998-04-13','1998-03-23',2.50,'Magazzini Alimentari Riuniti','Italy'),
            (10951,'RICSU',9,'1998-03-16','1998-04-27','1998-04-07',30.85,'Richter Supermarkt','Switzerland'),
            (11000,'RATTC',2,'1998-04-06','1998-05-04','1998-04-14',55.12,'Rattlesnake Canyon Grocery','USA'),
            (11001,'FOLKO',1,'1998-04-06','1998-05-04','1998-04-14',197.30,'Folk och fä HB','Sweden'),
            (11050,'FOLKO',8,'1998-04-27','1998-05-25',NULL,59.41,'Folk och fä HB','Sweden'),
            (11051,'LAMAI',7,'1998-04-27','1998-05-25',NULL,2.79,'La maison d''Asie','France')
        """))

        # OrderDetails
        conn.execute(text("""INSERT INTO OrderDetails VALUES
            (10248,11,14.00,12,0.0),(10248,42,9.80,10,0.0),(10248,72,34.80,5,0.0),
            (10249,14,18.60,9,0.0),(10249,51,42.40,40,0.0),
            (10250,41,7.70,10,0.0),(10250,51,42.40,35,0.15),(10250,65,16.80,15,0.15),
            (10251,22,16.80,6,0.05),(10251,57,15.60,15,0.05),(10251,65,16.80,20,0.0),
            (10252,20,64.80,40,0.05),(10252,33,2.00,25,0.05),(10252,60,27.20,40,0.0),
            (10253,31,10.00,20,0.0),(10253,39,14.40,42,0.0),(10253,49,16.00,40,0.0),
            (10258,2,15.20,50,0.2),(10258,5,17.00,65,0.2),(10258,32,25.60,6,0.2),
            (10262,5,17.00,12,0.2),(10262,7,24.00,15,0.0),(10262,56,30.40,2,0.0),
            (10263,16,13.90,60,0.25),(10263,24,3.60,28,0.0),(10263,30,20.35,60,0.25),
            (10400,29,99.00,21,0.0),(10400,35,14.40,35,0.0),(10400,49,16.00,30,0.0),
            (10402,23,7.20,60,0.0),(10402,63,35.20,65,0.0),
            (10404,26,24.90,30,0.0),(10404,42,11.20,40,0.0),(10404,49,16.00,30,0.0),
            (10500,15,12.40,12,0.05),(10500,28,36.40,8,0.05),
            (10501,54,5.90,20,0.0),(10501,62,39.40,25,0.0),
            (10600,54,5.90,4,0.0),(10600,73,15.00,30,0.0),
            (10700,1,14.40,5,0.2),(10700,34,11.20,12,0.2),(10700,68,10.00,40,0.2),
            (10800,13,4.80,40,0.1),(10800,14,18.60,20,0.1),(10800,17,31.20,3,0.1),
            (10900,1,14.40,6,0.25),(10900,6,20.00,12,0.25),
            (11000,4,17.60,25,0.25),(11000,24,4.50,30,0.25),(11000,77,10.40,30,0.0),
            (11001,7,24.00,60,0.0),(11001,22,17.00,25,0.0),(11001,46,9.60,25,0.25),
            (11050,76,14.40,50,0.1),(11051,24,4.50,10,0.0),(11051,30,25.89,10,0.0)
        """))

        conn.commit()
