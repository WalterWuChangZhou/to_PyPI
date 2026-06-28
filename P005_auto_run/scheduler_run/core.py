"""
定时执行模块 - 可嵌入到主程序中
支持：
1. 在指定时间定时执行
2. 支持交易日判断（只在交易日执行）
3. 支持命令行参数控制
4. 完整的日志记录
"""

import schedule
import time
import logging
import sys
from datetime import datetime, timedelta
from cn_stock_trading_days import trading_calendar
trading_calendar.TradingCalendar()

# ==================== 定时配置 ====================
SCHEDULE_CONFIG = {
    'time': '11:00',  # 每天执行时间
    'run_on_weekends': False,  # 是否在周末执行（False=只在交易日执行）
    'max_retries': 3,  # 执行失败最大重试次数
    'retry_delay': 300,  # 重试间隔（秒），5分钟
    'log_file': 'scheduler.log'
}


# ==================== 日志配置 ====================
def setup_logger(name='Scheduler'):
    """配置日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 如果已经有处理器，不重复添加
    if logger.handlers:
        return logger

    # 文件处理器
    file_handler = logging.FileHandler(SCHEDULE_CONFIG['log_file'], encoding='utf-8')
    file_handler.setLevel(logging.INFO)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # 格式化
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# ==================== 定时任务管理器 ====================
class TaskScheduler:
    def __init__(self, task_func, config=None):
        """
        初始化定时任务管理器

        Args:
            task_func: 要执行的任务函数（无参数）
            config: 配置字典，覆盖默认配置
        """
        self.task_func = task_func
        self.logger = setup_logger('TaskScheduler')
        self.running = False

        # 更新配置
        if config:
            SCHEDULE_CONFIG.update(config)

        self.time = SCHEDULE_CONFIG['time']
        self.run_on_weekends = SCHEDULE_CONFIG['run_on_weekends']
        self.max_retries = SCHEDULE_CONFIG['max_retries']
        self.retry_delay = SCHEDULE_CONFIG['retry_delay']

    def is_trading_day(self, date=None):
        """判断是否为交易日（周一到周五）"""
        if date is None:
            date = datetime.now()
        # 周一=0, 周日=6
        return date.weekday() < 5


    def execute_task(self):
        """执行任务（带重试机制）"""
        task_name = self.task_func.__name__ if hasattr(self.task_func, '__name__') else 'Task'

        # 检查是否在周末执行
        if not self.run_on_weekends and not self.is_trading_day():
            self.logger.info(f"Skipped: Not a trading day (weekend)")
            return False

        # 执行任务
        for attempt in range(1, self.max_retries + 1):
            try:
                self.logger.info(f"Executing {task_name} (Attempt {attempt}/{self.max_retries})")
                self.task_func()
                self.logger.info(f"✅ {task_name} completed successfully")
                return True

            except Exception as e:
                self.logger.error(f"❌ {task_name} failed (Attempt {attempt}/{self.max_retries}): {e}")

                if attempt < self.max_retries:
                    self.logger.info(f"Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    self.logger.error(f"❌ {task_name} failed after {self.max_retries} attempts")
                    return False

        return False

    def start(self, immediate=False):
        """
        启动定时任务

        Args:
            immediate: 是否立即执行一次（启动后马上执行）
        """
        if self.running:
            self.logger.warning("Scheduler is already running")
            return

        self.running = True

        # 设置定时任务
        schedule.every().day.at(self.time).do(self.execute_task)

        # 立即执行一次
        if immediate:
            self.logger.info("Executing task immediately...")
            self.execute_task()

        # 显示启动信息
        self.logger.info("=" * 60)
        self.logger.info(f"🔄 Scheduler started")
        self.logger.info(f"⏰ Scheduled time: {self.time}")
        self.logger.info(f"📅 Run on weekends: {self.run_on_weekends}")
        self.logger.info(f"🔄 Max retries: {self.max_retries}")
        self.logger.info("=" * 60)

        # 主循环
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(30)  # 每30秒检查一次
        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
            self.stop()
        except Exception as e:
            self.logger.error(f"Scheduler error: {e}")
            self.stop()

    def stop(self):
        """停止定时任务"""
        self.running = False
        self.logger.info("Scheduler stopped")

    def run_once(self):
        """手动运行一次任务"""
        self.logger.info("Manual execution started")
        return self.execute_task()


# ==================== 辅助函数 ====================
def run_with_scheduler(task_func, mode='auto', schedule_time='17:30', immediate=True):
    """
    便捷函数：根据模式运行任务

    Args:
        task_func: 要执行的任务函数
        mode: 'auto' - 自动判断, 'once' - 只运行一次, 'schedule' - 定时运行
        schedule_time: 定时执行时间
        immediate: 定时模式启动时是否立即执行
    """
    # 创建调度器
    scheduler = TaskScheduler(
        task_func,
        config={'time': schedule_time}
    )

    # 判断运行模式
    if mode == 'once' or (mode == 'auto' and '--once' in sys.argv):
        # 只运行一次
        scheduler.run_once()

    elif mode == 'schedule' or (mode == 'auto' and '--schedule' in sys.argv):
        # 定时运行
        scheduler.start(immediate=immediate)

    else:
        # 默认：如果带--schedule参数就定时，否则运行一次
        if '--schedule' in sys.argv:
            scheduler.start(immediate=immediate)
        else:
            scheduler.run_once()


# ==================== 使用示例 ====================
if __name__ == "__main__":
    """
    独立测试模块
    """


    # 示例任务函数
    def my_collector_task():
        """你的数据采集函数"""
        print(f"[{datetime.now()}] 执行数据采集任务...")
        # 在这里调用你的数据采集代码
        # 例如: collector = FundDataCollector(); collector.run()
        time.sleep(2)
        print(f"[{datetime.now()}] 采集完成")


    # 方式1：直接使用
    scheduler = TaskScheduler(my_collector_task)
    scheduler.start(immediate=True)

    # 方式2：使用便捷函数
    # run_with_scheduler(
    #     my_collector_task,
    #     mode='auto',  # 'auto', 'once', 'schedule'
    #     schedule_time='17:30',
    #     immediate=True
    # )