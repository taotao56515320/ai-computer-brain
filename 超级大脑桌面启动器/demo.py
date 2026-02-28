#!/usr/bin/env python3
"""
AI Computer Brain - 功能演示脚本

展示项目核心功能的完整演示
"""

import sys
import os
import time
from pathlib import Path

# 添加src路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def print_header(title):
    """打印标题"""
    print("\n" + "="*60)
    print(f"🎯 {title}")
    print("="*60)

def print_step(step_num, description):
    """打印步骤"""
    print(f"\n📍 步骤 {step_num}: {description}")

def print_result(result, success=True):
    """打印结果"""
    icon = "✅" if success else "❌"
    print(f"{icon} {result}")

def demo_environment_check():
    """演示环境检查"""
    print_header("环境检查演示")

    try:
        from src.environment_checker import env_checker

        print_step(1, "运行环境检查")
        results = env_checker.run_checks()

        print_step(2, "显示检查结果")
        summary = results['summary']
        print(f"总检查项: {summary['total_checks']}")
        print(f"通过: {summary['passed']}")
        print(f"警告: {summary['warnings']}")
        print(f"失败: {summary['failed']}")

        if summary['overall_status'] == 'pass':
            print_result("环境检查通过，系统准备就绪！")
            return True
        else:
            print_result("环境检查发现问题，请检查上述输出", False)
            return False

    except Exception as e:
        print_result(f"环境检查演示失败: {e}", False)
        return False

def demo_plugin_system():
    """演示插件系统"""
    print_header("插件系统演示")

    try:
        from src.plugin_system import plugin_manager

        print_step(1, "发现插件")
        plugins = plugin_manager.discover_plugins()
        print(f"发现 {len(plugins)} 个插件")

        # 检查是否找到文件管理插件
        if "file_manager" in plugins:
            print_result("找到文件管理插件")

            print_step(2, "加载插件")
            success = plugin_manager.load_plugin("file_manager")
            if success:
                print_result("插件加载成功")

                print_step(3, "执行插件命令")
                result = plugin_manager.execute_plugin_command(
                    "file_manager",
                    "get_file_info",
                    str(Path(__file__))
                )
                if result and "demo.py" in result:
                    print_result("插件命令执行成功")
                else:
                    print_result("插件命令执行结果异常", False)
            else:
                print_result("插件加载失败", False)
        else:
            print_result("未找到文件管理插件", False)

        return True

    except Exception as e:
        print_result(f"插件系统演示失败: {e}", False)
        return False

def demo_ai_learning():
    """演示AI学习功能"""
    print_header("AI学习演示")

    try:
        from src.ai_learning import behavior_analyzer, behavior_predictor

        print_step(1, "记录用户行为")
        behavior_analyzer.record_behavior(
            "file_open",
            "demo.py",
            time.time(),
            30.0,
            True,
            {"context": "demo"}
        )
        print_result("用户行为记录成功")

        print_step(2, "添加预测数据")
        behavior_predictor.add_historical_behavior(
            "file_open",
            "demo.py",
            time.time(),
            {"context": "demo"}
        )
        print_result("预测数据添加成功")

        print_step(3, "生成行为模式分析")
        patterns = behavior_analyzer.analyze_patterns()
        if patterns and not patterns.get("insufficient_data"):
            print_result("行为模式分析完成")
        else:
            print_result("数据不足，无法分析模式")

        return True

    except Exception as e:
        print_result(f"AI学习演示失败: {e}", False)
        return False

def demo_audit_logging():
    """演示审计日志"""
    print_header("审计日志演示")

    try:
        from src.audit_logger import audit_logger, AuditEvent, AuditEventType

        print_step(1, "记录审计事件")
        event = AuditEvent(
            event_type=AuditEventType.COMMAND_EXECUTE,
            user_id="demo_user",
            resource="demo_script",
            action="run_demo",
            status="success",
            details={"script": "demo.py", "duration": 1.5}
        )

        audit_logger.log_event(event)
        print_result("审计事件记录成功")

        print_step(2, "查询审计事件")
        events = audit_logger.query_events(
            event_type=AuditEventType.COMMAND_EXECUTE,
            limit=5
        )

        if len(events) > 0:
            print_result(f"成功查询到 {len(events)} 条审计记录")
        else:
            print_result("未查询到审计记录", False)

        return True

    except Exception as e:
        print_result(f"审计日志演示失败: {e}", False)
        return False

