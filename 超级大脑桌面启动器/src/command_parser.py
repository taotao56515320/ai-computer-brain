"""
指令解析和执行模块

解析用户指令并执行相应的自动化操作：
- 文件操作指令
- 系统信息查询
- 应用程序管理
- 系统控制
- 数据处理
"""

import re
from typing import Dict, Any, Optional, Tuple, Callable
from .advanced_automation import (
    file_manager, system_info, app_manager,
    system_controller, data_processor
)
from .logging_config import main_logger


class CommandParser:
    """指令解析器"""

    def __init__(self):
        self.command_patterns = self._initialize_patterns()

    def _initialize_patterns(self) -> Dict[str, Tuple[str, Callable]]:
        """初始化指令模式"""
        return {
            # 文件操作指令
            r'复制\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?\s+到\s+["\']?([^"\s]+)["\']?': ("copy_file", self._execute_copy_file),
            r'移动\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?\s+到\s+["\']?([^"\s]+)["\']?': ("move_file", self._execute_move_file),
            r'重命名\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?\s+为\s+["\']?([^"\s]+)["\']?': ("rename_file", self._execute_rename_file),
            r'删除\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?': ("delete_file", self._execute_delete_file),
            r'查看文件\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?': ("get_file_info", self._execute_get_file_info),
            r'列出目录\s+["\']?([^"\s]+)["\']?': ("list_directory", self._execute_list_directory),

            # 系统信息指令
            r'系统信息|获取系统信息': ("system_info", self._execute_system_info),
            r'内存信息|获取内存信息': ("memory_info", self._execute_memory_info),
            r'磁盘信息|获取磁盘信息': ("disk_info", self._execute_disk_info),
            r'网络信息|获取网络信息': ("network_info", self._execute_network_info),
            r'运行进程|获取运行进程': ("running_processes", self._execute_running_processes),

            # 应用程序管理指令
            r'启动\s+["\']?([^"\s]+)["\']?': ("launch_app", self._execute_launch_app),
            r'已安装应用|获取已安装应用': ("installed_apps", self._execute_installed_apps),

            # 系统控制指令
            r'锁屏|锁定屏幕': ("lock_screen", self._execute_lock_screen),
            r'关机|关闭系统': ("shutdown", self._execute_shutdown),
            r'重启|重启系统': ("restart", self._execute_restart),
            r'睡眠|休眠': ("sleep", self._execute_sleep),

            # 数据处理指令
            r'搜索文件\s+["\']?([^"\s]+)["\']?\s+在\s+["\']?([^"\s]+)["\']?': ("search_files", self._execute_search_files),
            r'预览文件\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?': ("file_preview", self._execute_file_preview),
            r'压缩\s+["\']?([^"\s]+)["\']?\s+到\s+["\']?([^"\s]+\.zip)["\']?': ("compress_dir", self._execute_compress_dir),
            r'解压\s+["\']?([^"\s]+\.(zip|tar\.gz|tar))["\']?\s+到\s+["\']?([^"\s]+)["\']?': ("extract_archive", self._execute_extract_archive),

            # 工作流相关指令
            r'创建工作流\s+["\']?([^"\s]+)["\']?\s+["\']?([^"\s]+)["\']?': ("create_workflow", self._execute_create_workflow),
            r'执行工作流\s+["\']?([^"\s]+)["\']?': ("execute_workflow", self._execute_execute_workflow),
            r'查看工作流\s+["\']?([^"\s]+)["\']?': ("get_workflow_status", self._execute_get_workflow_status),
            r'列出工作流': ("list_workflows", self._execute_list_workflows),
            r'取消工作流\s+["\']?([^"\s]+)["\']?': ("cancel_workflow", self._execute_cancel_workflow),
        }

    def parse_command(self, command: str) -> Optional[Tuple[str, Callable, tuple]]:
        """
        解析指令

        Args:
            command: 用户指令

        Returns:
            (指令类型, 执行函数, 参数元组) 或 None
        """
        command = command.strip()

        for pattern, (cmd_type, handler) in self.command_patterns.items():
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                args = match.groups()
                main_logger.info(f"指令解析成功: {cmd_type} - 参数: {args}")
                return cmd_type, handler, args

        main_logger.info(f"指令无法解析: {command}")
        return None

    def execute_command(self, command: str) -> str:
        """
        执行指令

        Args:
            command: 用户指令

        Returns:
            执行结果描述
        """
        try:
            parsed = self.parse_command(command)
            if not parsed:
                return "无法识别的指令，请检查语法或查看帮助文档"

            cmd_type, handler, args = parsed

            main_logger.info(f"开始执行指令: {cmd_type}")
            result = handler(*args)

            if result is True:
                return f"✅ 指令执行成功: {cmd_type}"
            elif result is False:
                return f"❌ 指令执行失败: {cmd_type}"
            elif isinstance(result, str):
                return result
            else:
                return f"✅ 指令执行完成: {cmd_type}\n{result}"

        except Exception as e:
            error_msg = f"指令执行异常: {str(e)}"
            main_logger.error(error_msg)
            return f"❌ {error_msg}"

    # 文件操作执行函数
    def _execute_copy_file(self, src: str, dst: str) -> str:
        """执行文件复制"""
        if file_manager.copy_file(src, dst):
            return f"文件复制成功: {src} -> {dst}"
        else:
            return "文件复制失败"

    def _execute_move_file(self, src: str, dst: str) -> str:
        """执行文件移动"""
        if file_manager.move_file(src, dst):
            return f"文件移动成功: {src} -> {dst}"
        else:
            return "文件移动失败"

    def _execute_rename_file(self, src: str, new_name: str) -> str:
        """执行文件重命名"""
        if file_manager.rename_file(src, new_name):
            return f"文件重命名成功: {src} -> {new_name}"
        else:
            return "文件重命名失败"

    def _execute_delete_file(self, file_path: str) -> str:
        """执行文件删除"""
        if file_manager.delete_file(file_path):
            return f"文件删除成功: {file_path}"
        else:
            return "文件删除失败"

    def _execute_get_file_info(self, file_path: str) -> str:
        """执行获取文件信息"""
        info = file_manager.get_file_info(file_path)
        if info:
            return f"""文件信息:
名称: {info['name']}
路径: {info['path']}
大小: {info['size_mb']:.2f} MB
修改时间: {info['modified']}
类型: {'文件' if info['is_file'] else '目录'}"""
        else:
            return "获取文件信息失败"

    def _execute_list_directory(self, dir_path: str) -> str:
        """执行列出目录内容"""
        items = file_manager.list_directory(dir_path)
        if items:
            result = f"目录内容 ({len(items)} 项):\n"
            for item in items[:20]:  # 限制显示数量
                item_type = "文件" if item['is_file'] else "目录"
                size_mb = item['size'] / 1024 / 1024
                result += f"- {item['name']} ({item_type}, {size_mb:.2f}MB)\n"
            if len(items) > 20:
                result += f"... 还有 {len(items) - 20} 项未显示"
            return result
        else:
            return "目录为空或不存在"

    # 系统信息执行函数
    def _execute_system_info(self) -> str:
        """执行获取系统信息"""
        info = system_info.get_basic_info()
        if info:
            return f"""系统信息:
平台: {info['platform']}
系统: {info['system']} {info['release']}
版本: {info['version']}
处理器: {info['processor']}
主机名: {info['hostname']}
IP地址: {info['ip_address']}"""
        else:
            return "获取系统信息失败"

    def _execute_memory_info(self) -> str:
        """执行获取内存信息"""
        info = system_info.get_memory_info()
        if info:
            return f"""内存信息:
总内存: {info['total_gb']:.2f} GB
可用内存: {info['available_gb']:.2f} GB
已用内存: {info['used']/1024/1024/1024:.2f} GB
使用率: {info['percentage']:.1f}%"""
        else:
            return "获取内存信息失败"

    def _execute_disk_info(self) -> str:
        """执行获取磁盘信息"""
        disks = system_info.get_disk_info()
        if disks:
            result = "磁盘信息:\n"
            for disk in disks:
                result += f"""盘符: {disk['mountpoint']}
总空间: {disk['total_gb']:.2f} GB
可用空间: {disk['free_gb']:.2f} GB
使用率: {disk['percentage']:.1f}%
{'-'*30}
"""
            return result
        else:
            return "获取磁盘信息失败"

    def _execute_network_info(self) -> str:
        """执行获取网络信息"""
        info = system_info.get_network_info()
        if info:
            return f"""网络信息:
发送字节: {info['bytes_sent']/1024/1024:.2f} MB
接收字节: {info['bytes_recv']/1024/1024:.2f} MB
发送数据包: {info['packets_sent']}
接收数据包: {info['packets_recv']}"""
        else:
            return "获取网络信息失败"

    def _execute_running_processes(self) -> str:
        """执行获取运行进程"""
        processes = system_info.get_running_processes()
        if processes:
            result = f"运行进程 (前{len(processes)}个，按CPU使用率排序):\n"
            for proc in processes:
                result += f"- {proc['name']} (PID: {proc['pid']}, CPU: {proc['cpu_percent']:.1f}%, 内存: {proc['memory_percent']:.1f}%)\n"
            return result
        else:
            return "获取运行进程失败"

    # 应用程序管理执行函数
    def _execute_launch_app(self, app_name: str) -> str:
        """执行启动应用程序"""
        if app_manager.launch_application(app_name):
            return f"应用程序启动成功: {app_name}"
        else:
            return f"应用程序启动失败: {app_name}"

    def _execute_installed_apps(self) -> str:
        """执行获取已安装应用"""
        apps = app_manager.get_installed_applications()
        if apps:
            result = f"已安装应用程序 (显示前{len(apps)}个):\n"
            for app in apps:
                result += f"- {app['name']} ({app['type']})\n"
            return result
        else:
            return "获取已安装应用程序失败"

    # 系统控制执行函数
    def _execute_lock_screen(self) -> str:
        """执行锁屏"""
        if system_controller.lock_screen():
            return "屏幕已锁定"
        else:
            return "锁屏失败"

    def _execute_shutdown(self) -> str:
        """执行关机"""
        if system_controller.shutdown_system(delay=30):  # 30秒后关机
            return "系统将在30秒后关机，如需取消请运行: shutdown /a"
        else:
            return "关机命令执行失败"

    def _execute_restart(self) -> str:
        """执行重启"""
        if system_controller.restart_system(delay=30):  # 30秒后重启
            return "系统将在30秒后重启，如需取消请运行: shutdown /a"
        else:
            return "重启命令执行失败"

    def _execute_sleep(self) -> str:
        """执行睡眠"""
        if system_controller.sleep_system():
            return "系统已进入睡眠状态"
        else:
            return "睡眠命令执行失败"

    # 数据处理执行函数
    def _execute_search_files(self, pattern: str, directory: str) -> str:
        """执行搜索文件"""
        files = data_processor.search_files(directory, pattern)
        if files:
            result = f"搜索结果 (共{len(files)}个文件):\n"
            for file_path in files[:20]:  # 限制显示数量
                result += f"- {file_path}\n"
            if len(files) > 20:
                result += f"... 还有 {len(files) - 20} 个文件未显示"
            return result
        else:
            return f"在 {directory} 中未找到包含 '{pattern}' 的文件"

    def _execute_file_preview(self, file_path: str) -> str:
        """执行文件预览"""
        content = data_processor.get_file_content_preview(file_path)
        return f"文件预览 ({file_path}):\n{content}"

    def _execute_compress_dir(self, src_dir: str, dst_archive: str) -> str:
        """执行目录压缩"""
        if data_processor.compress_directory(src_dir, dst_archive):
            return f"目录压缩成功: {src_dir} -> {dst_archive}"
        else:
            return "目录压缩失败"

    def _execute_extract_archive(self, archive_path: str, dst_dir: str) -> str:
        """执行归档解压"""
        if data_processor.extract_archive(archive_path, dst_dir):
            return f"归档解压成功: {archive_path} -> {dst_dir}"
        else:
            return "归档解压失败"

    # 工作流指令执行函数
    def _execute_create_workflow(self, workflow_id: str, name: str) -> str:
        """执行创建工作流"""
        try:
            from ..workflow_engine import workflow_engine
            workflow = workflow_engine.create_workflow(workflow_id, name)
            return f"工作流 '{name}' 创建成功，ID: {workflow_id}"
        except Exception as e:
            return f"创建工作流失败: {str(e)}"

    def _execute_execute_workflow(self, workflow_id: str) -> str:
        """执行运行工作流"""
        try:
            from ..workflow_engine import workflow_engine
            if workflow_id not in workflow_engine.workflows:
                return f"工作流 '{workflow_id}' 不存在"

            workflow = workflow_engine.workflows[workflow_id]
            execution_id = workflow_engine.execute_workflow(workflow)
            return f"工作流 '{workflow_id}' 开始执行，执行ID: {execution_id}"
        except Exception as e:
            return f"执行工作流失败: {str(e)}"

    def _execute_get_workflow_status(self, execution_id: str) -> str:
        """执行获取工作流状态"""
        try:
            from ..workflow_engine import workflow_engine
            status = workflow_engine.get_workflow_status(execution_id)

            if not status:
                return f"工作流执行 '{execution_id}' 不存在"

            result = f"""工作流状态: {execution_id}
状态: {status['status']}
进度: {status['progress']:.1%}
总任务数: {status['total_tasks']}
已完成: {len(status['completed_tasks'])}
失败: {len(status['failed_tasks'])}
运行中: {len(status['running_tasks'])}
待处理: {len(status['pending_tasks'])}"""

            if status['task_results']:
                result += "\n\n任务结果:"
                for task_id, task_result in status['task_results'].items():
                    result += f"\n- {task_id}: {str(task_result)[:50]}..."

            return result

        except Exception as e:
            return f"获取工作流状态失败: {str(e)}"

    def _execute_list_workflows(self) -> str:
        """执行列出工作流"""
        try:
            from ..workflow_engine import workflow_engine
            workflows = workflow_engine.list_workflows()

            if not workflows:
                return "暂无已定义的工作流"

            result = f"已定义的工作流 ({len(workflows)} 个):"
            for workflow in workflows:
                result += f"\n- {workflow['id']}: {workflow['name']} ({workflow['task_count']} 个任务)"

            # 同时显示活跃的执行
            active_executions = workflow_engine.list_active_executions()
            if active_executions:
                result += f"\n\n活跃的执行 ({len(active_executions)} 个):"
                for execution in active_executions:
                    if execution:
                        progress = execution.get('progress', 0) * 100
                        result += f"\n- {execution['execution_id']}: {execution['status']} ({progress:.1f}%)"

            return result

        except Exception as e:
            return f"列出工作流失败: {str(e)}"

    def _execute_cancel_workflow(self, execution_id: str) -> str:
        """执行取消工作流"""
        try:
            from ..workflow_engine import workflow_engine
            success = workflow_engine.cancel_workflow(execution_id)

            if success:
                return f"工作流 '{execution_id}' 已取消"
            else:
                return f"取消工作流失败，可能已经完成或不存在"

        except Exception as e:
            return f"取消工作流失败: {str(e)}"


# 全局指令解析器实例
command_parser = CommandParser()