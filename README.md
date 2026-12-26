# Smart-Inventory
Smart Inventory and Order Management System using Flask and MySQL

📋 1. Executive Summary
SmartStock is a full-stack web-based Inventory and Order Management
System developed to simplify inventory operations and improve the
efficiency of business workflows.

Managing inventory manually can lead to stock inaccuracies, difficulty
tracking orders, delayed updates, and limited visibility into business
performance.

SmartStock addresses these challenges through a centralized application
that allows users to manage products, categories, suppliers, customers,
orders, stock movements, and sales reports.

The system integrates a Python Flask backend with a MySQL relational
database and a web-based frontend. It provides structured data
management, automated stock updates during order processing, inventory
alerts, and sales visualization.

The project demonstrates the practical application of full-stack web
development, database management, backend programming, authentication,
and business workflow automation.
🎯 2. Problem Statement
Businesses that manage inventory manually or through disconnected
spreadsheets may experience several operational challenges:
- Difficulty maintaining accurate stock records.
- Time-consuming product and supplier management.
- Errors during order processing.
- Lack of visibility into current stock availability.
- Difficulty identifying low-stock and out-of-stock products.
- Limited access to sales and order summaries.
- Lack of a centralized record of stock movements.
These challenges can affect operational efficiency and make inventory
decisions more difficult.

SmartStock provides a centralized solution to organize these
activities and improve inventory visibility.
💡 3. Project Objectives
The primary objectives of SmartStock are:
1. To develop a centralized inventory management application.
2. To simplify product, category, supplier, and customer management.
3. To automate stock deduction during order creation.
4. To maintain stock accuracy through restocking and order cancellation
   workflows.
5. To provide low-stock and out-of-stock visibility.
6. To maintain order history and individual order details.
7. To provide sales summaries and monthly sales visualization.
8. To implement secure user authentication and structured database
   operations.
9. To demonstrate practical full-stack development skills.
✨ 4. Key Features & Functional Modules
🔐 4.1 User Authentication
- User registration and login.
- Secure password hashing using Werkzeug.
- Session-based authentication.
- Protected application routes.
- Logout functionality.
📊 4.2 Dashboard & Inventory Overview
- Total product count.
- Total category count.
- Supplier and customer summaries.
- Total order count.
- Low-stock product alerts.
- Out-of-stock product alerts.
📦 4.3 Product Management
- Add, view, edit, and delete products.
- Maintain unique product SKU information.
- Manage purchase and selling prices.
- Track available stock quantity.
- Configure minimum stock levels.
- Associate products with categories and suppliers.
🗂️ 4.4 Category Management
- Create product categories.
- View category information.
- Edit category details.
- Delete categories.
🏭 4.5 Supplier Management
- Maintain supplier records.
- Store contact details and addresses.
- Update supplier information.
- Delete supplier records.
👥 4.6 Customer Management
- Maintain customer information.
- Store email, phone, and address details.
- Edit customer records.
- Delete customer records.
🛒 4.7 Order Management
- Create customer orders.
- Select products and quantities.
- Calculate order totals automatically.
- Validate available stock before processing.
- Deduct stock after successful order creation.
- View order history.
- View individual order details.
- Update order status.
- Restore stock when an order is cancelled.
📈 4.8 Reports & Analytics
- Display completed order statistics.
- Calculate total sales from completed orders.
- Display total product count.
- Monitor low-stock products.
- Summarize pending, completed, and cancelled orders.
- Visualize monthly sales using Chart.js.
🔄 4.9 Stock Management & Movement History
- Restock existing products.
- Automatically calculate updated stock quantities.
- Record previous and new stock values.
- Maintain restocking history.
- Record the quantity added, date, and user responsible.
- View stock movement records through a dedicated page.
🏢 5. Business Workflow
SmartStock follows a structured inventory and order processing workflow.
1. A user registers and logs into the application.
2. Product categories and supplier details are maintained.
3. Products are added with SKU, pricing, and stock information.
4. Customer information is recorded.
5. An order is created by selecting a customer, products, and
   quantities.
6. The system validates stock availability.
7. The order is saved and product stock is reduced.
8. Order status can be updated as required.
9. When an order is cancelled, the applicable stock quantity is
   restored.
10. Products can be restocked, with the movement recorded in stock
    history.
11. Dashboard statistics and reports provide an overview of inventory
    and sales.
⚙️ 6. Technical Architecture
SmartStock uses a three-layer application structure.
                 USER
                   |
                   v
          PRESENTATION LAYER
       HTML5 + CSS3 + JavaScript
                   |
                   v
           APPLICATION LAYER
              Python Flask
                 app.py
                   |
          +--------+--------+
          |                 |
          v                 v
       config.py         database.py
          |                 |
          +--------+--------+
                   |
                   v
             DATA LAYER
               MySQL 8.0
            smart_inventory
