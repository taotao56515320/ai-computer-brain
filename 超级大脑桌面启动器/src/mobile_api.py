"""
手机远程指令模块

实现Flask服务接收手机端指令，支持：
- 文字指令接收和发送
- 指令队列管理
- 并发请求处理
- 错误处理
"""

from flask import Flask, request, jsonify, Response
import threading
import time
import os
import json
from typing import Dict, Any, List, Optional
from .logging_config import mobile_api_logger, log_error_with_context
from .error_handler import error_handler
from .task_manager import task_manager
from .command_parser import command_parser
from .advanced_automation import system_info
from .enterprise_integration import enterprise_service


# Flask应用配置
app = Flask(__name__)
SERVER_PORT = int(os.getenv("MOBILE_API_PORT", "5000"))

# 全局指令队列（简单实现，生产环境建议使用队列库）
latest_command = ""
command_lock = threading.Lock()


@app.route("/send_command", methods=["GET"])
def send_command() -> Dict[str, Any]:
    """
    接收手机发送的文字指令

    处理手机端发送的指令请求，将指令存储到队列中。

    URL格式: http://电脑IP:5000/send_command?prompt=你的指令

    Returns:
        Dict[str, Any]: JSON响应，包含状态码、消息和指令内容

    Raises:
        无直接异常抛出，错误信息在响应中返回

    Example:
        GET /send_command?prompt=写一个Hello World程序
        Response: {"code": 200, "msg": "指令接收成功", "command": "写一个Hello World程序"}
    """
    global latest_command

    try:
        prompt = request.args.get("prompt", "").strip()
        mobile_api_logger.info(f"收到手机指令请求，指令长度: {len(prompt)}")

        if not prompt:
            mobile_api_logger.warning("收到空的指令请求")
            return jsonify({
                "code": 400,
                "msg": "指令不能为空",
                "command": ""
            })

        with command_lock:
            latest_command = prompt
            mobile_api_logger.info(f"指令已存储到队列: {prompt[:50]}...")

        return jsonify({
            "code": 200,
            "msg": "指令接收成功",
            "command": prompt
        })

    except Exception as e:
        error_info = error_handler.handle_error(e, "send_command", {"endpoint": "/send_command"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "command": ""
        })


@app.route("/get_command", methods=["GET"])
def get_command() -> Dict[str, Any]:
    """
    获取最新的指令（供主程序调用）

    从指令队列中取出最新的指令，返回给主程序处理。

    Returns:
        Dict[str, Any]: JSON响应，包含状态码、消息和指令内容

    Raises:
        无直接异常抛出，错误信息在响应中返回

    Example:
        GET /get_command
        Response: {"code": 200, "msg": "获取成功", "command": "写一个Hello World程序"}
    """
    global latest_command

    try:
        mobile_api_logger.debug("收到获取指令请求")

        with command_lock:
            if latest_command:
                command = latest_command
                latest_command = ""  # 取走后清空
                mobile_api_logger.info(f"返回指令给主程序: {command[:50]}...")
                return jsonify({
                    "code": 200,
                    "msg": "获取成功",
                    "command": command
                })
            else:
                mobile_api_logger.debug("指令队列为空")
                return jsonify({
                    "code": 204,
                    "msg": "暂无新指令",
                    "command": ""
                })

    except Exception as e:
        error_info = error_handler.handle_error(e, "get_command", {"endpoint": "/get_command"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "command": ""
        })


@app.route("/submit_batch", methods=["POST"])
def submit_batch():
    """
    批量提交指令

    POST数据格式: {"commands": ["指令1", "指令2", ...]}

    Returns:
        JSON响应，包含每个指令的任务ID
    """
    try:
        data = request.get_json()
        if not data or "commands" not in data:
            return jsonify({
                "code": 400,
                "msg": "请求格式错误，需要包含commands字段",
                "tasks": []
            })

        commands = data["commands"]
        if not isinstance(commands, list) or len(commands) > 10:
            return jsonify({
                "code": 400,
                "msg": "commands必须是数组，且最多包含10个指令",
                "tasks": []
            })

        tasks = []
        for cmd in commands:
            if isinstance(cmd, str) and cmd.strip():
                # 这里可以调用主程序的异步处理函数
                # 暂时返回模拟结果
                task_id = f"batch_task_{int(time.time())}_{len(tasks)}"
                tasks.append({
                    "command": cmd,
                    "task_id": task_id,
                    "status": "submitted"
                })

        mobile_api_logger.info(f"批量提交 {len(tasks)} 个指令")
        return jsonify({
            "code": 200,
            "msg": f"成功提交 {len(tasks)} 个指令",
            "tasks": tasks
        })

    except Exception as e:
        error_info = error_handler.handle_error(e, "submit_batch", {"endpoint": "/submit_batch"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "tasks": []
        })


