"""
AI Computer Brain 错误处理模块

提供统一的错误分类、处理和用户反馈机制。
"""

import os
import sys
from enum import Enum
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from .logging_config import main_logger, log_error_with_context


class ErrorCategory(Enum):
    """错误分类枚举"""
    NETWORK = "network"          # 网络连接错误
    API = "api"                  # API调用错误
    FILE_SYSTEM = "filesystem"   # 文件系统错误
    PROCESS = "process"          # 进程管理错误
    CONFIGURATION = "config"     # 配置错误
    PERMISSION = "permission"    # 权限错误
    VALIDATION = "validation"    # 输入验证错误
    SYSTEM = "system"            # 系统级别错误
    UNKNOWN = "unknown"          # 未知错误


class ErrorSeverity(Enum):
    """错误严重程度"""
    LOW = "low"          # 低严重程度，不影响主要功能
    MEDIUM = "medium"    # 中等严重程度，部分功能受影响
    HIGH = "high"        # 高严重程度，主要功能无法使用
    CRITICAL = "critical"  # 严重错误，系统无法继续运行


@dataclass
class ErrorInfo:
    """错误信息数据类"""
    category: ErrorCategory
    severity: ErrorSeverity
    code: str
    message: str
    user_message: str
    suggestions: List[str]
    context: Optional[Dict[str, Any]] = None
    recoverable: bool = True


class ErrorHandler:
    """统一错误处理器"""

    def __init__(self):
        self.error_codes = self._initialize_error_codes()

    def _initialize_error_codes(self) -> Dict[str, ErrorInfo]:
        """初始化错误代码映射"""
        return {
            # 网络相关错误
            "NET_001": ErrorInfo(
                category=ErrorCategory.NETWORK,
                severity=ErrorSeverity.HIGH,
                code="NET_001",
                message="网络连接失败",
                user_message="网络连接出现问题，请检查网络连接",
                suggestions=[
                    "检查网络连接是否正常",
                    "确认防火墙设置",
                    "尝试重启网络服务"
                ]
            ),

            # API相关错误
            "API_001": ErrorInfo(
                category=ErrorCategory.API,
                severity=ErrorSeverity.HIGH,
                code="API_001",
                message="豆包API调用失败",
                user_message="AI助手服务暂时不可用",
                suggestions=[
                    "检查API密钥是否正确配置",
                    "确认网络连接正常",
                    "稍后重试或联系技术支持"
                ]
            ),

            "API_002": ErrorInfo(
                category=ErrorCategory.API,
                severity=ErrorSeverity.HIGH,
                code="API_002",
                message="Cursor API调用失败",
                user_message="代码生成服务暂时不可用",
                suggestions=[
                    "确保Cursor已正确安装并启动",
                    "检查本地API服务是否开启",
                    "重启Cursor应用程序"
                ]
            ),

            "API_003": ErrorInfo(
                category=ErrorCategory.API,
                severity=ErrorSeverity.MEDIUM,
                code="API_003",
                message="API响应超时",
                user_message="服务响应较慢，请稍候",
                suggestions=[
                    "等待一段时间后重试",
                    "检查网络连接质量",
                    "考虑简化指令内容"
                ]
            ),

            # 文件系统错误
            "FS_001": ErrorInfo(
                category=ErrorCategory.FILE_SYSTEM,
                severity=ErrorSeverity.MEDIUM,
                code="FS_001",
                message="文件保存失败",
                user_message="无法保存生成的文件",
                suggestions=[
                    "检查磁盘空间是否充足",
                    "确认保存路径权限设置",
                    "选择其他保存位置"
                ]
            ),

            "FS_002": ErrorInfo(
                category=ErrorCategory.FILE_SYSTEM,
                severity=ErrorSeverity.MEDIUM,
                code="FS_002",
                message="文件不存在",
                user_message="指定的文件不存在",
                suggestions=[
                    "检查文件路径是否正确",
                    "确认文件是否已被删除",
                    "重新选择文件"
                ]
            ),

            # 进程管理错误
            "PROC_001": ErrorInfo(
                category=ErrorCategory.PROCESS,
                severity=ErrorSeverity.MEDIUM,
                code="PROC_001",
                message="软件启动失败",
                user_message="无法启动指定的软件",
                suggestions=[
                    "检查软件安装路径是否正确",
                    "确认软件文件是否存在",
                    "检查是否有足够的系统权限"
                ]
            ),

            "PROC_002": ErrorInfo(
                category=ErrorCategory.PROCESS,
                severity=ErrorSeverity.LOW,
                code="PROC_002",
                message="进程终止失败",
                user_message="软件关闭过程遇到问题",
                suggestions=[
                    "手动关闭相关进程",
                    "检查是否有残留进程",
                    "重启系统清理进程"
                ]
            ),

            # 配置错误
            "CFG_001": ErrorInfo(
                category=ErrorCategory.CONFIGURATION,
                severity=ErrorSeverity.HIGH,
                code="CFG_001",
                message="配置文件错误",
                user_message="系统配置出现问题",
                suggestions=[
                    "检查配置文件格式是否正确",
                    "确认所有必需的配置项都已设置",
                    "参考文档重新配置系统"
                ]
            ),

            # 权限错误
            "PERM_001": ErrorInfo(
                category=ErrorCategory.PERMISSION,
                severity=ErrorSeverity.MEDIUM,
                code="PERM_001",
                message="权限不足",
                user_message="操作权限不足",
                suggestions=[
                    "以管理员身份运行程序",
                    "检查文件/文件夹权限设置",
                    "修改安全策略设置"
                ]
            ),

            # 输入验证错误
            "VAL_001": ErrorInfo(
                category=ErrorCategory.VALIDATION,
                severity=ErrorSeverity.LOW,
                code="VAL_001",
                message="输入参数无效",
                user_message="输入的内容不符合要求",
                suggestions=[
                    "检查输入格式是否正确",
                    "确认内容长度是否合适",
                    "参考使用说明重新输入"
                ]
            ),

            # 系统错误
            "SYS_001": ErrorInfo(
                category=ErrorCategory.SYSTEM,
                severity=ErrorSeverity.CRITICAL,
                code="SYS_001",
                message="系统资源不足",
                user_message="系统资源不足，无法继续运行",
                suggestions=[
                    "关闭其他应用程序释放资源",
                    "增加系统内存",
                    "清理磁盘空间"
                ],
                recoverable=False
            )
        }

    def get_error_info(self, error_code: str, context: Optional[Dict[str, Any]] = None) -> ErrorInfo:
        """
        根据错误代码获取错误信息

        Args:
            error_code (str): 错误代码
            context (Optional[Dict[str, Any]]): 错误上下文信息

        Returns:
            ErrorInfo: 错误信息对象
        """
        if error_code in self.error_codes:
            error_info = self.error_codes[error_code]
            if context:
                error_info.context = context
            return error_info

        # 返回通用未知错误
        return ErrorInfo(
            category=ErrorCategory.UNKNOWN,
            severity=ErrorSeverity.MEDIUM,
            code="UNKNOWN",
            message=f"未知错误: {error_code}",
            user_message="发生未知错误，请查看日志了解详情",
            suggestions=[
                "查看系统日志了解详细错误信息",
                "重试操作",
                "联系技术支持"
            ],
            context=context
        )

    def classify_error(self, exception: Exception) -> str:
        """
        根据异常类型分类错误

        Args:
            exception (Exception): 异常对象

        Returns:
            str: 错误代码
        """
        exception_type = type(exception).__name__

        # 网络相关异常
        if exception_type in ['ConnectionError', 'Timeout', 'ConnectTimeout', 'ReadTimeout']:
            return "NET_001"

        # 文件系统异常
        elif exception_type in ['FileNotFoundError', 'PermissionError', 'IsADirectoryError']:
            if isinstance(exception, PermissionError):
                return "PERM_001"
            else:
                return "FS_002"

        # 系统资源异常
        elif exception_type in ['MemoryError', 'OSError']:
            return "SYS_001"

        # 其他异常归类为未知错误
        else:
            return "UNKNOWN"

    def handle_error(self, exception: Exception, operation: str = "operation",
                    context: Optional[Dict[str, Any]] = None) -> ErrorInfo:
        """
        处理异常并返回错误信息

        Args:
            exception (Exception): 异常对象
            operation (str): 操作名称
            context (Optional[Dict[str, Any]]): 错误上下文

        Returns:
            ErrorInfo: 处理后的错误信息
        """
        error_code = self.classify_error(exception)

        # 记录错误日志
        log_error_with_context(
            main_logger,
            exception,
            {
                "operation": operation,
                "error_code": error_code,
                **(context or {})
            }
        )

        error_info = self.get_error_info(error_code, context)
        return error_info

    def format_user_message(self, error_info: ErrorInfo) -> str:
        """
        格式化用户友好的错误消息

        Args:
            error_info (ErrorInfo): 错误信息

        Returns:
            str: 格式化的用户消息
        """
        message_parts = [
            f"❌ {error_info.user_message}",
            "",
            "💡 建议解决方案:"
        ]

        for i, suggestion in enumerate(error_info.suggestions, 1):
            message_parts.append(f"   {i}. {suggestion}")

        if not error_info.recoverable:
            message_parts.append("")
            message_parts.append("⚠️  此错误可能需要重启系统或重新安装软件")

        return "\n".join(message_parts)


