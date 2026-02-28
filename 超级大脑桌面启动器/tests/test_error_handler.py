"""
错误处理模块测试用例

测试覆盖：
- 错误信息获取和格式化
- 异常分类和处理
- 用户友好错误消息生成
- 错误上下文记录
"""

import pytest
from unittest.mock import Mock, patch
import sys
import os

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestErrorHandler:
    """错误处理器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.error_handler import error_handler, ErrorCategory, ErrorSeverity
        self.error_handler = error_handler
        self.ErrorCategory = ErrorCategory
        self.ErrorSeverity = ErrorSeverity

    @pytest.mark.unit
    def test_get_error_info_known_code(self):
        """测试获取已知错误代码的信息"""
        error_info = self.error_handler.get_error_info("API_001")

        assert error_info is not None
        assert error_info.code == "API_001"
        assert error_info.category == self.ErrorCategory.API
        assert error_info.severity == self.ErrorSeverity.HIGH
        assert "豆包API调用失败" in error_info.message
        assert "AI助手服务暂时不可用" in error_info.user_message
        assert len(error_info.suggestions) > 0

    @pytest.mark.unit
    def test_get_error_info_unknown_code(self):
        """测试获取未知错误代码的信息"""
        error_info = self.error_handler.get_error_info("UNKNOWN_ERROR")

        assert error_info is not None
        assert error_info.code == "UNKNOWN"
        assert error_info.category == self.ErrorCategory.UNKNOWN
        assert "未知错误" in error_info.message

    @pytest.mark.unit
    def test_classify_error_network(self):
        """测试网络异常分类"""
        from requests.exceptions import ConnectionError, Timeout

        assert self.error_handler.classify_error(ConnectionError()) == "NET_001"
        assert self.error_handler.classify_error(Timeout()) == "NET_001"

    @pytest.mark.unit
    def test_classify_error_filesystem(self):
        """测试文件系统异常分类"""
        assert self.error_handler.classify_error(FileNotFoundError()) == "FS_002"
        assert self.error_handler.classify_error(PermissionError()) == "PERM_001"

    @pytest.mark.unit
    def test_classify_error_unknown(self):
        """测试未知异常分类"""
        assert self.error_handler.classify_error(ValueError()) == "UNKNOWN"

    @pytest.mark.unit
    def test_handle_error_with_context(self):
        """测试带上下文的错误处理"""
        test_exception = ValueError("测试错误")
        context = {"operation": "test_op", "param": "test_value"}

        error_info = self.error_handler.handle_error(test_exception, "test_operation", context)

        assert error_info is not None
        assert error_info.context == context
        assert error_info.code == "UNKNOWN"  # ValueError被归类为未知错误

    @pytest.mark.unit
    def test_format_user_message(self):
        """测试用户友好错误消息格式化"""
        error_info = self.error_handler.get_error_info("API_001")

        message = self.error_handler.format_user_message(error_info)

        assert "❌" in message
        assert "AI助手服务暂时不可用" in message
        assert "💡 建议解决方案:" in message
        assert len(message.split('\n')) > 3  # 有多行内容

    @pytest.mark.unit
    def test_format_user_message_recoverable(self):
        """测试可恢复错误的格式化"""
        error_info = self.error_handler.get_error_info("API_001")
        message = self.error_handler.format_user_message(error_info)

        # 可恢复错误不应该包含严重错误提示
        assert "⚠️" not in message or "重启" not in message

    @pytest.mark.unit
    def test_format_user_message_critical(self):
        """测试严重错误的格式化"""
        error_info = self.error_handler.get_error_info("SYS_001")
        message = self.error_handler.format_user_message(error_info)

        # 严重错误应该包含重启提示
        assert "⚠️" in message

    @pytest.mark.unit
    def test_error_codes_completeness(self):
        """测试错误代码的完整性"""
        # 确保所有错误代码都有对应的信息
        for code in ["API_001", "NET_001", "FS_001", "PROC_001", "CFG_001", "PERM_001", "VAL_001", "SYS_001"]:
            error_info = self.error_handler.get_error_info(code)
            assert error_info is not None
            assert error_info.code == code
            assert error_info.message
            assert error_info.user_message
            assert len(error_info.suggestions) > 0

    @pytest.mark.unit
    def test_error_severity_levels(self):
        """测试错误严重程度分级"""
        low_error = self.error_handler.get_error_info("VAL_001")  # 输入验证错误
        high_error = self.error_handler.get_error_info("API_001")  # API调用失败
        critical_error = self.error_handler.get_error_info("SYS_001")  # 系统错误

        assert low_error.severity == self.ErrorSeverity.LOW
        assert high_error.severity == self.ErrorSeverity.HIGH
        assert critical_error.severity == self.ErrorSeverity.CRITICAL

    @pytest.mark.unit
    def test_error_categories(self):
        """测试错误分类"""
        api_error = self.error_handler.get_error_info("API_001")
        net_error = self.error_handler.get_error_info("NET_001")
        fs_error = self.error_handler.get_error_info("FS_001")

        assert api_error.category == self.ErrorCategory.API
        assert net_error.category == self.ErrorCategory.NETWORK
        assert fs_error.category == self.ErrorCategory.FILE_SYSTEM


class TestErrorHelperFunctions:
    """错误处理辅助函数测试类"""

    @pytest.mark.unit
    def test_handle_api_error(self):
        """测试API错误处理函数"""
        from src.error_handler import handle_api_error

        test_exception = Exception("API调用失败")

        result = handle_api_error(test_exception, "doubao", "test_call")

        assert isinstance(result, str)
        assert "❌" in result
        assert "建议解决方案:" in result

    @pytest.mark.unit
    def test_handle_filesystem_error(self):
        """测试文件系统错误处理函数"""
        from src.error_handler import handle_filesystem_error

        test_exception = FileNotFoundError("文件不存在")

        result = handle_filesystem_error(test_exception, "read_file", "/test/path")

        assert isinstance(result, str)
        assert "❌" in result
        assert "建议解决方案:" in result

    @pytest.mark.unit
    def test_handle_process_error(self):
        """测试进程错误处理函数"""
        from src.error_handler import handle_process_error

        test_exception = Exception("进程启动失败")

        result = handle_process_error(test_exception, "start_app", "notepad")

        assert isinstance(result, str)
        assert "❌" in result
        assert "建议解决方案:" in result