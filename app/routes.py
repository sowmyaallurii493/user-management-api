# from fastapi import APIRouter
# router = APIRouter(prefix="/api")

from fastapi import APIRouter, HTTPException, status
from app.models import UserRegister, UserLogin, UserUpdate
from app.database import get_connection
from app.auth import hash_password, verify_password

from datetime import datetime, timedelta
import psycopg2.extras

router = APIRouter(prefix="/api")

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserRegister):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        # Check duplicate email
        cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
        existing_user = cursor.fetchone()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password
        hashed_password = hash_password(user.password)

        # Insert user
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
            """,
            (user.name, user.email, hashed_password, user.role),
        )

        conn.commit()

        return {"message": "User registered successfully"}

    finally:
        cursor.close()
        conn.close()


# below code is later added to add login route

@router.post("/login")
def login_user(user: UserLogin):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        # Check if user exists
        cursor.execute(
            "SELECT id, password_hash, failed_attempts, lock_until FROM users WHERE email = %s",
            (user.email,)
        )
        db_user = cursor.fetchone()

        if not db_user:
            raise HTTPException(status_code=400, detail="Invalid email or password")

        user_id = db_user["id"]
        stored_password = db_user["password_hash"]
        failed_attempts = db_user["failed_attempts"]
        lock_until = db_user["lock_until"]

        # Check if account is locked
        if lock_until and datetime.now() < lock_until:
            raise HTTPException(
                status_code=403,
                detail="Account locked. Try again later."
            )

        # Verify password
        if not verify_password(user.password, stored_password):

            failed_attempts += 1

            # Lock account after 3 failed attempts
            if failed_attempts >= 3:
                lock_time = datetime.now() + timedelta(minutes=5)
                cursor.execute(
                    "UPDATE users SET failed_attempts = %s, lock_until = %s WHERE id = %s",
                    (failed_attempts, lock_time, user_id)
                )
                conn.commit()

                raise HTTPException(
                    status_code=403,
                    detail="Account locked due to multiple failed attempts. Try again in 5 minutes."
                )

            # Update failed attempts
            cursor.execute(
                "UPDATE users SET failed_attempts = %s WHERE id = %s",
                (failed_attempts, user_id)
            )
            conn.commit()

            raise HTTPException(status_code=400, detail="Invalid email or password")

        # Successful login → reset failed attempts
        cursor.execute(
            "UPDATE users SET failed_attempts = 0, lock_until = NULL WHERE id = %s",
            (user_id,)
        )
        conn.commit()

        return {"message": "Login successful"}

    finally:
        cursor.close()
        conn.close()


@router.get("/profile")
def get_profile(email: str):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        cursor.execute(
            "SELECT id, name, email, role FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }

    finally:
        cursor.close()
        conn.close()


@router.put("/profile")
def update_profile(email: str, updated_data: UserUpdate):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        # Check if current user exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        current_user_id = user["id"]

        # Check if new email already exists for another user
        cursor.execute("SELECT id FROM users WHERE email = %s", (updated_data.email,))
        existing_email_user = cursor.fetchone()

        if existing_email_user and existing_email_user["id"] != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )

        # Update user
        cursor.execute(
            "UPDATE users SET name = %s, email = %s WHERE id = %s",
            (updated_data.name, updated_data.email, current_user_id)
        )

        conn.commit()

        return {"message": "Profile updated successfully"}

    finally:
        cursor.close()
        conn.close()


# added later for Admin only feature

@router.get("/users")
def get_all_users(email: str):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        # Check if requester is admin
        cursor.execute("SELECT role FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user or user["role"] != "Admin":
            raise HTTPException(status_code=403, detail="Access denied")

        # Fetch all users
        cursor.execute("SELECT id, name, email, role FROM users")
        users = cursor.fetchall()

        return users

    finally:
        cursor.close()
        conn.close()


# added later for delete feature

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, email: str):
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        # Check if requester is admin
        cursor.execute("SELECT role FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user or user["role"] != "Admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        # Check if target user exists
        cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
        target_user = cursor.fetchone()

        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Delete target user
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()

    finally:
        cursor.close()
        conn.close()
