from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import logging
from pathlib import Path
from datetime import timedelta
from jose import jwt, JWTError

# Import our modules  
# from database import get_db, create_tables, User as UserModel, TradingAccount
from auth import (
    UserCreate, UserLogin, UserResponse, Token, SocialLoginRequest,
    verify_password, get_password_hash, create_access_token, generate_user_id,
    MOCK_USERS, SECRET_KEY, ALGORITHM
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create tables on startup
# create_tables()

# Create the main app
app = FastAPI(title="TradingGrow API", version="1.0.0")

# Create a router with the /api prefix  
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        # For mock implementation, return user from MOCK_USERS
        user_data = MOCK_USERS.get(email)
        if user_data is None:
            raise HTTPException(status_code=401, detail="User not found")
            
        return UserResponse(**user_data)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Auth Routes
@api_router.post("/auth/login", response_model=Token)
async def login(user_login: UserLogin):
    """Authenticate user with email and password"""
    user_data = MOCK_USERS.get(user_login.email)
    
    if not user_data or not verify_password(user_login.password, user_data["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user_data["email"]}, expires_delta=access_token_expires
    )
    
    user_response = UserResponse(**user_data)
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=user_response
    )

@api_router.post("/auth/register", response_model=Token)
async def register(user_create: UserCreate):
    """Register new user with email and password"""
    if user_create.email in MOCK_USERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user (in production, save to database)
    user_id = generate_user_id()
    password_hash = get_password_hash(user_create.password)
    
    new_user = {
        "id": user_id,
        "email": user_create.email,
        "password_hash": password_hash,
        "first_name": user_create.first_name,
        "last_name": user_create.last_name,
        "is_admin": user_create.is_admin,
        "is_active": True,
        "auth_provider": "email",
        "avatar_url": None,
        "created_at": datetime.utcnow()
    }
    
    # Add to mock storage
    MOCK_USERS[user_create.email] = new_user
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user_create.email}, expires_delta=access_token_expires
    )
    
    user_response = UserResponse(**new_user)
    
    return Token(
        access_token=access_token,
        token_type="bearer", 
        user=user_response
    )

@api_router.post("/auth/social-login", response_model=Token)
async def social_login(social_request: SocialLoginRequest):
    """Handle social login (Google, Microsoft, Apple)"""
    # Mock social login - in production, verify tokens with respective providers
    email = social_request.email
    
    # Check if user exists
    user_data = MOCK_USERS.get(email)
    
    if not user_data:
        # Create new user from social login
        user_id = generate_user_id()
        user_data = {
            "id": user_id,
            "email": social_request.email,
            "password_hash": None,  # No password for social login
            "first_name": social_request.first_name,
            "last_name": social_request.last_name,
            "is_admin": False,
            "is_active": True,
            "auth_provider": social_request.provider,
            "avatar_url": social_request.avatar_url,
            "created_at": datetime.utcnow()
        }
        MOCK_USERS[email] = user_data
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": email}, expires_delta=access_token_expires
    )
    
    user_response = UserResponse(**user_data)
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=user_response
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: UserResponse = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@api_router.post("/auth/logout")
async def logout():
    """Logout user (client should remove token)"""
    return {"message": "Successfully logged out"}

# Dashboard Routes
@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: UserResponse = Depends(get_current_user)):
    """Get dashboard statistics for the user"""
    # Mock trading data
    if current_user.is_admin:
        return {
            "total_users": 1250,
            "active_trades": 89,
            "total_volume": "2,450,000",
            "profit_loss": "+15.4%",
            "user_growth": "+8.5%",
            "system_status": "operational"
        }
    else:
        return {
            "account_balance": "10,500.00",
            "open_positions": 3,
            "daily_pnl": "+245.50", 
            "win_rate": "68.5%",
            "portfolio_value": "12,750.30",
            "available_margin": "5,250.00"
        }

@api_router.get("/")
async def root():
    return {"message": "TradingGrow API is running"}

# Include the router in the main app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from datetime import datetime