"""
交易时间模块
"""

from datetime import datetime, time
from typing import Union, Tuple, Optional
import time as time_module


class TradingTime:
    """A股交易时间处理类"""

    # 交易时段定义
    MORNING_SESSION = (time(9, 30), time(11, 30))
    AFTERNOON_SESSION = (time(13, 0), time(15, 0))
    OPEN_AUCTION = (time(9, 15), time(9, 25))
    CLOSE_AUCTION = (time(14, 57), time(15, 0))

    def __init__(self, calendar):
        """
        初始化交易时间处理器

        Args:
            calendar: TradingCalendar实例
        """
        self.calendar = calendar

    def get_current_session(self) -> Optional[str]:
        """
        获取当前所处的交易时段

        Returns:
            str: 交易时段名称，非交易时间返回None
        """
        now = datetime.now()

        if not self.calendar.is_trading_day(now):
            return None

        current_time = now.time()

        if self.OPEN_AUCTION[0] <= current_time <= self.OPEN_AUCTION[1]:
            return "集合竞价"
        elif self.MORNING_SESSION[0] <= current_time <= self.MORNING_SESSION[1]:
            return "上午连续竞价"
        elif self.AFTERNOON_SESSION[0] <= current_time <= self.AFTERNOON_SESSION[1]:
            if current_time >= self.CLOSE_AUCTION[0]:
                return "收盘集合竞价"
            return "下午连续竞价"

        return None

    def time_to_seconds(self, t: Union[str, time]) -> int:
        """
        将时间转换为秒数

        Args:
            t: 时间对象或时间字符串

        Returns:
            int: 秒数
        """
        if isinstance(t, str):
            t = datetime.strptime(t, '%H:%M:%S').time()

        return t.hour * 3600 + t.minute * 60 + t.second

    def seconds_to_time(self, seconds: int) -> time:
        """
        将秒数转换为时间对象

        Args:
            seconds: 秒数

        Returns:
            time: 时间对象
        """
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return time(hours, minutes, secs)

    def get_remaining_trading_time(self, date: Optional[datetime] = None) -> int:
        """
        获取当天剩余交易时间（秒）

        Args:
            date: 指定日期，默认为当前时间

        Returns:
            int: 剩余秒数，非交易日返回0
        """
        if date is None:
            date = datetime.now()

        if not self.calendar.is_trading_day(date):
            return 0

        current_time = date.time()

        if current_time > self.AFTERNOON_SESSION[1]:
            return 0

        # 计算剩余秒数
        if current_time < self.MORNING_SESSION[0]:
            # 还没开盘
            morning_seconds = self.time_to_seconds(self.MORNING_SESSION[1]) - self.time_to_seconds(
                self.MORNING_SESSION[0])
            afternoon_seconds = self.time_to_seconds(self.AFTERNOON_SESSION[1]) - self.time_to_seconds(
                self.AFTERNOON_SESSION[0])
            return morning_seconds + afternoon_seconds
        elif current_time <= self.MORNING_SESSION[1]:
            # 上午时段
            remaining = self.time_to_seconds(self.MORNING_SESSION[1]) - self.time_to_seconds(current_time)
            afternoon_seconds = self.time_to_seconds(self.AFTERNOON_SESSION[1]) - self.time_to_seconds(
                self.AFTERNOON_SESSION[0])
            return remaining + afternoon_seconds
        elif current_time < self.AFTERNOON_SESSION[0]:
            # 午休时段
            return self.time_to_seconds(self.AFTERNOON_SESSION[1]) - self.time_to_seconds(self.AFTERNOON_SESSION[0])
        elif current_time <= self.AFTERNOON_SESSION[1]:
            # 下午时段
            return self.time_to_seconds(self.AFTERNOON_SESSION[1]) - self.time_to_seconds(current_time)

        return 0

    def wait_for_trading_time(self, max_wait_seconds: int = 86400) -> bool:
        """
        等待直到交易时间

        Args:
            max_wait_seconds: 最大等待秒数

        Returns:
            bool: 是否成功等到交易时间
        """
        start_time = time_module.time()

        while time_module.time() - start_time < max_wait_seconds:
            now = datetime.now()
            if self.calendar.is_trading_day(now) and self.get_current_session() is not None:
                return True

            # 等待1分钟后重试
            time_module.sleep(60)

        return False

    def is_time_to_trade(self,
                         target_time: Union[str, time],
                         tolerance_seconds: int = 0) -> bool:
        """
        判断是否到了指定交易时间

        Args:
            target_time: 目标时间
            tolerance_seconds: 容许误差秒数

        Returns:
            bool: 是否到达指定时间
        """
        if isinstance(target_time, str):
            target_time = datetime.strptime(target_time, '%H:%M:%S').time()

        now = datetime.now()

        if not self.calendar.is_trading_day(now):
            return False

        current_seconds = self.time_to_seconds(now.time())
        target_seconds = self.time_to_seconds(target_time)

        diff = target_seconds - current_seconds

        return 0 <= diff <= tolerance_seconds