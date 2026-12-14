# 🛍️ ShopZone – E-Commerce Web Application

ShopZone is a web-based e-commerce application developed using **Python Flask, MySQL, HTML, CSS, and JavaScript**.

The application provides a simple and user-friendly shopping experience where users can browse products, explore categories, add products to their cart, manage delivery addresses, place orders, and view their order history.

## 🚀 Features

### 👤 User Authentication
- User registration with name, email, and password.
- Existing user login.
- Session-based user authentication.
- Profile management.

### 🛒 Product Management
- Display available products.
- Browse products by categories.
- Categories include Clothing, Electronics, and Footwear.
- Display product names, prices, images, and stock information.

### 🛍️ Shopping Cart
- Add products to the shopping cart.
- View selected products.
- Calculate individual product totals.
- Display the overall cart total.

### 📦 Checkout & Orders
- Enter delivery details during checkout.
- Place orders.
- Store order information in MySQL.
- View previous orders.
- View individual order details and purchased products.

### 📍 Delivery Address Management
- Manage delivery addresses.
- Select a delivery address.
- Display the selected delivery location on the home page.

### 👤 User Profile
- View account information.
- Access order history.
- Manage account-related information.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database management |
| HTML | Page structure |
| CSS | Styling and layout |
| JavaScript | Frontend interactions |
| Jinja2 | Dynamic HTML templates |
| Git & GitHub | Version control and project hosting |

## 📂 Project Structure

```text
ShopZone/
│
├── backend/
│   │
│   ├── app.py
│   ├── .env
│   │
│   ├── templates/
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── cart.html
│   │   ├── checkout.html
│   │   ├── my_orders.html
│   │   └── ...
│   │
│   └── static/
│       ├── style.css
│       └── images/
│
└── README.md
```

## ⚙️ Installation and Setup

Follow these steps to run ShopZone on your local machine.

### 1. Clone the Repository

```bash
git clone https://github.com/yaswasree-21/ShopZone-project-2026.git
```

### 2. Navigate to the Project

```bash
cd ShopZone-project-2026
```

### 3. Navigate to the Backend Folder

```bash
cd backend
```

### 4. Install Required Packages

```bash
pip install flask mysql-connector-python python-dotenv
```

### 5. Configure the Database

- Install and start MySQL.
- Create a database named `shopzone`.
- Create the required tables for users, products, categories, carts/orders, and addresses as used by the application.
- Configure your database connection details in the `.env` file.

Example `.env` configuration:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=shopzone
DB_PORT=your_mysql_port
```

Replace the example values with your actual MySQL configuration.

**Important:** Do not upload your `.env` file to GitHub.

### 6. Run the Application

From the `backend` directory, execute:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🗄️ Database

ShopZone uses MySQL to store and manage application data.

The database supports:

- User account information.
- Product details.
- Product categories.
- Shopping orders.
- Order items.
- Delivery addresses.

## 🔮 Future Enhancements

- Secure password hashing.
- Online payment gateway integration.
- Product search and advanced filtering.
- Product reviews and ratings.
- Admin dashboard for product and order management.
- Improved responsive design.

## 👩‍💻 Developer

**Yaswasree S**

B.Tech Graduate

## 🔗 GitHub Repository

[ShopZone – E-Commerce Web Application](https://github.com/yaswasree-21/ShopZone-project-2026)

---

⭐ If you find this project interesting, feel free to explore the repository!