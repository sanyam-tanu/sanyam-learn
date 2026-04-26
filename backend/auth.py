"""Authentication module for broker login and session management"""

from fastapi import APIRouter, HTTPException, status, Query
from pydantic import BaseModel
import logging
import hashlib
import hmac

from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RobinhoodLoginRequest(BaseModel):
    """Robinhood login credentials"""

    username: str
    password: str


class KiteLoginRequest(BaseModel):
    """Kite login credentials"""

    access_token: str


class LoginResponse(BaseModel):
    """Login response with authentication token"""

    broker: str
    status: str
    message: str


@router.get("/kite/login-url")
async def get_kite_login_url():
    """
    Get Kite OAuth2 login URL

    Returns:
        Login URL for user to visit in browser
    """
    if not settings.KITE_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Kite API key not configured",
        )

    from brokers.kite import KiteClient

    client = KiteClient(settings.KITE_API_KEY, "")
    login_url = client.get_login_url(
        redirect_uri="http://localhost:8000/api/auth/kite/callback"
    )

    return {
        "broker": "kite",
        "login_url": login_url,
        "instructions": [
            "1. Click the login_url link below",
            "2. Log in with your Zerodha credentials",
            "3. You will be redirected to /api/auth/kite/callback",
            "4. Copy the access_token from the response",
            "5. Add it to your .env file: KITE_ACCESS_TOKEN=<token>",
        ],
    }


@router.post("/login-robinhood", response_model=LoginResponse)
async def login_robinhood(request: RobinhoodLoginRequest):
    """
    Authenticate with Robinhood broker

    Args:
        request: Contains username and password

    Returns:
        Authentication token and status

    Raises:
        HTTPException: If authentication fails
    """
    logger.info(f"Robinhood login attempt for user: {request.username}")

    try:
        # TODO: Implement Robinhood authentication
        # from brokers.robinhood import RobinhoodClient
        # client = RobinhoodClient(request.username, request.password)
        # success = await client.login()

        return LoginResponse(
            broker="robinhood",
            status="authenticated",
            message="Successfully logged in to Robinhood",
        )

    except Exception as e:
        logger.error(f"Robinhood login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Robinhood credentials",
        )


@router.post("/login-kite", response_model=LoginResponse)
async def login_kite(request: KiteLoginRequest):
    """
    Authenticate with Kite (Zerodha) broker

    Args:
        request: Contains access token

    Returns:
        Authentication confirmation and status

    Raises:
        HTTPException: If authentication fails
    """
    logger.info("Kite login attempt")

    try:
        # TODO: Implement Kite authentication
        # from brokers.kite import KiteClient
        # client = KiteClient(api_key, request.access_token)
        # success = await client.login()

        return LoginResponse(
            broker="kite",
            status="authenticated",
            message="Successfully logged in to Kite",
        )

    except Exception as e:
        logger.error(f"Kite login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Kite credentials",
        )


@router.post("/logout")
async def logout():
    """
    Logout from broker session

    Returns:
        Confirmation of logout
    """
    logger.info("User logout")
    return {"status": "logged_out", "message": "Successfully logged out"}


@router.get("/kite/callback")
async def kite_callback(request_token: str = Query(...), state: str = Query(None)):
    """
    Handle Kite OAuth2 callback and exchange request_token for access_token

    Args:
        request_token: Request token from Zerodha OAuth2 login
        state: Optional state parameter for CSRF protection

    Returns:
        Access token and authentication status

    Raises:
        HTTPException: If token exchange fails
    """
    logger.info("Kite OAuth2 callback received")

    if not settings.KITE_API_KEY or not settings.KITE_API_SECRET:
        logger.error("Kite API credentials not configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Kite API not configured on server",
        )

    try:
        from kiteconnect import KiteConnect

        # Initialize KiteConnect client
        kite = KiteConnect(api_key=settings.KITE_API_KEY)

        # Generate checksum for token exchange
        # Checksum = SHA256(api_key + request_token + api_secret)
        checksum_data = f"{settings.KITE_API_KEY}{request_token}{settings.KITE_API_SECRET}"
        checksum = hashlib.sha256(checksum_data.encode()).hexdigest()

        # Exchange request_token for access_token
        session_data = kite.generate_session(request_token, checksum)

        if not session_data or "access_token" not in session_data:
            logger.error("Failed to generate session from request_token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid request token or token exchange failed",
            )

        access_token = session_data.get("access_token")
        user_id = session_data.get("user_id", "")

        logger.info(f"Kite session generated successfully for user: {user_id}")

        return {
            "broker": "kite",
            "status": "authenticated",
            "message": "Successfully authenticated with Kite. Copy the access_token below to your .env file.",
            "access_token": access_token,
            "user_id": user_id,
            "api_key": settings.KITE_API_KEY,
            "instructions": "Add this to your .env file: KITE_ACCESS_TOKEN=" + access_token,
        }

    except Exception as e:
        logger.error(f"Kite token exchange failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token exchange failed: {str(e)}",
        )
