"""
文件管理插件示例

提供高级文件管理功能：
- 批量文件操作
- 文件搜索和过滤
- 文件监控
- 智能文件整理
"""

import os
import shutil
import time
from typing import Dict, Any, List, Optional
from pathlib import Path

from ..plugin_system import PluginInterface
from ..logging_config import main_logger


class FileManagerPlugin(PluginInterface):
    """文件管理插件"""

    name = "file_manager"
    version = "1.0.0"
    description = "高级文件管理插件，提供批量操作、搜索、监控等功能"
    author = "AI Computer Brain"
    dependencies = []
    permissions = ["file_system"]

    def __init__(self):
        super().__init__()
        self.watch_dirs: List[str] = []
        self.file_cache: Dict[str, Dict[str, Any]] = {}
        self.last_scan_time = 0

    def on_load(self) -> bool:
        """插件加载"""
        try:
            main_logger.info("文件管理插件加载中...")

            # 初始化配置
            self.watch_dirs = self.config.get("watch_dirs", [])
            self.scan_interval = self.config.get("scan_interval", 300)  # 5分钟

            main_logger.info(f"文件管理插件加载完成，监控目录: {self.watch_dirs}")
            return True

        except Exception as e:
            main_logger.error(f"文件管理插件加载失败: {e}")
            return False

    def on_unload(self) -> bool:
        """插件卸载"""
        try:
            main_logger.info("文件管理插件卸载中...")

            # 清理资源
            self.file_cache.clear()
            self.watch_dirs.clear()

            main_logger.info("文件管理插件卸载完成")
            return True

        except Exception as e:
            main_logger.error(f"文件管理插件卸载异常: {e}")
            return False

    def get_commands(self) -> List[str]:
        """获取支持的命令"""
        return [
            "batch_copy",
            "batch_move",
            "smart_search",
            "organize_files",
            "monitor_changes",
            "cleanup_temp"
        ]

    def execute_command(self, command: str, args: Any) -> Any:
        """执行命令"""
        try:
            if command == "batch_copy":
                return self._batch_copy(args)
            elif command == "batch_move":
                return self._batch_move(args)
            elif command == "smart_search":
                return self._smart_search(args)
            elif command == "organize_files":
                return self._organize_files(args)
            elif command == "monitor_changes":
                return self._monitor_changes(args)
            elif command == "cleanup_temp":
                return self._cleanup_temp(args)
            else:
                return f"未知命令: {command}"

        except Exception as e:
            main_logger.error(f"文件管理插件命令执行异常: {command} - {e}")
            return f"命令执行失败: {str(e)}"

    def _batch_copy(self, args: Dict[str, Any]) -> str:
        """批量复制文件"""
        source_files = args.get("source_files", [])
        destination_dir = args.get("destination_dir", "")
        overwrite = args.get("overwrite", False)

        if not source_files or not destination_dir:
            return "参数错误：需要 source_files 和 destination_dir"

        success_count = 0
        error_count = 0

        for source_file in source_files:
            try:
                if os.path.exists(source_file):
                    file_name = os.path.basename(source_file)
                    dest_path = os.path.join(destination_dir, file_name)

                    if os.path.exists(dest_path) and not overwrite:
                        error_count += 1
                        continue

                    shutil.copy2(source_file, dest_path)
                    success_count += 1
                    main_logger.info(f"文件复制成功: {source_file} -> {dest_path}")
                else:
                    error_count += 1
                    main_logger.warning(f"源文件不存在: {source_file}")

            except Exception as e:
                error_count += 1
                main_logger.error(f"文件复制失败: {source_file} - {e}")

        return f"批量复制完成：成功 {success_count} 个，失败 {error_count} 个"

    def _batch_move(self, args: Dict[str, Any]) -> str:
        """批量移动文件"""
        source_files = args.get("source_files", [])
        destination_dir = args.get("destination_dir", "")

        if not source_files or not destination_dir:
            return "参数错误：需要 source_files 和 destination_dir"

        success_count = 0
        error_count = 0

        for source_file in source_files:
            try:
                if os.path.exists(source_file):
                    file_name = os.path.basename(source_file)
                    dest_path = os.path.join(destination_dir, file_name)

                    shutil.move(source_file, dest_path)
                    success_count += 1
                    main_logger.info(f"文件移动成功: {source_file} -> {dest_path}")
                else:
                    error_count += 1
                    main_logger.warning(f"源文件不存在: {source_file}")

            except Exception as e:
                error_count += 1
                main_logger.error(f"文件移动失败: {source_file} - {e}")

        return f"批量移动完成：成功 {success_count} 个，失败 {error_count} 个"

    def _smart_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """智能文件搜索"""
        directory = args.get("directory", ".")
        patterns = args.get("patterns", [])
        file_types = args.get("file_types", [])
        size_range = args.get("size_range", None)  # [min_size, max_size] in bytes
        date_range = args.get("date_range", None)  # [start_date, end_date] in timestamp

        if not patterns and not file_types:
            return {"error": "请指定搜索模式或文件类型"}

        results = []
        search_path = Path(directory)

        try:
            for file_path in search_path.rglob("*"):
                if file_path.is_file():
                    # 检查文件名模式
                    if patterns:
                        matched = any(pattern.lower() in file_path.name.lower() for pattern in patterns)
                        if not matched:
                            continue

                    # 检查文件类型
                    if file_types:
                        file_ext = file_path.suffix.lower()
                        if file_ext not in [f".{ft.lower()}" for ft in file_types]:
                            continue

                    # 检查文件大小
                    if size_range:
                        file_size = file_path.stat().st_size
                        if not (size_range[0] <= file_size <= size_range[1]):
                            continue

                    # 检查修改日期
                    if date_range:
                        mtime = file_path.stat().st_mtime
                        if not (date_range[0] <= mtime <= date_range[1]):
                            continue

                    results.append({
                        "path": str(file_path),
                        "name": file_path.name,
                        "size": file_path.stat().st_size,
                        "modified": file_path.stat().st_mtime,
                        "type": file_path.suffix
                    })

                    # 限制结果数量
                    if len(results) >= 100:
                        break

        except Exception as e:
            return {"error": f"搜索异常: {str(e)}"}

        return {
            "total_found": len(results),
            "results": results[:50]  # 限制返回数量
        }

    def _organize_files(self, args: Dict[str, Any]) -> str:
        """智能文件整理"""
        directory = args.get("directory", ".")
        organize_by = args.get("organize_by", "type")  # type, date, size

        if not os.path.exists(directory):
            return f"目录不存在: {directory}"

        organized_count = 0
        error_count = 0

        try:
            for file_path in Path(directory).iterdir():
                if not file_path.is_file():
                    continue

                try:
                    if organize_by == "type":
                        # 按文件类型整理
                        ext = file_path.suffix[1:] if file_path.suffix else "no_extension"
                        target_dir = os.path.join(directory, ext.upper())

                    elif organize_by == "date":
                        # 按修改日期整理
                        mtime = file_path.stat().st_mtime
                        date_str = time.strftime("%Y-%m", time.localtime(mtime))
                        target_dir = os.path.join(directory, date_str)

                    elif organize_by == "size":
                        # 按文件大小整理
                        size = file_path.stat().st_size
                        if size < 1024 * 1024:  # < 1MB
                            size_category = "small"
                        elif size < 100 * 1024 * 1024:  # < 100MB
                            size_category = "medium"
                        else:
                            size_category = "large"
                        target_dir = os.path.join(directory, f"size_{size_category}")

                    else:
                        continue

                    # 创建目标目录
                    os.makedirs(target_dir, exist_ok=True)

                    # 移动文件
                    new_path = os.path.join(target_dir, file_path.name)
                    if not os.path.exists(new_path):
                        shutil.move(str(file_path), new_path)
                        organized_count += 1
                        main_logger.info(f"文件整理: {file_path.name} -> {target_dir}")

                except Exception as e:
                    error_count += 1
                    main_logger.error(f"文件整理失败: {file_path.name} - {e}")

        except Exception as e:
            return f"文件整理异常: {str(e)}"

        return f"文件整理完成：整理 {organized_count} 个文件，失败 {error_count} 个"

    def _monitor_changes(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """监控文件变化"""
        directory = args.get("directory", ".")

        if not os.path.exists(directory):
            return {"error": f"目录不存在: {directory}"}

        current_time = time.time()

        # 定期扫描（避免过于频繁）
        if current_time - self.last_scan_time < 60:  # 1分钟间隔
            return {"status": "skipped", "message": "扫描过于频繁"}

        self.last_scan_time = current_time

        try:
            current_files = {}
            for file_path in Path(directory).rglob("*"):
                if file_path.is_file():
                    stat = file_path.stat()
                    current_files[str(file_path)] = {
                        "size": stat.st_size,
                        "mtime": stat.st_mtime
                    }

            # 检测新增文件
            new_files = []
            for file_path, info in current_files.items():
                if file_path not in self.file_cache:
                    new_files.append({
                        "path": file_path,
                        "size": info["size"],
                        "modified": info["mtime"]
                    })

            # 检测修改文件
            modified_files = []
            for file_path, info in current_files.items():
                if file_path in self.file_cache:
                    cached_info = self.file_cache[file_path]
                    if (info["size"] != cached_info["size"] or
                        abs(info["mtime"] - cached_info["mtime"]) > 1):  # 1秒容差
                        modified_files.append({
                            "path": file_path,
                            "old_size": cached_info["size"],
                            "new_size": info["size"],
                            "modified": info["mtime"]
                        })

            # 检测删除文件
            deleted_files = []
            for file_path in self.file_cache:
                if file_path not in current_files:
                    deleted_files.append({"path": file_path})

            # 更新缓存
            self.file_cache = current_files

            return {
                "scanned_at": current_time,
                "new_files": new_files,
                "modified_files": modified_files,
                "deleted_files": deleted_files,
                "total_files": len(current_files)
            }

        except Exception as e:
            return {"error": f"文件监控异常: {str(e)}"}

    def _cleanup_temp(self, args: Dict[str, Any]) -> str:
        """清理临时文件"""
        directories = args.get("directories", ["./temp", "C:\\Temp", "/tmp"])
        patterns = args.get("patterns", ["*.tmp", "*.temp", "*.log", "*.cache"])
        max_age_days = args.get("max_age_days", 7)

        cleaned_count = 0
        total_size = 0
        error_count = 0

        cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)

        for directory in directories:
            if not os.path.exists(directory):
                main_logger.debug(f"目录不存在，跳过: {directory}")
                continue

            try:
                for pattern in patterns:
                    for file_path in Path(directory).glob(f"**/{pattern}"):
                        try:
                            if file_path.is_file():
                                stat = file_path.stat()
                                if stat.st_mtime < cutoff_time:
                                    file_size = stat.st_size
                                    os.remove(file_path)
                                    cleaned_count += 1
                                    total_size += file_size
                                    main_logger.debug(f"清理临时文件: {file_path}")

                        except Exception as e:
                            error_count += 1
                            main_logger.warning(f"清理文件失败: {file_path} - {e}")

            except Exception as e:
                main_logger.error(f"清理目录异常: {directory} - {e}")

        size_mb = total_size / (1024 * 1024)
        return f"临时文件清理完成：删除 {cleaned_count} 个文件，释放 {size_mb:.2f}MB 空间，失败 {error_count} 个"

    def get_status(self) -> Dict[str, Any]:
        """获取插件状态"""
        return {
            **super().get_status(),
            "watch_dirs": self.watch_dirs,
            "cached_files": len(self.file_cache),
            "last_scan": self.last_scan_time
        }