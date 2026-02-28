"""
高级自动化操作模块

提供更多实用的电脑自动化功能：
- 文件和目录管理
- 系统信息获取
- 网络操作
- 应用程序高级管理
- 系统控制
- 数据处理
"""

import os
import shutil
import psutil
import platform
import socket
import subprocess
import winreg
import ctypes
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from .logging_config import main_logger, log_performance
from .error_handler import handle_filesystem_error, handle_process_error


class FileManager:
    """文件管理器"""

    @staticmethod
    def copy_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """复制文件"""
        try:
            if not os.path.exists(src):
                raise FileNotFoundError(f"源文件不存在: {src}")

            if os.path.exists(dst) and not overwrite:
                raise FileExistsError(f"目标文件已存在: {dst}")

            # 创建目标目录
            os.makedirs(os.path.dirname(dst), exist_ok=True)

            shutil.copy2(src, dst)
            main_logger.info(f"文件复制成功: {src} -> {dst}")
            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "copy_file", src)
            main_logger.error(error_msg)
            return False

    @staticmethod
    def move_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """移动文件"""
        try:
            if not os.path.exists(src):
                raise FileNotFoundError(f"源文件不存在: {src}")

            if os.path.exists(dst) and not overwrite:
                raise FileExistsError(f"目标文件已存在: {dst}")

            # 创建目标目录
            os.makedirs(os.path.dirname(dst), exist_ok=True)

            shutil.move(src, dst)
            main_logger.info(f"文件移动成功: {src} -> {dst}")
            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "move_file", src)
            main_logger.error(error_msg)
            return False

    @staticmethod
    def rename_file(src: str, new_name: str) -> bool:
        """重命名文件"""
        try:
            if not os.path.exists(src):
                raise FileNotFoundError(f"文件不存在: {src}")

            directory = os.path.dirname(src)
            dst = os.path.join(directory, new_name)

            if os.path.exists(dst):
                raise FileExistsError(f"文件名已存在: {new_name}")

            os.rename(src, dst)
            main_logger.info(f"文件重命名成功: {src} -> {dst}")
            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "rename_file", src)
            main_logger.error(error_msg)
            return False

    @staticmethod
    def delete_file(file_path: str, force: bool = False) -> bool:
        """删除文件"""
        try:
            if not os.path.exists(file_path):
                main_logger.warning(f"文件不存在，跳过删除: {file_path}")
                return True

            if os.path.isdir(file_path):
                if force:
                    shutil.rmtree(file_path)
                    main_logger.info(f"目录删除成功: {file_path}")
                else:
                    raise IsADirectoryError(f"路径是目录，使用force=True删除: {file_path}")
            else:
                os.remove(file_path)
                main_logger.info(f"文件删除成功: {file_path}")

            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "delete_file", file_path)
            main_logger.error(error_msg)
            return False

    @staticmethod
    def get_file_info(file_path: str) -> Optional[Dict[str, Any]]:
        """获取文件信息"""
        try:
            if not os.path.exists(file_path):
                return None

            stat = os.stat(file_path)
            path_obj = Path(file_path)

            return {
                "name": path_obj.name,
                "path": str(path_obj.absolute()),
                "size": stat.st_size,
                "size_mb": stat.st_size / 1024 / 1024,
                "modified": stat.st_mtime,
                "is_file": path_obj.is_file(),
                "is_dir": path_obj.is_dir(),
                "extension": path_obj.suffix,
                "parent": str(path_obj.parent)
            }

        except Exception as e:
            main_logger.error(f"获取文件信息失败: {e}")
            return None

    @staticmethod
    def list_directory(dir_path: str, pattern: str = "*") -> List[Dict[str, Any]]:
        """列出目录内容"""
        try:
            if not os.path.exists(dir_path):
                return []

            path_obj = Path(dir_path)
            items = []

            for item in path_obj.glob(pattern):
                try:
                    stat = item.stat()
                    items.append({
                        "name": item.name,
                        "path": str(item),
                        "size": stat.st_size,
                        "is_file": item.is_file(),
                        "is_dir": item.is_dir(),
                        "modified": stat.st_mtime
                    })
                except Exception as e:
                    main_logger.warning(f"获取项目信息失败: {item} - {e}")
                    continue

            return items

        except Exception as e:
            main_logger.error(f"列出目录失败: {e}")
            return []


