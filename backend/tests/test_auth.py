"""
Test suite for authentication endpoints.
"""
import pytest
from backend.app.security import hash_password, verify_password


class TestPasswordHashing:
    """Test password hashing utilities."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "mysecurepassword123"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password(self):
        """Test password verification."""
        password = "mysecurepassword123"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed)
        assert not verify_password("wrongpassword", hashed)


class TestAuthenticationEndpoints:
    """Test authentication API endpoints."""
    
    def test_register_user(self, client):
        """Test user registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "securepassword123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
    
    def test_register_duplicate_email(self, client, db, sample_user):
        """Test registration with duplicate email."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "anotheruser",
                "email": sample_user.email,
                "password": "password123"
            }
        )
        assert response.status_code == 400
    
    def test_login_success(self, client, sample_user):
        """Test successful login."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": sample_user.email,
                "password": "password123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user_id"] == sample_user.id
    
    def test_login_invalid_password(self, client, sample_user):
        """Test login with invalid password."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": sample_user.email,
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password123"
            }
        )
        assert response.status_code == 401
    
    def test_get_user_profile(self, client, sample_user):
        """Test getting user profile."""
        # First login
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": sample_user.email,
                "password": "password123"
            }
        )
        token = login_response.json()["access_token"]
        
        # Get profile with token
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == sample_user.email
