"""
AI Computer Brain 自动化任务编排引擎

提供工作流编排功能：
- 任务依赖管理
- 并行和串行执行
- 条件分支和循环
- 错误处理和重试
- 状态监控和控制
"""

import time
import threading
import uuid
from enum import Enum
from typing import Dict, Any, List, Optional, Callable, Set
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, Future, as_completed

from .logging_config import main_logger, log_performance
from .audit_logger import audit_logger, AuditEvent, AuditEventType


class WorkflowStatus(Enum):
    """工作流状态"""
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


@dataclass
class WorkflowTask:
    """工作流任务"""
    id: str
    name: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    max_retries: int = 0
    retry_delay: float = 1.0
    timeout: Optional[float] = None
    conditional: Optional[Callable[[], bool]] = None
    recovery_task_id: Optional[str] = None

    # 运行时状态
    status: TaskStatus = TaskStatus.PENDING
    retry_count: int = 0
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    result: Any = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


@dataclass
class WorkflowExecution:
    """工作流执行实例"""
    workflow_id: str
    status: WorkflowStatus = WorkflowStatus.CREATED
    tasks: Dict[str, WorkflowTask] = field(default_factory=dict)
    task_results: Dict[str, Any] = field(default_factory=dict)
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    progress: float = 0.0

    @property
    def completed_tasks(self) -> List[str]:
        """已完成的任务"""
        return [task_id for task_id, task in self.tasks.items()
                if task.status == TaskStatus.COMPLETED]

    @property
    def failed_tasks(self) -> List[str]:
        """失败的任务"""
        return [task_id for task_id, task in self.tasks.items()
                if task.status == TaskStatus.FAILED]

    @property
    def running_tasks(self) -> List[str]:
        """运行中的任务"""
        return [task_id for task_id, task in self.tasks.items()
                if task.status == TaskStatus.RUNNING]

    @property
    def pending_tasks(self) -> List[str]:
        """待处理的任务"""
        return [task_id for task_id, task in self.tasks.items()
                if task.status == TaskStatus.PENDING]


