CREATE DATABASE IF NOT EXISTS student_budget_tracker;
USE student_budget_tracker;

CREATE TABLE IF NOT EXISTS admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash CHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    password_hash CHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS budgets (
    budget_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    month_year CHAR(7) NOT NULL,
    monthly_limit DECIMAL(10,2) NOT NULL DEFAULT 1000.00,
    UNIQUE KEY unique_student_month (student_id, month_year),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    category_id INT NOT NULL,
    expense_name VARCHAR(120) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    expense_date DATE NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- Default admin login: username=admin, password=admin123
-- Hash is SHA-256 of "admin123"
INSERT IGNORE INTO admins (username, password_hash)
VALUES ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9');

INSERT IGNORE INTO categories (category_name)
VALUES ('Travel'), ('Lunch'), ('Other Expense');


USE student_budget_tracker;

SELECT DATABASE();
SHOW TABLES;
