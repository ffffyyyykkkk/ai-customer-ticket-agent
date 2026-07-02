import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# 日志文件夹
LOG_DIR = Path(__file__).parent / "logs"

# 日志文件
LOG_FILE = LOG_DIR / "app.log"


def create_logger():
    """
    创建项目统一日志记录器。
    """

    # 自动创建logs文件夹
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger = logging.getLogger(
        "customer_ticket_agent"
    )

    logger.setLevel(logging.INFO)

    # 避免模块多次导入后重复添加处理器
    if logger.handlers:
        return logger

    log_format = logging.Formatter(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(filename)s:%(lineno)d | "
        "%(message)s"
    )

    # 写入日志文件
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )

    file_handler.setFormatter(
        log_format
    )

    # 同时在终端显示日志
    console_handler = logging.StreamHandler()

    console_handler.setFormatter(
        log_format
    )

    logger.addHandler(
        file_handler
    )

    logger.addHandler(
        console_handler
    )

    return logger


# 其他文件直接导入这个logger即可
logger = create_logger()


if __name__ == "__main__":

    logger.info(
        "日志模块测试成功。"
    )

    logger.warning(
        "这是一条测试警告。"
    )

    logger.error(
        "这是一条测试错误。"
    )

    print(
        f"日志文件位置：{LOG_FILE}"
    )