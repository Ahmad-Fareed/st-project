-- Test data for the Database data source.
-- Loaded into H2 at suite start (see DatabaseUtil). Point db.url at MySQL/PostgreSQL
-- and run this script there to use a real server instead.

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS checkout_info;

CREATE TABLE users (
    username  VARCHAR(100) PRIMARY KEY,
    password  VARCHAR(100) NOT NULL,
    user_type VARCHAR(50),
    expected  VARCHAR(20)
);

CREATE TABLE products (
    product_name VARCHAR(200) PRIMARY KEY,
    price        DECIMAL(10, 2) NOT NULL,
    description  VARCHAR(500)
);

CREATE TABLE checkout_info (
    id         VARCHAR(20) PRIMARY KEY,
    first_name VARCHAR(100),
    last_name  VARCHAR(100),
    zip_code   VARCHAR(20)
);

INSERT INTO users VALUES ('standard_user',           'secret_sauce', 'standard',    'success');
INSERT INTO users VALUES ('locked_out_user',         'secret_sauce', 'locked',      'locked');
INSERT INTO users VALUES ('problem_user',            'secret_sauce', 'problem',     'success');
INSERT INTO users VALUES ('performance_glitch_user', 'secret_sauce', 'performance', 'success');
INSERT INTO users VALUES ('invalid_user',            'wrong_password', 'invalid',   'failure');

INSERT INTO products VALUES ('Sauce Labs Backpack',               29.99, 'carry.allTheThings() with the sleek and streamlined Sly Pack');
INSERT INTO products VALUES ('Sauce Labs Bike Light',              9.99, 'A red light isn''t the desired state in testing');
INSERT INTO products VALUES ('Sauce Labs Bolt T-Shirt',           15.99, 'Get your testing superhero on');
INSERT INTO products VALUES ('Sauce Labs Fleece Jacket',          49.99, 'A midweight quarter-zip fleece jacket');
INSERT INTO products VALUES ('Sauce Labs Onesie',                  7.99, 'Rib snap infant onesie for the junior automation engineer');
INSERT INTO products VALUES ('Test.allTheThings() T-Shirt (Red)', 15.99, 'This classic Sauce Labs t-shirt is perfect');

INSERT INTO checkout_info VALUES ('customer1', 'John',  'Doe',      '12345');
INSERT INTO checkout_info VALUES ('customer2', 'Jane',  'Smith',    '67890');
INSERT INTO checkout_info VALUES ('customer3', 'Bob',   'Johnson',  '54321');
INSERT INTO checkout_info VALUES ('customer4', 'Alice', 'Williams', '98765');