class Workflow:
    """工作流定义"""

    def __init__(self, workflow_id: str, name: str, description: str = ""):
        """
        初始化工作流

        Args:
            workflow_id: 工作流ID
            name: 工作流名称
            description: 工作流描述
        """
        self.id = workflow_id
        self.name = name
        self.description = description
        self.tasks: Dict[str, WorkflowTask] = {}
        self.dependencies: Dict[str, List[str]] = {}
        self.reverse_dependencies: Dict[str, List[str]] = {}  # 反向依赖
        self.status = WorkflowStatus.CREATED
        self.created_at = time.time()

    def add_task(self, task_id: str, name: str, func: Callable,
                dependencies: Optional[List[str]] = None,
                max_retries: int = 0, timeout: Optional[float] = None,
                **kwargs) -> WorkflowTask:
        """
        添加任务

        Args:
            task_id: 任务ID
            name: 任务名称
            func: 任务函数
            dependencies: 依赖任务列表
            max_retries: 最大重试次数
            timeout: 超时时间
            **kwargs: 其他参数

        Returns:
            创建的任务对象
        """
        if task_id in self.tasks:
            raise ValueError(f"任务 {task_id} 已存在")

        task = WorkflowTask(
            id=task_id,
            name=name,
            func=func,
            dependencies=dependencies or [],
            max_retries=max_retries,
            timeout=timeout,
            kwargs=kwargs
        )

        self.tasks[task_id] = task
        self.dependencies[task_id] = task.dependencies

        # 建立反向依赖关系
        for dep in task.dependencies:
            if dep not in self.reverse_dependencies:
                self.reverse_dependencies[dep] = []
            self.reverse_dependencies[dep].append(task_id)

        return task

    def add_conditional_task(self, task_id: str, name: str, condition: Callable[[], bool],
                           func: Callable, description: str = "",
                           dependencies: Optional[List[str]] = None) -> WorkflowTask:
        """
        添加条件任务

        Args:
            task_id: 任务ID
            name: 任务名称
            condition: 条件检查函数
            func: 任务执行函数
            description: 任务描述
            dependencies: 依赖任务列表

        Returns:
            创建的任务对象
        """
        def conditional_func():
            if condition():
                main_logger.info(f"条件满足，执行任务: {name}")
                return func()
            else:
                main_logger.info(f"条件不满足，跳过任务: {name}")
                return None

        return self.add_task(task_id, name, conditional_func, dependencies)

    def add_loop_task(self, task_id: str, name: str, condition: Callable[[], bool],
                     func: Callable, description: str = "",
                     max_iterations: int = 100) -> WorkflowTask:
        """
        添加循环任务

        Args:
            task_id: 任务ID
            name: 任务名称
            condition: 循环条件函数
            func: 循环执行函数
            description: 任务描述
            max_iterations: 最大循环次数

        Returns:
            创建的任务对象
        """
        iteration_count = 0

        def loop_func():
            nonlocal iteration_count
            results = []

            while condition() and iteration_count < max_iterations:
                iteration_count += 1
                main_logger.debug(f"循环任务 {name} 执行第 {iteration_count} 次")
                try:
                    result = func()
                    results.append(result)
                except Exception as e:
                    main_logger.error(f"循环任务 {name} 第 {iteration_count} 次执行失败: {e}")
                    break

            return results

        return self.add_task(task_id, name, loop_func)

    def add_recovery_task(self, failed_task_id: str, recovery_task_id: str,
                         name: str, recovery_func: Callable) -> WorkflowTask:
        """
        添加恢复任务

        Args:
            failed_task_id: 失败的任务ID
            recovery_task_id: 恢复任务ID
            name: 恢复任务名称
            recovery_func: 恢复执行函数

        Returns:
            创建的恢复任务对象
        """
        if failed_task_id not in self.tasks:
            raise ValueError(f"原任务 {failed_task_id} 不存在")

        # 设置原任务的恢复任务
        self.tasks[failed_task_id].recovery_task_id = recovery_task_id

        # 添加恢复任务（依赖于原任务）
        return self.add_task(recovery_task_id, name, recovery_func, dependencies=[failed_task_id])

    def validate(self) -> bool:
        """
        验证工作流定义

        Returns:
            是否有效
        """
        # 检查循环依赖
        if self._has_circular_dependencies():
            main_logger.error(f"工作流 {self.id} 存在循环依赖")
            return False

        # 检查所有依赖的任务都存在
        for task_id, deps in self.dependencies.items():
            for dep in deps:
                if dep not in self.tasks:
                    main_logger.error(f"工作流 {self.id} 任务 {task_id} 的依赖 {dep} 不存在")
                    return False

        return True

    def _has_circular_dependencies(self) -> bool:
        """检查是否存在循环依赖"""
        def visit(task_id: str, visited: Set[str], path: Set[str]) -> bool:
            if task_id in path:
                return True  # 发现循环
            if task_id in visited:
                return False  # 已访问过

            visited.add(task_id)
            path.add(task_id)

            for dep in self.dependencies.get(task_id, []):
                if visit(dep, visited, path):
                    return True

            path.remove(task_id)
            return False

        visited = set()
        for task_id in self.tasks:
            if visit(task_id, visited, set()):
                return True

        return False


