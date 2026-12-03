-- =====================================================
-- STUDENT BUDGET TRACKER
-- COMPLETE DATABASE MANAGEMENT SYSTEM
-- MySQL 8.0+
-- =====================================================

-- STEP 1: CREATE FRESH DATABASE

DROP DATABASE IF EXISTS student_budget_app;

CREATE DATABASE student_budget_app;

USE student_budget_app;


-- =====================================================
-- TABLE 1: USERS
-- Admin and Student Login
-- =====================================================

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    college_name VARCHAR(150),
    role ENUM('admin', 'student') NOT NULL DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =====================================================
-- TABLE 2: CATEGORIES
-- Expense Categories
-- =====================================================

CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(200)
);


-- =====================================================
-- TABLE 3: BUDGETS
-- Monthly Budget Management
-- =====================================================

CREATE TABLE budgets (
    budget_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    budget_month DATE NOT NULL,
    budget_amount DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
    REFERENCES users(user_id),

    UNIQUE (student_id, budget_month),

    CHECK (budget_amount > 0)
);


-- =====================================================
-- TABLE 4: EXPENSES
-- Expense Management
-- =====================================================

CREATE TABLE expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    category_id INT NOT NULL,
    budget_id INT,
    expense_name VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    expense_date DATE NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    description VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
    REFERENCES users(user_id),

    FOREIGN KEY (category_id)
    REFERENCES categories(category_id),

    FOREIGN KEY (budget_id)
    REFERENCES budgets(budget_id),

    CHECK (amount > 0),

    INDEX idx_expense_date (expense_date),
    INDEX idx_expense_student (student_id)
);


-- =====================================================
-- TABLE 5: INCOME
-- Income Management
-- =====================================================

CREATE TABLE income (
    income_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    income_source VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    income_date DATE NOT NULL,
    description VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
    REFERENCES users(user_id),

    CHECK (amount > 0)
);


-- =====================================================
-- TABLE 6: SAVINGS
-- Savings Goal Management
-- =====================================================

CREATE TABLE savings (
    saving_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    saving_goal VARCHAR(100) NOT NULL,
    target_amount DECIMAL(10,2) NOT NULL,
    saved_amount DECIMAL(10,2) DEFAULT 0,
    target_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
    REFERENCES users(user_id),

    CHECK (target_amount > 0),
    CHECK (saved_amount >= 0),
    CHECK (saved_amount <= target_amount)
);


-- =====================================================
-- TABLE 7: NOTIFICATIONS
-- Automatic Budget Alerts
-- =====================================================

CREATE TABLE notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    budget_id INT NOT NULL,
    alert_type ENUM('80_PERCENT', '100_PERCENT') NOT NULL,
    message VARCHAR(255) NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
    REFERENCES users(user_id),

    FOREIGN KEY (budget_id)
    REFERENCES budgets(budget_id),

    UNIQUE (student_id, budget_id, alert_type)
);


-- =====================================================
-- TABLE 8: PAYMENT HISTORY
-- Payment Transaction Records
-- =====================================================

CREATE TABLE payment_history (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    expense_id INT NOT NULL,
    payment_status ENUM('Pending', 'Completed', 'Failed')
        DEFAULT 'Completed',
    transaction_reference VARCHAR(100),
    paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (expense_id)
    REFERENCES expenses(expense_id)
    ON DELETE CASCADE
);


-- =====================================================
-- STEP 2: INSERT DEFAULT CATEGORIES
-- =====================================================

INSERT INTO categories (category_name, description)
VALUES
('Food', 'Food and refreshments'),
('Travel', 'Bus and travel expenses'),
('Education', 'Books and study materials'),
('Shopping', 'Personal shopping'),
('Entertainment', 'Movies and outings'),
('Accommodation', 'Hostel and rent'),
('Medical', 'Medical expenses'),
('Others', 'Other expenses');


-- =====================================================
-- STEP 3: AUTOMATIC BUDGET ALERT TRIGGER
-- 80% AND 100% ALERTS
-- =====================================================

DELIMITER //