@app.route("/system_status", methods=["GET"])
def system_status():
    """
    获取系统状态信息

    Returns:
        JSON响应，包含系统基本信息
    """
    try:
        basic_info = system_info.get_basic_info()
        memory_info = system_info.get_memory_info()
        disk_info = system_info.get_disk_info()

        status_data = {
            "system": {
                "platform": basic_info.get("platform", "未知"),
                "hostname": basic_info.get("hostname", "未知"),
                "ip_address": basic_info.get("ip_address", "未知")
            },
            "memory": {
                "total_gb": round(memory_info.get("total_gb", 0), 1),
                "available_gb": round(memory_info.get("available_gb", 0), 1),
                "percentage": round(memory_info.get("percentage", 0), 1)
            },
            "disk": [
                {
                    "mountpoint": disk.get("mountpoint", "未知"),
                    "total_gb": round(disk.get("total_gb", 0), 1),
                    "free_gb": round(disk.get("free_gb", 0), 1),
                    "percentage": round(disk.get("percentage", 0), 1)
                } for disk in disk_info[:3]  # 只显示前3个磁盘
            ],
            "timestamp": int(time.time())
        }

        return jsonify({
            "code": 200,
            "msg": "获取成功",
            "data": status_data
        })

    except Exception as e:
        error_info = error_handler.handle_error(e, "system_status", {"endpoint": "/system_status"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "data": {}
        })


@app.route("/supported_commands", methods=["GET"])
def supported_commands():
    """
    获取支持的指令列表

    Returns:
        JSON响应，包含支持的指令类型和示例
    """
    try:
        commands = {
            "file_operations": {
                "description": "文件操作指令",
                "examples": [
                    "复制文件 'source.txt' 到 'dest.txt'",
                    "移动文件 'file.txt' 到 'folder/'",
                    "重命名文件 'old.txt' 为 'new.txt'",
                    "删除文件 'unwanted.txt'",
                    "查看文件 'document.pdf'",
                    "列出目录 'C:/Users'"
                ]
            },
            "system_info": {
                "description": "系统信息查询",
                "examples": [
                    "获取系统信息",
                    "获取内存信息",
                    "获取磁盘信息",
                    "获取网络信息",
                    "获取运行进程"
                ]
            },
            "app_management": {
                "description": "应用程序管理",
                "examples": [
                    "启动 'notepad'",
                    "获取已安装应用"
                ]
            },
            "system_control": {
                "description": "系统控制",
                "examples": [
                    "锁屏",
                    "关机",
                    "重启",
                    "睡眠"
                ]
            },
            "data_processing": {
                "description": "数据处理",
                "examples": [
                    "搜索文件 'report' 在 'C:/Documents'",
                    "预览文件 'readme.txt'",
                    "压缩目录 'project' 到 'backup.zip'",
                    "解压文件 'archive.zip' 到 'extracted'"
                ]
            },
            "ai_generation": {
                "description": "AI代码生成",
                "examples": [
                    "写一个Python计算斐波那契数列的函数",
                    "创建一个Tkinter界面程序",
                    "读取图片 'diagram.png' 并分析内容"
                ]
            }
        }

        return jsonify({
            "code": 200,
            "msg": "获取成功",
            "commands": commands
        })

    except Exception as e:
        error_info = error_handler.handle_error(e, "supported_commands", {"endpoint": "/supported_commands"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "commands": {}
        })


@app.route("/webhook/dingtalk", methods=["POST"])
def dingtalk_webhook():
    """钉钉机器人Webhook接口"""
    try:
        # 获取请求头
        signature = request.headers.get('sign', '')
        timestamp = request.headers.get('timestamp', '')
        body = request.get_data(as_text=True)

        # 验证签名（如果配置了）
        dingtalk_platform = None
        for platform in enterprise_service.platforms.values():
            if platform.name == "dingtalk":
                dingtalk_platform = platform
                break

        if dingtalk_platform and dingtalk_platform.app_secret:
            if not dingtalk_platform.verify_signature(signature, timestamp, body):
                mobile_api_logger.warning("钉钉签名验证失败")
                return jsonify({"error": "Invalid signature"}), 401

        # 解析消息
        data = request.get_json()
        mobile_api_logger.info(f"收到钉钉消息: {data}")

        # 处理消息
        response = enterprise_service.process_platform_message("dingtalk", data)

        if response:
            # 如果有响应消息，发送回钉钉
            if dingtalk_platform:
                # 从原始消息中提取发送者ID
                sender_id = data.get("senderId", "")
                if sender_id:
                    dingtalk_platform.send_message(sender_id, response)

            return jsonify({"code": 200, "msg": "Message processed"})

        return jsonify({"code": 200, "msg": "Message received"})

    except Exception as e:
        error_info = error_handler.handle_error(e, "dingtalk_webhook", {"endpoint": "/webhook/dingtalk"})
        mobile_api_logger.error(f"钉钉Webhook处理异常: {error_handler.format_user_message(error_info)}")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/webhook/feishu", methods=["POST"])
