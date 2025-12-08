SELECT * FROM inquiries;

-- create database mydatabase; 
 use ccprs;
-- create table users(id int auto_increment primary key,
-- name varchar(100) not null);
show tables;
DROP TABLE managed_tables;
-- CREATE TABLE inquiries (
--     id INT AUTO_INCREMENT PRIMARY KEY,
--     name VARCHAR(255) NOT NULL,
--     email VARCHAR(255) NOT NULL,
--     reason VARCHAR(100) NOT NULL,
--     message TEXT NOT NULL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

ALTER TABLE inquiries
DROP COLUMN phone,
DROP COLUMN subject;

DESCRIBE inquiries;

-- drop table users;
-- USERS Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

select * from users;

Alter table users drop column status;

-- ADMINS Table
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- COMMENTS Table
-- CREATE TABLE IF NOT EXISTS comments (
--     id INT AUTO_INCREMENT PRIMARY KEY,
--     user_id INT NOT NULL,
--     content TEXT NOT NULL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
-- );

-- Optional: if you are logging table names for dynamic listing (GET /getTable route)
-- Note: This is only required if you're not querying actual DB tables dynamically with SHOW TABLES
-- You can skip this if using SHOW TABLES directly.
CREATE TABLE IF NOT EXISTS managed_tables (
    id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE users ADD COLUMN status ENUM('active', 'blocked') DEFAULT 'active';

SELECT * FROM users;

-- Deleted Records Log
CREATE TABLE IF NOT EXISTS deleted_churn_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_email VARCHAR(100),
    deleted_data TEXT,
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- prediction history
CREATE TABLE IF NOT EXISTS churn_submissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    submission_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Gender VARCHAR(10),
    SeniorCitizen VARCHAR(5),
    Partner VARCHAR(5),
    Dependents VARCHAR(5),
    Tenure INT,
    PhoneService VARCHAR(5),
    MultipleLines VARCHAR(20),
    InternetService VARCHAR(20),
    OnlineSecurity VARCHAR(20),
    OnlineBackup VARCHAR(20),
    DeviceProtection VARCHAR(20),
    TechSupport VARCHAR(20),
    StreamingTV VARCHAR(20),
    StreamingMovies VARCHAR(20),
    Contract VARCHAR(20),
    PaperlessBilling VARCHAR(5),
    PaymentMethod VARCHAR(50),
    MonthlyCharges FLOAT,
    TotalCharges FLOAT
);
describe churn_submissions;
select * from churn_submissions;