CREATE TRIGGER after_expense_insert
AFTER INSERT ON expenses
FOR EACH ROW
BEGIN

    DECLARE total_spent DECIMAL(10,2);
    DECLARE budget_limit DECIMAL(10,2);

    IF NEW.budget_id IS NOT NULL THEN

        SELECT budget_amount
        INTO budget_limit
        FROM budgets
        WHERE budget_id = NEW.budget_id;

        SELECT COALESCE(SUM(amount), 0)
        INTO total_spent
        FROM expenses
        WHERE budget_id = NEW.budget_id;

        IF total_spent >= budget_limit THEN

            INSERT IGNORE INTO notifications
            (student_id, budget_id, alert_type, message)
            VALUES
            (NEW.student_id, NEW.budget_id,
             '100_PERCENT',
             'Alert! Your monthly budget has reached 100%.');

        ELSEIF total_spent >= budget_limit * 0.80 THEN

            INSERT IGNORE INTO notifications
            (student_id, budget_id, alert_type, message)
            VALUES
            (NEW.student_id, NEW.budget_id,
             '80_PERCENT',
             'Warning! You have used 80% of your monthly budget.');

        END IF;

    END IF;

END//


-- =====================================================
-- TRIGGER FOR UPDATED EXPENSES
-- =====================================================

CREATE TRIGGER after_expense_update
AFTER UPDATE ON expenses
FOR EACH ROW
BEGIN

    DECLARE total_spent DECIMAL(10,2);
    DECLARE budget_limit DECIMAL(10,2);

    IF NEW.budget_id IS NOT NULL THEN

        SELECT budget_amount
        INTO budget_limit
        FROM budgets
        WHERE budget_id = NEW.budget_id;

        SELECT COALESCE(SUM(amount), 0)
        INTO total_spent
        FROM expenses
        WHERE budget_id = NEW.budget_id;

        IF total_spent >= budget_limit THEN

            INSERT IGNORE INTO notifications
            (student_id, budget_id, alert_type, message)
            VALUES
            (NEW.student_id, NEW.budget_id,
             '100_PERCENT',
             'Alert! Your monthly budget has reached 100%.');

        ELSEIF total_spent >= budget_limit * 0.80 THEN

            INSERT IGNORE INTO notifications
            (student_id, budget_id, alert_type, message)
            VALUES
            (NEW.student_id, NEW.budget_id,
             '80_PERCENT',
             'Warning! You have used 80% of your monthly budget.');

        END IF;

    END IF;

END//

DELIMITER ;


-- =====================================================
-- STEP 4: DASHBOARD VIEW
-- =====================================================

CREATE VIEW dashboard_summary AS

SELECT
    u.user_id,
    u.full_name,

    COALESCE((
        SELECT SUM(b.budget_amount)
        FROM budgets b
        WHERE b.student_id = u.user_id
    ), 0) AS total_budget,

    COALESCE((
        SELECT SUM(e.amount)
        FROM expenses e
        WHERE e.student_id = u.user_id
    ), 0) AS total_expenses,

    COALESCE((
        SELECT SUM(i.amount)
        FROM income i
        WHERE i.student_id = u.user_id
    ), 0) AS total_income,

    COALESCE((
        SELECT SUM(s.saved_amount)
        FROM savings s
        WHERE s.student_id = u.user_id
    ), 0) AS total_savings

FROM users u
WHERE u.role = 'student';


-- =====================================================
-- STEP 5: MONTHLY EXPENSE REPORT
-- =====================================================

CREATE VIEW monthly_expense_report AS

SELECT
    e.student_id,
    u.full_name,
    DATE_FORMAT(e.expense_date, '%Y-%m') AS expense_month,
    SUM(e.amount) AS monthly_expenses,
    COUNT(e.expense_id) AS total_transactions

FROM expenses e

JOIN users u
ON e.student_id = u.user_id

GROUP BY
    e.student_id,
    u.full_name,
    DATE_FORMAT(e.expense_date, '%Y-%m');


-- =====================================================
-- STEP 6: CATEGORY-WISE EXPENSE REPORT
-- =====================================================

CREATE VIEW category_expense_report AS

SELECT
    e.student_id,
    c.category_name,
    SUM(e.amount) AS total_amount,
    COUNT(e.expense_id) AS total_transactions

FROM expenses e

JOIN categories c
ON e.category_id = c.category_id

GROUP BY
    e.student_id,
    c.category_id,
    c.category_name;


-- =====================================================
-- STEP 7: MONTHLY BUDGET STATUS
-- =====================================================

CREATE VIEW budget_status AS