def demo_command_parsing():
    """演示指令解析"""
    print_header("指令解析演示")

    try:
        from src.command_parser import command_parser

        test_commands = [
            ("复制文件 test.txt 到 backup.txt", "copy_file"),
            ("获取系统信息", "system_info"),
            ("启动 notepad", "launch_app"),
            ("锁屏", "lock_screen"),
            ("搜索文件 .py 在 ./src", "search_files")
        ]

        print_step(1, "测试指令解析")

        success_count = 0
        for command, expected_type in test_commands:
            result = command_parser.parse_command(command)
            if result:
                cmd_type, handler, args = result
                if cmd_type == expected_type:
                    print(f"✅ '{command}' -> {cmd_type}")
                    success_count += 1
                else:
                    print(f"❌ '{command}' -> {cmd_type} (期望: {expected_type})")
            else:
                print(f"❌ '{command}' -> 解析失败")

        print_result(f"指令解析测试: {success_count}/{len(test_commands)} 通过")

        return success_count > 0

    except Exception as e:
        print_result(f"指令解析演示失败: {e}", False)
        return False

def demo_multimodal_processing():
    """演示多模态处理"""
    print_header("多模态处理演示")

    try:
        from src.multimodal_processor import multimodal_processor

        print_step(1, "检查支持的文件格式")
        formats = multimodal_processor.get_supported_formats()
        print(f"支持图片格式: {len(formats['images'])} 种")
        print(f"支持文档格式: {len(formats['documents'])} 种")
        print(f"支持视频格式: {len(formats['videos'])} 种")

        print_step(2, "验证文件处理能力")
        # 创建一个测试文本文件
        test_file = os.path.join(os.path.dirname(__file__), "test_demo.txt")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("这是AI Computer Brain的演示文件\n包含多行测试内容")

        # 验证文件
        is_valid, error_msg = multimodal_processor.validate_file(test_file)
        if is_valid:
            print_result("文件验证通过")

            # 获取文件预览
            preview = multimodal_processor.get_file_content_preview(test_file, 2)
            if "演示文件" in preview:
                print_result("文件内容预览成功")
            else:
                print_result("文件预览内容异常", False)
        else:
            print_result(f"文件验证失败: {error_msg}", False)

        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)

        return True

    except Exception as e:
        print_result(f"多模态处理演示失败: {e}", False)
        return False

def demo_task_management():
    """演示任务管理"""
    print_header("任务管理演示")

    try:
        from src.task_manager import task_manager, TaskPriority

        print_step(1, "查看当前队列状态")
        status = task_manager.get_queue_status()
        print(f"队列大小: {status['queue_size']}")
        print(f"运行任务: {status['running_tasks']}")
        print(f"等待任务: {status['pending_tasks']}")

        print_step(2, "提交演示任务")
        def demo_task():
            time.sleep(1)
            return "演示任务完成"

        task_id = task_manager.submit_task(
            "演示任务",
            demo_task,
            priority=TaskPriority.NORMAL
        )

        print(f"任务已提交，ID: {task_id}")

        # 等待任务完成
        time.sleep(2)

        task_status = task_manager.get_task_status(task_id)
        if task_status and task_status['status'] == 'completed':
            print_result("任务执行成功")
        else:
            print_result("任务执行状态异常", False)

        return True

    except Exception as e:
        print_result(f"任务管理演示失败: {e}", False)
        return False

def main():
    """主演示函数"""
    print("🚀 AI Computer Brain - 功能演示")
    print("展示项目的核心功能和特性")
    print("="*60)

    # 演示列表
    demos = [
        ("环境检查", demo_environment_check),
        ("插件系统", demo_plugin_system),
        ("AI学习", demo_ai_learning),
        ("审计日志", demo_audit_logging),
        ("指令解析", demo_command_parsing),
        ("多模态处理", demo_multimodal_processing),
        ("任务管理", demo_task_management),
    ]

    results = []

    for demo_name, demo_func in demos:
        try:
            print(f"\n开始演示: {demo_name}")
            result = demo_func()
            results.append((demo_name, result))
        except Exception as e:
            print(f"演示 {demo_name} 异常: {e}")
            results.append((demo_name, False))

    # 显示总结
    print_header("演示总结")

    successful = 0
    total = len(results)

    for demo_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{demo_name}: {status}")
        if result:
            successful += 1

    print(f"\n总体结果: {successful}/{total} 个演示通过")

    if successful == total:
        print("\n🎉 所有演示均通过！AI Computer Brain 功能完整正常！")
        return True
    else:
        print(f"\n⚠️  {total - successful} 个演示失败，请检查相关功能")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)