class SystemInfo:
    """系统信息获取器"""

    @staticmethod
    def get_basic_info() -> Dict[str, Any]:
        """获取基本系统信息"""
        try:
            return {
                "platform": platform.platform(),
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "hostname": socket.gethostname(),
                "ip_address": socket.gethostbyname(socket.gethostname())
            }
        except Exception as e:
            main_logger.error(f"获取系统信息失败: {e}")
            return {}

    @staticmethod
    def get_memory_info() -> Dict[str, Any]:
        """获取内存信息"""
        try:
            mem = psutil.virtual_memory()
            return {
                "total": mem.total,
                "available": mem.available,
                "used": mem.used,
                "percentage": mem.percent,
                "total_gb": mem.total / 1024 / 1024 / 1024,
                "available_gb": mem.available / 1024 / 1024 / 1024
            }
        except Exception as e:
            main_logger.error(f"获取内存信息失败: {e}")
            return {}

    @staticmethod
    def get_disk_info() -> List[Dict[str, Any]]:
        """获取磁盘信息"""
        try:
            disks = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disks.append({
                        "device": partition.device,
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total": usage.total,
                        "used": usage.used,
                        "free": usage.free,
                        "percentage": usage.percent,
                        "total_gb": usage.total / 1024 / 1024 / 1024,
                        "free_gb": usage.free / 1024 / 1024 / 1024
                    })
                except Exception as e:
                    main_logger.warning(f"获取磁盘信息失败: {partition.mountpoint} - {e}")
                    continue

            return disks

        except Exception as e:
            main_logger.error(f"获取磁盘信息失败: {e}")
            return []

    @staticmethod
    def get_network_info() -> Dict[str, Any]:
        """获取网络信息"""
        try:
            net = psutil.net_io_counters()
            return {
                "bytes_sent": net.bytes_sent,
                "bytes_recv": net.bytes_recv,
                "packets_sent": net.packets_sent,
                "packets_recv": net.packets_recv,
                "errin": net.errin,
                "errout": net.errout
            }
        except Exception as e:
            main_logger.error(f"获取网络信息失败: {e}")
            return {}

    @staticmethod
    def get_running_processes() -> List[Dict[str, Any]]:
        """获取运行中的进程"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append({
                        "pid": proc.info['pid'],
                        "name": proc.info['name'],
                        "cpu_percent": proc.info['cpu_percent'],
                        "memory_percent": proc.info['memory_percent']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # 按CPU使用率排序
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            return processes[:20]  # 返回前20个

        except Exception as e:
            main_logger.error(f"获取进程信息失败: {e}")
            return []


class ApplicationManager:
    """应用程序管理器"""

    @staticmethod
    def get_installed_applications() -> List[Dict[str, Any]]:
        """获取已安装的应用程序"""
        try:
            apps = []

            # 检查常见安装路径
            install_paths = [
                r"C:\Program Files",
                r"C:\Program Files (x86)",
                r"C:\Users\Public\Desktop",
                os.path.expanduser(r"~\AppData\Roaming\Microsoft\Windows\Start Menu\Programs")
            ]

            for path in install_paths:
                if os.path.exists(path):
                    try:
                        for item in os.listdir(path)[:50]:  # 限制数量
                            full_path = os.path.join(path, item)
                            if os.path.isdir(full_path):
                                apps.append({
                                    "name": item,
                                    "path": full_path,
                                    "type": "directory"
                                })
                            elif item.endswith('.lnk') or item.endswith('.exe'):
                                apps.append({
                                    "name": item,
                                    "path": full_path,
                                    "type": "shortcut" if item.endswith('.lnk') else "executable"
                                })
                    except Exception as e:
                        main_logger.warning(f"扫描安装路径失败: {path} - {e}")
                        continue

            return apps[:50]  # 限制返回数量

        except Exception as e:
            main_logger.error(f"获取已安装应用程序失败: {e}")
            return []

    @staticmethod
    def launch_application(app_name: str, arguments: str = "") -> bool:
        """启动应用程序"""
        try:
            # 尝试直接启动
            if os.path.exists(app_name):
                subprocess.Popen([app_name] + arguments.split(), shell=True)
                main_logger.info(f"应用程序启动成功: {app_name}")
                return True

            # 搜索PATH中的应用程序
            app_path = shutil.which(app_name)
            if app_path:
                subprocess.Popen([app_path] + arguments.split(), shell=True)
                main_logger.info(f"应用程序启动成功: {app_name}")
                return True

            main_logger.error(f"应用程序未找到: {app_name}")
            return False

        except Exception as e:
            error_msg = handle_process_error(e, "launch_application", app_name)
            main_logger.error(error_msg)
            return False


class SystemController:
    """系统控制器"""

    @staticmethod
    def lock_screen() -> bool:
        """锁屏"""
        try:
            ctypes.windll.user32.LockWorkStation()
            main_logger.info("系统已锁屏")
            return True
        except Exception as e:
            main_logger.error(f"锁屏失败: {e}")
            return False

    @staticmethod
    def shutdown_system(delay: int = 0, force: bool = False) -> bool:
        """关机系统"""
        try:
            cmd = f"shutdown /s /t {delay}"
            if force:
                cmd += " /f"
            subprocess.run(cmd, shell=True, check=True)
            main_logger.info(f"系统将在{delay}秒后关机")
            return True
        except Exception as e:
            main_logger.error(f"关机失败: {e}")
            return False

    @staticmethod
    def restart_system(delay: int = 0, force: bool = False) -> bool:
        """重启系统"""
        try:
            cmd = f"shutdown /r /t {delay}"
            if force:
                cmd += " /f"
            subprocess.run(cmd, shell=True, check=True)
            main_logger.info(f"系统将在{delay}秒后重启")
            return True
        except Exception as e:
            main_logger.error(f"重启失败: {e}")
            return False

    @staticmethod
    def sleep_system() -> bool:
        """睡眠系统"""
        try:
            # Windows睡眠命令
            subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True, check=True)
            main_logger.info("系统已进入睡眠状态")
            return True
        except Exception as e:
            main_logger.error(f"睡眠失败: {e}")
            return False

    @staticmethod
    def hibernate_system() -> bool:
        """休眠系统"""
        try:
            # Windows休眠命令
            subprocess.run("shutdown /h", shell=True, check=True)
            main_logger.info("系统已进入休眠状态")
            return True
        except Exception as e:
            main_logger.error(f"休眠失败: {e}")
            return False


class DataProcessor:
    """数据处理器"""

    @staticmethod
    def search_files(directory: str, pattern: str, max_results: int = 50) -> List[str]:
        """搜索文件"""
        try:
            matches = []
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if pattern.lower() in file.lower():
                        matches.append(os.path.join(root, file))
                        if len(matches) >= max_results:
                            break
                if len(matches) >= max_results:
                    break

            main_logger.info(f"文件搜索完成，共找到{len(matches)}个匹配项")
            return matches

        except Exception as e:
            main_logger.error(f"文件搜索失败: {e}")
            return []

    @staticmethod
    def get_file_content_preview(file_path: str, max_lines: int = 20) -> str:
        """获取文件内容预览"""
        try:
            if not os.path.exists(file_path):
                return "文件不存在"

            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        break
                    lines.append(line.rstrip())

            if len(lines) == max_lines:
                lines.append("... (文件过长，已截断)")

            return '\n'.join(lines)

        except Exception as e:
            return f"读取文件失败: {e}"

    @staticmethod
    def compress_directory(src_dir: str, dst_archive: str) -> bool:
        """压缩目录"""
        try:
            if not os.path.exists(src_dir):
                raise FileNotFoundError(f"源目录不存在: {src_dir}")

            shutil.make_archive(dst_archive.replace('.zip', ''), 'zip', src_dir)
            main_logger.info(f"目录压缩成功: {src_dir} -> {dst_archive}")
            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "compress_directory", src_dir)
            main_logger.error(error_msg)
            return False

    @staticmethod
    def extract_archive(archive_path: str, dst_dir: str) -> bool:
        """解压归档文件"""
        try:
            if not os.path.exists(archive_path):
                raise FileNotFoundError(f"归档文件不存在: {archive_path}")

            os.makedirs(dst_dir, exist_ok=True)

            if archive_path.endswith('.zip'):
                shutil.unpack_archive(archive_path, dst_dir, 'zip')
            elif archive_path.endswith(('.tar.gz', '.tar')):
                shutil.unpack_archive(archive_path, dst_dir)
            else:
                raise ValueError(f"不支持的归档格式: {archive_path}")

            main_logger.info(f"归档解压成功: {archive_path} -> {dst_dir}")
            return True

        except Exception as e:
            error_msg = handle_filesystem_error(e, "extract_archive", archive_path)
            main_logger.error(error_msg)
            return False


# 全局实例
file_manager = FileManager()
system_info = SystemInfo()
app_manager = ApplicationManager()
system_controller = SystemController()
data_processor = DataProcessor()