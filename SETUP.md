 # Project Setup & Implementation Guide

This document provides a detailed walkthrough of setting up and implementing the Portfolio Health Analysis Web App.

## Table of Contents

1. [Initial Setup](#initial-setup)
2. [Broker API Configuration](#broker-api-configuration)
3. [Backend Implementation](#backend-implementation)
4. [Frontend Setup](#frontend-setup)
5. [Running the Application](#running-the-application)
6. [Security Configuration](#security-configuration)

---

## Initial Setup

### 1. Clone and Initialize Project

```bash
# Navigate to project directory
cd sanyam-learn

# Initialize git (if not already done)
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Verify git status
git status
```

### 2. Python Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate it
# On Linux/Mac:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate

# Verify activation (you should see (.venv) in terminal)
which python  # Should show .venv path
```

### 3. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# Verify installation
pip list  # Should show fastapi, uvicorn, python-dotenv, etc.
```

### 4. Environment Configuration

```bash
# Copy template to actual .env file
cp .env.example .env

# Edit .env with your credentials
# On Linux/Mac:
nano .env

# On Windows (using Notepad):
notepad .env
```

**Important**: The `.env` file is already in `.gitignore` - it will never be committed to git.

---

## Broker API Configuration

### Robinhood (USA) Setup

Robinhood doesn't have an official public API, but we use the `robin-stocks` library for authentication:

#### Getting Your Credentials

1. **Login to Robinhood**: Visit https://robinhood.com
2. **Enable 2FA** (Two-Factor Authentication) if not already enabled
3. **Get your username and password** (used directly in .env)

#### Configuration

In `.env`, add:

```env
ROBINHOOD_USERNAME=your_robinhood_username
ROBINHOOD_PASSWORD=your_robinhood_password
```

#### Testing Connection

```bash
python -c "
from robin_stocks import robinhood
import os

username = os.getenv('ROBINHOOD_USERNAME')
password = os.getenv('ROBINHOOD_PASSWORD')

try:
    result = robinhood.login(username, password)
    print('✓ Robinhood login successful')
    print(f'Account value: {robinhood.account.get_account(\"account_number\")}')
except Exception as e:
    print(f'✗ Robinhood login failed: {e}')
"
```

### Kite (India) Setup

Kite by Zerodha has an official API. This requires more setup but is more reliable.

#### Step 1: Register for Kite API

1. Visit https://kite.trade/
2. Click on **"API"** in the top menu
3. Click **"Developers"** or go directly to https://developer.kite.trade/
4. Sign in with your Zerodha account (or create one)
5. Click **"Create an app"**

#### Step 2: Create Application

Fill in the form:
- **App Name**: "Portfolio Analyzer" (or your preferred name)
- **Purpose**: "Portfolio analysis and rebalancing"
- **Redirect URL**: `http://localhost:8000/api/auth/kite/callback` (for development)

Click **"Create app"** → You'll get:
- **API Key** (save this)
- **API Secret** (save this)

#### Step 3: Generate Access Token

Kite uses OAuth2 flow. You have two options:

**Option A: Request Token (Manual)**

1. Visit: `https://kite.zerodha.com/connect/login?api_key=YOUR_API_KEY&v=3`
2. Log in with your Zerodha credentials
3. You'll be redirected with a `request_token` in the URL
4. Use the request token to get an access token:

```bash
python -c "
import requests
import os

api_key = os.getenv('KITE_API_KEY')
api_secret = os.getenv('KITE_API_SECRET')
request_token = 'your_request_token_here'  # From step 3

url = 'https://api.kite.trade/session/token'
data = {
    'api_key': api_key,
    'request_token': request_token,
    'checksum': generate_checksum(api_key, request_token, api_secret)
}

response = requests.post(url, data=data)
access_token = response.json()['data']['access_token']
print(f'Access Token: {access_token}')
"
```

**Option B: Use Official Library (Recommended)**

```bash
# The kiteconnect library handles OAuth2 automatically
python -c "
from kiteconnect import KiteConnect
import os

api_key = os.getenv('KITE_API_KEY')
api_secret = os.getenv('KITE_API_SECRET')

kite = KiteConnect(api_key=api_key)
print('Login URL:', kite.login_url())
# Visit the URL, authenticate, you'll be redirected with request_token
"
```

#### Step 4: Store Credentials

In `.env`, add:

```env
KITE_API_KEY=your_kite_api_key
KITE_API_SECRET=your_kite_api_secret
KITE_ACCESS_TOKEN=your_kite_access_token
```

#### Testing Connection

```bash
python -c "
from kiteconnect import KiteConnect
import os

api_key = os.getenv('KITE_API_KEY')
access_token = os.getenv('KITE_ACCESS_TOKEN')

try:
    kite = KiteConnect(api_key=api_key)
    kite.set_access_token(access_token)
    
    holdings = kite.holdings()
    print('✓ Kite login successful')
    print(f'Holdings count: {len(holdings)}')
except Exception as e:
    print(f'✗ Kite login failed: {e}')
"
```

---

## Backend Implementation

### Phase 1: Core Backend Setup

#### 1. Create Backend Entry Point

Create `backend/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

from config import settings

app = FastAPI(
    title="Portfolio Health API",
    description="API for portfolio analysis",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

# API Routes (to be implemented)
# @app.include_router(auth_router)
# @app.include_router(portfolio_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

#### 2. Configuration Module

Create `backend/config.py`:

```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # API Configuration
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-change-this"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Broker Credentials
    ROBINHOOD_USERNAME: str = ""
    ROBINHOOD_PASSWORD: str = ""
    KITE_API_KEY: str = ""
    KITE_API_SECRET: str = ""
    KITE_ACCESS_TOKEN: str = ""
    
    # Database (optional)
    DATABASE_URL: str = "sqlite:///./portfolio.db"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings()
```

#### 3. Create `__init__.py` files

```bash
touch backend/__init__.py
touch backend/brokers/__init__.py
touch backend/analysis/__init__.py
touch backend/tests/__init__.py
```

#### 4. Run Health Check

```bash
cd backend
uvicorn main:app --reload
```

Visit `http://localhost:8000/health` in browser or:

```bash
curl http://localhost:8000/health
```

Expected output:
```json
{"status": "ok", "version": "1.0.0"}
```

### Phase 2: Broker Integration

#### Robinhood Wrapper

Create `backend/brokers/robinhood.py`:

```python
from robin_stocks import robinhood
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class RobinhoodClient:
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.authenticated = False
    
    async def login(self) -> bool:
        try:
            robinhood.login(self.username, self.password)
            self.authenticated = True
            logger.info("Robinhood login successful")
            return True
        except Exception as e:
            logger.error(f"Robinhood login failed: {e}")
            return False
    
    async def get_holdings(self) -> List[Dict[str, Any]]:
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Robinhood")
        
        try:
            holdings = robinhood.account.build_holdings()
            return holdings
        except Exception as e:
            logger.error(f"Error fetching holdings: {e}")
            return []
    
    async def get_portfolio_value(self) -> Dict[str, Any]:
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Robinhood")
        
        try:
            account = robinhood.account.get_account()
            return {
                "portfolio_value": float(account.get("portfolio_value", 0)),
                "cash": float(account.get("cash", 0)),
                "buying_power": float(account.get("buying_power", 0)),
            }
        except Exception as e:
            logger.error(f"Error fetching portfolio value: {e}")
            return {}
```

#### Kite Wrapper

Create `backend/brokers/kite.py`:

```python
from kiteconnect import KiteConnect
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class KiteClient:
    def __init__(self, api_key: str, access_token: str):
        self.api_key = api_key
        self.access_token = access_token
        self.kite = KiteConnect(api_key=api_key)
        self.authenticated = False
    
    async def login(self) -> bool:
        try:
            self.kite.set_access_token(self.access_token)
            # Test connection
            self.kite.holdings()
            self.authenticated = True
            logger.info("Kite login successful")
            return True
        except Exception as e:
            logger.error(f"Kite login failed: {e}")
            return False
    
    async def get_holdings(self) -> List[Dict[str, Any]]:
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Kite")
        
        try:
            holdings = self.kite.holdings()
            return holdings
        except Exception as e:
            logger.error(f"Error fetching holdings: {e}")
            return []
    
    async def get_portfolio_value(self) -> Dict[str, Any]:
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Kite")
        
        try:
            profile = self.kite.profile()
            margins = self.kite.margins()
            
            return {
                "portfolio_value": float(margins.get("equity", {}).get("net", 0)),
                "cash": float(margins.get("equity", {}).get("cash", 0)),
                "buying_power": float(margins.get("equity", {}).get("available", 0)),
            }
        except Exception as e:
            logger.error(f"Error fetching portfolio value: {e}")
            return {}
```

### Phase 3: Authentication Endpoints

Create `backend/auth.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import os

from brokers.robinhood import RobinhoodClient
from brokers.kite import KiteClient
from config import settings

router = APIRouter(prefix="/api/auth", tags=["authentication"])

class LoginRequest(BaseModel):
    username: str
    password: str

class KiteLoginRequest(BaseModel):
    access_token: str

@router.post("/login-robinhood")
async def login_robinhood(request: LoginRequest):
    client = RobinhoodClient(request.username, request.password)
    success = await client.login()
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Robinhood credentials"
        )
    
    return {
        "broker": "robinhood",
        "status": "authenticated",
        "token": "session_token_here"  # TODO: Generate JWT
    }

@router.post("/login-kite")
async def login_kite(request: KiteLoginRequest):
    client = KiteClient(settings.KITE_API_KEY, request.access_token)
    success = await client.login()
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Kite credentials"
        )
    
    return {
        "broker": "kite",
        "status": "authenticated",
        "token": "session_token_here"  # TODO: Generate JWT
    }

@router.post("/logout")
async def logout():
    return {"status": "logged_out"}
```

Then add to `main.py`:

```python
from auth import router as auth_router
app.include_router(auth_router)
```

#### Test Authentication

```bash
# Test Robinhood login
curl -X POST "http://localhost:8000/api/auth/login-robinhood" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'

# Test Kite login
curl -X POST "http://localhost:8000/api/auth/login-kite" \
  -H "Content-Type: application/json" \
  -d '{
    "access_token": "your_access_token"
  }'
```

---

## Frontend Setup

### 1. Create Vite Project

```bash
cd frontend
npm install
```

### 2. Configure TypeScript

Create `tsconfig.json` in frontend directory with React + TypeScript config.

### 3. Create React Components

Basic structure:
- `src/pages/Login.tsx` - Credential input
- `src/pages/Dashboard.tsx` - Main app
- `src/components/PortfolioChart.tsx` - Visualization
- `src/App.tsx` - Router

(Detailed component code follows in Phase 3)

---

## Running the Application

### Terminal 1: Backend

```bash
cd backend
uvicorn main:app --reload
```

Backend will be at `http://localhost:8000`
Swagger docs at `http://localhost:8000/docs`

### Terminal 2: Frontend

```bash
cd frontend
npm run dev
```

Frontend will be at `http://localhost:5173`

---

## Security Configuration

### HTTPS in Production

```bash
# Generate self-signed certificate (dev only)
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365

# Run with SSL
uvicorn main:app --ssl-keyfile=key.pem --ssl-certfile=cert.pem
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/auth/login-robinhood")
@limiter.limit("5/minute")
async def login_robinhood(request: LoginRequest):
    ...
```

### Environment Variables

Always load sensitive data from `.env`:

```python
from dotenv import load_dotenv
import os

load_dotenv()

secret_key = os.getenv("SECRET_KEY")
db_url = os.getenv("DATABASE_URL")
```

---

## Verification Checklist

- [ ] Python dependencies installed (`pip list`)
- [ ] `.env` file created with credentials
- [ ] Backend runs without errors (`uvicorn main:app --reload`)
- [ ] Health check responds (`curl http://localhost:8000/health`)
- [ ] Robinhood authentication works
- [ ] Kite authentication works
- [ ] Frontend installs (`npm install`)
- [ ] Frontend runs (`npm run dev`)
- [ ] `.env` is in `.gitignore`

---

**Next Steps**: Continue with Phase 2 and 3 implementation using this setup as foundation.