# 全局错误处理器实例
error_handler = ErrorHandler()


def handle_api_error(exception: Exception, service: str, operation: str = "api_call") -> str:
    """
    处理API相关错误

    Args:
        exception (Exception): 异常对象
        service (str): 服务名称
        operation (str): 操作名称

    Returns:
        str: 用户友好的错误消息
    """
    context = {"service": service, "api_operation": operation}
    error_info = error_handler.handle_error(exception, operation, context)

    # 根据服务类型调整错误代码
    if service == "doubao":
        error_info.code = "API_001"
    elif service == "cursor":
        error_info.code = "API_002"

    return error_handler.format_user_message(error_info)


def handle_filesystem_error(exception: Exception, operation: str, file_path: Optional[str] = None) -> str:
    """
    处理文件系统相关错误

    Args:
        exception (Exception): 异常对象
        operation (str): 操作名称
        file_path (Optional[str]): 文件路径

    Returns:
        str: 用户友好的错误消息
    """
    context = {"file_operation": operation, "file_path": file_path}
    error_info = error_handler.handle_error(exception, operation, context)
    return error_handler.format_user_message(error_info)


def handle_process_error(exception: Exception, operation: str, process_name: Optional[str] = None) -> str:
    """
    处理进程管理相关错误

    Args:
        exception (Exception): 异常对象
        operation (str): 操作名称
        process_name (Optional[str]): 进程名称

    Returns:
        str: 用户友好的错误消息
    """
    context = {"process_operation": operation, "process_name": process_name}
    error_info = error_handler.handle_error(exception, operation, context)
    return error_handler.format_user_message(error_info)