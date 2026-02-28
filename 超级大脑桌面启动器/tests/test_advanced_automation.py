"""
高级自动化模块测试用例

测试覆盖：
- 文件管理器功能
- 系统信息获取
- 应用程序管理
- 系统控制器
- 数据处理器
"""

import pytest
import os
import tempfile
import sys
from unittest.mock import Mock, patch, mock_open

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestFileManager:
    """文件管理器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.advanced_automation import file_manager
        self.fm = file_manager

        # 创建临时目录
        self.temp_dir = tempfile.mkdtemp()
        self.src_file = os.path.join(self.temp_dir, "source.txt")
        self.dst_file = os.path.join(self.temp_dir, "dest.txt")

        # 创建测试文件
        with open(self.src_file, 'w') as f:
            f.write("test content")

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    @pytest.mark.unit
    def test_copy_file_success(self):
        """测试文件复制成功"""
        result = self.fm.copy_file(self.src_file, self.dst_file)

        assert result is True
        assert os.path.exists(self.dst_file)

        with open(self.dst_file, 'r') as f:
            assert f.read() == "test content"

    @pytest.mark.unit
    def test_copy_file_source_not_exists(self):
        """测试复制不存在的源文件"""
        nonexistent = os.path.join(self.temp_dir, "nonexistent.txt")

        result = self.fm.copy_file(nonexistent, self.dst_file)

        assert result is False
        assert not os.path.exists(self.dst_file)

    @pytest.mark.unit
    def test_copy_file_destination_exists_no_overwrite(self):
        """测试复制到已存在的目标文件（不覆盖）"""
        with open(self.dst_file, 'w') as f:
            f.write("existing content")

        result = self.fm.copy_file(self.src_file, self.dst_file, overwrite=False)

        assert result is False

        # 目标文件内容应该不变
        with open(self.dst_file, 'r') as f:
            assert f.read() == "existing content"

    @pytest.mark.unit
    def test_move_file_success(self):
        """测试文件移动成功"""
        result = self.fm.move_file(self.src_file, self.dst_file)

        assert result is True
        assert not os.path.exists(self.src_file)
        assert os.path.exists(self.dst_file)

    @pytest.mark.unit
    def test_rename_file_success(self):
        """测试文件重命名成功"""
        new_name = "renamed.txt"

        result = self.fm.rename_file(self.src_file, new_name)

        assert result is True
        assert not os.path.exists(self.src_file)
        assert os.path.exists(os.path.join(self.temp_dir, new_name))

    @pytest.mark.unit
    def test_delete_file_success(self):
        """测试文件删除成功"""
        result = self.fm.delete_file(self.src_file)

        assert result is True
        assert not os.path.exists(self.src_file)

    @pytest.mark.unit
    def test_get_file_info_success(self):
        """测试获取文件信息成功"""
        info = self.fm.get_file_info(self.src_file)

        assert info is not None
        assert info['name'] == 'source.txt'
        assert info['size'] > 0
        assert info['is_file'] is True
        assert info['extension'] == '.txt'

    @pytest.mark.unit
    def test_get_file_info_not_exists(self):
        """测试获取不存在的文件信息"""
        nonexistent = os.path.join(self.temp_dir, "nonexistent.txt")

        info = self.fm.get_file_info(nonexistent)

        assert info is None


class TestSystemInfo:
    """系统信息测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.advanced_automation import system_info
        self.si = system_info

    @pytest.mark.unit
    def test_get_basic_info(self):
        """测试获取基本系统信息"""
        info = self.si.get_basic_info()

        assert isinstance(info, dict)
        assert 'platform' in info
        assert 'system' in info
        # 其他字段可能在某些环境下为空，但不应该抛异常

    @pytest.mark.unit
    def test_get_memory_info(self):
        """测试获取内存信息"""
        info = self.si.get_memory_info()

        assert isinstance(info, dict)
        # 内存信息可能因系统而异，但不应该抛异常

    @pytest.mark.unit
    def test_get_disk_info(self):
        """测试获取磁盘信息"""
        disks = self.si.get_disk_info()

        assert isinstance(disks, list)
        # 磁盘信息可能因系统而异，但不应该抛异常

    @pytest.mark.unit
    def test_get_network_info(self):
        """测试获取网络信息"""
        info = self.si.get_network_info()

        assert isinstance(info, dict)
        # 网络信息可能因系统而异，但不应该抛异常

    @pytest.mark.unit
    def test_get_running_processes(self):
        """测试获取运行进程"""
        processes = self.si.get_running_processes()

        assert isinstance(processes, list)
        assert len(processes) <= 20  # 应该限制返回数量