SELECT
    b.budget_id,
    b.student_id,
    u.full_name,
    b.budget_month,
    b.budget_amount,

    COALESCE(SUM(e.amount), 0) AS amount_spent,

    b.budget_amount - COALESCE(SUM(e.amount), 0)
        AS remaining_budget,

    CASE
        WHEN COALESCE(SUM(e.amount), 0) >= b.budget_amount
            THEN 'Budget Exceeded'

        WHEN COALESCE(SUM(e.amount), 0) >= b.budget_amount * 0.80
            THEN 'Warning'

        ELSE 'Within Budget'
    END AS budget_status

FROM budgets b

JOIN users u
ON b.student_id = u.user_id

LEFT JOIN expenses e
ON b.budget_id = e.budget_id

GROUP BY
    b.budget_id,
    b.student_id,
    u.full_name,
    b.budget_month,
    b.budget_amount;


-- =====================================================
-- STEP 8: VERIFY DATABASE
-- =====================================================

SHOW TABLES;

SELECT * FROM users;
SELECT * FROM categories;
SELECT * FROM budgets;
SELECT * FROM expenses;
SELECT * FROM income;
SELECT * FROM savings;
SELECT * FROM notifications;
SELECT * FROM payment_history;

SELECT * FROM dashboard_summary;
SELECT * FROM monthly_expense_report;
SELECT * FROM category_expense_report;
SELECT * FROM budget_status;

SELECT DATABASE();

-- =====================================================
-- DATABASE CREATION COMPLETED
-- =====================================================

USE student_budget_app;
INSERT INTO users
(user_id, full_name, username, password_hash, email, phone, college_name, role)
VALUES
(1, 'Arun Kumar', 'arun01', SHA2('Arun@123', 256),
 'arun@gmail.com', '9876543210', 'ABC College', 'student'),

(2, 'Priya Sharma', 'priya02', SHA2('Priya@123', 256),
 'priya@gmail.com', '9876543211', 'ABC College', 'student'),

(3, 'Rahul Kumar', 'rahul03', SHA2('Rahul@123', 256),
 'rahul@gmail.com', '9876543212', 'XYZ College', 'student'),

(4, 'Admin User', 'admin01', SHA2('Admin@123', 256),
 'admin@gmail.com', '9876543213', 'ABC College', 'admin');
 
 
 INSERT IGNORE INTO categories
(category_id, category_name, description)
VALUES
(1, 'Food', 'Food and refreshments'),
(2, 'Travel', 'Bus and travel expenses'),
(3, 'Education', 'Books and study materials'),
(4, 'Shopping', 'Personal shopping'),
(5, 'Entertainment', 'Movies and outings'),
(6, 'Accommodation', 'Hostel and rent'),
(7, 'Medical', 'Medical expenses'),
(8, 'Others', 'Other expenses');

INSERT INTO budgets
(budget_id, student_id, budget_month, budget_amount)
VALUES
(1, 1, '2026-11-01', 10000),
(2, 2, '2026-11-01', 8000),
(3, 3, '2026-11-01', 12000);

INSERT INTO expenses
(expense_id, student_id, category_id, budget_id,
 expense_name, amount, expense_date, payment_method, description)
VALUES

(1, 1, 1, 1, 'Lunch', 150,
 '2026-11-02', 'Cash', 'College lunch'),

(2, 1, 2, 1, 'Bus Ticket', 100,
 '2026-11-03', 'UPI', 'Daily college travel'),

(3, 1, 3, 1, 'Notebook', 250,
 '2026-11-04', 'Cash', 'Study materials'),

(4, 1, 4, 1, 'Shopping', 800,
 '2026-11-05', 'UPI', 'Personal shopping'),

(5, 2, 1, 2, 'Breakfast', 100,
 '2026-11-02', 'Cash', 'Morning food'),

(6, 2, 5, 2, 'Movie Ticket', 300,
 '2026-11-06', 'UPI', 'Weekend movie'),

(7, 2, 2, 2, 'Bus Pass', 500,
 '2026-11-07', 'UPI', 'Monthly bus pass'),

(8, 3, 4, 3, 'Shopping', 1000,
 '2026-11-08', 'Cash', 'Personal shopping'),

(9, 3, 3, 3, 'Books', 1500,
 '2026-11-09', 'UPI', 'Reference books');
 
 INSERT INTO income
