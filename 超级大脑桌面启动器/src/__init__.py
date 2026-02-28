"""
AI Computer Brain - 超级大脑桌面启动器

一款本地部署的AI全自动控制大脑程序
"""

__version__ = "0.1.0"
__author__ = "AI Assistant"

# 导出主要日志器
from .logging_config import main_logger, doubao_logger, cursor_logger, pc_control_logger, mobile_api_logger

# 导出插件系统
from .plugin_system import plugin_manager, PluginInterface, PluginManager

__all__ = [
    'main_logger',
    'doubao_logger',
    'cursor_logger',
    'pc_control_logger',
    'mobile_api_logger',
    'plugin_manager',
    'PluginInterface',
    'PluginManager'
]