# Flask Toy Store Management

A simple **Flask + MySQL** toy store web app (“Toy Mart”) with:
- a **customer** flow (browse toys, view details, login/signup, add to cart, update/remove cart items, checkout)
- an **admin** flow (admin login, add/edit/delete toys, upload product images)

The app entrypoint is `main.py`.

## What’s included

- **Home / catalog**: lists toys from the `Toy` table.
- **Toy details**: `/ViewDetails/<Id>`
- **Auth (customer)**:
  - `/Signup`
  - `/Login`
  - `/SignOut`
- **Cart**:
  - `/addToCart` (POST)
  - `/ShowAllCartItems`
  - `/updateItem` (POST)
  - `/RemoveItem/<Id>`
- **Checkout (demo)**:
  - `/MakePayment` (GET/POST) inserts a demo “card submission” and writes a transaction history, then clears the cart.
  - **Note:** this stores card-like fields in the database for demonstration. Do not use as-is for real payments.
- **Admin**:
  - `/Adminlogin`
  - `/AdminHome`
  - `/AddRecord` (GET/POST)
  - `/edit/<id>` (GET/POST)
  - `/Remove/<id>`

## Tech stack

- **Python** (Flask)
- **MySQL** (`mysql-connector-python`)
- **HTML templates** in `templates/`
- **Static assets** in `static/` (CSS + images)

## Prerequisites

- Python **3.9+**
- MySQL Server (local)
- (Recommended) Create a virtual environment

## Database setup (MySQL)

`main.py` uses this hard-coded config:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123abc',
    'database': 'ecom_db'
}
```

Create the database and tables/views below (or adapt them to your existing schema).

### 1) Create database

```sql
CREATE DATABASE IF NOT EXISTS ecom_db;
USE ecom_db;
```

### 2) Create tables

```sql
-- Products
CREATE TABLE IF NOT EXISTS Toy (
  Id INT AUTO_INCREMENT PRIMARY KEY,
  Name VARCHAR(255) NOT NULL,
  Price DECIMAL(10,2) NOT NULL,
  Qty INT NOT NULL DEFAULT 0,
  Image_Url VARCHAR(255)
);

-- Customer accounts
CREATE TABLE IF NOT EXISTS user_info (
  username VARCHAR(100) PRIMARY KEY,
  password VARCHAR(255) NOT NULL,
  email VARCHAR(255)
);

-- Admin accounts (role must be 'Admin' for login to work)
CREATE TABLE IF NOT EXISTS admin_info (
  username VARCHAR(100) PRIMARY KEY,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(50) NOT NULL
);

-- Cart items (per user)
CREATE TABLE IF NOT EXISTS MyCart (
  Id INT NOT NULL,
  qty INT NOT NULL,
  username VARCHAR(100) NOT NULL,
  PRIMARY KEY (Id, username),
  CONSTRAINT fk_cart_toy FOREIGN KEY (Id) REFERENCES Toy(Id) ON DELETE CASCADE,
  CONSTRAINT fk_cart_user FOREIGN KEY (username) REFERENCES user_info(username) ON DELETE CASCADE
);

-- Checkout demo: stores card-like submissions (for demo only)
CREATE TABLE IF NOT EXISTS card_submissions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  cardno VARCHAR(30),
  cvv VARCHAR(10),
  expiry VARCHAR(20),
  username VARCHAR(100),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Checkout demo: transaction history
CREATE TABLE IF NOT EXISTS Transaction_history (
  Id INT,
  Name VARCHAR(255),
  Price DECIMAL(10,2),
  Qty INT,
  Username VARCHAR(100),
  TxnTime DATETIME,
  Amount DECIMAL(10,2)
);
```

### 3) Create view used for totals

`/ShowAllCartItems` and `/MakePayment` depend on `cartitems_vw`.

```sql
CREATE OR REPLACE VIEW cartitems_vw AS
SELECT
  t.Id,
  t.Name,
  t.Price,
  m.qty AS Qty,
  m.username AS Username
FROM Toy t
JOIN MyCart m ON t.Id = m.Id;
```

### 4) Add a sample admin user (optional)

```sql
INSERT INTO admin_info (username, password, role)
VALUES ('admin', 'admin', 'Admin');
```

### 5) Add sample toys (optional)

```sql
INSERT INTO Toy (Name, Price, Qty, Image_Url)
VALUES
('Toy Car', 9.99, 50, 'Car.jpg'),
('Toy Doll', 14.99, 40, 'Doll.jpg');
```

## How to run (Windows)

From the project folder:

### 1) Create & activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies

```bash
pip install Flask mysql-connector-python Werkzeug
```

### 3) Start the app

```bash
python main.py
```

Then open:
- **Home/catalog**: `http://127.0.0.1:5000/`
- **Admin login**: `http://127.0.0.1:5000/Adminlogin`

## Notes / troubleshooting

- **MySQL connection errors**: confirm your MySQL service is running and the credentials in `main.py` match your local MySQL setup.
- **Database missing tables/view**: create the tables and `cartitems_vw` view above.
- **Image uploads**: Admin “Add Record” saves uploaded images under `static/images/product/` and stores the filename in `Toy.Image_Url`.
- **Table name casing (Toy vs toy)**: `main.py` sometimes queries `Toy` and sometimes `toy`. On Windows MySQL this often works, but on Linux it may not. If you deploy on Linux, keep your table name consistent (recommended: `Toy`) or adjust the queries.
- **Uploaded image path bug**: the code currently builds the save path as `static/images/product` + filename (missing a slash). If uploads don’t appear, update `main.py` to use `static/images/product/` (with `/`) or ensure the path resolves correctly on your system.

