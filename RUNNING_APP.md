# Running the Portfolio Health Analysis App

## Prerequisites

- Python 3.12+ (or 3.13 with C++ build tools)
- Node.js 18+
- Zerodha account with Kite API credentials (for Kite testing)
- Robinhood account (optional, for Robinhood testing)

## Setup

### 1. Backend Setup

```bash
# Navigate to project root
cd sanyam-learn

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file with your credentials
cp .env.example .env
# Edit .env and add:
# KITE_API_KEY=your_api_key
# KITE_API_SECRET=your_api_secret
# KITE_ACCESS_TOKEN=your_access_token
```

### 2. Start Backend

```bash
# From project root, navigate to backend
cd backend

# Run the server
python -m uvicorn main:app --reload
```

The backend will be available at `http://localhost:8000`
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### 3. Frontend Setup

```bash
# Open a new terminal/PowerShell

# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Testing the App

### Kite (Zerodha) Flow

1. Go to http://localhost:5173
2. Click "Login with Kite"
3. You'll be redirected to Zerodha login
4. After login, copy the access token and paste it in the prompt
5. You should see your portfolio dashboard

### API Endpoints

**Kite Endpoints:**
- `GET /api/auth/kite/login-url` - Get login URL
- `GET /api/auth/kite/callback` - OAuth2 callback
- `GET /api/portfolio/kite/holdings` - Get holdings
- `GET /api/portfolio/kite/value` - Get portfolio value

**Robinhood Endpoints:**
- `POST /api/auth/login-robinhood` - Login with username/password
- `GET /api/portfolio/robinhood/holdings` - Get holdings
- `GET /api/portfolio/robinhood/value` - Get portfolio value

**Health & Status:**
- `GET /health` - Health check
- `GET /` - API info

## Troubleshooting

### Backend won't start
- Ensure `.venv` is activated
- Check `.env` file has API credentials
- Try running from the `backend/` directory

### Frontend can't connect to backend
- Ensure backend is running on http://localhost:8000
- Check browser console for CORS errors
- The vite.config.ts has a proxy configured for `/api` calls

### Kite authentication fails
- Verify KITE_API_KEY and KITE_API_SECRET in .env
- Check redirect URL matches in Zerodha console: `http://localhost:8000/api/auth/kite/callback`
- Access tokens expire - you may need to generate a new one

## Project Structure

```
sanyam-learn/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   ├── auth.py              # Authentication routes
│   ├── portfolio.py         # Portfolio endpoints
│   ├── brokers/
│   │   ├── kite.py         # Kite client
│   │   └── robinhood.py    # Robinhood client
│   └── analysis/            # Analysis modules
├── frontend/
│   ├── src/
│   │   ├── pages/          # Login and Dashboard pages
│   │   ├── api/            # API client
│   │   ├── App.tsx         # Main component
│   │   └── main.tsx        # Entry point
│   ├── package.json        # Node dependencies
│   └── vite.config.ts      # Vite configuration
└── requirements.txt        # Python dependencies
```

## Next Steps

1. **Frontend Enhancements:**
   - Add real-time portfolio updates
   - Implement portfolio analysis visualizations
   - Add portfolio rebalancing recommendations

2. **Backend Analysis Features:**
   - Risk assessment
   - Diversification analysis
   - Performance metrics
   - Rebalancing suggestions

3. **Database:**
   - Setup SQLite/PostgreSQL for storing user data
   - Track portfolio history

4. **Authentication:**
   - Implement JWT tokens for session management
   - Store user tokens securely

## Documentation

- See `SETUP.md` for detailed setup instructions
- See `TESTING_KITE_OAUTH2.md` for Kite OAuth2 testing guide
