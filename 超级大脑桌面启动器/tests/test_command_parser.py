"""
指令解析器测试用例

测试覆盖：
- 指令模式匹配
- 指令参数提取
- 指令执行分派
- 错误指令处理
"""

import pytest
import sys
import os

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestCommandParser:
    """指令解析器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.command_parser import command_parser
        self.cp = command_parser

    @pytest.mark.unit
    def test_parse_file_copy_command(self):
        """测试解析文件复制指令"""
        command = "复制文件 'source.txt' 到 'dest.txt'"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "copy_file"
        assert args == ("source.txt", "dest.txt")

    @pytest.mark.unit
    def test_parse_file_move_command(self):
        """测试解析文件移动指令"""
        command = "移动文件 'file.txt' 到 'folder/'"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "move_file"
        assert args == ("file.txt", "folder/")

    @pytest.mark.unit
    def test_parse_file_rename_command(self):
        """测试解析文件重命名指令"""
        command = "重命名文件 'old.txt' 为 'new.txt'"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "rename_file"
        assert args == ("old.txt", "new.txt")

    @pytest.mark.unit
    def test_parse_system_info_command(self):
        """测试解析系统信息指令"""
        commands = [
            "系统信息",
            "获取系统信息"
        ]

        for command in commands:
            result = self.cp.parse_command(command)
            assert result is not None
            cmd_type, handler, args = result
            assert cmd_type == "system_info"
            assert args == ()

    @pytest.mark.unit
    def test_parse_memory_info_command(self):
        """测试解析内存信息指令"""
        commands = [
            "内存信息",
            "获取内存信息"
        ]

        for command in commands:
            result = self.cp.parse_command(command)
            assert result is not None
            cmd_type, handler, args = result
            assert cmd_type == "memory_info"
            assert args == ()

    @pytest.mark.unit
    def test_parse_launch_app_command(self):
        """测试解析启动应用程序指令"""
        command = "启动 'notepad'"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "launch_app"
        assert args == ("notepad",)

    @pytest.mark.unit
    def test_parse_lock_screen_command(self):
        """测试解析锁屏指令"""
        command = "锁屏"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "lock_screen"
        assert args == ()

    @pytest.mark.unit
    def test_parse_search_files_command(self):
        """测试解析搜索文件指令"""
        command = "搜索文件 'report' 在 'C:/Documents'"

        result = self.cp.parse_command(command)

        assert result is not None
        cmd_type, handler, args = result
        assert cmd_type == "search_files"
        assert args == ("report", "C:/Documents")

    @pytest.mark.unit
    def test_parse_invalid_command(self):
        """测试解析无效指令"""
        invalid_commands = [
            "这是一个无效的指令",
            "unknown command format",
            "",
            "   ",
            "命令格式错误"
        ]

        for command in invalid_commands:
            result = self.cp.parse_command(command)
            assert result is None

    @pytest.mark.unit
    def test_execute_file_copy_command(self):
        """测试执行文件复制指令"""
        command = "复制文件 'source.txt' 到 'dest.txt'"

        result = self.cp.execute_command(command)

        # 由于实际的文件不存在，应该返回错误信息
        assert isinstance(result, str)
        assert "❌" in result or "失败" in result

    @pytest.mark.unit
    def test_execute_system_info_command(self):
        """测试执行系统信息指令"""
        command = "获取系统信息"

        result = self.cp.execute_command(command)

        # 应该返回系统信息
        assert isinstance(result, str)
        assert "✅" in result

    @pytest.mark.unit
    def test_execute_invalid_command(self):
        """测试执行无效指令"""
        command = "这是一个无效的指令"

        result = self.cp.execute_command(command)

        assert isinstance(result, str)
        assert "无法识别的指令" in result

    @pytest.mark.unit
    def test_command_patterns_coverage(self):
        """测试指令模式覆盖范围"""
        # 确保所有预期的指令类型都有对应的模式
        expected_commands = [
            "copy_file", "move_file", "rename_file", "delete_file",
            "get_file_info", "list_directory", "system_info",
            "memory_info", "disk_info", "network_info",
            "running_processes", "launch_app", "installed_apps",
            "lock_screen", "shutdown", "restart", "sleep",
            "search_files", "file_preview", "compress_dir", "extract_archive"
        ]

        pattern_commands = set(self.cp.command_patterns.keys())

        for expected in expected_commands:
            assert expected in pattern_commands, f"缺少指令类型: {expected}"

    @pytest.mark.unit
    def test_case_insensitive_matching(self):
        """测试大小写不敏感匹配"""
        commands = [
            ("系统信息", "system_info"),
            ("SYSTEM INFO", "system_info"),
            ("获取系统信息", "system_info"),
            ("锁屏", "lock_screen"),
            ("LOCK SCREEN", "lock_screen")
        ]

        for command, expected_type in commands:
            result = self.cp.parse_command(command)
            assert result is not None, f"指令 '{command}' 未能匹配"
            cmd_type, _, _ = result
            assert cmd_type == expected_type, f"指令 '{command}' 匹配到错误的类型: {cmd_type}"

    @pytest.mark.unit
    def test_command_with_quotes(self):
        """测试带引号的指令参数"""
        test_cases = [
            ("复制文件 'file with spaces.txt' 到 'dest.txt'", ("file with spaces.txt", "dest.txt")),
            ("启动 'notepad.exe'", ("notepad.exe",)),
            ("搜索文件 'test file' 在 'C:/folder'", ("test file", "C:/folder"))
        ]

        for command, expected_args in test_cases:
            result = self.cp.parse_command(command)
            assert result is not None, f"指令 '{command}' 未能解析"
            _, _, args = result
            assert args == expected_args, f"指令 '{command}' 参数不匹配: {args} != {expected_args}"

    @pytest.mark.unit
    def test_command_without_quotes(self):
        """测试不带引号的指令参数"""
        test_cases = [
            ("复制文件 source.txt 到 dest.txt", ("source.txt", "dest.txt")),
            ("启动 notepad", ("notepad",)),
            ("搜索文件 report 在 C:/Documents", ("report", "C:/Documents"))
        ]

        for command, expected_args in test_cases:
            result = self.cp.parse_command(command)
            assert result is not None, f"指令 '{command}' 未能解析"
            _, _, args = result
            assert args == expected_args, f"指令 '{command}' 参数不匹配: {args} != {expected_args}"

    @pytest.mark.unit
    def test_command_pattern_precedence(self):
        """测试指令模式优先级"""
        # 确保更具体的模式不会被通用模式覆盖
        specific_command = "获取系统信息"
        general_command = "系统信息获取"

        specific_result = self.cp.parse_command(specific_command)
        general_result = self.cp.parse_command(general_command)

        assert specific_result is not None
        # general_result 可能为None，因为它不符合任何模式