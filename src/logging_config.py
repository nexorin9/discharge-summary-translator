"""
日志配置模块
配置日志输出到 logs/app.log 和控制台
"""
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler


# ANSI 颜色码
class ColoredFormatter(logging.Formatter):
    """带颜色的日志格式化器"""

    COLORS = {
        'DEBUG': '\033[36m',     # 青色
        'INFO': '\033[32m',      # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',     # 红色
        'CRITICAL': '\033[35m',  # 紫色
    }
    RESET = '\033[0m'

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logging(log_file="logs/app.log", level=logging.INFO):
    """
    配置日志系统

    Args:
        log_file: 日志文件路径
        level: 日志级别

    Returns:
        logger: 配置好的 logger 实例
    """
    # 创建 logs 目录
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # 获取 logger
    logger = logging.getLogger("discharge_translator")
    logger.setLevel(level)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    # 日志格式
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_formatter = ColoredFormatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )

    # 文件 handler（带日志轮转）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(file_formatter)

    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(console_formatter)

    # 添加 handler
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def get_logger(name=None):
    """
    获取 logger 实例

    Args:
        name: logger 名称，默认为 "discharge_translator"

    Returns:
        logger: logger 实例
    """
    if name:
        return logging.getLogger(f"discharge_translator.{name}")
    return logging.getLogger("discharge_translator")