#!/usr/bin/env python3
"""
AI Computer Brain 工作流引擎演示

展示工作流编排功能：
- 任务依赖管理
- 并行执行
- 条件分支
- 错误重试
- 状态监控
"""

import sys
import os
import time

# 添加src路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demo_basic_workflow():
    """演示基础工作流"""
    print("🎯 演示1: 基础工作流（串行执行）")

    from src.workflow_engine import workflow_engine, Workflow

    # 创建工作流
    workflow = Workflow("demo_basic", "基础工作流演示")

    # 添加任务
    results = []
    workflow.add_task("init", "初始化", lambda: results.append("初始化完成"))
    workflow.add_task("process", "处理数据", lambda: results.append("数据处理完成"), dependencies=["init"])
    workflow.add_task("cleanup", "清理资源", lambda: results.append("资源清理完成"), dependencies=["process"])

    # 执行工作流
    execution_id = workflow_engine.execute_workflow(workflow)
    print(f"工作流开始执行，执行ID: {execution_id}")

    # 等待完成
    time.sleep(1)

    # 检查结果
    status = workflow_engine.get_workflow_status(execution_id)
    print(f"执行状态: {status['status']}")
    print(f"执行顺序: {results}")

    return status['status'] == 'completed'

def demo_parallel_workflow():
    """演示并行工作流"""
    print("\n🎯 演示2: 并行工作流")

    from src.workflow_engine import workflow_engine, Workflow

    workflow = Workflow("demo_parallel", "并行工作流演示")

    # 添加并行任务（无依赖关系）
    start_times = {}
    end_times = {}

    def task_func(task_name):
        start_times[task_name] = time.time()
        time.sleep(0.5)  # 模拟处理时间
        end_times[task_name] = time.time()
        return f"{task_name} 完成"

    workflow.add_task("task_a", "任务A", lambda: task_func("任务A"))
    workflow.add_task("task_b", "任务B", lambda: task_func("任务B"))
    workflow.add_task("task_c", "任务C", lambda: task_func("任务C"))

    # 执行
    execution_id = workflow_engine.execute_workflow(workflow)
    print(f"并行工作流开始执行，执行ID: {execution_id}")

    # 等待完成
    time.sleep(1)

    # 检查并行执行
    status = workflow_engine.get_workflow_status(execution_id)
    print(f"执行状态: {status['status']}")
    print("任务开始时间:"    for task, start_time in start_times.items():
        print(".3f")

    # 检查是否并行（时间差异小）
    if start_times:
        time_diffs = [abs(t - min(start_times.values())) for t in start_times.values()]
        max_diff = max(time_diffs)
        print(".3f"        if max_diff < 0.1:
            print("✅ 任务成功并行执行")
        else:
            print("⚠️ 任务可能未完全并行")

    return status['status'] == 'completed'

def demo_dependency_workflow():
    """演示依赖关系工作流"""
    print("\n🎯 演示3: 复杂依赖关系工作流")

    from src.workflow_engine import workflow_engine, Workflow

    workflow = Workflow("demo_dependency", "依赖关系演示")

    execution_order = []

    # 创建菱形依赖结构：
    #     A
    #    / \
    #   B   C
    #    \ /
    #     D

    workflow.add_task("task_a", "任务A", lambda: execution_order.append("A"))
    workflow.add_task("task_b", "任务B", lambda: execution_order.append("B"), dependencies=["task_a"])
    workflow.add_task("task_c", "任务C", lambda: execution_order.append("C"), dependencies=["task_a"])
    workflow.add_task("task_d", "任务D", lambda: execution_order.append("D"), dependencies=["task_b", "task_c"])

    # 执行
    execution_id = workflow_engine.execute_workflow(workflow)
    print(f"依赖关系工作流开始执行，执行ID: {execution_id}")

    # 等待完成
    time.sleep(1)

    # 检查依赖顺序
    status = workflow_engine.get_workflow_status(execution_id)
    print(f"执行状态: {status['status']}")
    print(f"执行顺序: {execution_order}")

    # 验证依赖关系
    if (execution_order.index("A") < execution_order.index("B") and
        execution_order.index("A") < execution_order.index("C") and
        execution_order.index("B") < execution_order.index("D") and
        execution_order.index("C") < execution_order.index("D")):
        print("✅ 依赖关系正确维护")
        return True
    else:
        print("❌ 依赖关系未正确维护")
        return False

def demo_retry_workflow():
    """演示重试机制"""
    print("\n🎯 演示4: 错误重试机制")

    from src.workflow_engine import workflow_engine, Workflow

    workflow = Workflow("demo_retry", "重试机制演示")

    attempt_count = 0

    def flaky_task():
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 3:
            raise Exception(f"第{attempt_count}次失败")
        return f"第{attempt_count}次成功"

    # 添加带重试的任务
    workflow.add_task("retry_task", "重试任务", flaky_task, max_retries=3)

    # 执行
    execution_id = workflow_engine.execute_workflow(workflow)
    print(f"重试工作流开始执行，执行ID: {execution_id}")

    # 等待完成
    time.sleep(2)

    # 检查结果
    status = workflow_engine.get_workflow_status(execution_id)
    print(f"执行状态: {status['status']}")
    print(f"尝试次数: {attempt_count}")

    if status['status'] == 'completed' and attempt_count == 3:
        print("✅ 重试机制工作正常")
        return True
    else:
        print("❌ 重试机制异常")
        return False

def demo_conditional_workflow():
    """演示条件分支"""
    print("\n🎯 演示5: 条件分支工作流")

    from src.workflow_engine import workflow_engine, Workflow

    workflow = Workflow("demo_conditional", "条件分支演示")

    results = []

    def check_condition():
        return True  # 条件满足

    def conditional_task():
        results.append("条件任务执行")

    def alternative_task():
        results.append("替代任务执行")

    # 添加条件任务
    workflow.add_conditional_task(
        "condition_check",
        "检查条件",
        check_condition,
        conditional_task,
        "当条件满足时执行"
    )

    # 执行
    execution_id = workflow_engine.execute_workflow(workflow)
    print(f"条件分支工作流开始执行，执行ID: {execution_id}")

    # 等待完成
    time.sleep(1)

    # 检查结果
    status = workflow_engine.get_workflow_status(execution_id)
    print(f"执行状态: {status['status']}")
    print(f"执行结果: {results}")

    return "条件任务执行" in results

def demo_workflow_commands():
    """演示工作流指令"""
    print("\n🎯 演示6: 工作流指令操作")

    from src.command_parser import command_parser

    # 测试创建工作流指令
    result1 = command_parser.execute_command('创建工作流 "test_workflow" "测试工作流"')
    print(f"创建工作流: {result1}")

    # 测试列出工作流指令
    result2 = command_parser.execute_command('列出工作流')
    print(f"列出工作流: {result2[:100]}...")

    return "成功" in result1

def main():
    """主演示函数"""
    print("🚀 AI Computer Brain - 工作流引擎演示")
    print("展示自动化任务编排的核心功能")
    print("="*60)

    demos = [
        ("基础工作流", demo_basic_workflow),
        ("并行工作流", demo_parallel_workflow),
        ("依赖关系工作流", demo_dependency_workflow),
        ("重试机制", demo_retry_workflow),
        ("条件分支", demo_conditional_workflow),
        ("工作流指令", demo_workflow_commands),
    ]

    results = []
    passed_count = 0

    for demo_name, demo_func in demos:
        try:
            print(f"\n{'='*20} {demo_name} {'='*20}")
            success = demo_func()
            results.append((demo_name, success))
            if success:
                passed_count += 1
                print(f"✅ {demo_name} 演示成功")
            else:
                print(f"❌ {demo_name} 演示失败")
        except Exception as e:
            print(f"💥 {demo_name} 演示异常: {e}")
            results.append((demo_name, False))

    # 显示总结
    print("\n" + "="*60)
    print("📊 演示总结")
    print("="*60)

    print(f"总演示数: {len(demos)}")
    print(f"成功演示: {passed_count}")
    print(f"失败演示: {len(demos) - passed_count}")

    print("
详细结果:"    for demo_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {demo_name}: {status}")

    if passed_count == len(demos):
        print("\n🎉 所有演示均通过！工作流引擎功能完整正常！")
        print("🚀 可以开始使用自动化任务编排功能了！")
        return True
    else:
        print(f"\n⚠️  {len(demos) - passed_count} 个演示失败，请检查相关功能")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)