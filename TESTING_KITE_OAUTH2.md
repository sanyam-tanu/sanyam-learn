# Kite OAuth2 Testing Checklist

## Part 1: Get API Key from Zerodha ✓

- [ ] **Go to**: https://developer.kite.trade/
- [ ] **Sign in** with your Zerodha account
- [ ] **Click**: "Create an app" or open existing app
- [ ] **Configure the app:**
  - App name: "Portfolio Analyzer" (or any name)
  - Redirect URL: `http://localhost:8000/api/auth/kite/callback`
  - Description: "Portfolio health analysis"
  - Click "Create"
  
- [ ] **Copy these values:**
  - API Key: `_____________________`
  - API Secret: `_____________________`

## Part 2: Update .env File ✓

- [ ] Open `.env` file in your editor
- [ ] Add:
```env
KITE_API_KEY=<paste_your_api_key_here>
KITE_API_SECRET=<paste_your_api_secret_here>
```
- [ ] Save the file
- [ ] **Do NOT commit .env to git**

## Part 3: Start Backend Server ✓

```bash
cd backend
pip install -r requirements.txt  # If needed
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Part 4: Test Login URL Endpoint ✓

In a **new terminal**, run:

```bash
curl http://localhost:8000/api/auth/kite/login-url
```

You should get a response like:
```json
{
  "broker": "kite",
  "login_url": "https://kite.zerodha.com/connect/login?api_key=XXXXX&v=3",
  "instructions": [...]
}
```

## Part 5: Manual Login Flow ✓

1. **Copy the `login_url`** from the response
2. **Paste it in your browser** and press Enter
3. **Sign in** with your Zerodha credentials
4. **You'll be redirected** to: `http://localhost:8000/api/auth/kite/callback?request_token=...`
5. **The page will show:**
```json
{
  "broker": "kite",
  "status": "authenticated",
  "access_token": "abc123def456...",
  "message": "...",
  "instructions": "Add this to your .env file: KITE_ACCESS_TOKEN=abc123def456..."
}
```

## Part 6: Save Access Token ✓

- [ ] **Copy the `access_token`** from the response
- [ ] **Edit `.env`** and add:
```env
KITE_ACCESS_TOKEN=<paste_token_here>
```
- [ ] Save the file

## Part 7: Verify Connection Works ✓

In your terminal, run:

```bash
python -c "
from kiteconnect import KiteConnect
import os

api_key = os.getenv('KITE_API_KEY')
access_token = os.getenv('KITE_ACCESS_TOKEN')

try:
    kite = KiteConnect(api_key=api_key)
    kite.set_access_token(access_token)
    
    # Test the connection
    holdings = kite.holdings()
    margins = kite.margins()
    
    print('✓ SUCCESS! Kite is authenticated')
    print(f'  - You have {len(holdings)} holdings')
    print(f'  - Available cash: {margins[\"equity\"][\"available\"]}')
except Exception as e:
    print(f'✗ ERROR: {e}')
"
```

## Troubleshooting

**Error: "Kite API not configured"**
- Make sure `KITE_API_KEY` is in `.env`
- Restart the backend server

**Error: "Invalid request token"**
- Request token expires in ~10 minutes
- Start the flow again from Part 4

**Error: "Token exchange failed"**
- Verify your Zerodha is configured correctly
- Check API Key and Redirect URL match in Zerodha console

**CORS Error**
- Make sure backend is running on `http://localhost:8000`
- Check firewall isn't blocking port 8000

## Success Indicators

✅ All of the following should work:
- `GET /api/auth/kite/login-url` returns valid login URL
- Login URL redirects you to Zerodha successfully
- Zerodha redirects back to your callback endpoint
- Callback endpoint returns access_token
- You can use access_token to fetch holdings from Kite API
