# User Management API

## Project Overview

This project is a RESTful User Management API built using FastAPI and PostgreSQL.

It provides user registration, authentication, profile management, and role-based access control. The system also implements important security practices such as password hashing, input validation, prevention of SQL injection, and login attempt limits.

---

## Features

- User Registration  
- User Login  
- View Profile  
- Update Profile  
- Admin: View All Users  
- Admin: Delete Users  
- Strong password validation  
- Duplicate email prevention  
- Account lock after 3 failed login attempts  
- Centralized error handling  
- Unit testing using Pytest  
- Postman collection for manual testing  

---

## Tech Stack

- FastAPI  
- PostgreSQL  
- Pydantic  
- Passlib (bcrypt)  
- Pytest  
- Postman  

---

## Project Structure

```
user-management/
│
├── app/
│   ├── main.py
│   ├── routes.py
│   ├── models.py
│   ├── database.py
│   ├── auth.py
│
├── tests/
│   └── test_api.py
│
├── database.sql
├── .env
├── requirements.txt
├── README.md
```

---

## Database Schema

The application uses a single `users` table.

```
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Admin', 'User')),
    failed_attempts INTEGER DEFAULT 0,
    lock_until TIMESTAMP NULL
);
```

### Field Description

- `id` – Unique identifier for each user  
- `name` – Stores user’s name  
- `email` – Must be unique for each user  
- `password_hash` – Stores bcrypt hashed password  
- `role` – Defines access level (Admin or User)  
- `failed_attempts` – Tracks failed login attempts  
- `lock_until` – Stores timestamp until account remains locked  

---

## How to Run Locally

### 1. Clone the repository

```
git clone <your-repository-link>
cd user-management
```

### 2. Create and activate a virtual environment

```
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file and add:

```
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
```

### 5. Run the application

```
python -m uvicorn app.main:app --reload
```

Open in browser:

```
http://127.0.0.1:8000/docs
```

---

## Running Tests

To run unit tests:

```
pytest
```

All tests should pass successfully.

---

## API Documentation

| Method | Endpoint | Description |
|--------|----------|------------|
| POST | /api/register | Register a new user |
| POST | /api/login | Login user |
| GET | /api/profile | View user profile |
| PUT | /api/profile | Update user profile |
| GET | /api/users | Get all users (Admin only) |
| DELETE | /api/users/{user_id} | Delete user (Admin only) |

---

## Sample Requests

### Register User

```
POST /api/register
```

Request Body:

```
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "Password123",
  "role": "User"
}
```

---

### Login User

```
POST /api/login
```

Request Body:

```
{
  "email": "john@example.com",
  "password": "Password123"
}
```

---

### Get All Users (Admin Only)

```
GET /api/users?email=admin@example.com
```

---

## Notes

- Only Admin users can access user listing and deletion features.  
- Login attempts are limited to prevent brute-force attacks.  
- The project follows a modular structure for maintainability.  

---

## Author

Sowmya Alluri