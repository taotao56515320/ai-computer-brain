"""
AI Computer Brain 日志系统

提供统一的日志记录功能，包括：
- 文件和控制台双重输出
- 不同日志级别的配置
- 性能监控日志
- API调用日志
- 结构化日志记录
- 异常自动记录
"""

import logging
import logging.handlers
import time
import json
import os
from contextlib import contextmanager
from typing import Dict, Any, Optional


def setup_logger(name: str, log_file: str, level: int = logging.INFO,
                max_bytes: int = 10*1024*1024, backup_count: int = 5) -> logging.Logger:
    """
    设置日志器

    Args:
        name: 日志器名称
        log_file: 日志文件路径
        level: 日志级别
        max_bytes: 单个日志文件最大大小
        backup_count: 备份文件数量

    Returns:
        配置好的日志器实例
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 文件处理器（带轮转）
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=max_bytes, backupCount=backup_count, encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_level = level if os.getenv("ENVIRONMENT") != "production" else logging.WARNING
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


@contextmanager
def log_performance(logger: logging.Logger, operation: str):
    """
    性能监控上下文管理器

    Args:
        logger: 日志器实例
        operation: 操作名称
    """
    start_time = time.time()
    try:
        logger.info(f"Starting operation: {operation}")
        yield
        end_time = time.time()
        duration = end_time - start_time
        logger.info(".3f")
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        logger.error(".3f")
        raise


@contextmanager
def log_api_call(logger: logging.Logger, service: str, method: str):
    """
    API调用日志上下文管理器

    Args:
        logger: 日志器实例
        service: 服务名称
        method: 方法名称
    """
    start_time = time.time()
    try:
        logger.info(f"API call started: {service}.{method}")
        yield
        end_time = time.time()
        duration = end_time - start_time
        logger.info(".3f")
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        logger.error(".3f")
        raise


def log_structured(logger: logging.Logger, event_type: str, data: Dict[str, Any],
                  level: int = logging.INFO):
    """
    记录结构化日志

    Args:
        logger: 日志器实例
        event_type: 事件类型
        data: 结构化数据
        level: 日志级别
    """
    message = f"{event_type}: {json.dumps(data, ensure_ascii=False, indent=None)}"
    logger.log(level, message)


def log_error_with_context(logger: logging.Logger, error: Exception,
                          context: Optional[Dict[str, Any]] = None,
                          operation: str = "operation"):
    """
    记录错误及上下文信息

    Args:
        logger: 日志器实例
        error: 异常对象
        context: 上下文信息
        operation: 操作名称
    """
    error_data = {
        "operation": operation,
        "error_type": type(error).__name__,
        "error_message": str(error),
        "context": context or {}
    }

    log_structured(logger, "error_occurred", error_data, logging.ERROR)


def get_logger(name: str) -> logging.Logger:
    """
    获取或创建日志器

    Args:
        name: 日志器名称

    Returns:
        日志器实例
    """
    # 检查是否已存在
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    # 创建默认日志文件路径
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"{name}.log")

    return setup_logger(name, log_file)


# 全局日志器实例
main_logger = get_logger("ai_computer_brain")
doubao_logger = get_logger("doubao_api")
cursor_logger = get_logger("cursor_api")
pc_control_logger = get_logger("pc_control")
mobile_api_logger = get_logger("mobile_api")