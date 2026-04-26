# Portfolio Health Analysis Web App

A web application that connects to your stock brokers (Robinhood USA and Kite India), analyzes your portfolio holdings, and provides actionable portfolio health insights including diversification metrics, risk analysis, performance tracking, and rebalancing recommendations.

## Features

- **Multi-Broker Support**: Connect to Robinhood (USA) and Kite (India) accounts
- **Portfolio Dashboard**: Unified view of all holdings across brokers
- **Diversification Analysis**: Asset allocation by sector, asset class, and market cap
- **Risk Metrics**: Portfolio volatility, beta, Sharpe ratio, concentration analysis
- **Performance Tracking**: Total returns, YTD performance, gain/loss by holding
- **Rebalancing Suggestions**: AI-powered recommendations to maintain target allocation
- **Secure Credentials**: Environment variable-based credential management with .env support

## Architecture

```
Frontend (React + TypeScript)
       ↓ (HTTPS)
Backend (FastAPI) → Robinhood API
       ↑ (Kite API)
```

### Tech Stack

- **Backend**: FastAPI (Python 3.13+)
- **Frontend**: React + TypeScript + TailwindCSS
- **APIs**: robin-stocks (Robinhood), kiteconnect (Kite)
- **Testing**: pytest
- **Security**: python-jose (JWT), passlib (password hashing), cryptography

## Getting Started

### Prerequisites

- Python 3.11 or higher
- Node.js 18+ (for frontend)
- Robinhood account (USA)
- Kite account (India)

### Installation

1. **Clone the repository**
```bash
git clone <repo-url>
cd sanyam-learn
```

2. **Set up Python virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
nano .env
```

5. **Set up frontend dependencies**
```bash
cd frontend
npm install
cd ..
```

### Configuration

Create a `.env` file in the project root (see `.env.example`):

```env
# Robinhood
ROBINHOOD_USERNAME=your_username
ROBINHOOD_PASSWORD=your_password

# Kite
KITE_API_KEY=your_api_key
KITE_API_SECRET=your_api_secret
KITE_ACCESS_TOKEN=your_access_token

# Backend
SECRET_KEY=your-secret-key-change-in-production
BACKEND_DEBUG=True
```

**⚠️ Security Note**: Never commit `.env` to git. It's already in `.gitignore`.

## Getting Broker API Access

### Robinhood (USA)

Robinhood doesn't have an official public API. We use the `robin-stocks` library which authenticates with your username and password:

```python
from robin_stocks import robinhood

login = robinhood.login(username, password)
holdings = robinhood.account.build_holdings()
```

### Kite (India)

Official API available from Zerodha:

1. Go to https://kite.trade/
2. Register for API access (free tier available)
3. Create an app in Kite Developer Console
4. Get API Key and API Secret
5. Generate access token using OAuth2 or request token flow
6. Add credentials to `.env` file

## Running the Application

### Start Backend Server

```bash
cd backend
uvicorn main:app --reload
```

Server runs on `http://localhost:8000`
API docs available at `http://localhost:8000/docs`

### Start Frontend Development Server

```bash
cd frontend
npm run dev
```

Frontend runs on `http://localhost:5173`

## API Endpoints

### Authentication
- `POST /api/auth/login-robinhood` - Login with Robinhood
- `POST /api/auth/login-kite` - Login with Kite
- `POST /api/auth/logout` - Logout

### Portfolio
- `GET /api/portfolio/holdings` - Get all holdings from connected brokers
- `GET /api/portfolio/summary` - Get portfolio summary
- `GET /api/portfolio/diversification` - Get diversification metrics
- `GET /api/portfolio/risk` - Get risk metrics
- `GET /api/portfolio/performance` - Get performance metrics
- `GET /api/portfolio/rebalancing` - Get rebalancing suggestions

## Project Structure

```
sanyam-learn/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Configuration & environment loading
│   ├── auth.py                    # Authentication logic
│   ├── brokers/
│   │   ├── __init__.py
│   │   ├── robinhood.py           # Robinhood API wrapper
│   │   └── kite.py                # Kite API wrapper
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── portfolio.py           # Portfolio analysis orchestrator
│   │   ├── diversification.py     # Sector/asset allocation
│   │   ├── risk.py                # Risk metrics
│   │   ├── performance.py         # Return tracking
│   │   └── rebalancing.py         # Rebalancing suggestions
│   └── tests/
│       ├── __init__.py
│       ├── test_auth.py
│       ├── test_brokers.py
│       └── test_analysis.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   └── Dashboard.tsx
│   │   ├── components/
│   │   │   ├── PortfolioChart.tsx
│   │   │   ├── RiskMetrics.tsx
│   │   │   └── RebalancingSuggestions.tsx
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
├── .env.example
├── .env                           # (IGNORED)
├── .gitignore
├── requirements.txt
└── README.md
```

## Security

### Credential Management

- **Development**: Credentials stored in `.env` file (not committed)
- **Production**: Use encrypted credential vault (AWS Secrets Manager, HashiCorp Vault)
- **Session**: JWT tokens stored in secure, HTTP-only cookies
- **Transport**: HTTPS enforced in production
- **Validation**: All inputs validated; outputs sanitized against XSS

### Security Checklist

- [x] `.env` in `.gitignore`
- [ ] HTTPS enabled in production
- [ ] Rate limiting on login endpoint
- [ ] CSRF protection on all forms
- [ ] XSS prevention (React escaping)
- [ ] Secure headers (CSP, X-Frame-Options)
- [ ] Credential encryption in production

## Testing

Run unit tests:

```bash
pytest backend/tests/
```

Run with coverage:

```bash
pytest --cov=backend backend/tests/
```

## Troubleshooting

### "Module not found" errors

Make sure virtual environment is activated and dependencies installed:

```bash
pip install -r requirements.txt
```

### Broker authentication fails

1. Check credentials in `.env` file
2. Verify Robinhood account hasn't changed password
3. For Kite, ensure access token hasn't expired
4. Check broker API status/rate limits

### CORS errors in frontend

Backend CORS settings need to match frontend URL. Check `backend/config.py`.

## Contributing

1. Create a feature branch
2. Make changes
3. Run tests
4. Commit with clear messages
5. Push to repository

## Deployment

### Production Deployment

1. Set `BACKEND_DEBUG=False` in `.env`
2. Use production ASGI server: `gunicorn`
3. Enable HTTPS/TLS
4. Use encrypted credential storage
5. Set up rate limiting
6. Configure security headers
7. Use environment-specific `.env` files

## License

MIT

## Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Last Updated**: 2026-04-26  
**Status**: Development (Phase 1)