"""
AI Computer Brain - 主程序入口

整合所有核心模块，实现完整的AI自动化流程：
1. 手机指令接收
2. 豆包需求分析/任务拆解
3. Cursor代码生成
4. 豆包代码审查
5. 电脑自动化执行（保存/运行/测试）
6. 结果反馈
"""

from doubao_api import call_doubao_text, call_doubao_multimodal
from cursor_api import call_cursor_generate, call_cursor_modify
from pc_control import start_software, save_code_to_file, run_python_file, close_software
from mobile_api import start_mobile_server, app as mobile_app
from .logging_config import main_logger, log_performance, log_error_with_context
from .error_handler import error_handler, ErrorSeverity
from .task_manager import task_manager, TaskPriority
from .multimodal_processor import multimodal_processor
from .command_parser import command_parser
from .environment_checker import env_checker
from .audit_logger import audit_logger, AuditEvent, AuditEventType
from .enterprise_integration import create_dingtalk_integration, create_feishu_integration
from .workflow_engine import workflow_engine, Workflow
from .ai_learning import behavior_analyzer, preference_learner, behavior_predictor
import threading
import time
import os
import sys
import re
from typing import Dict, Any, Optional, Tuple


# 默认配置
DEFAULT_CONFIG = {
    "cursor_path": r"C:\Program Files\Cursor\Cursor.exe",  # Cursor安装路径
    "project_dir": "./projects",  # 程序开发的项目保存目录
    "doubao_prompt_prefix": "请作为资深技术总监，将以下需求拆解为精准的Cursor编码指令，指令要求：1. 语言明确（如Python）；2. 框架明确（如Tkinter）；3. 功能详细；4. 要求代码可直接运行，添加详细注释，无需多余解释，仅输出编码指令：",
    "review_prompt_prefix": "请作为资深代码审查工程师，检查以下代码是否存在语法错误/逻辑错误/功能缺失，若有错误，输出具体修改指令；若无错误，输出'代码无问题，可直接运行'：",
    "mobile_port": 5000
}


def parse_multimodal_command(command: str) -> Tuple[str, Optional[str]]:
    """
    解析多模态指令，提取文字指令和文件路径

    Args:
        command: 原始指令

    Returns:
        (解析后的文字指令, 文件路径)
    """
    # 匹配文件路径的正则表达式
    file_path_patterns = [
        r'读取\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 读取 "file.txt"
        r'分析\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 分析 "file.png"
        r'处理\s+["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 处理 "video.mp4"
        r'文件[:：]\s*["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 文件: "doc.docx"
        r'图片[:：]\s*["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 图片: "img.jpg"
        r'视频[:：]\s*["\']?([^"\s]+\.[a-zA-Z0-9]+)["\']?',  # 视频: "movie.mp4"
    ]

    for pattern in file_path_patterns:
        match = re.search(pattern, command, re.IGNORECASE)
        if match:
            file_path = match.group(1)
            # 移除文件路径部分，保留文字指令
            clean_command = re.sub(pattern, '', command, flags=re.IGNORECASE).strip()
            return clean_command, file_path

    return command, None


def handle_command_async(command: str, config: Optional[Dict[str, Any]] = None) -> str:
    """
    异步处理单条指令（提交到任务队列）

    Args:
        command (str): 用户指令文本
        config (Optional[Dict[str, Any]]): 配置参数

    Returns:
        str: 任务ID
    """
    if config is None:
        config = DEFAULT_CONFIG

    # 提交任务到队列
    task_id = task_manager.submit_task(
        name=f"指令处理: {command[:30]}...",
        func=handle_command,
        command=command,
        config=config,
        priority=TaskPriority.NORMAL
    )

    return f"任务已提交到队列，任务ID: {task_id}"


