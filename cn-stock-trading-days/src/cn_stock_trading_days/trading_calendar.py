"""
交易日历模块
"""

from datetime import datetime, timedelta
from typing import List, Union


class TradingCalendar:
    """A股交易日历"""

    def __init__(self):
        """初始化交易日历，加载节假日数据"""
        self.holidays = self._load_holidays()

    def _load_holidays(self) -> dict:
        """加载节假日数据（2020-2026）"""
        holidays = {
            # 2020年
            '20200101': '元旦', '20200124': '春节', '20200127': '春节',
            '20200128': '春节', '20200129': '春节', '20200130': '春节',
            '20200406': '清明', '20200501': '劳动节', '20200504': '劳动节',
            '20200505': '劳动节', '20200625': '端午', '20200626': '端午',
            '20201001': '国庆中秋', '20201002': '国庆中秋', '20201005': '国庆中秋',
            '20201006': '国庆中秋', '20201007': '国庆中秋', '20201008': '国庆中秋',

            # 2021年
            '20210101': '元旦', '20210211': '春节', '20210212': '春节',
            '20210215': '春节', '20210216': '春节', '20210217': '春节',
            '20210405': '清明', '20210503': '劳动节', '20210504': '劳动节',
            '20210505': '劳动节', '20210614': '端午', '20210920': '中秋',
            '20210921': '中秋', '20211001': '国庆', '20211004': '国庆',
            '20211005': '国庆', '20211006': '国庆', '20211007': '国庆',

            # 2022年
            '20220103': '元旦', '20220131': '春节', '20220201': '春节',
            '20220202': '春节', '20220203': '春节', '20220204': '春节',
            '20220405': '清明', '20220502': '劳动节', '20220503': '劳动节',
            '20220504': '劳动节', '20220603': '端午', '20220912': '中秋',
            '20221003': '国庆', '20221004': '国庆', '20221005': '国庆',
            '20221006': '国庆', '20221007': '国庆',

            # 2023年
            '20230102': '元旦', '20230123': '春节', '20230124': '春节',
            '20230125': '春节', '20230126': '春节', '20230127': '春节',
            '20230405': '清明', '20230501': '劳动节', '20230502': '劳动节',
            '20230503': '劳动节', '20230622': '端午', '20230623': '端午',
            '20230929': '中秋', '20231002': '国庆', '20231003': '国庆',
            '20231004': '国庆', '20231005': '国庆', '20231006': '国庆',

            # 2024年（完整）
            '20240101': '元旦',
            '20240209': '春节', '20240210': '春节', '20240211': '春节',
            '20240212': '春节', '20240213': '春节', '20240214': '春节',
            '20240215': '春节', '20240216': '春节', '20240217': '春节',
            '20240404': '清明', '20240405': '清明',
            '20240501': '劳动节', '20240502': '劳动节', '20240503': '劳动节',
            '20240610': '端午',
            '20240916': '中秋', '20240917': '中秋',
            '20241001': '国庆', '20241002': '国庆', '20241003': '国庆',
            '20241004': '国庆', '20241007': '国庆',

            # 2025年
            '20250101': '元旦', '20250128': '春节', '20250129': '春节',
            '20250130': '春节', '20250131': '春节', '20250203': '春节',
            '20250404': '清明', '20250501': '劳动节', '20250502': '劳动节',
            '20250602': '端午', '20251001': '国庆', '20251002': '国庆',
            '20251003': '国庆', '20251006': '国庆', '20251007': '国庆', '20251008': '国庆',

            # 2026年
            '20260101': '元旦',
            '20260129': '春节', '20260130': '春节', '20260131': '春节',
            '20260201': '春节', '20260202': '春节', '20260203': '春节', '20260204': '春节',
            '20260405': '清明', '20260406': '清明',
            '20260501': '劳动节', '20260502': '劳动节', '20260503': '劳动节',
            '20260619': '端午',
            '20260925': '中秋',
            '20261001': '国庆', '20261002': '国庆', '20261003': '国庆',
            '20261004': '国庆', '20261005': '国庆', '20261006': '国庆', '20261007': '国庆',
        }
        return holidays

    def is_trading_day(self, date: Union[str, datetime]) -> bool:
        """
        判断是否为交易日

        A股交易规则：
        1. 周一至周五交易
        2. 周末不交易（即使调休工作日也不交易）
        3. 国家法定节假日不交易
        """
        if isinstance(date, str):
            date = datetime.strptime(date, '%Y-%m-%d')

        date_str = date.strftime('%Y%m%d')
        weekday = date.weekday()  # 0=周一, 5=周六, 6=周日

        # 周末不交易（A股周末从来不开盘）
        if weekday >= 5:
            return False

        # 节假日不交易
        if date_str in self.holidays:
            return False

        return True

    from typing import List, Union
    from datetime import datetime, timedelta



    def get_trading_days(self, start_date: str | datetime,
                         end_date: str | datetime) -> List[str]:
        """获取指定日期范围内的所有交易日"""
        # 统一转换为 datetime
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, '%Y-%m-%d')

        # 确保开始日期不大于结束日期
        if start_date > end_date:
            start_date, end_date = end_date, start_date

        trading_days = []
        current_date = start_date

        while current_date <= end_date:
            if self.is_trading_day(current_date):  # 现在传入 datetime 也没问题
                trading_days.append(current_date.strftime('%Y-%m-%d'))
            current_date += timedelta(days=1)

        return trading_days

    def get_previous_trading_day(self, date: Union[str, datetime]) -> str:
        """获取前一个交易日"""
        if isinstance(date, str):
            date = datetime.strptime(date, '%Y-%m-%d')

        current_date = date - timedelta(days=1)

        while not self.is_trading_day(current_date):
            current_date -= timedelta(days=1)

        return current_date.strftime('%Y-%m-%d')

    def get_next_trading_day(self, date: Union[str, datetime]) -> str:
        """获取后一个交易日"""
        if isinstance(date, str):
            date = datetime.strptime(date, '%Y-%m-%d')

        current_date = date + timedelta(days=1)

        while not self.is_trading_day(current_date):
            current_date += timedelta(days=1)

        return current_date.strftime('%Y-%m-%d')

    def get_trading_days_in_month(self, year: int, month: int) -> List[str]:
        """获取指定月份的所有交易日"""
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year, month, 31)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(days=1)

        return self.get_trading_days(start_date, end_date)

    def get_trading_days_in_year(self, year: int) -> List[str]:
        """获取指定年份的所有交易日"""
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        return self.get_trading_days(start_date, end_date)

    def is_morning_session(self, datetime_obj: datetime) -> bool:
        """判断是否为上午交易时段（9:30-11:30）"""
        time = datetime_obj.time()
        morning_start = datetime.strptime('09:30:00', '%H:%M:%S').time()
        morning_end = datetime.strptime('11:30:00', '%H:%M:%S').time()
        return morning_start <= time <= morning_end

    def is_afternoon_session(self, datetime_obj: datetime) -> bool:
        """判断是否为下午交易时段（13:00-15:00）"""
        time = datetime_obj.time()
        afternoon_start = datetime.strptime('13:00:00', '%H:%M:%S').time()
        afternoon_end = datetime.strptime('15:00:00', '%H:%M:%S').time()
        return afternoon_start <= time <= afternoon_end

    def is_trading_time(self, datetime_obj: datetime) -> bool:
        """判断是否为交易时间（包含集合竞价）"""
        if not self.is_trading_day(datetime_obj):
            return False

        time = datetime_obj.time()

        # 集合竞价时间：9:15-9:25
        auction_start = datetime.strptime('09:15:00', '%H:%M:%S').time()
        auction_end = datetime.strptime('09:25:00', '%H:%M:%S').time()

        # 连续竞价时间
        morning_start = datetime.strptime('09:30:00', '%H:%M:%S').time()
        morning_end = datetime.strptime('11:30:00', '%H:%M:%S').time()
        afternoon_start = datetime.strptime('13:00:00', '%H:%M:%S').time()
        afternoon_end = datetime.strptime('15:00:00', '%H:%M:%S').time()

        return (auction_start <= time <= auction_end or
                morning_start <= time <= morning_end or
                afternoon_start <= time <= afternoon_end)