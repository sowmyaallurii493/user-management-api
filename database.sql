
--User Management System Database Script

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Admin', 'User')),
    failed_attempts INTEGER DEFAULT 0,
    lock_until TIMESTAMP NULL
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);