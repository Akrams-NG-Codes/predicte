"""
Authentication API endpoints for user registration, login, and token management.
"""
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from datetime import timedelta
from pydantic import BaseModel, EmailStr
from backend.app.db import get_db
from backend.app import models
from backend.app.security import hash_password, verify_password, create_access_token
from loguru import logger


# Schemas
class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    bankroll: float
    is_active: bool
    created_at: str

    class Config:
        orm_mode = True


# Router
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
async def register(request: UserRegister, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    existing = db.query(models.User).filter(
        (models.User.username == request.username) | (models.User.email == request.email)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create new user
    hashed_pwd = hash_password(request.password)
    user = models.User(
        username=request.username,
        email=request.email,
        hashed_password=hashed_pwd
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    logger.info(f"New user registered: {user.username}")
    return user


@router.post("/login", response_model=Token)
async def login(request: UserLogin, db: Session = Depends(get_db)):
    """Login a user and return access token."""
    user = db.query(models.User).filter(models.User.email == request.email).first()
    
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id, "is_admin": user.role == models.UserRole.ADMIN}
    )
    
    logger.info(f"User logged in: {user.username}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username
    }


@router.get("/me", response_model=UserOut)
async def get_current_user_profile(current_user: dict = Depends(lambda r: r), db: Session = Depends(get_db)):
    """Get current user profile."""
    user_id = current_user.get("user_id")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.put("/me", response_model=UserOut)
async def update_profile(bankroll: float = None, current_user: dict = Depends(lambda r: r), 
                         db: Session = Depends(get_db)):
    """Update user profile."""
    user_id = current_user.get("user_id")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if bankroll is not None:
        user.bankroll = bankroll
    
    db.commit()
    db.refresh(user)
    return user