class TestApplicationManager:
    """应用程序管理器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.advanced_automation import app_manager
        self.am = app_manager

    @pytest.mark.unit
    def test_get_installed_applications(self):
        """测试获取已安装应用程序"""
        apps = self.am.get_installed_applications()

        assert isinstance(apps, list)
        # 应用程序列表可能因系统而异，但不应该抛异常

    @pytest.mark.unit
    @patch('subprocess.Popen')
    def test_launch_application_success(self, mock_popen):
        """测试启动应用程序成功"""
        mock_process = Mock()
        mock_popen.return_value = mock_process

        result = self.am.launch_application("notepad")

        assert result is True
        mock_popen.assert_called_once()

    @pytest.mark.unit
    @patch('subprocess.Popen')
    def test_launch_application_failure(self, mock_popen):
        """测试启动应用程序失败"""
        mock_popen.side_effect = Exception("启动失败")

        result = self.am.launch_application("nonexistent_app")

        assert result is False


class TestSystemController:
    """系统控制器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.advanced_automation import system_controller
        self.sc = system_controller

    @pytest.mark.unit
    @patch('ctypes.windll.user32.LockWorkStation')
    def test_lock_screen_success(self, mock_lock):
        """测试锁屏成功"""
        result = self.sc.lock_screen()

        assert result is True
        mock_lock.assert_called_once()

    @pytest.mark.unit
    @patch('ctypes.windll.user32.LockWorkStation')
    def test_lock_screen_failure(self, mock_lock):
        """测试锁屏失败"""
        mock_lock.side_effect = Exception("锁屏失败")

        result = self.sc.lock_screen()

        assert result is False

    @pytest.mark.unit
    @patch('subprocess.run')
    def test_shutdown_system_success(self, mock_run):
        """测试关机成功"""
        mock_run.return_value = Mock(returncode=0)

        result = self.sc.shutdown_system(delay=30)

        assert result is True
        mock_run.assert_called_once()

    @pytest.mark.unit
    @patch('subprocess.run')
    def test_shutdown_system_failure(self, mock_run):
        """测试关机失败"""
        mock_run.side_effect = Exception("关机失败")

        result = self.sc.shutdown_system()

        assert result is False

    @pytest.mark.unit
    @patch('subprocess.run')
    def test_restart_system_success(self, mock_run):
        """测试重启成功"""
        mock_run.return_value = Mock(returncode=0)

        result = self.sc.restart_system(delay=30)

        assert result is True

    @pytest.mark.unit
    @patch('subprocess.run')
    def test_sleep_system_success(self, mock_run):
        """测试睡眠成功"""
        mock_run.return_value = Mock(returncode=0)

        result = self.sc.sleep_system()

        assert result is True


class TestDataProcessor:
    """数据处理器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.advanced_automation import data_processor
        self.dp = data_processor

        # 创建临时目录和文件
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test.txt")
        with open(self.test_file, 'w') as f:
            f.write("test content")

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    @pytest.mark.unit
    def test_search_files_found(self):
        """测试搜索文件找到结果"""
        results = self.dp.search_files(self.temp_dir, "test")

        assert isinstance(results, list)
        assert len(results) > 0
        assert self.test_file in results

    @pytest.mark.unit
    def test_search_files_not_found(self):
        """测试搜索文件未找到结果"""
        results = self.dp.search_files(self.temp_dir, "nonexistent")

        assert isinstance(results, list)
        assert len(results) == 0

    @pytest.mark.unit
    def test_get_file_content_preview(self):
        """测试获取文件内容预览"""
        preview = self.dp.get_file_content_preview(self.test_file)

        assert isinstance(preview, str)
        assert "test content" in preview

    @pytest.mark.unit
    @patch('shutil.make_archive')
    def test_compress_directory_success(self, mock_make_archive):
        """测试目录压缩成功"""
        result = self.dp.compress_directory(self.temp_dir, "test.zip")

        assert result is True
        mock_make_archive.assert_called_once()

    @pytest.mark.unit
    @patch('shutil.unpack_archive')
    def test_extract_archive_success(self, mock_unpack_archive):
        """测试归档解压成功"""
        archive_path = os.path.join(self.temp_dir, "test.zip")

        result = self.dp.extract_archive(archive_path, self.temp_dir)

        assert result is True
        mock_unpack_archive.assert_called_once()