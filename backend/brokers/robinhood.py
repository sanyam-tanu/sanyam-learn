"""Robinhood broker API wrapper"""

from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class RobinhoodClient:
    """Client for Robinhood API interactions"""

    def __init__(self, username: str, password: str):
        """
        Initialize Robinhood client

        Args:
            username: Robinhood account username
            password: Robinhood account password
        """
        self.username = username
        self.password = password
        self.authenticated = False
        self.client = None

    async def login(self) -> bool:
        """
        Authenticate with Robinhood

        Returns:
            True if login successful, False otherwise
        """
        try:
            from robin_stocks import robinhood

            robinhood.login(self.username, self.password)
            self.authenticated = True

            logger.info("Robinhood login successful")
            return True
        except Exception as e:
            logger.error(f"Robinhood login failed: {e}")
            return False

    async def get_holdings(self) -> List[Dict[str, Any]]:
        """
        Get all stock holdings from Robinhood account

        Returns:
            List of holdings with symbol, quantity, price, etc.

        Raises:
            RuntimeError: If not authenticated
        """
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Robinhood")

        try:
            from robin_stocks import robinhood

            holdings = robinhood.account.build_holdings()
            logger.info(f"Retrieved {len(holdings)} holdings from Robinhood")
            return holdings
        except Exception as e:
            logger.error(f"Error fetching holdings: {e}")
            return []

    async def get_portfolio_value(self) -> Dict[str, Any]:
        """
        Get portfolio value and cash information

        Returns:
            Dictionary with portfolio_value, cash, buying_power

        Raises:
            RuntimeError: If not authenticated
        """
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Robinhood")

        try:
            from robin_stocks import robinhood

            account = robinhood.account.get_account()

            return {
                "portfolio_value": float(account.get("portfolio_value", 0)),
                "cash": float(account.get("cash", 0)),
                "buying_power": float(account.get("buying_power", 0)),
            }
        except Exception as e:
            logger.error(f"Error fetching portfolio value: {e}")
            return {}

    async def get_stock_price(self, symbol: str) -> Optional[float]:
        """
        Get current price for a stock symbol

        Args:
            symbol: Stock symbol (e.g., 'AAPL')

        Returns:
            Current stock price or None if error

        Raises:
            RuntimeError: If not authenticated
        """
        if not self.authenticated:
            raise RuntimeError("Not authenticated with Robinhood")

        try:
            from robin_stocks import robinhood

            quote = robinhood.stocks.get_quotes(symbol)
            return float(quote[0]["last_trade_price"])
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None
