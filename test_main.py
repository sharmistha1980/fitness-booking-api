import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# Create a separate test database (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.drop_all(bind=engine)

# Create tables in the test database
Base.metadata.create_all(bind=engine)

# Override the get_db dependency so the app uses our test DB
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# --- THE TESTS ---

def test_signup():
    response = client.post(
        "/signup",
        json={"name": "Test User", "email": "test1@example.com", "password": "password123"}
    )
    assert response.status_code == 201
    assert response.json() == {"message": "User created successfully"}

def test_signup_duplicate_email():
    # Try to sign up with the exact same email from the first test
    response = client.post(
        "/signup",
        json={"name": "Test User 2", "email": "test1@example.com", "password": "password123"}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Email already registered"}

def test_login_success():
    response = client.post(
        "/login",
        data={"username": "test1@example.com", "password": "password123"} # Form Data
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()

def test_get_classes_unauthorized():
    # Should be 200 because GET /classes does not require auth!
    response = client.get("/classes")
    assert response.status_code == 200
    assert type(response.json()) == list

def test_create_class_unauthorized():
    # Should be 401 because POST /classes requires auth
    response = client.post(
        "/classes",
        json={
            "name": "Yoga", 
            "dateTime": "2025-06-15T10:00:00Z", 
            "instructor": "John", 
            "availableSlots": 10
        }
    )
    assert response.status_code == 401