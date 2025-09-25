from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from typing import Optional
import uuid
import os

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Pydantic Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    is_admin: bool = False

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    is_admin: bool
    is_active: bool
    auth_provider: str
    avatar_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class SocialLoginRequest(BaseModel):
    provider: str  # google, microsoft, apple
    token: str
    email: EmailStr
    first_name: str
    last_name: str
    avatar_url: Optional[str] = None

# Auth utility functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def generate_user_id() -> str:
    return str(uuid.uuid4())

# Mock user data for testing
MOCK_USERS = {
    "demo@tradinggrow.com": {
        "id": generate_user_id(),
        "email": "demo@tradinggrow.com",
        "password_hash": get_password_hash("password123"),
        "first_name": "Demo",
        "last_name": "User",
        "is_admin": False,
        "is_active": True,
        "auth_provider": "email",
        "avatar_url": None,
        "created_at": datetime.utcnow()
    },
    "admin@tradinggrow.com": {
        "id": generate_user_id(),
        "email": "admin@tradinggrow.com", 
        "password_hash": get_password_hash("admin123"),
        "first_name": "Admin",
        "last_name": "User",
        "is_admin": True,
        "is_active": True,
        "auth_provider": "email",
        "avatar_url": None,
        "created_at": datetime.utcnow()
    }
}