def handle_command(command: str, config: Optional[Dict[str, Any]] = None) -> str:
    """
    处理单条指令的核心业务逻辑

    执行完整的AI自动化流程：豆包分析 → Cursor编码 → 豆包审查 → 电脑执行。

    Args:
        command (str): 用户指令文本
        config (Optional[Dict[str, Any]]): 配置参数，默认为None时使用默认配置

    Returns:
        str: 处理结果描述，包含执行状态和结果信息

    Raises:
        无直接异常抛出，所有错误信息在返回字符串中

    Example:
        >>> result = handle_command("写一个计算斐波那契数列的函数")
        >>> print(result)  # 任务执行成功/失败的详细信息
    """
    if config is None:
        config = DEFAULT_CONFIG

    with log_performance(main_logger, f"handle_command_{command[:30].replace(' ', '_')}"):
        try:
            main_logger.info(f"开始处理指令: {command}")

            # 记录用户行为（AI学习）
            behavior_analyzer.record_behavior(
                action="command_execute",
                resource="ai_brain",
                timestamp=time.time(),
                metadata={"command": command[:100], "command_type": "manual"}
            )

            # 记录指令执行审计事件
            audit_logger.log_event(AuditEvent(
                event_type=AuditEventType.COMMAND_EXECUTE,
                user_id="user",  # 在实际应用中应该从认证系统获取
                resource="command_processor",
                action="execute",
                status="started",
                details={"command": command[:100], "command_length": len(command)}
            ))

            # 首先检查是否是自动化操作指令
            if command_parser.parse_command(command):
                main_logger.info("检测到自动化操作指令，转交指令解析器处理")
                result = command_parser.execute_command(command)

                # 记录指令完成审计事件
                audit_logger.log_event(AuditEvent(
                    event_type=AuditEventType.COMMAND_EXECUTE,
                    user_id="user",
                    resource="command_processor",
                    action="complete",
                    status="success",
                    details={"command": command[:100], "result": str(result)[:200]}
                ))

                return result

            # 解析多模态指令
            text_command, file_path = parse_multimodal_command(command)

            if file_path:
                main_logger.info(f"检测到多模态指令，文件路径: {file_path}")

                # 验证文件
                is_valid, error_msg = multimodal_processor.validate_file(file_path)
                if not is_valid:
                    main_logger.error(f"文件验证失败: {error_msg}")
                    return f"任务执行失败：{error_msg}"

                main_logger.info("【1/6】豆包开始分析需求和多模态内容")
            else:
                main_logger.info("【1/6】豆包开始分析需求")

            # 步骤1：豆包分析需求，生成Cursor精准编码指令
            if file_path:
                # 多模态分析
                full_prompt = config["doubao_prompt_prefix"] + text_command
                code_prompt = call_doubao_multimodal(full_prompt, file_path)
            else:
                # 纯文字分析
                full_prompt = config["doubao_prompt_prefix"] + command
                code_prompt = call_doubao_text(full_prompt)

            if (code_prompt.startswith("豆包API调用失败") or
                code_prompt.startswith("豆包API调用超时") or
                code_prompt.startswith("豆包多模态API调用失败")):
                raise Exception(code_prompt)

            main_logger.info("【2/6】豆包生成编码指令完成")
            main_logger.debug(f"生成的编码指令: {code_prompt[:100]}...")

            # 步骤2：启动Cursor，调用Cursor生成代码
            main_logger.info("【3/6】启动Cursor，开始生成代码")
            cursor_proc = start_software(config["cursor_path"])

            if cursor_proc is None:
                main_logger.warning("Cursor可能未正确启动，请手动确认")

            code_content = call_cursor_generate(code_prompt)
            if code_content.startswith("Cursor调用失败") or code_content.startswith("Cursor API"):
                raise Exception(code_content)

            main_logger.info(f"【4/6】Cursor生成代码完成，代码长度：{len(code_content)}字符")

            # 步骤3：豆包审查代码，若有问题则让Cursor修改
            main_logger.info("【5/6】豆包开始审查代码")
            review_prompt = config["review_prompt_prefix"] + code_content
            review_result = call_doubao_text(review_prompt)

            if "代码无问题" not in review_result:
                main_logger.info(f"代码存在问题，开始修改: {review_result[:100]}...")
                code_content = call_cursor_modify(code_content, review_result)

                if code_content.startswith("Cursor代码修改失败"):
                    main_logger.warning("代码修改失败，继续使用原始代码")

            # 步骤4：电脑自动化操作：保存代码→运行代码→真机测试
            safe_command = command[:20].replace(" ", "_").replace("/", "_").replace("\\", "_")
            file_name = f"{safe_command}_{int(time.time())}.py"
            file_path = os.path.join(config["project_dir"], file_name)

            main_logger.info(f"保存代码到: {file_path}")
            save_result = save_code_to_file(code_content, file_path)

            if not isinstance(save_result, str) or not save_result.endswith(".py"):
                raise Exception(f"代码保存失败：{save_result}")

            main_logger.info("启动代码运行")
            run_result = run_python_file(file_path)

            if not run_result:
                main_logger.warning("代码运行可能失败，请检查控制台输出")

            result_msg = (
                "任务执行成功：\n"
                f"1. 代码保存路径：{file_path}\n"
                "2. 已自动启动运行程序\n"
                "3. 可在CMD窗口查看运行结果"
            )

            main_logger.info("【6/6】任务执行完成")
            main_logger.info(result_msg)
            return result_msg

        except Exception as e:
            error_info = error_handler.handle_error(e, "handle_command", {
                "command": command[:100],
                "config_keys": list(config.keys())
            })

            error_msg = f"任务执行失败：{error_handler.format_user_message(error_info)}"
            return error_msg


