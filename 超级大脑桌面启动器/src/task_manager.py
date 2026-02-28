"""
AI Computer Brain 任务管理模块

提供并发任务处理能力，包括：
- 任务队列管理
- 线程池控制
- 任务优先级
- 资源限制
- 任务状态跟踪
"""

import threading
import queue
import time
import uuid
from enum import Enum
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, Future
from .logging_config import main_logger
from .error_handler import error_handler


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 运行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消


class TaskPriority(Enum):
    """任务优先级枚举"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Task:
    """任务数据类"""
    id: str
    name: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    result: Any = None
    error: Optional[str] = None
    progress: float = 0.0
    dependencies: List[str] = field(default_factory=list)  # 依赖的任务ID


class TaskManager:
    """任务管理器"""

    def __init__(self, max_workers: int = 3, max_queue_size: int = 10):
        """
        初始化任务管理器

        Args:
            max_workers: 最大并发线程数
            max_queue_size: 队列最大大小
        """
        self.max_workers = max_workers
        self.max_queue_size = max_queue_size

        # 任务队列（按优先级排序）
        self.task_queue: queue.PriorityQueue = queue.PriorityQueue(maxsize=max_queue_size)

        # 任务存储
        self.tasks: Dict[str, Task] = {}
        self.tasks_lock = threading.RLock()

        # 线程池
        self.executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="TaskWorker")

        # 工作线程
        self.worker_thread: Optional[threading.Thread] = None
        self.running = False

        # 资源锁（避免多个任务同时访问共享资源）
        self.resource_locks = {
            "cursor_api": threading.Semaphore(1),  # Cursor API每次只能一个任务使用
            "file_system": threading.Semaphore(2),  # 文件系统最多2个并发操作
            "process_control": threading.Semaphore(1),  # 进程控制每次只能一个任务
        }

        main_logger.info(f"任务管理器初始化完成 - 最大线程数: {max_workers}, 队列大小: {max_queue_size}")

    def start(self):
        """启动任务管理器"""
        if self.running:
            return

        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, name="TaskManager")
        self.worker_thread.daemon = True
        self.worker_thread.start()

        main_logger.info("任务管理器已启动")

    def stop(self, timeout: float = 5.0):
        """停止任务管理器"""
        if not self.running:
            return

        main_logger.info("正在停止任务管理器...")
        self.running = False

        # 等待工作线程结束
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=timeout)

        # 关闭线程池
        self.executor.shutdown(wait=True, timeout=timeout)

        main_logger.info("任务管理器已停止")

    def submit_task(self, name: str, func: Callable, *args,
                   priority: TaskPriority = TaskPriority.NORMAL,
                   dependencies: Optional[List[str]] = None,
                   **kwargs) -> str:
        """
        提交任务到队列

        Args:
            name: 任务名称
            func: 要执行的函数
            priority: 任务优先级
            dependencies: 依赖的任务ID列表
            *args, **kwargs: 函数参数

        Returns:
            任务ID
        """
        task_id = str(uuid.uuid4())

        task = Task(
            id=task_id,
            name=name,
            func=func,
            args=args,
            kwargs=kwargs,
            priority=priority,
            dependencies=dependencies or []
        )

        with self.tasks_lock:
            self.tasks[task_id] = task

        # 计算优先级值（负数使高优先级排在前面）
        priority_value = (-priority.value, task.created_at)

        try:
            self.task_queue.put((priority_value, task_id), timeout=1.0)
            main_logger.info(f"任务已提交: {name} (ID: {task_id}, 优先级: {priority.name})")
            return task_id
        except queue.Full:
            with self.tasks_lock:
                del self.tasks[task_id]
            error_msg = f"任务队列已满，无法提交任务: {name}"
            main_logger.error(error_msg)
            raise Exception(error_msg)

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务状态

        Args:
            task_id: 任务ID

        Returns:
            任务状态信息字典
        """
        with self.tasks_lock:
            task = self.tasks.get(task_id)
            if not task:
                return None

            return {
                "id": task.id,
                "name": task.name,
                "status": task.status.value,
                "priority": task.priority.name,
                "progress": task.progress,
                "created_at": task.created_at,
                "started_at": task.started_at,
                "completed_at": task.completed_at,
                "result": task.result,
                "error": task.error,
                "dependencies": task.dependencies.copy()
            }

    def cancel_task(self, task_id: str) -> bool:
        """
        取消任务

        Args:
            task_id: 任务ID

        Returns:
            是否成功取消
        """
        with self.tasks_lock:
            task = self.tasks.get(task_id)
            if not task or task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                return False

            task.status = TaskStatus.CANCELLED
            main_logger.info(f"任务已取消: {task.name} (ID: {task_id})")
            return True

    def get_queue_status(self) -> Dict[str, Any]:
        """获取队列状态"""
        with self.tasks_lock:
            stats = {
                "queue_size": self.task_queue.qsize(),
                "max_queue_size": self.max_queue_size,
                "active_workers": self.max_workers,
                "total_tasks": len(self.tasks),
                "pending_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.PENDING]),
                "running_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.RUNNING]),
                "completed_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.COMPLETED]),
                "failed_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.FAILED]),
            }

        return stats

    def _check_dependencies(self, task: Task) -> bool:
        """
        检查任务依赖是否满足

        Args:
            task: 任务对象

        Returns:
            依赖是否满足
        """
        if not task.dependencies:
            return True

        with self.tasks_lock:
            for dep_id in task.dependencies:
                dep_task = self.tasks.get(dep_id)
                if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                    return False

        return True

    def _acquire_resources(self, task: Task) -> List[str]:
        """
        获取任务所需的资源锁

        Args:
            task: 任务对象

        Returns:
            获取的资源锁名称列表
        """
        acquired_locks = []

        # 根据任务类型确定需要的资源锁
        if "cursor" in task.name.lower():
            if self.resource_locks["cursor_api"].acquire(timeout=1.0):
                acquired_locks.append("cursor_api")

        if "file" in task.name.lower() or "save" in task.name.lower():
            if self.resource_locks["file_system"].acquire(timeout=1.0):
                acquired_locks.append("file_system")

        if "software" in task.name.lower() or "process" in task.name.lower():
            if self.resource_locks["process_control"].acquire(timeout=1.0):
                acquired_locks.append("process_control")

        return acquired_locks

    def _release_resources(self, locks: List[str]):
        """
        释放资源锁

        Args:
            locks: 要释放的锁名称列表
        """
        for lock_name in locks:
            if lock_name in self.resource_locks:
                self.resource_locks[lock_name].release()

    def _execute_task(self, task: Task) -> Any:
        """
        执行任务

        Args:
            task: 任务对象

        Returns:
            任务执行结果
        """
        try:
            # 获取资源锁
            acquired_locks = self._acquire_resources(task)

            if len(acquired_locks) < len([k for k in self.resource_locks.keys() if k in task.name.lower()]):
                main_logger.warning(f"任务 {task.name} 未能获取所有所需资源锁")
                return None

            # 执行任务
            main_logger.info(f"开始执行任务: {task.name}")
            result = task.func(*task.args, **task.kwargs)

            # 释放资源锁
            self._release_resources(acquired_locks)

            return result

        except Exception as e:
            # 释放资源锁（异常情况下也要释放）
            self._release_resources(self.resource_locks.keys())
            raise e

    def _worker_loop(self):
        """工作线程主循环"""
        main_logger.info("任务管理器工作线程已启动")

        while self.running:
            try:
                # 获取下一个任务
                try:
                    priority_value, task_id = self.task_queue.get(timeout=1.0)
                except queue.Empty:
                    continue

                with self.tasks_lock:
                    task = self.tasks.get(task_id)
                    if not task or task.status != TaskStatus.PENDING:
                        continue

                    # 检查依赖
                    if not self._check_dependencies(task):
                        # 依赖未满足，重新放回队列
                        self.task_queue.put((priority_value, task_id))
                        continue

                    # 更新任务状态
                    task.status = TaskStatus.RUNNING
                    task.started_at = time.time()

                main_logger.info(f"开始处理任务: {task.name} (ID: {task_id})")

                # 提交到线程池执行
                future = self.executor.submit(self._execute_task, task)

                def on_complete(fut: Future):
                    """任务完成回调"""
                    try:
                        result = fut.result()
                        with self.tasks_lock:
                            task.status = TaskStatus.COMPLETED
                            task.completed_at = time.time()
                            task.result = result
                            task.progress = 1.0

                        main_logger.info(f"任务完成: {task.name} (ID: {task_id})")

                    except Exception as e:
                        error_info = error_handler.handle_error(e, f"task_{task.name}")
                        error_msg = error_handler.format_user_message(error_info)

                        with self.tasks_lock:
                            task.status = TaskStatus.FAILED
                            task.completed_at = time.time()
                            task.error = error_msg

                        main_logger.error(f"任务失败: {task.name} (ID: {task_id}) - {error_msg}")

                future.add_done_callback(on_complete)
                self.task_queue.task_done()

            except Exception as e:
                main_logger.error(f"任务管理器工作循环异常: {e}")

        main_logger.info("任务管理器工作线程已退出")

    def cleanup_completed_tasks(self, max_age: int = 3600):
        """
        清理已完成的任务

        Args:
            max_age: 最大保留时间（秒）
        """
        current_time = time.time()

        with self.tasks_lock:
            to_remove = []
            for task_id, task in self.tasks.items():
                if (task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED] and
                    task.completed_at and
                    current_time - task.completed_at > max_age):
                    to_remove.append(task_id)

            for task_id in to_remove:
                del self.tasks[task_id]

            if to_remove:
                main_logger.info(f"已清理 {len(to_remove)} 个过期任务")


# 全局任务管理器实例
task_manager = TaskManager(max_workers=3, max_queue_size=20)