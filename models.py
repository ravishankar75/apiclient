"""Pydantic models for stock and Nifty index data."""

from pydantic import BaseModel, Field
from datetime import datetime


class Stock(BaseModel):
    """Model representing a stock in the Nifty index."""

    symbol: str = Field(..., description="Stock ticker symbol")
    name: str = Field(..., description="Company name")
    current_price: float = Field(..., description="Current stock price")
    previous_close: float = Field(..., description="Previous close price")
    gain_amount: float = Field(..., description="Price change amount")
    gain_percent: float = Field(..., description="Price change percentage")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "RELIANCE.NS",
                "name": "Reliance Industries Limited",
                "current_price": 2850.50,
                "previous_close": 2800.00,
                "gain_amount": 50.50,
                "gain_percent": 1.80,
            }
        }


class NiftyResponse(BaseModel):
    """Model representing the response from Nifty analysis."""

    timestamp: datetime = Field(
        default_factory=datetime.now, description="When data was fetched"
    )
    top_gainers: list[Stock] = Field(..., description="Top 10 gainers from Nifty index")
    total_stocks_analyzed: int = Field(..., description="Total stocks analyzed")

    class Config:
        json_schema_extra = {
            "example": {
                "timestamp": "2026-01-15T10:30:00",
                "top_gainers": [],
                "total_stocks_analyzed": 50,
            }
        }
