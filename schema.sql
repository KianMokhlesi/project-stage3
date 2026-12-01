DROP TABLE IF EXISTS Services_performed;
DROP TABLE IF EXISTS Cars;
DROP TABLE IF EXISTS Services;
DROP TABLE IF EXISTS Shops;

CREATE TABLE Cars (
    id integer PRIMARY KEY,
    make text,
    model text,
    year integer
);

CREATE TABLE Services (
    id integer PRIMARY KEY,
    name text
);

CREATE TABLE Shops (
    id integer PRIMARY KEY,
    name text,
    city text,
    state text
);

CREATE TABLE Services_performed (
    id integer PRIMARY KEY,
    date_performed text,
    mileage integer,
    price real,
    car_id integer,
    service_id integer,
    shop_id integer,

    FOREIGN KEY (car_id) REFERENCES Cars(id),
    FOREIGN KEY (service_id) REFERENCES Services(id),
    FOREIGN KEY (shop_id) REFERENCES Shops(id)

);

CREATE INDEX index_car_id ON Services_performed(car_id);
CREATE INDEX index_service_id ON Services_performed(service_id);
CREATE INDEX index_shop_id ON Services_performed(shop_id);

CREATE INDEX index_mileage ON Services_performed(mileage);
CREATE INDEX index_price ON Services_performed(price);


INSERT INTO Cars (make, model, year) VALUES
('Toyota', 'Highlander', 2021),
('Honda', 'Civic', 2001),
('BMW', 'X5', 2020);

INSERT INTO Services (name) VALUES
('Oil Change'), 
('New Tires'),
('New Brake Pads');

INSERT INTO Shops (name, city, state) VALUES
('FireStone', 'Chicago', 'IL'),
('Jiffy Lube', 'San Francisco', 'CA'),
('Midas', 'Miami', 'FL'),
('FireStone', 'New York', 'NY');

INSERT INTO Services_performed (date_performed, mileage, price, car_id, service_id, shop_id) VALUES
('2026-03-18', 10000, 55.00, 1, 1, 2),
('2025-11-12', 9500, 650, 1, 2, 1),
('2024-07-07', 75000, 300, 2, 3, 4),
('2023-02-19', 76650, 400, 3, 3, 3),
('2023-08-21', 84000, 600, 3, 2, 1);