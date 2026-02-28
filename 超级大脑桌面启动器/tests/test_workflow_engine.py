"""
自动化任务编排测试用例

测试覆盖：
- 工作流定义和执行
- 任务依赖管理
- 条件分支和循环
- 错误处理和重试
- 工作流状态监控
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestWorkflowEngine:
    """工作流引擎测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.workflow_engine import WorkflowEngine, Workflow, WorkflowTask, WorkflowStatus
        self.WorkflowEngine = WorkflowEngine
        self.Workflow = Workflow
        self.WorkflowTask = WorkflowTask
        self.WorkflowStatus = WorkflowStatus

    def teardown_method(self):
        """测试后清理"""
        pass

    @pytest.mark.unit
    def test_workflow_engine_initialization(self):
        """测试工作流引擎初始化"""
        engine = self.WorkflowEngine()

        assert engine is not None
        assert isinstance(engine.workflows, dict)
        assert isinstance(engine.active_workflows, dict)

    @pytest.mark.unit
    def test_workflow_creation(self):
        """测试工作流创建"""
        workflow = self.Workflow("test_workflow", "Test workflow")

        assert workflow.id == "test_workflow"
        assert workflow.name == "Test workflow"
        assert workflow.status == self.WorkflowStatus.CREATED
        assert isinstance(workflow.tasks, dict)
        assert isinstance(workflow.dependencies, dict)

    @pytest.mark.unit
    def test_workflow_task_creation(self):
        """测试工作流任务创建"""
        def sample_task():
            return "task executed"

        task = self.WorkflowTask("task1", "Sample task", sample_task)

        assert task.id == "task1"
        assert task.name == "Sample task"
        assert task.func == sample_task
        assert task.status == "pending"
        assert task.retry_count == 0

    @pytest.mark.unit
    def test_workflow_task_with_dependencies(self):
        """测试带依赖的任务"""
        workflow = self.Workflow("test_workflow", "Test workflow")

        # 添加任务
        task1 = workflow.add_task("task1", "First task", lambda: "result1")
        task2 = workflow.add_task("task2", "Second task", lambda: "result2", dependencies=["task1"])

        assert "task1" in workflow.tasks
        assert "task2" in workflow.tasks
        assert task2.dependencies == ["task1"]
        assert workflow.dependencies["task2"] == ["task1"]

    @pytest.mark.unit
    def test_workflow_execution_simple(self):
        """测试简单工作流执行"""
        workflow = self.Workflow("simple_workflow", "Simple workflow")

        # 添加任务
        results = []
        workflow.add_task("task1", "Task 1", lambda: results.append("task1_done"))
        workflow.add_task("task2", "Task 2", lambda: results.append("task2_done"))

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.1)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert len(results) == 2
        assert "task1_done" in results
        assert "task2_done" in results

    @pytest.mark.unit
    def test_workflow_execution_with_dependencies(self):
        """测试带依赖关系的工作流执行"""
        workflow = self.Workflow("dep_workflow", "Workflow with dependencies")

        execution_order = []

        # 添加有依赖关系的任务
        workflow.add_task("init", "Initialize", lambda: execution_order.append("init"))
        workflow.add_task("process", "Process", lambda: execution_order.append("process"), dependencies=["init"])
        workflow.add_task("cleanup", "Cleanup", lambda: execution_order.append("cleanup"), dependencies=["process"])

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.2)

        # 检查执行顺序
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert execution_order == ["init", "process", "cleanup"]

    @pytest.mark.unit
    def test_workflow_execution_with_failure(self):
        """测试工作流执行失败处理"""
        workflow = self.Workflow("fail_workflow", "Workflow with failure")

        results = []

        def failing_task():
            results.append("failed")
            raise Exception("Task failed")

        def success_task():
            results.append("success")

        # 添加任务：失败任务后面跟着成功任务
        workflow.add_task("fail_task", "Failing task", failing_task)
        workflow.add_task("success_task", "Success task", success_task, dependencies=["fail_task"])

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.2)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "failed"
        assert len(results) == 1  # 只有失败任务执行了
        assert "failed" in results

    @pytest.mark.unit
    def test_workflow_task_retry(self):
        """测试任务重试机制"""
        workflow = self.Workflow("retry_workflow", "Workflow with retry")

        attempt_count = 0

        def flaky_task():
            nonlocal attempt_count
            attempt_count += 1
            if attempt_count < 3:
                raise Exception(f"Attempt {attempt_count} failed")
            return "success"

        # 添加带重试的任务
        workflow.add_task("retry_task", "Retry task", flaky_task, max_retries=3)

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.5)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert attempt_count == 3  # 应该重试了3次

    @pytest.mark.unit
    def test_workflow_conditional_execution(self):
        """测试条件执行"""
        workflow = self.Workflow("conditional_workflow", "Workflow with conditions")

        results = []

        def check_condition():
            # 模拟条件检查
            return True  # 条件满足

        def conditional_task():
            results.append("conditional_executed")

        # 添加条件任务
        workflow.add_conditional_task(
            "check_condition",
            "Check condition",
            check_condition,
            conditional_task,
            "Condition met"
        )

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.1)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert "conditional_executed" in results

    @pytest.mark.unit
    def test_workflow_loop_execution(self):
        """测试循环执行"""
        workflow = self.Workflow("loop_workflow", "Workflow with loop")

        counter = 0

        def loop_condition():
            nonlocal counter
            return counter < 3

        def loop_task():
            nonlocal counter
            counter += 1

        # 添加循环任务
        workflow.add_loop_task(
            "loop_task",
            "Loop task",
            loop_condition,
            loop_task,
            "Process items"
        )

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.2)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert counter == 3

    @pytest.mark.unit
    def test_workflow_parallel_execution(self):
        """测试并行执行"""
        workflow = self.Workflow("parallel_workflow", "Workflow with parallel tasks")

        results = []
        start_times = []

        def parallel_task(task_id):
            start_times.append(time.time())
            time.sleep(0.1)  # 模拟处理时间
            results.append(f"task_{task_id}_done")

        # 添加并行任务（无依赖关系）
        workflow.add_task("parallel_1", "Parallel Task 1", lambda: parallel_task(1))
        workflow.add_task("parallel_2", "Parallel Task 2", lambda: parallel_task(2))
        workflow.add_task("parallel_3", "Parallel Task 3", lambda: parallel_task(3))

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.3)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"
        assert len(results) == 3
        assert len(start_times) == 3

        # 检查是否并行执行（所有任务几乎同时开始）
        time_diffs = [t - min(start_times) for t in start_times]
        max_diff = max(time_diffs)
        assert max_diff < 0.05  # 时间差应该很小

    @pytest.mark.unit
    def test_workflow_status_monitoring(self):
        """测试工作流状态监控"""
        workflow = self.Workflow("monitor_workflow", "Workflow for monitoring")

        # 添加长时间运行的任务
        def long_task():
            time.sleep(0.2)
            return "completed"

        workflow.add_task("long_task", "Long running task", long_task)

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 立即检查状态（应该正在运行）
        status = engine.get_workflow_status(workflow_id)
        assert status["status"] in ["running", "pending", "completed"]

        # 等待完成
        time.sleep(0.3)

        # 检查最终状态
        final_status = engine.get_workflow_status(workflow_id)
        assert final_status["status"] == "completed"
        assert "long_task" in final_status["completed_tasks"]

    @pytest.mark.unit
    def test_workflow_cancellation(self):
        """测试工作流取消"""
        workflow = self.Workflow("cancel_workflow", "Workflow for cancellation")

        # 添加长时间运行的任务
        def very_long_task():
            time.sleep(1.0)  # 很长时间
            return "should_not_complete"

        workflow.add_task("long_task", "Very long task", very_long_task)

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 立即取消
        cancelled = engine.cancel_workflow(workflow_id)
        assert cancelled is True

        # 检查状态
        status = engine.get_workflow_status(workflow_id)
        assert status["status"] == "cancelled"

    @pytest.mark.unit
    def test_workflow_complex_dependencies(self):
        """测试复杂依赖关系"""
        workflow = self.Workflow("complex_dep_workflow", "Complex dependencies")

        execution_order = []

        # 创建菱形依赖结构：
        #     A
        #    / \
        #   B   C
        #    \ /
        #     D

        workflow.add_task("task_a", "Task A", lambda: execution_order.append("A"))
        workflow.add_task("task_b", "Task B", lambda: execution_order.append("B"), dependencies=["task_a"])
        workflow.add_task("task_c", "Task C", lambda: execution_order.append("C"), dependencies=["task_a"])
        workflow.add_task("task_d", "Task D", lambda: execution_order.append("D"), dependencies=["task_b", "task_c"])

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.2)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"

        # 验证执行顺序：A必须在B和C之前，D必须在B和C之后
        assert execution_order.index("A") < execution_order.index("B")
        assert execution_order.index("A") < execution_order.index("C")
        assert execution_order.index("B") < execution_order.index("D")
        assert execution_order.index("C") < execution_order.index("D")

    @pytest.mark.unit
    def test_workflow_error_recovery(self):
        """测试工作流错误恢复"""
        workflow = self.Workflow("recovery_workflow", "Workflow with error recovery")

        results = []

        def failing_task():
            results.append("failed_attempt")
            raise Exception("Task failed")

        def recovery_task():
            results.append("recovery_executed")
            return "recovered"

        # 添加失败任务和恢复任务
        workflow.add_task("main_task", "Main task", failing_task, max_retries=1)
        workflow.add_recovery_task("main_task", "recovery_task", "Recovery task", recovery_task)

        # 执行工作流
        engine = self.WorkflowEngine()
        workflow_id = engine.execute_workflow(workflow)

        # 等待执行完成
        time.sleep(0.3)

        # 检查结果
        workflow_status = engine.get_workflow_status(workflow_id)
        assert workflow_status["status"] == "completed"  # 应该通过恢复任务完成
        assert "failed_attempt" in results
        assert "recovery_executed" in results