(income_id, student_id, income_source,
 amount, income_date, description)
VALUES

(1, 1, 'Pocket Money', 5000,
 '2026-11-01', 'Monthly allowance'),

(2, 1, 'Part Time Job', 2000,
 '2026-11-10', 'Part time earnings'),

(3, 2, 'Pocket Money', 4000,
 '2026-11-01', 'Monthly allowance'),

(4, 2, 'Scholarship', 3000,
 '2026-11-05', 'Scholarship amount'),

(5, 3, 'Pocket Money', 6000,
 '2026-11-01', 'Monthly allowance'),

(6, 3, 'Part Time Job', 2500,
 '2026-11-12', 'Part time earnings');
 
 INSERT INTO savings
(saving_id, student_id, saving_goal,
 target_amount, saved_amount, target_date)
VALUES

(1, 1, 'Buy Laptop', 50000, 10000, '2027-06-01'),

(2, 1, 'Emergency Fund', 15000, 3000, '2027-05-01'),

(3, 2, 'Buy Headphones', 5000, 2000, '2027-02-01'),

(4, 3, 'Buy Mobile', 20000, 5000, '2027-05-01');

INSERT INTO payment_history
(expense_id, payment_status, transaction_reference)
VALUES

(1, 'Completed', 'TXN10001'),
(2, 'Completed', 'TXN10002'),
(3, 'Completed', 'TXN10003'),
(4, 'Completed', 'TXN10004'),
(5, 'Completed', 'TXN10005'),
(6, 'Completed', 'TXN10006'),
(7, 'Completed', 'TXN10007'),
(8, 'Completed', 'TXN10008'),
(9, 'Completed', 'TXN10009');

USE student_budget_app;

SELECT * FROM users;

SELECT * FROM categories;

SELECT * FROM budgets;

SELECT * FROM expenses;

SELECT * FROM income;

SELECT * FROM savings;

SELECT * FROM notifications;

SELECT * FROM payment_history;

SELECT * FROM dashboard_summary;

SELECT * FROM monthly_expense_report;

SELECT * FROM category_expense_report;

SELECT * FROM budget_status;

USE student_budget_app;

-- Assumption: budgets.student_id, expenses.student_id,
-- income.student_id and savings.student_id refer to users.user_id.
-- If your project has a separate students table, change these JOINs
-- and the Python lookup queries accordingly.

-- Add Budget Name without deleting existing budget records.
ALTER TABLE budgets
ADD COLUMN budget_name VARCHAR(100) NOT NULL DEFAULT 'Monthly Budget';

-- Optional: verify the existing student and category relationships.
SELECT user_id, full_name FROM users;
SELECT category_id, category_name FROM categories;

-- Verify the new budget column.
DESCRIBE budgets;

-- Example display queries used by the Python application:

-- Budgets: Budget ID + Student ID + Student Name + Budget Name
SELECT b.budget_id, b.student_id, u.full_name,
       b.budget_name, b.budget_month, b.budget_amount
FROM budgets b
LEFT JOIN users u ON u.user_id = b.student_id;

-- Expenses: Expense ID + Student Name + Category Name (no Budget ID)
SELECT e.expense_id, u.full_name, c.category_name,
       e.expense_name, e.amount, e.expense_date,
       e.payment_method, e.description
FROM expenses e
LEFT JOIN users u ON u.user_id = e.student_id
LEFT JOIN categories c ON c.category_id = e.category_id;

-- Income: Student Name is shown instead of Income ID
SELECT u.full_name, i.income_source, i.amount,
       i.income_date, i.description
FROM income i
LEFT JOIN users u ON u.user_id = i.student_id;

-- Savings: Student ID and Student Name are both shown
SELECT s.saving_id, s.student_id, u.full_name,
       s.saving_goal, s.target_amount, s.saved_amount, s.target_date
FROM savings s
LEFT JOIN users u ON u.user_id = s.student_id;
USE student_budget_app;

-- 1. Add budget_name only if it does not already exist.
-- Safe to run even if you already added this column earlier.
SET @budget_name_exists = (
    SELECT COUNT(*)
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = 'budgets'
      AND COLUMN_NAME = 'budget_name'
);

