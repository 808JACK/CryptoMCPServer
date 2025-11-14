"""Utility functions for the MCP server"""

import time
from functools import wraps
from typing import Callable, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def retry_on_error(max_retries: int = 3, delay: float = 1.0):
    """
    Decorator to retry function on error
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Delay between retries in seconds
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))
            logger.error(f"All {max_retries} attempts failed")
            raise last_exception
        return wrapper
    return decorator


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize cryptocurrency symbol
    
    Args:
        symbol: Trading pair symbol (e.g., BTC/USDT)
    
    Returns:
        Normalized symbol
    """
    if not symbol or '/' not in symbol:
        raise ValueError(f"Invalid symbol format: {symbol}. Expected format: BASE/QUOTE (e.g., BTC/USDT)")
    return symbol.upper()


def validate_timeframe(timeframe: str) -> str:
    """
    Validate timeframe parameter
    
    Args:
        timeframe: Timeframe string (e.g., 1m, 5m, 1h, 1d)
    
    Returns:
        Validated timeframe
    """
    valid_timeframes = ['1m', '5m', '15m', '30m', '1h', '4h', '1d', '1w', '1M']
    if timeframe not in valid_timeframes:
        raise ValueError(f"Invalid timeframe: {timeframe}. Valid options: {valid_timeframes}")
    return timeframe


def format_price(price: float, decimals: int = 8) -> str:
    """Format price with appropriate decimal places"""
    return f"{price:.{decimals}f}".rstrip('0').rstrip('.')


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100
