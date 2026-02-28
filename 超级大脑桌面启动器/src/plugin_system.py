"""
AI Computer Brain 插件系统

提供插件架构支持：
- 插件接口定义
- 插件生命周期管理
- 插件安全验证
- 插件配置管理
- 插件通信机制
"""

import os
import sys
import importlib.util
import hashlib
import inspect
from typing import Dict, Any, List, Optional, Callable, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
import json

from .logging_config import main_logger, log_performance
from .error_handler import error_handler


@dataclass
class PluginInfo:
    """插件信息"""
    name: str
    version: str
    description: str
    author: str = ""
    dependencies: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    file_path: Optional[str] = None
    checksum: Optional[str] = None


class PluginInterface(ABC):
    """插件接口基类"""

    # 插件基本信息（子类必须定义）
    name: str = ""
    version: str = ""
    description: str = ""
    author: str = ""
    dependencies: List[str] = []
    permissions: List[str] = []

    def __init__(self):
        self._config: Dict[str, Any] = {}
        self._manager: Optional['PluginManager'] = None
        self._loaded: bool = False

    @property
    def config(self) -> Dict[str, Any]:
        """获取插件配置"""
        return self._config.copy()

    @property
    def is_loaded(self) -> bool:
        """检查插件是否已加载"""
        return self._loaded

    @abstractmethod
    def on_load(self) -> bool:
        """
        插件加载时调用

        Returns:
            bool: 加载是否成功
        """
        pass

    @abstractmethod
    def on_unload(self) -> bool:
        """
        插件卸载时调用

        Returns:
            bool: 卸载是否成功
        """
        pass

    def configure(self, config: Dict[str, Any]) -> bool:
        """
        配置插件

        Args:
            config: 配置字典

        Returns:
            bool: 配置是否成功
        """
        try:
            self._config.update(config)
            main_logger.info(f"插件 {self.name} 配置更新: {config}")
            return True
        except Exception as e:
            main_logger.error(f"插件 {self.name} 配置失败: {e}")
            return False

    def get_commands(self) -> List[str]:
        """
        获取插件支持的命令列表

        Returns:
            List[str]: 命令名称列表
        """
        return []

    def execute_command(self, command: str, args: Any) -> Any:
        """
        执行插件命令

        Args:
            command: 命令名称
            args: 命令参数

        Returns:
            执行结果
        """
        return None

    def get_status(self) -> Dict[str, Any]:
        """
        获取插件状态

        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "name": self.name,
            "version": self.version,
            "loaded": self._loaded,
            "config_keys": list(self._config.keys())
        }

    def on_event(self, event_type: str, data: Dict[str, Any]) -> bool:
        """
        事件处理方法

        Args:
            event_type: 事件类型
            data: 事件数据

        Returns:
            bool: 处理是否成功
        """
        return True

    def emit_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """
        发送事件到插件管理器

        Args:
            event_type: 事件类型
            data: 事件数据
        """
        if self._manager:
            self._manager.emit_event(event_type, data, self.name)


class PluginSecurityValidator:
    """插件安全验证器"""

    # 禁止的模块列表
    FORBIDDEN_MODULES = {
        'os', 'sys', 'subprocess', 'shutil', 'socket', 'urllib',
        'http', 'ftplib', 'smtplib', 'imaplib', 'poplib',
        'sqlite3', 'psycopg2', 'pymongo', 'redis'
    }

    # 禁止的函数列表
    FORBIDDEN_FUNCTIONS = {
        'exec', 'eval', 'compile', '__import__',
        'open', 'file', 'input', 'raw_input'
    }

    @staticmethod
    def validate_plugin_code(code: str) -> Tuple[bool, Optional[str]]:
        """
        验证插件代码安全性

        Args:
            code: 插件代码字符串

        Returns:
            Tuple[bool, Optional[str]]: (是否安全, 错误信息)
        """
        try:
            # 检查禁止的import语句
            lines = code.split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('import ') or line.startswith('from '):
                    for forbidden in PluginSecurityValidator.FORBIDDEN_MODULES:
                        if forbidden in line:
                            return False, f"禁止导入模块: {forbidden}"

            # 检查禁止的函数调用
            for func in PluginSecurityValidator.FORBIDDEN_FUNCTIONS:
                if f"{func}(" in code:
                    return False, f"禁止使用函数: {func}"

            # 检查危险的系统操作
            dangerous_patterns = [
                'os.system', 'subprocess.call', 'subprocess.run',
                'shutil.rmtree', 'os.remove', 'os.unlink',
                '__builtins__', 'globals()', 'locals()'
            ]

            for pattern in dangerous_patterns:
                if pattern in code:
                    return False, f"检测到危险操作: {pattern}"

            return True, None

        except Exception as e:
            return False, f"代码验证异常: {str(e)}"


class PluginManager:
    """插件管理器"""

    def __init__(self, plugin_dirs: Optional[List[str]] = None,
                 config_file: Optional[str] = None):
        """
        初始化插件管理器

        Args:
            plugin_dirs: 插件目录列表
            config_file: 插件配置文件路径
        """
        self.plugin_dirs = plugin_dirs or [os.path.join(os.path.dirname(__file__), "plugins")]
        self.config_file = config_file or os.path.join(os.path.dirname(__file__), "plugin_config.json")

        self.plugins: Dict[str, PluginInfo] = {}  # 已发现的插件
        self.loaded_plugins: Dict[str, PluginInterface] = {}  # 已加载的插件
        self.event_listeners: Dict[str, List[Callable]] = {}  # 事件监听器

        self.security_validator = PluginSecurityValidator()

        # 确保插件目录存在
        for plugin_dir in self.plugin_dirs:
            os.makedirs(plugin_dir, exist_ok=True)

        # 加载配置
        self._load_config()

        main_logger.info(f"插件管理器初始化完成，插件目录: {self.plugin_dirs}")

    def _load_config(self) -> None:
        """加载插件配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)

                # 恢复插件配置
                for plugin_name, plugin_config in config.get('plugins', {}).items():
                    if plugin_name in self.loaded_plugins:
                        self.loaded_plugins[plugin_name].configure(plugin_config)

                main_logger.info("插件配置加载完成")

            except Exception as e:
                main_logger.error(f"插件配置加载失败: {e}")

    def _save_config(self) -> None:
        """保存插件配置"""
        try:
            config = {
                'plugins': {}
            }

            for name, plugin in self.loaded_plugins.items():
                config['plugins'][name] = plugin.config

            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)

            main_logger.debug("插件配置保存完成")

        except Exception as e:
            main_logger.error(f"插件配置保存失败: {e}")

    def discover_plugins(self) -> Dict[str, PluginInfo]:
        """
        发现所有可用插件

        Returns:
            Dict[str, PluginInfo]: 插件信息字典
        """
        self.plugins.clear()

        for plugin_dir in self.plugin_dirs:
            if not os.path.exists(plugin_dir):
                continue

            for file_path in Path(plugin_dir).glob("*.py"):
                try:
                    plugin_info = self._analyze_plugin_file(str(file_path))
                    if plugin_info:
                        self.plugins[plugin_info.name] = plugin_info
                        main_logger.info(f"发现插件: {plugin_info.name} v{plugin_info.version}")

                except Exception as e:
                    main_logger.warning(f"插件文件分析失败 {file_path}: {e}")

        main_logger.info(f"插件发现完成，共找到 {len(self.plugins)} 个插件")
        return self.plugins.copy()

    def _analyze_plugin_file(self, file_path: str) -> Optional[PluginInfo]:
        """
        分析插件文件

        Args:
            file_path: 插件文件路径

        Returns:
            Optional[PluginInfo]: 插件信息
        """
        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            # 安全验证
            is_safe, error_msg = self.security_validator.validate_plugin_code(code)
            if not is_safe:
                main_logger.warning(f"插件安全验证失败 {file_path}: {error_msg}")
                return None

            # 计算校验和
            checksum = hashlib.md5(code.encode()).hexdigest()

            # 解析插件信息
            spec = importlib.util.spec_from_file_location("temp_plugin", file_path)
            if not spec or not spec.loader:
                return None

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # 查找插件类
            plugin_class = None
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and
                    issubclass(obj, PluginInterface) and
                    obj != PluginInterface):
                    plugin_class = obj
                    break

            if not plugin_class:
                main_logger.warning(f"未找到插件类: {file_path}")
                return None

            # 创建插件信息
            plugin_info = PluginInfo(
                name=getattr(plugin_class, 'name', ''),
                version=getattr(plugin_class, 'version', ''),
                description=getattr(plugin_class, 'description', ''),
                author=getattr(plugin_class, 'author', ''),
                dependencies=getattr(plugin_class, 'dependencies', []),
                permissions=getattr(plugin_class, 'permissions', []),
                file_path=file_path,
                checksum=checksum
            )

            # 验证必需字段
            if not plugin_info.name or not plugin_info.version:
                main_logger.warning(f"插件缺少必需字段: {file_path}")
                return None

            return plugin_info

        except Exception as e:
            main_logger.error(f"插件文件分析异常 {file_path}: {e}")
            return None

    @log_performance(main_logger, "plugin_loading")
    def load_plugin(self, plugin_name: str, config: Optional[Dict[str, Any]] = None) -> bool:
        """
        加载插件

        Args:
            plugin_name: 插件名称
            config: 插件配置

        Returns:
            bool: 加载是否成功
        """
        try:
            # 检查插件是否已发现
            if plugin_name not in self.plugins:
                main_logger.error(f"插件未发现: {plugin_name}")
                return False

            plugin_info = self.plugins[plugin_name]

            # 检查依赖
            for dep in plugin_info.dependencies:
                if dep not in self.loaded_plugins:
                    main_logger.error(f"插件依赖未满足: {plugin_name} -> {dep}")
                    return False

            # 动态加载插件模块
            spec = importlib.util.spec_from_file_location(plugin_name, plugin_info.file_path)
            if not spec or not spec.loader:
                main_logger.error(f"无法创建模块规格: {plugin_name}")
                return False

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # 实例化插件
            plugin_class = getattr(module, plugin_info.name + "Plugin", None) or \
                          getattr(module, plugin_info.name.title() + "Plugin", None)

            if not plugin_class:
                # 查找所有插件类
                for name, obj in inspect.getmembers(module):
                    if (inspect.isclass(obj) and
                        issubclass(obj, PluginInterface) and
                        obj != PluginInterface):
                        plugin_class = obj
                        break

            if not plugin_class:
                main_logger.error(f"无法找到插件类: {plugin_name}")
                return False

            plugin_instance = plugin_class()
            plugin_instance._manager = self

            # 配置插件
            if config:
                plugin_instance.configure(config)

            # 调用加载方法
            if not plugin_instance.on_load():
                main_logger.error(f"插件加载失败: {plugin_name}")
                return False

            # 注册到已加载插件
            self.loaded_plugins[plugin_name] = plugin_instance
            plugin_instance._loaded = True

            main_logger.info(f"插件加载成功: {plugin_name} v{plugin_info.version}")
            return True

        except Exception as e:
            error_info = error_handler.handle_error(e, "plugin_loading", {"plugin_name": plugin_name})
            main_logger.error(f"插件加载异常: {error_handler.format_user_message(error_info)}")
            return False

    @log_performance(main_logger, "plugin_unloading")
    def unload_plugin(self, plugin_name: str) -> bool:
        """
        卸载插件

        Args:
            plugin_name: 插件名称

        Returns:
            bool: 卸载是否成功
        """
        try:
            if plugin_name not in self.loaded_plugins:
                main_logger.warning(f"插件未加载: {plugin_name}")
                return False

            plugin = self.loaded_plugins[plugin_name]

            # 调用卸载方法
            if not plugin.on_unload():
                main_logger.warning(f"插件卸载方法返回失败: {plugin_name}")

            # 从已加载插件中移除
            del self.loaded_plugins[plugin_name]
            plugin._loaded = False
            plugin._manager = None

            main_logger.info(f"插件卸载成功: {plugin_name}")
            return True

        except Exception as e:
            main_logger.error(f"插件卸载异常: {plugin_name} - {e}")
            return False

    def reload_plugin(self, plugin_name: str) -> bool:
        """
        重新加载插件

        Args:
            plugin_name: 插件名称

        Returns:
            bool: 重新加载是否成功
        """
        try:
            if plugin_name not in self.loaded_plugins:
                main_logger.warning(f"插件未加载，无法重新加载: {plugin_name}")
                return False

            # 获取当前配置
            current_config = self.loaded_plugins[plugin_name].config

            # 卸载插件
            if not self.unload_plugin(plugin_name):
                return False

            # 重新发现插件（检查是否有更新）
            self.discover_plugins()

            # 重新加载插件
            return self.load_plugin(plugin_name, current_config)

        except Exception as e:
            main_logger.error(f"插件重新加载异常: {plugin_name} - {e}")
            return False

    def execute_plugin_command(self, plugin_name: str, command: str, args: Any) -> Any:
        """
        执行插件命令

        Args:
            plugin_name: 插件名称
            command: 命令名称
            args: 命令参数

        Returns:
            命令执行结果
        """
        try:
            if plugin_name not in self.loaded_plugins:
                return f"插件未加载: {plugin_name}"

            plugin = self.loaded_plugins[plugin_name]

            # 检查插件是否支持该命令
            if command not in plugin.get_commands():
                return f"插件不支持该命令: {command}"

            return plugin.execute_command(command, args)

        except Exception as e:
            error_info = error_handler.handle_error(e, "plugin_command", {
                "plugin_name": plugin_name,
                "command": command
            })
            return f"插件命令执行失败: {error_handler.format_user_message(error_info)}"

    def emit_event(self, event_type: str, data: Dict[str, Any],
                   source_plugin: Optional[str] = None) -> None:
        """
        发送事件到所有插件

        Args:
            event_type: 事件类型
            data: 事件数据
            source_plugin: 源插件名称
        """
        try:
            main_logger.debug(f"发送事件: {event_type} from {source_plugin}")

            for plugin_name, plugin in self.loaded_plugins.items():
                if plugin_name != source_plugin:  # 不发送给自己
                    try:
                        plugin.on_event(event_type, data)
                    except Exception as e:
                        main_logger.error(f"插件事件处理异常 {plugin_name}: {e}")

        except Exception as e:
            main_logger.error(f"事件发送异常: {e}")

    def get_plugin_status(self) -> Dict[str, Any]:
        """
        获取所有插件状态

        Returns:
            Dict[str, Any]: 插件状态信息
        """
        status = {
            "total_plugins": len(self.plugins),
            "loaded_plugins": len(self.loaded_plugins),
            "plugin_details": {}
        }

        for name, plugin in self.loaded_plugins.items():
            status["plugin_details"][name] = plugin.get_status()

        return status

    def cleanup(self) -> None:
        """清理资源"""
        try:
            # 卸载所有插件
            for plugin_name in list(self.loaded_plugins.keys()):
                self.unload_plugin(plugin_name)

            # 保存配置
            self._save_config()

            main_logger.info("插件管理器清理完成")

        except Exception as e:
            main_logger.error(f"插件管理器清理异常: {e}")


# 全局插件管理器实例
plugin_manager = PluginManager()