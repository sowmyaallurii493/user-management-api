import sys
import os
import uuid
from fastapi.testclient import TestClient
from app.main import app

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

client = TestClient(app)

def test_register_success():
    unique_email = f"{uuid.uuid4()}@example.com"

    response = client.post("/api/register", json={
        "name": "TestUser",
        "email": unique_email,
        "password": "Password123",
        "role": "User"
    })

    assert response.status_code == 201


def test_duplicate_email():
    client.post("/api/register", json={
        "name": "DuplicateUser",
        "email": "duplicate@example.com",
        "password": "Password123",
        "role": "User"
    })

    response = client.post("/api/register", json={
        "name": "DuplicateUser",
        "email": "duplicate@example.com",
        "password": "Password123",
        "role": "User"
    })

    assert response.status_code == 400


def test_login_success():
    client.post("/api/register", json={
        "name": "LoginUser",
        "email": "loginuser@example.com",
        "password": "Password123",
        "role": "User"
    })

    response = client.post("/api/login", json={
        "email": "loginuser@example.com",
        "password": "Password123"
    })

    assert response.status_code == 200


def test_admin_access_blocked_for_user():
    client.post("/api/register", json={
        "name": "NormalUser",
        "email": "normaluser@example.com",
        "password": "Password123",
        "role": "User"
    })

    response = client.get("/api/users?email=normaluser@example.com")

    assert response.status_code == 403

def test_login_attempt_limit():
    # Register user
    client.post("/api/register", json={
        "name": "LockUser",
        "email": "lockuser@example.com",
        "password": "Password123",
        "role": "User"
    })

    # Fail login 3 times
    for _ in range(3):
        client.post("/api/login", json={
            "email": "lockuser@example.com",
            "password": "WrongPassword123"
        })

    # Try correct password after lock
    response = client.post("/api/login", json={
        "email": "lockuser@example.com",
        "password": "Password123"
    })

    assert response.status_code == 403


def test_admin_delete_user():
    # Register admin
    client.post("/api/register", json={
        "name": "AdminUser",
        "email": "adminuser@example.com",
        "password": "Password123",
        "role": "Admin"
    })

    # Register normal user
    client.post("/api/register", json={
        "name": "DeleteMe",
        "email": "deleteme@example.com",
        "password": "Password123",
        "role": "User"
    })

    # Get users to find ID of DeleteMe
    users_response = client.get("/api/users?email=adminuser@example.com")
    users = users_response.json()

    user_id = None
    for user in users:
        if user["email"] == "deleteme@example.com":
            user_id = user["id"]

    # Delete user
    delete_response = client.delete(f"/api/users/{user_id}?email=adminuser@example.com")

    assert delete_response.status_code == 204