def feishu_webhook():
    """飞书机器人Webhook接口"""
    try:
        # 获取请求头
        signature = request.headers.get('X-Lark-Signature', '')
        timestamp = request.headers.get('X-Lark-Request-Timestamp', '')
        body = request.get_data(as_text=True)

        # 验证签名（如果配置了）
        feishu_platform = None
        for platform in enterprise_service.platforms.values():
            if platform.name == "feishu":
                feishu_platform = platform
                break

        if feishu_platform and feishu_platform.verification_token:
            if not feishu_platform.verify_signature(signature, timestamp, body):
                mobile_api_logger.warning("飞书签名验证失败")
                return jsonify({"code": 400, "msg": "Invalid signature"}), 400

        # 解析消息
        data = request.get_json()
        mobile_api_logger.info(f"收到飞书消息: {data}")

        # 处理消息并获取响应
        response = enterprise_service.process_platform_message("feishu", data)

        if response:
            return jsonify({"code": 0, "msg": "success", "content": response})
        else:
            return jsonify({"code": 0, "msg": "success"})

    except Exception as e:
        error_info = error_handler.handle_error(e, "feishu_webhook", {"endpoint": "/webhook/feishu"})
        mobile_api_logger.error(f"飞书Webhook处理异常: {error_handler.format_user_message(error_info)}")
        return jsonify({"code": -1, "msg": "Internal server error"}), 500


@app.route("/enterprise/platforms", methods=["GET"])
def get_platforms():
    """获取支持的企业平台"""
    try:
        platforms = enterprise_service.get_supported_platforms()
        status = enterprise_service.get_platform_status()

        return jsonify({
            "code": 200,
            "msg": "获取成功",
            "platforms": platforms,
            "status": status
        })

    except Exception as e:
        error_info = error_handler.handle_error(e, "get_platforms", {"endpoint": "/enterprise/platforms"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info),
            "platforms": [],
            "status": {}
        })


@app.route("/enterprise/send", methods=["POST"])
def send_enterprise_message():
    """发送企业平台消息"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"code": 400, "msg": "缺少请求数据"})

        platform = data.get("platform", "")
        user_id = data.get("user_id", "")
        message = data.get("message", "")

        if not platform or not user_id or not message:
            return jsonify({"code": 400, "msg": "缺少必需参数: platform, user_id, message"})

        success = enterprise_service.send_message(platform, user_id, message)

        if success:
            return jsonify({"code": 200, "msg": "消息发送成功"})
        else:
            return jsonify({"code": 500, "msg": "消息发送失败"})

    except Exception as e:
        error_info = error_handler.handle_error(e, "send_enterprise_message", {"endpoint": "/enterprise/send"})
        return jsonify({
            "code": 500,
            "msg": error_handler.format_user_message(error_info)
        })


def start_mobile_server() -> threading.Thread:
    """
    启动手机远程服务

    在后台启动Flask Web服务器，监听手机端的指令请求。

    Returns:
        threading.Thread: Flask服务器运行的线程对象

    Raises:
        无直接异常抛出，启动失败通过日志记录

    Example:
        >>> server_thread = start_mobile_server()
        >>> if server_thread.is_alive():
        ...     print("服务器启动成功")
    """
    def run_server():
        try:
            mobile_api_logger.info(f"启动手机远程服务，端口：{SERVER_PORT}")
            app.run(host="0.0.0.0", port=SERVER_PORT, debug=False, threaded=True)
        except Exception as e:
            mobile_api_logger.error(f"手机远程服务启动失败：{str(e)}")

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    # 等待服务启动
    mobile_api_logger.info("等待服务启动...")
    time.sleep(2)

    if server_thread.is_alive():
        mobile_api_logger.info("手机远程服务启动成功")
    else:
        mobile_api_logger.error("手机远程服务启动失败")

    return server_thread


# 测试函数（仅在直接运行此模块时执行）
if __name__ == "__main__":
    # 启动服务
    server_thread = start_mobile_server()

    print(f"手机远程服务已启动，可通过以下方式测试：")
    print(f"发送指令：http://localhost:{SERVER_PORT}/send_command?prompt=测试指令")
    print(f"获取指令：http://localhost:{SERVER_PORT}/get_command")
    print("按Ctrl+C停止服务")

    try:
        while True:
            time.sleep(3)
            # 模拟获取指令
            with command_lock:
                if latest_command:
                    print(f"收到新指令：{latest_command}")
    except KeyboardInterrupt:
        print("服务已停止")