def load_config() -> Dict[str, Any]:
    """
    加载配置（支持环境变量覆盖）

    从默认配置和环境变量加载系统配置。

    Returns:
        Dict[str, Any]: 配置字典，包含所有系统参数

    Raises:
        无直接异常抛出，配置问题通过日志记录

    Example:
        >>> config = load_config()
        >>> print(f"Cursor路径: {config['cursor_path']}")
    """
    config = DEFAULT_CONFIG.copy()

    # 从环境变量加载配置
    env_mappings = {
        "CURSOR_PATH": "cursor_path",
        "PROJECT_DIR": "project_dir",
        "DOUBAO_PROMPT_PREFIX": "doubao_prompt_prefix",
        "REVIEW_PROMPT_PREFIX": "review_prompt_prefix",
        "MOBILE_API_PORT": "mobile_port"
    }

    for env_var, config_key in env_mappings.items():
        env_value = os.getenv(env_var)
        if env_value:
            if config_key == "mobile_port":
                config[config_key] = int(env_value)
            else:
                config[config_key] = env_value

    return config


def main() -> None:
    """
    主程序入口

    初始化系统、启动服务并开始监听手机指令。

    Returns:
        None: 不返回值，通过日志输出运行状态

    Raises:
        无直接异常抛出，错误通过日志记录和异常处理

    Example:
        >>> main()  # 启动AI Computer Brain系统
    """
    main_logger.info("=== AI Computer Brain v0.1.0 启动 ===")
    main_logger.info("超级大脑桌面启动器 - 让电脑听懂你的指令")

    # 记录系统启动审计事件
    audit_logger.log_event(AuditEvent(
        event_type=AuditEventType.SYSTEM_STARTUP,
        user_id="system",
        resource="ai_computer_brain",
        action="startup",
        status="success",
        details={"version": "0.1.0", "environment": os.getenv("ENVIRONMENT", "development")}
    ))

    # 环境检查
    main_logger.info("执行环境检查...")
    check_results = env_checker.run_checks()

    summary = check_results['summary']
    if summary['overall_status'] == 'fail':
        main_logger.error("环境检查失败，无法继续启动")
        env_checker.print_report()
        return
    elif summary['overall_status'] == 'warn':
        main_logger.warning("环境检查发现警告，请注意")
        env_checker.print_report()

    # 加载配置
    config = load_config()
    main_logger.info("配置加载完成")
    main_logger.info(f"- Cursor路径: {config['cursor_path']}")
    main_logger.info(f"- 项目目录: {config['project_dir']}")
    main_logger.info(f"- 手机API端口: {config['mobile_port']}")

    # 创建项目目录
    try:
        os.makedirs(config["project_dir"], exist_ok=True)
        main_logger.info(f"项目目录创建/确认成功: {config['project_dir']}")
    except Exception as e:
        main_logger.error(f"创建项目目录失败: {e}")
        return

    # 启动任务管理器
    task_manager.start()
    main_logger.info("任务管理器启动成功")

    # 初始化企业平台集成
    try:
        # 钉钉集成
        if os.getenv("DINGTALK_APP_KEY"):
            dingtalk_config = {
                "app_key": os.getenv("DINGTALK_APP_KEY"),
                "app_secret": os.getenv("DINGTALK_APP_SECRET"),
                "agent_id": os.getenv("DINGTALK_AGENT_ID"),
                "webhook_url": os.getenv("DINGTALK_WEBHOOK_URL")
            }
            dingtalk_bot = create_dingtalk_integration(dingtalk_config)
            main_logger.info("钉钉集成初始化成功")

        # 飞书集成
        if os.getenv("FEISHU_APP_ID"):
            feishu_config = {
                "app_id": os.getenv("FEISHU_APP_ID"),
                "app_secret": os.getenv("FEISHU_APP_SECRET"),
                "verification_token": os.getenv("FEISHU_VERIFICATION_TOKEN"),
                "encrypt_key": os.getenv("FEISHU_ENCRYPT_KEY")
            }
            feishu_bot = create_feishu_integration(feishu_config)
            main_logger.info("飞书集成初始化成功")

    except Exception as e:
        main_logger.error(f"企业平台集成初始化失败: {e}")
        # 不影响主程序启动

    # 启动手机远程服务
    main_logger.info("启动手机远程指令服务...")
    server_thread = start_mobile_server()
    time.sleep(2)

    if server_thread.is_alive():
        main_logger.info("手机远程服务启动成功！")
        main_logger.info(f"手机访问地址：http://你的电脑IP:{config['mobile_port']}/send_command?prompt=你的指令")
    else:
        main_logger.error("手机远程服务启动失败")
        task_manager.stop()
        return

    # 显示队列状态的后台线程
    def status_monitor():
        """状态监控线程"""
        while task_manager.running:
            try:
                time.sleep(30)  # 每30秒显示一次状态
                queue_status = task_manager.get_queue_status()
                main_logger.info(f"队列状态 - 待处理: {queue_status['pending_tasks']}, "
                               f"运行中: {queue_status['running_tasks']}, "
                               f"已完成: {queue_status['completed_tasks']}")

                # 清理过期任务
                task_manager.cleanup_completed_tasks()

            except Exception as e:
                main_logger.error(f"状态监控异常: {e}")

    status_thread = threading.Thread(target=status_monitor, name="StatusMonitor", daemon=True)
    status_thread.start()

    # 持续监听指令
    main_logger.info("开始监听手机指令...（按Ctrl+C退出）")

    try:
        while True:
            # 检查是否有新指令（这里可以调用mobile_api的get_command功能）
            # 在实际运行中，这里的指令会来自手机端

            time.sleep(5)  # 检查间隔
            main_logger.debug("等待指令...")

    except KeyboardInterrupt:
        main_logger.info("收到退出信号，正在关闭服务...")

        # 停止任务管理器
        task_manager.stop(timeout=10.0)

        main_logger.info("AI Computer Brain已停止")
    except Exception as e:
        error_info = error_handler.handle_error(e, "main_loop")
        main_logger.error(f"主程序异常退出: {error_handler.format_user_message(error_info)}")
        task_manager.stop()


if __name__ == "__main__":
    main()