SET @budget_name_sql = IF(
    @budget_name_exists = 0,
    "ALTER TABLE budgets ADD COLUMN budget_name VARCHAR(100) NOT NULL DEFAULT 'Monthly Budget'",
    "SELECT 'budget_name column already exists' AS message"
);
PREPARE budget_stmt FROM @budget_name_sql;
EXECUTE budget_stmt;
DEALLOCATE PREPARE budget_stmt;

-- 2. Confirm the users table has the role values required for login.
-- Change the username below to the username of your admin account.
-- Run this UPDATE only after replacing YOUR_ADMIN_USERNAME.
-- UPDATE users SET role='admin' WHERE username='YOUR_ADMIN_USERNAME';

-- Existing student accounts should have role='student'.
-- Example (replace with your actual student usernames):
-- UPDATE users SET role='student' WHERE username IN ('student1','student2');

-- 3. Check accounts and roles before using the login screen.
SELECT user_id, full_name, username, role FROM users;

-- 4. Confirm the updated Budget structure.
DESCRIBE budgets;

-- 5. Income display: Student ID + Student Name (Income ID hidden in UI).
SELECT i.income_id, i.student_id, u.full_name,
       i.income_source, i.amount, i.income_date, i.description
FROM income i
LEFT JOIN users u ON u.user_id = i.student_id;

-- 6. Category report: add Student Name through users JOIN.
-- Assumes category_expense_report contains student_id, category, amount,
-- and transactions columns, as in the earlier project UI.
SELECT r.student_id, u.full_name AS student_name,
       r.category, r.amount, r.transactions
FROM category_expense_report r
LEFT JOIN users u ON u.user_id = r.student_id;

-- 7. Budget display: Budget ID, Student ID, Student Name, Budget Name.
SELECT b.budget_id, b.student_id, u.full_name AS student_name,
       b.budget_name, b.budget_month, b.budget_amount
FROM budgets b
LEFT JOIN users u ON u.user_id = b.student_id;
SELECT user_id, full_name, username, role
FROM users;

USE student_budget_app;

INSERT INTO users
(full_name, username, password_hash, email, phone, college_name, role)
VALUES
('Karthik Raj', 'karthik04', SHA2('Karthik@123', 256), 'karthik@gmail.com', '9876543214', 'ABC College', 'student'),

('Sneha Devi', 'sneha05', SHA2('Sneha@123', 256), 'sneha@gmail.com', '9876543215', 'ABC College', 'student'),

('Vignesh Kumar', 'vignesh06', SHA2('Vignesh@123', 256), 'vignesh@gmail.com', '9876543216', 'XYZ College', 'student'),

('Divya Sri', 'divya07', SHA2('Divya@123', 256), 'divya@gmail.com', '9876543217', 'ABC College', 'student'),

('Arunima', 'arunima08', SHA2('Arunima@123', 256), 'arunima@gmail.com', '9876543218', 'XYZ College', 'student'),

('Praveen Kumar', 'praveen09', SHA2('Praveen@123', 256), 'praveen@gmail.com', '9876543219', 'ABC College', 'student'),

('Keerthana', 'keerthana10', SHA2('Keerthana@123', 256), 'keerthana@gmail.com', '9876543220', 'XYZ College', 'student'),

('Sanjay', 'sanjay11', SHA2('Sanjay@123', 256), 'sanjay@gmail.com', '9876543221', 'ABC College', 'student'),

('Harini', 'harini12', SHA2('Harini@123', 256), 'harini@gmail.com', '9876543222', 'ABC College', 'student'),

('Gokul', 'gokul13', SHA2('Gokul@123', 256), 'gokul@gmail.com', '9876543223', 'XYZ College', 'student'),

('Naveen', 'naveen14', SHA2('Naveen@123', 256), 'naveen@gmail.com', '9876543224', 'ABC College', 'student'),

('Meena', 'meena15', SHA2('Meena@123', 256), 'meena@gmail.com', '9876543225', 'XYZ College', 'student');

SELECT user_id, full_name, username, email, role
FROM users;

SELECT role, COUNT(*) AS total
FROM users
GROUP BY role;

 USE student_budget_app;

SELECT
    user_id,
    full_name,
    username,
    password_hash,
    email,
    phone,
    college_name,
    role,
    created_at
FROM users
ORDER BY user_id;
 SELECT role,
    COUNT(*) AS total_users
FROM users
GROUP BY role;

USE student_budget_app;

SELECT COUNT(*) AS total_users FROM users;