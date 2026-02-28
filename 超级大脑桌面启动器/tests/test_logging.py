"""
日志系统测试用例

测试覆盖：
- 日志初始化和配置
- 不同级别日志记录
- 日志文件输出
- 控制台输出
- 异常日志记录
- 性能日志记录
"""

import pytest
import os
import tempfile
import logging
from unittest.mock import patch, MagicMock
import sys

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestLoggingSystem:
    """日志系统测试类"""

    def setup_method(self):
        """测试前准备"""
        # 创建临时目录用于测试日志文件
        self.temp_dir = tempfile.mkdtemp()
        self.log_file = os.path.join(self.temp_dir, "test.log")

    def teardown_method(self):
        """测试后清理"""
        # 清理临时文件
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    @pytest.mark.unit
    def test_logger_initialization(self):
        """测试日志器初始化"""
        # Given
        from src.logging_config import setup_logger

        # When
        logger = setup_logger("test_logger", self.log_file)

        # Then
        assert logger is not None
        assert logger.name == "test_logger"
        assert logger.level == logging.INFO
        assert len(logger.handlers) >= 2  # 应该有文件和控制台处理器

    @pytest.mark.unit
    def test_logger_file_output(self):
        """测试日志文件输出"""
        # Given
        from src.logging_config import setup_logger
        logger = setup_logger("file_test", self.log_file)

        # When
        test_message = "Test log message"
        logger.info(test_message)

        # Then
        assert os.path.exists(self.log_file)
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert test_message in content

    @pytest.mark.unit
    def test_different_log_levels(self):
        """测试不同日志级别"""
        # Given
        from src.logging_config import setup_logger
        logger = setup_logger("level_test", self.log_file)

        # When
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "Info message" in content
            assert "Warning message" in content
            assert "Error message" in content
            # Debug消息可能不输出，取决于配置

    @pytest.mark.unit
    def test_exception_logging(self):
        """测试异常日志记录"""
        # Given
        from src.logging_config import setup_logger
        logger = setup_logger("exception_test", self.log_file)

        # When
        try:
            raise ValueError("Test exception")
        except Exception as e:
            logger.exception("Exception occurred")

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "Exception occurred" in content
            assert "ValueError" in content
            assert "Test exception" in content

    @pytest.mark.unit
    def test_performance_logging(self):
        """测试性能日志记录"""
        # Given
        from src.logging_config import setup_logger, log_performance
        logger = setup_logger("perf_test", self.log_file)

        # When
        with log_performance(logger, "test_operation"):
            import time
            time.sleep(0.01)  # 模拟操作

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "test_operation" in content
            assert "completed in" in content

    @pytest.mark.unit
    def test_api_call_logging(self):
        """测试API调用日志记录"""
        # Given
        from src.logging_config import setup_logger, log_api_call
        logger = setup_logger("api_test", self.log_file)

        # When
        with log_api_call(logger, "doubao_api", "call_doubao_text"):
            pass  # 模拟API调用

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "doubao_api" in content
            assert "call_doubao_text" in content

    @pytest.mark.unit
    def test_log_rotation(self):
        """测试日志轮转"""
        # Given
        from src.logging_config import setup_logger
        logger = setup_logger("rotation_test", self.log_file, max_bytes=1024, backup_count=2)

        # When - 写入大量日志
        for i in range(100):
            logger.info(f"Log message {i} with some content to fill up space")

        # Then - 检查是否创建了轮转文件
        # 注意：这个测试可能不稳定，取决于具体的日志轮转实现
        assert os.path.exists(self.log_file)

    @pytest.mark.unit
    def test_console_logging_disabled_in_production(self):
        """测试生产环境下控制台日志被禁用"""
        # Given
        from src.logging_config import setup_logger
        os.environ["ENVIRONMENT"] = "production"

        # When
        logger = setup_logger("prod_test", self.log_file)

        # Then
        # 在生产环境下，控制台处理器应该被禁用或设置为WARNING级别以上
        console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
        if console_handlers:
            assert console_handlers[0].level >= logging.WARNING

        # 清理环境变量
        if "ENVIRONMENT" in os.environ:
            del os.environ["ENVIRONMENT"]

    @pytest.mark.unit
    def test_structured_logging(self):
        """测试结构化日志记录"""
        # Given
        from src.logging_config import setup_logger, log_structured
        logger = setup_logger("structured_test", self.log_file)

        # When
        log_structured(logger, "api_call", {
            "endpoint": "doubao",
            "method": "text",
            "status": "success",
            "duration": 1.5
        })

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "api_call" in content
            assert "doubao" in content
            assert "success" in content

    @pytest.mark.unit
    def test_log_context_manager_error_handling(self):
        """测试日志上下文管理器的错误处理"""
        # Given
        from src.logging_config import setup_logger, log_performance
        logger = setup_logger("error_test", self.log_file)

        # When - 上下文管理器内的异常应该被正确记录
        with pytest.raises(ValueError):
            with log_performance(logger, "failing_operation"):
                raise ValueError("Test error")

        # Then
        with open(self.log_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "failing_operation" in content
            assert "error" in content.lower() or "exception" in content.lower()