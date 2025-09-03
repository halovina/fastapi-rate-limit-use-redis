
CREATE DATABASE IF NOT EXISTS topup_db;
USE topup_db;

-- Tabel untuk menyimpan data pengguna dan saldo mereka
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel untuk mencatat setiap transaksi top-up
CREATE TABLE transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    amount DECIMAL(15, 2) NOT NULL,
    status VARCHAR(20) NOT NULL, -- e.g., 'SUCCESS', 'FAILED'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Tambahkan beberapa data dummy untuk pengujian
INSERT INTO users (username, balance) VALUES ('user_a', 100000.00);
INSERT INTO users (username, balance) VALUES ('user_b', 50000.00);