Frontend Layer
Responsible for displaying application pages, forms, navigation, tables,
and reports.
Backend Layer
Python Flask handles application routes, user sessions, authentication,
business logic, form processing, and database operations.
Database Layer
MySQL stores structured application data and maintains relationships
between products, customers, orders, suppliers, and stock movements.
🛠️ 7. Technologies & Tools
  Technology / Tool        Purpose
  Python                   Backend programming
Flask                    Web application framework
MySQL 8.0                Relational database
MySQL Connector/Python   Database connectivity
HTML5                    Frontend structure
CSS3                     Interface styling
JavaScript               Client-side functionality
Chart.js                 Sales chart visualization
Werkzeug                 Password hashing
python-dotenv            Environment variable management
Visual Studio Code       Development environment
MySQL Workbench          Database administration
Git                      Version control
GitHub                   Source code management
🗄️ 8. Database Design
Database Name: smart_inventory

The application uses a relational database with the following tables:

  Table               Responsibility
  users             User account information
categories        Product category records
suppliers         Supplier details
products          Product, pricing, and stock information
customers         Customer information
orders            Customer order records and status
order_items       Products and quantities within each order
stock_movements   Stock restocking history
Database Relationships
- Categories can be associated with multiple products.
- Suppliers can be associated with multiple products.
- Customers can have multiple orders.
- Orders can contain multiple order items.
- Each order item references a product.
- Stock movement records reference products and users.
Data Integrity
The application uses relational keys and database transactions in
important order and stock operations.

For example, order creation includes stock validation, order insertion,
order-item insertion, and stock deduction. These operations are
committed together to help maintain consistent records.
🔒 9. Security & Data Management
Security-related implementation includes:
- Password hashing using Werkzeug.
- Environment-based database configuration.
- Secret key configuration through environment variables.
- Session-based authentication.
- Login protection for application routes.
- Database transactions for important stock and order operations.
- .gitignore configuration to exclude sensitive local files.
Security Note: Database credentials and secret keys must be
maintained locally and must never be committed to a public repository.
🧪 10. Testing & Validation
The following application workflows were tested during development:

  Test Area             Validation
  User Authentication   Registration and login
Product Management    Add, edit, and delete
Category Management   Create, update, and delete
Supplier Management   Add, edit, and delete
Customer Management   Add, edit, and delete
Order Management      Order creation and order details
Order Status          Pending, completed, and cancelled workflows
Stock Management      Stock deduction, restoration, and restocking
Stock History         Stock movement records
Dashboard             Inventory statistics and alerts
Reports               Sales statistics and monthly chart

These tests validate the main application workflows during local
development. Additional automated testing and production testing can be
included in future development.
📊 11. Business Benefits
SmartStock is designed to support business inventory operations through:
- Centralized Management: Maintains products, customers,
  suppliers, and orders in one application.
- Improved Stock Visibility: Helps identify low-stock and
  out-of-stock products.
- Reduced Manual Work: Automates stock updates during order
  processing.
- Better Order Tracking: Maintains order history and status
  information.
- Stock Traceability: Records restocking activities and stock
  changes.
- Sales Visibility: Provides completed sales summaries and monthly
  visualization.
- Structured Data Storage: Uses a relational database to organize
  business information.
🚀 12. Installation & Setup
Prerequisites
Install the following software:
- Python 3
- MySQL Server 8.0
- MySQL Workbench
- Git
- Visual Studio Code
Step 1: Clone the Repository
git clone https://github.com/pooveshj4-dci/Smart-Inventory.git
cd Smart-Inventory
Step 2: Create a Virtual Environment
python -m venv venv
Activate on Windows PowerShell:
.\venv\Scripts\Activate
Step 3: Install Dependencies
pip install -r requirements.txt
Step 4: Create the Database
Open MySQL Workbench and execute:
CREATE DATABASE smart_inventory;
USE smart_inventory;
Create the required tables using the database schema for this
application.
Step 5: Configure Environment Variables
Create a .env file in the project root:
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=smart_inventory
SECRET_KEY=your_random_secret_key
Replace the example values with your local MySQL credentials and a newly
generated secret key.
Step 6: Run the Application
python app.py
Open the application in your browser:
http://127.0.0.1:5000
🔮 13. Future Enhancements
The following features are potential improvements for future versions:
- Role-based access control for administrators and staff.
- PDF and Excel report exports.
- Invoice generation.
- Email notifications for low-stock products.
- Advanced sales and inventory analytics.
- Automated stock alerts.
- Improved mobile interface.
- Cloud deployment.
- Automated unit and integration testing.
📌 14. Project Information
  Detail                              Description
  Project                             SmartStock

  Application                         Smart Inventory & Order Management System

  Project Type                        Full-Stack Web Application

  Backend                             Python Flask

  Frontend                            HTML5, CSS3, JavaScript

  Database                            MySQL 8.0
Repository                          View Project on
GitHub
⭐ 15. Support & Contributions
Suggestions, improvements, and contributions are welcome.
- ⭐ Star the repository.
- 🍴 Fork the project.
- 🐛 Report bugs through GitHub Issues.
- 💡 Suggest improvements and new features.