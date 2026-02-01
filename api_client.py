"""API client for fetching Nifty index stock data."""

import yfinance as yf
from typing import Optional
import logging

from models import Stock, NiftyResponse

logger = logging.getLogger(__name__)

# NSE (National Stock Exchange) - Nifty 50 constituents
NSE_SYMBOLS = [
    "RELIANCE.NS",
    "TCS.NS",
    "HDFCBANK.NS",
    "INFY.NS",
    "AXISBANK.NS",
    "BAJAJ-AUTO.NS",
    "BAJAJFINSV.NS",
    "LICI.NS",
    "MARUTI.NS",
    "M&M.NS",
    "SBIN.NS",
    "HDFC.NS",
    "BHARTIARTL.NS",
    "KOTAKBANK.NS",
    "SUNPHARMA.NS",
    "ASIANPAINT.NS",
    "ICICIBANK.NS",
    "WIPRO.NS",
    "NTPC.NS",
    "POWERGRID.NS",
]

# BSE (Bombay Stock Exchange) - selected blue chips
BSE_SYMBOLS = [
    "RELIANCE.BO",
    "TCS.BO",
    "HDFCBANK.BO",
    "INFY.BO",
    "AXISBANK.BO",
    "BAJAJ-AUTO.BO",
    "BAJAJFINSV.BO",
    "LICI.BO",
    "MARUTI.BO",
    "M&M.BO",
    "SBIN.BO",
    "HDFC.BO",
    "BHARTIARTL.BO",
    "KOTAKBANK.BO",
    "SUNPHARMA.BO",
    "ASIANPAINT.BO",
    "ICICIBANK.BO",
    "WIPRO.BO",
    "NTPC.BO",
    "POWERGRID.BO",
]

# Combined list for backward compatibility
NIFTY_50_SYMBOLS = NSE_SYMBOLS


class NiftyAPIClient:
    """Client to fetch Nifty index stock data and identify top gainers."""

    def __init__(self):
        """Initialize the API client."""
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initialized NiftyAPIClient")

    def fetch_stock_data(self, symbol: str) -> Optional[Stock]:
        """
        Fetch current price data for a given stock symbol.

        Args:
            symbol: Stock ticker symbol (e.g., "RELIANCE.NS")

        Returns:
            Stock object with current price and change data, or None if fetch fails
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d")
            info = ticker.info

            if data.empty:
                self.logger.warning(f"No data found for {symbol}")
                return None

            current_price = data["Close"].iloc[-1]
            previous_close = info.get("previousClose", data["Open"].iloc[0])

            gain_amount = current_price - previous_close
            gain_percent = (
                (gain_amount / previous_close * 100) if previous_close > 0 else 0
            )

            # Extract company name, fallback to symbol if not available
            name = info.get("longName", symbol.replace(".NS", ""))

            return Stock(
                symbol=symbol,
                name=name,
                current_price=round(current_price, 2),
                previous_close=round(previous_close, 2),
                gain_amount=round(gain_amount, 2),
                gain_percent=round(gain_percent, 2),
            )
        except Exception as e:
            self.logger.error(f"Error fetching data for {symbol}: {str(e)}")
            return None

    def get_top_gainers(self, limit: int = 10, symbols: list = None) -> NiftyResponse:
        """
        Fetch stocks and identify top gainers.

        Args:
            limit: Number of top gainers to return (default: 10)
            symbols: List of stock symbols to analyze (default: NIFTY_50_SYMBOLS)

        Returns:
            NiftyResponse containing top gainers sorted by gain percentage
        """
        if symbols is None:
            symbols = NIFTY_50_SYMBOLS

        self.logger.info(f"Fetching data for {len(symbols)} stocks")

        stocks = []
        for symbol in symbols:
            stock_data = self.fetch_stock_data(symbol)
            if stock_data:
                stocks.append(stock_data)
                self.logger.debug(f"Fetched {symbol}: {stock_data.gain_percent}%")

        # Sort by gain percentage in descending order
        top_gainers = sorted(stocks, key=lambda s: s.gain_percent, reverse=True)[:limit]

        self.logger.info(
            f"Found {len(top_gainers)} top gainers from {len(stocks)} stocks"
        )

        return NiftyResponse(
            top_gainers=top_gainers,
            total_stocks_analyzed=len(stocks),
        )

    def get_nse_top_gainers(self, limit: int = 10) -> NiftyResponse:
        """
        Get top gainers from NSE (National Stock Exchange).

        Args:
            limit: Number of top gainers to return (default: 10)

        Returns:
            NiftyResponse containing NSE top gainers
        """
        self.logger.info(f"Fetching NSE top {limit} gainers")
        return self.get_top_gainers(limit=limit, symbols=NSE_SYMBOLS)

    def get_bse_top_gainers(self, limit: int = 10) -> NiftyResponse:
        """
        Get top gainers from BSE (Bombay Stock Exchange).

        Args:
            limit: Number of top gainers to return (default: 10)

        Returns:
            NiftyResponse containing BSE top gainers
        """
        self.logger.info(f"Fetching BSE top {limit} gainers")
        return self.get_top_gainers(limit=limit, symbols=BSE_SYMBOLS)
