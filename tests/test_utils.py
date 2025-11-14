"""Tests for utils module"""

import pytest
from src.utils import (
    validate_symbol,
    validate_timeframe,
    format_price,
    calculate_percentage_change,
    retry_on_error
)


class TestValidateSymbol:
    """Test cases for validate_symbol"""
    
    def test_valid_symbol(self):
        """Test valid symbol validation"""
        assert validate_symbol("BTC/USDT") == "BTC/USDT"
        assert validate_symbol("eth/usdt") == "ETH/USDT"
    
    def test_invalid_symbol_no_slash(self):
        """Test invalid symbol without slash"""
        with pytest.raises(ValueError, match="Invalid symbol format"):
            validate_symbol("BTCUSDT")
    
    def test_invalid_symbol_empty(self):
        """Test empty symbol"""
        with pytest.raises(ValueError, match="Invalid symbol format"):
            validate_symbol("")


class TestValidateTimeframe:
    """Test cases for validate_timeframe"""
    
    def test_valid_timeframes(self):
        """Test valid timeframe validation"""
        valid = ['1m', '5m', '15m', '30m', '1h', '4h', '1d', '1w', '1M']
        for tf in valid:
            assert validate_timeframe(tf) == tf
    
    def test_invalid_timeframe(self):
        """Test invalid timeframe"""
        with pytest.raises(ValueError, match="Invalid timeframe"):
            validate_timeframe("2h")


class TestFormatPrice:
    """Test cases for format_price"""
    
    def test_format_price_default(self):
        """Test price formatting with default decimals"""
        assert format_price(123.45678900) == "123.456789"
        assert format_price(100.00000000) == "100"
    
    def test_format_price_custom_decimals(self):
        """Test price formatting with custom decimals"""
        assert format_price(123.456, decimals=2) == "123.46"


class TestCalculatePercentageChange:
    """Test cases for calculate_percentage_change"""
    
    def test_positive_change(self):
        """Test positive percentage change"""
        result = calculate_percentage_change(100, 110)
        assert result == 10.0
    
    def test_negative_change(self):
        """Test negative percentage change"""
        result = calculate_percentage_change(100, 90)
        assert result == -10.0
    
    def test_zero_old_value(self):
        """Test with zero old value"""
        result = calculate_percentage_change(0, 100)
        assert result == 0.0
    
    def test_no_change(self):
        """Test with no change"""
        result = calculate_percentage_change(100, 100)
        assert result == 0.0


class TestRetryOnError:
    """Test cases for retry_on_error decorator"""
    
    def test_retry_success_on_first_attempt(self):
        """Test successful execution on first attempt"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def successful_function():
            nonlocal call_count
            call_count += 1
            return "success"
        
        result = successful_function()
        assert result == "success"
        assert call_count == 1
    
    def test_retry_success_after_failures(self):
        """Test successful execution after some failures"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def eventually_successful():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Temporary error")
            return "success"
        
        result = eventually_successful()
        assert result == "success"
        assert call_count == 3
    
    def test_retry_all_attempts_fail(self):
        """Test when all retry attempts fail"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def always_fails():
            nonlocal call_count
            call_count += 1
            raise Exception("Permanent error")
        
        with pytest.raises(Exception, match="Permanent error"):
            always_fails()
        
        assert call_count == 3