class WorkflowEngine:
    """工作流引擎"""

    def __init__(self, max_workers: int = 4):
        """
        初始化工作流引擎

        Args:
            max_workers: 最大并发线程数
        """
        self.max_workers = max_workers
        self.workflows: Dict[str, Workflow] = {}
        self.active_workflows: Dict[str, WorkflowExecution] = {}
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.lock = threading.RLock()
        self.running = True

        # 启动状态监控线程
        self.monitor_thread = threading.Thread(target=self._monitor_workflows, daemon=True)
        self.monitor_thread.start()

        main_logger.info(f"工作流引擎初始化完成，最大并发数: {max_workers}")

    def create_workflow(self, workflow_id: str, name: str, description: str = "") -> Workflow:
        """
        创建工作流

        Args:
            workflow_id: 工作流ID
            name: 工作流名称
            description: 工作流描述

        Returns:
            创建的工作流对象
        """
        workflow = Workflow(workflow_id, name, description)
        self.workflows[workflow_id] = workflow
        return workflow

    def execute_workflow(self, workflow: Workflow) -> str:
        """
        执行工作流

        Args:
            workflow: 要执行的工作流

        Returns:
            执行实例ID
        """
        if not workflow.validate():
            raise ValueError(f"工作流 {workflow.id} 验证失败")

        execution_id = f"{workflow.id}_{int(time.time())}_{uuid.uuid4().hex[:8]}"

        with self.lock:
            execution = WorkflowExecution(
                workflow_id=execution_id,
                status=WorkflowStatus.RUNNING,
                start_time=time.time()
            )

            # 复制任务到执行实例
            for task_id, task in workflow.tasks.items():
                execution.tasks[task_id] = WorkflowTask(
                    id=task.id,
                    name=task.name,
                    func=task.func,
                    args=task.args,
                    kwargs=task.kwargs,
                    dependencies=task.dependencies.copy(),
                    max_retries=task.max_retries,
                    retry_delay=task.retry_delay,
                    timeout=task.timeout
                )

            self.active_workflows[execution_id] = execution

        # 异步执行工作流
        self.executor.submit(self._execute_workflow_async, execution)

        # 记录审计事件
        audit_logger.log_event(AuditEvent(
            event_type=AuditEventType.COMMAND_EXECUTE,
            user_id="system",
            resource="workflow_engine",
            action="execute_workflow",
            status="started",
            details={"workflow_id": workflow.id, "execution_id": execution_id}
        ))

        main_logger.info(f"工作流 {workflow.id} 开始执行，执行ID: {execution_id}")
        return execution_id

    def _execute_workflow_async(self, execution: WorkflowExecution):
        """异步执行工作流"""
        try:
            # 拓扑排序任务
            sorted_tasks = self._topological_sort(execution.tasks)

            # 执行任务
            futures = {}
            completed_tasks = set()

            while sorted_tasks and execution.status == WorkflowStatus.RUNNING:
                # 找出可以执行的任务（所有依赖都已完成）
                ready_tasks = []
                for task_id in sorted_tasks:
                    task = execution.tasks[task_id]
                    if all(dep in completed_tasks for dep in task.dependencies):
                        ready_tasks.append(task_id)

                if not ready_tasks:
                    # 没有就绪的任务，等待一会
                    time.sleep(0.1)
                    continue

                # 并行执行就绪的任务
                for task_id in ready_tasks:
                    task = execution.tasks[task_id]
                    future = self.executor.submit(self._execute_task, execution, task)
                    futures[future] = task_id

                    sorted_tasks.remove(task_id)
                    task.status = TaskStatus.RUNNING
                    task.start_time = time.time()

                # 等待任务完成
                for future in as_completed(futures, timeout=30):
                    task_id = futures[future]
                    try:
                        result = future.result()
                        completed_tasks.add(task_id)
                        execution.task_results[task_id] = result

                        task = execution.tasks[task_id]
                        task.status = TaskStatus.COMPLETED
                        task.end_time = time.time()
                        task.execution_time = task.end_time - (task.start_time or task.end_time)
                        task.result = result

                        main_logger.info(f"任务 {task_id} 执行完成")

                    except Exception as e:
                        main_logger.error(f"任务 {task_id} 执行失败: {e}")

                        task = execution.tasks[task_id]
                        task.status = TaskStatus.FAILED
                        task.error = str(e)
                        task.end_time = time.time()

                        # 处理恢复任务
                        if task.recovery_task_id and task.recovery_task_id in execution.tasks:
                            recovery_task = execution.tasks[task.recovery_task_id]
                            if recovery_task.status == TaskStatus.PENDING:
                                main_logger.info(f"执行恢复任务: {task.recovery_task_id}")
                                try:
                                    recovery_result = self._execute_task(execution, recovery_task)
                                    completed_tasks.add(task.recovery_task_id)
                                    execution.task_results[task.recovery_task_id] = recovery_result
                                except Exception as recovery_e:
                                    main_logger.error(f"恢复任务 {task.recovery_task_id} 执行失败: {recovery_e}")

            # 更新执行状态
            failed_tasks = [t for t in execution.tasks.values() if t.status == TaskStatus.FAILED]
            if failed_tasks:
                execution.status = WorkflowStatus.FAILED
            else:
                execution.status = WorkflowStatus.COMPLETED

            execution.end_time = time.time()
            execution.progress = 1.0

            main_logger.info(f"工作流 {execution.workflow_id} 执行完成，状态: {execution.status.value}")

        except Exception as e:
            main_logger.error(f"工作流 {execution.workflow_id} 执行异常: {e}")
            execution.status = WorkflowStatus.FAILED
            execution.end_time = time.time()

    def _execute_task(self, execution: WorkflowExecution, task: WorkflowTask) -> Any:
        """执行单个任务"""
        retry_count = 0
        last_exception = None

        while retry_count <= task.max_retries:
            try:
                # 设置超时
                import signal
                if task.timeout:
                    def timeout_handler(signum, frame):
                        raise TimeoutError(f"任务 {task.id} 执行超时")
                    signal.signal(signal.SIGALRM, timeout_handler)
                    signal.alarm(int(task.timeout))

                # 执行任务
                result = task.func(*task.args, **task.kwargs)

                # 取消超时
                if task.timeout:
                    signal.alarm(0)

                return result

            except Exception as e:
                last_exception = e
                retry_count += 1

                if retry_count <= task.max_retries:
                    main_logger.warning(f"任务 {task.id} 执行失败，重试 {retry_count}/{task.max_retries}: {e}")
                    time.sleep(task.retry_delay)
                else:
                    main_logger.error(f"任务 {task.id} 执行失败，已达到最大重试次数: {e}")
                    raise e

    def _topological_sort(self, tasks: Dict[str, WorkflowTask]) -> List[str]:
        """拓扑排序任务"""
        # Kahn算法实现
        result = []
        in_degree = {task_id: len(task.dependencies) for task_id, task in tasks.items()}
        queue = [task_id for task_id, degree in in_degree.items() if degree == 0]

        while queue:
            current = queue.pop(0)
            result.append(current)

            # 减少依赖此任务的任务的入度
            for task_id, task in tasks.items():
                if current in task.dependencies:
                    in_degree[task_id] -= 1
                    if in_degree[task_id] == 0:
                        queue.append(task_id)

        # 检查是否存在循环依赖
        if len(result) != len(tasks):
            raise ValueError("存在循环依赖，无法排序任务")

        return result

    def get_workflow_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        获取工作流执行状态

        Args:
            execution_id: 执行ID

        Returns:
            状态信息字典
        """
        with self.lock:
            execution = self.active_workflows.get(execution_id)
            if not execution:
                return None

            # 计算进度
            total_tasks = len(execution.tasks)
            completed_count = len(execution.completed_tasks)

            if total_tasks > 0:
                execution.progress = completed_count / total_tasks

            return {
                "execution_id": execution_id,
                "workflow_id": execution.workflow_id,
                "status": execution.status.value,
                "progress": execution.progress,
                "start_time": execution.start_time,
                "end_time": execution.end_time,
                "total_tasks": total_tasks,
                "completed_tasks": execution.completed_tasks,
                "failed_tasks": execution.failed_tasks,
                "running_tasks": execution.running_tasks,
                "pending_tasks": execution.pending_tasks,
                "task_results": execution.task_results
            }

    def cancel_workflow(self, execution_id: str) -> bool:
        """
        取消工作流执行

        Args:
            execution_id: 执行ID

        Returns:
            是否成功取消
        """
        with self.lock:
            execution = self.active_workflows.get(execution_id)
            if not execution or execution.status not in [WorkflowStatus.RUNNING, WorkflowStatus.CREATED]:
                return False

            execution.status = WorkflowStatus.CANCELLED
            execution.end_time = time.time()

            # 取消所有待处理和运行中的任务
            for task in execution.tasks.values():
                if task.status in [TaskStatus.PENDING, TaskStatus.RUNNING]:
                    task.status = TaskStatus.CANCELLED

            main_logger.info(f"工作流 {execution_id} 已取消")
            return True

    def list_workflows(self) -> List[Dict[str, Any]]:
        """
        列出所有工作流

        Returns:
            工作流列表
        """
        with self.lock:
            return [
                {
                    "id": workflow.id,
                    "name": workflow.name,
                    "description": workflow.description,
                    "task_count": len(workflow.tasks),
                    "status": workflow.status.value,
                    "created_at": workflow.created_at
                }
                for workflow in self.workflows.values()
            ]

    def list_active_executions(self) -> List[Dict[str, Any]]:
        """
        列出活跃的执行实例

        Returns:
            执行实例列表
        """
        with self.lock:
            return [
                self.get_workflow_status(execution_id)
                for execution_id in self.active_workflows.keys()
            ]

    def _monitor_workflows(self):
        """监控工作流状态"""
        while self.running:
            try:
                # 清理已完成的执行实例（保留24小时）
                current_time = time.time()
                to_remove = []

                with self.lock:
                    for execution_id, execution in self.active_workflows.items():
                        if (execution.status in [WorkflowStatus.COMPLETED, WorkflowStatus.FAILED, WorkflowStatus.CANCELLED] and
                            execution.end_time and current_time - execution.end_time > 24 * 3600):
                            to_remove.append(execution_id)

                    for execution_id in to_remove:
                        del self.active_workflows[execution_id]

                if to_remove:
                    main_logger.info(f"清理了 {len(to_remove)} 个过期的执行实例")

            except Exception as e:
                main_logger.error(f"工作流监控异常: {e}")

            time.sleep(300)  # 每5分钟检查一次

    def shutdown(self):
        """关闭引擎"""
        main_logger.info("正在关闭工作流引擎...")

        self.running = False

        # 取消所有活跃的工作流
        with self.lock:
            for execution_id in list(self.active_workflows.keys()):
                self.cancel_workflow(execution_id)

        # 关闭线程池
        self.executor.shutdown(wait=True)

        main_logger.info("工作流引擎已关闭")


# 全局工作流引擎实例
workflow_engine = WorkflowEngine()