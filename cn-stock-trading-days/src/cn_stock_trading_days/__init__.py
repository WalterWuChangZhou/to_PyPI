"""
A股交易日工具包
提供交易日历、交易时间判断等功能
"""

from .trading_calendar import TradingCalendar
from .trading_time import TradingTime

__version__ = "0.1.2"
__author__ = "WalterWu"
__license__ = "MIT"

__all__ = ['TradingCalendar', 'TradingTime']