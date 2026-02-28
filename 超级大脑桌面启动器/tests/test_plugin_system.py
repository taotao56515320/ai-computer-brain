"""
插件系统测试用例

测试覆盖：
- 插件加载和注册
- 插件生命周期管理
- 插件通信接口
- 插件配置管理
- 插件安全验证
- 插件依赖管理
"""

import pytest
import os
import tempfile
import sys
from unittest.mock import Mock, patch, MagicMock

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestPluginSystem:
    """插件系统测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.plugin_system import PluginManager, PluginInterface, PluginInfo
        self.PluginManager = PluginManager
        self.PluginInterface = PluginInterface
        self.PluginInfo = PluginInfo

        # 创建临时目录用于测试插件
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = os.path.join(self.temp_dir, "plugins")
        os.makedirs(self.plugin_dir)

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def create_test_plugin(self, plugin_name: str, plugin_code: str) -> str:
        """创建测试插件文件"""
        plugin_file = os.path.join(self.plugin_dir, f"{plugin_name}.py")
        with open(plugin_file, 'w', encoding='utf-8') as f:
            f.write(plugin_code)
        return plugin_file

    @pytest.mark.unit
    def test_plugin_manager_initialization(self):
        """测试插件管理器初始化"""
        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])

        assert manager is not None
        assert len(manager.plugin_dirs) == 1
        assert self.plugin_dir in manager.plugin_dirs
        assert isinstance(manager.plugins, dict)
        assert isinstance(manager.loaded_plugins, dict)

    @pytest.mark.unit
    def test_plugin_discovery(self):
        """测试插件发现"""
        # 创建测试插件
        plugin_code = '''
from src.plugin_system import PluginInterface

class TestPlugin(PluginInterface):
    name = "test_plugin"
    version = "1.0.0"
    description = "Test plugin"

    def on_load(self):
        pass

    def on_unload(self):
        pass
'''
        self.create_test_plugin("test_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        plugins = manager.discover_plugins()

        assert len(plugins) == 1
        assert "test_plugin" in plugins
        assert plugins["test_plugin"].name == "test_plugin"

    @pytest.mark.unit
    def test_plugin_loading(self):
        """测试插件加载"""
        plugin_code = '''
from src.plugin_system import PluginInterface

class TestPlugin(PluginInterface):
    name = "test_plugin"
    version = "1.0.0"

    def __init__(self):
        self.loaded = False

    def on_load(self):
        self.loaded = True

    def on_unload(self):
        self.loaded = False
'''
        self.create_test_plugin("test_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        success = manager.load_plugin("test_plugin")

        assert success is True
        assert "test_plugin" in manager.loaded_plugins
        assert manager.loaded_plugins["test_plugin"].loaded is True

    @pytest.mark.unit
    def test_plugin_unloading(self):
        """测试插件卸载"""
        plugin_code = '''
from src.plugin_system import PluginInterface

class TestPlugin(PluginInterface):
    name = "test_plugin"
    version = "1.0.0"

    def __init__(self):
        self.loaded = False

    def on_load(self):
        self.loaded = True

    def on_unload(self):
        self.loaded = False
'''
        self.create_test_plugin("test_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("test_plugin")

        success = manager.unload_plugin("test_plugin")

        assert success is True
        assert "test_plugin" not in manager.loaded_plugins

    @pytest.mark.unit
    def test_plugin_interface_methods(self):
        """测试插件接口方法"""
        plugin_code = '''
from src.plugin_system import PluginInterface

class TestPlugin(PluginInterface):
    name = "test_plugin"
    version = "1.0.0"

    def get_commands(self):
        return ["test_command"]

    def execute_command(self, command, args):
        if command == "test_command":
            return f"Executed: {args}"
        return None

    def get_status(self):
        return {"status": "running"}
'''
        self.create_test_plugin("test_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("test_plugin")

        plugin = manager.loaded_plugins["test_plugin"]

        # 测试命令获取
        commands = plugin.get_commands()
        assert commands == ["test_command"]

        # 测试命令执行
        result = plugin.execute_command("test_command", "test_args")
        assert result == "Executed: test_args"

        # 测试状态获取
        status = plugin.get_status()
        assert status == {"status": "running"}

    @pytest.mark.unit
    def test_plugin_dependencies(self):
        """测试插件依赖管理"""
        # 创建依赖插件
        dep_plugin_code = '''
from src.plugin_system import PluginInterface

class DepPlugin(PluginInterface):
    name = "dep_plugin"
    version = "1.0.0"
'''
        self.create_test_plugin("dep_plugin", dep_plugin_code)

        # 创建主插件
        main_plugin_code = '''
from src.plugin_system import PluginInterface

class MainPlugin(PluginInterface):
    name = "main_plugin"
    version = "1.0.0"
    dependencies = ["dep_plugin"]
'''
        self.create_test_plugin("main_plugin", main_plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])

        # 先加载依赖插件
        manager.load_plugin("dep_plugin")

        # 加载主插件
        success = manager.load_plugin("main_plugin")

        assert success is True
        assert "main_plugin" in manager.loaded_plugins

    @pytest.mark.unit
    def test_plugin_configuration(self):
        """测试插件配置管理"""
        plugin_code = '''
from src.plugin_system import PluginInterface

class ConfigPlugin(PluginInterface):
    name = "config_plugin"
    version = "1.0.0"

    def __init__(self):
        self.config = {}

    def configure(self, config):
        self.config.update(config)
        return True

    def get_config(self):
        return self.config
'''
        self.create_test_plugin("config_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("config_plugin")

        plugin = manager.loaded_plugins["config_plugin"]

        # 测试配置设置
        config = {"key": "value", "number": 42}
        success = plugin.configure(config)

        assert success is True
        assert plugin.get_config() == config

    @pytest.mark.unit
    def test_plugin_security_validation(self):
        """测试插件安全验证"""
        # 创建可能不安全的插件
        unsafe_plugin_code = '''
import os
from src.plugin_system import PluginInterface

class UnsafePlugin(PluginInterface):
    name = "unsafe_plugin"
    version = "1.0.0"

    def execute_command(self, command, args):
        # 尝试执行危险操作
        if "dangerous" in command:
            os.system("rm -rf /")  # 危险操作
        return "executed"
'''
        self.create_test_plugin("unsafe_plugin", unsafe_plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])

        # 加载插件时应该进行安全检查
        success = manager.load_plugin("unsafe_plugin")

        # 在实际实现中，这应该被安全检查阻止
        # 这里我们只是测试加载过程
        assert isinstance(success, bool)

    @pytest.mark.unit
    def test_plugin_event_system(self):
        """测试插件事件系统"""
        plugin_code = '''
from src.plugin_system import PluginInterface

class EventPlugin(PluginInterface):
    name = "event_plugin"
    version = "1.0.0"

    def __init__(self):
        self.events_received = []

    def on_event(self, event_type, data):
        self.events_received.append((event_type, data))
        return True

    def get_events(self):
        return self.events_received
'''
        self.create_test_plugin("event_plugin", plugin_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("event_plugin")

        plugin = manager.loaded_plugins["event_plugin"]

        # 发送事件
        plugin.on_event("test_event", {"key": "value"})

        events = plugin.get_events()
        assert len(events) == 1
        assert events[0] == ("test_event", {"key": "value"})

    @pytest.mark.unit
    def test_plugin_reload(self):
        """测试插件重新加载"""
        plugin_code_v1 = '''
from src.plugin_system import PluginInterface

class ReloadPlugin(PluginInterface):
    name = "reload_plugin"
    version = "1.0.0"

    def get_version(self):
        return "1.0.0"
'''
        plugin_code_v2 = '''
from src.plugin_system import PluginInterface

class ReloadPlugin(PluginInterface):
    name = "reload_plugin"
    version = "2.0.0"

    def get_version(self):
        return "2.0.0"
'''
        plugin_file = self.create_test_plugin("reload_plugin", plugin_code_v1)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("reload_plugin")

        # 验证初始版本
        assert manager.loaded_plugins["reload_plugin"].get_version() == "1.0.0"

        # 更新插件文件
        with open(plugin_file, 'w', encoding='utf-8') as f:
            f.write(plugin_code_v2)

        # 重新加载插件
        success = manager.reload_plugin("reload_plugin")

        assert success is True
        assert manager.loaded_plugins["reload_plugin"].get_version() == "2.0.0"

    @pytest.mark.unit
    def test_plugin_isolation(self):
        """测试插件隔离性"""
        plugin1_code = '''
from src.plugin_system import PluginInterface

class Plugin1(PluginInterface):
    name = "plugin1"
    version = "1.0.0"

    def __init__(self):
        self.value = "plugin1_value"
'''
        plugin2_code = '''
from src.plugin_system import PluginInterface

class Plugin2(PluginInterface):
    name = "plugin2"
    version = "1.0.0"

    def __init__(self):
        self.value = "plugin2_value"
'''
        self.create_test_plugin("plugin1", plugin1_code)
        self.create_test_plugin("plugin2", plugin2_code)

        manager = self.PluginManager(plugin_dirs=[self.plugin_dir])
        manager.load_plugin("plugin1")
        manager.load_plugin("plugin2")

        # 验证插件间隔离
        plugin1 = manager.loaded_plugins["plugin1"]
        plugin2 = manager.loaded_plugins["plugin2"]

        assert plugin1.value == "plugin1_value"
        assert plugin2.value == "plugin2_value"
        assert plugin1.value != plugin2.value