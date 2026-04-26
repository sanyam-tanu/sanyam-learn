# Kite OAuth2 Integration Guide

This guide explains how to use the Kite OAuth2 callback handler to authenticate with Zerodha and get an access token for the portfolio analysis app.

## Overview

The app uses OAuth2 to authenticate with Kite (Zerodha):

1. **User initiates login** → Requests `/api/auth/kite/login-url`
2. **Backend provides login URL** → User visits Zerodha login page
3. **User authenticates** → Zerodha redirects to `/api/auth/kite/callback` with request_token
4. **Backend exchanges token** → Trades request_token for access_token
5. **User stores token** → Adds KITE_ACCESS_TOKEN to .env

## Step-by-Step Setup

### Step 1: Start Backend Server

```bash
cd backend
pip install -r requirements.txt  # If not already installed
uvicorn main:app --reload
```

Backend runs on `http://localhost:8000`

### Step 2: Get Kite API Credentials

1. Visit https://developer.kite.trade/
2. Sign in with your Zerodha account
3. Click **"Create an app"** (or open existing app)
4. Configure:
   - **App Name**: "Portfolio Analyzer"
   - **Redirect URL**: `http://localhost:8000/api/auth/kite/callback`
   - Save the app
5. Copy your **API Key** and **API Secret**

### Step 3: Add API Key to .env

```bash
# Create .env if you haven't already
cp .env.example .env

# Add to .env
KITE_API_KEY=your_api_key_here
KITE_API_SECRET=your_api_secret_here  # Not used in callback, but good to save
```

### Step 4: Get Access Token

**Option A: Using API Endpoint (Recommended)**

```bash
# Get login URL
curl http://localhost:8000/api/auth/kite/login-url

# Response:
# {
#   "broker": "kite",
#   "login_url": "https://kite.zerodha.com/connect/login?api_key=YOUR_KEY&v=3",
#   "instructions": [...]
# }
```

Click the `login_url` in the response

**Option B: Manual URL**

Visit this URL in your browser (replace with your API key):
```
https://kite.zerodha.com/connect/login?api_key=YOUR_API_KEY&v=3
```

### Step 5: Login and Get Redirected

1. Enter your Zerodha credentials
2. You'll be redirected to: `http://localhost:8000/api/auth/kite/callback?request_token=YOUR_TOKEN`
3. The backend automatically exchanges the token

### Step 6: Copy Access Token

The response will look like:

```json
{
  "broker": "kite",
  "status": "authenticated",
  "message": "Successfully authenticated with Kite...",
  "access_token": "abc123def456...",
  "user_id": "AB1234",
  "instructions": "Add this to your .env file: KITE_ACCESS_TOKEN=abc123def456..."
}
```

**Copy the `access_token` value**

### Step 7: Add Token to .env

```bash
# Edit .env and add:
KITE_ACCESS_TOKEN=abc123def456...
```

**Important**: Never commit `.env` to git!

### Step 8: Test Connection

```bash
# Test that the token works
python -c "
from kiteconnect import KiteConnect
import os

api_key = os.getenv('KITE_API_KEY')
access_token = os.getenv('KITE_ACCESS_TOKEN')

kite = KiteConnect(api_key=api_key)
kite.set_access_token(access_token)

holdings = kite.holdings()
print(f'✓ Connected! You have {len(holdings)} holdings')
"
```

## API Endpoints

### Get Login URL
```bash
GET /api/auth/kite/login-url

Response:
{
  "broker": "kite",
  "login_url": "https://kite.zerodha.com/...",
  "instructions": [...]
}
```

### OAuth2 Callback (Automatic)
```bash
GET /api/auth/kite/callback?request_token=TOKEN

# Backend automatically exchanges token
# Returns access_token
```

### Login with Kite (Future)
```bash
POST /api/auth/login-kite
Body: {"access_token": "your_token"}

Response:
{
  "broker": "kite",
  "status": "authenticated",
  "message": "..."
}
```

## Troubleshooting

### "Kite API not configured"
- Add `KITE_API_KEY` to `.env`

### "Invalid request token or token exchange failed"
- The request_token has expired (valid for ~10 minutes)
- Restart the OAuth2 flow
- Verify API Secret is correct in code

### "CORS error when logging in"
- Backend CORS is misconfigured
- Check `backend/config.py` CORS_ORIGINS

### "Access token not working"
- Token has expired (typically 30 days)
- Generate a new token using this flow

## Token Expiration

- **Request Token**: Valid for ~10 minutes
- **Access Token**: Valid for ~30 days
- **Refresh**: Use this flow to get a new access token

## Security Notes

1. **Never share access_token** - It's like a password
2. **Use HTTPS in production** - OAuth2 requires secure transport
3. **Never commit .env** - Already in .gitignore
4. **Rotate tokens periodically** - Generate new tokens regularly
5. **Use environment variables** - Never hardcode tokens

## Example Integration

```python
# Once you have the access token in .env
from kiteconnect import KiteConnect
import os

api_key = os.getenv('KITE_API_KEY')
access_token = os.getenv('KITE_ACCESS_TOKEN')

# Create client
kite = KiteConnect(api_key=api_key)
kite.set_access_token(access_token)

# Get holdings
holdings = kite.holdings()
for holding in holdings:
    print(f"{holding['tradingsymbol']}: {holding['quantity']}")

# Get margins
margins = kite.margins()
print(f"Available: {margins['equity']['available']}")
```

## Next Steps

- Use the access token with the backend portfolio endpoints
- Implement portfolio analysis and rebalancing suggestions
- Build frontend to display dashboard
