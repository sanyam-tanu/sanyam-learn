"""Portfolio endpoints for fetching holdings and analysis"""

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging

from config import settings
from brokers.kite import KiteClient
from brokers.robinhood import RobinhoodClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/portfolio", tags=["Portfolio"])


class HoldingResponse(BaseModel):
    """Single holding in portfolio"""

    symbol: str
    quantity: float
    price: float
    value: float


class PortfolioValueResponse(BaseModel):
    """Portfolio value summary"""

    portfolio_value: float
    cash: float
    buying_power: float


class PortfolioHoldingsResponse(BaseModel):
    """All holdings in portfolio"""

    broker: str
    total_holdings: int
    holdings: List[Dict[str, Any]]


@router.get("/kite/holdings", response_model=PortfolioHoldingsResponse)
async def get_kite_holdings():
    """
    Get all holdings from Kite account

    Returns:
        List of holdings with details
    """
    if not settings.KITE_API_KEY or not settings.KITE_ACCESS_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kite credentials not configured in .env",
        )

    try:
        kite = KiteClient(settings.KITE_API_KEY, settings.KITE_ACCESS_TOKEN)
        success = await kite.login()

        if not success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to authenticate with Kite",
            )

        holdings = await kite.get_holdings()

        return PortfolioHoldingsResponse(
            broker="kite", total_holdings=len(holdings), holdings=holdings
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Kite holdings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching holdings: {str(e)}",
        )


@router.get("/kite/value", response_model=PortfolioValueResponse)
async def get_kite_portfolio_value():
    """
    Get portfolio value from Kite account

    Returns:
        Portfolio value, cash, and buying power
    """
    if not settings.KITE_API_KEY or not settings.KITE_ACCESS_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kite credentials not configured in .env",
        )

    try:
        kite = KiteClient(settings.KITE_API_KEY, settings.KITE_ACCESS_TOKEN)
        success = await kite.login()

        if not success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to authenticate with Kite",
            )

        value = await kite.get_portfolio_value()

        return PortfolioValueResponse(**value)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Kite portfolio value: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching portfolio value: {str(e)}",
        )


@router.get("/robinhood/holdings", response_model=PortfolioHoldingsResponse)
async def get_robinhood_holdings():
    """
    Get all holdings from Robinhood account

    Returns:
        List of holdings with details
    """
    if not settings.ROBINHOOD_USERNAME or not settings.ROBINHOOD_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Robinhood credentials not configured in .env",
        )

    try:
        rh = RobinhoodClient(settings.ROBINHOOD_USERNAME, settings.ROBINHOOD_PASSWORD)
        success = await rh.login()

        if not success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to authenticate with Robinhood",
            )

        holdings = await rh.get_holdings()

        return PortfolioHoldingsResponse(
            broker="robinhood", total_holdings=len(holdings), holdings=holdings
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Robinhood holdings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching holdings: {str(e)}",
        )


@router.get("/robinhood/value", response_model=PortfolioValueResponse)
async def get_robinhood_portfolio_value():
    """
    Get portfolio value from Robinhood account

    Returns:
        Portfolio value, cash, and buying power
    """
    if not settings.ROBINHOOD_USERNAME or not settings.ROBINHOOD_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Robinhood credentials not configured in .env",
        )

    try:
        rh = RobinhoodClient(settings.ROBINHOOD_USERNAME, settings.ROBINHOOD_PASSWORD)
        success = await rh.login()

        if not success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to authenticate with Robinhood",
            )

        value = await rh.get_portfolio_value()

        return PortfolioValueResponse(**value)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Robinhood portfolio value: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching portfolio value: {str(e)}",
        )
