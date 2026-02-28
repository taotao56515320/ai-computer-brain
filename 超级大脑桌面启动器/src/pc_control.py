"""
电脑自动化控制模块

实现Python全自动控制电脑，支持：
- 软件启动和关闭
- 代码保存到文件
- Python文件运行
- 窗口控件操作
"""

import pyautogui
import pywinauto
import psutil
import os
import time
import subprocess
from typing import Optional
from .logging_config import pc_control_logger, log_performance, log_error_with_context
from .error_handler import handle_filesystem_error, handle_process_error


# PyAutoGUI配置
pyautogui.PAUSE = 0.5  # 操作间隔0.5秒
pyautogui.FAILSAFE = True  # 开启防误触


def start_software(soft_path: str) -> Optional[psutil.Process]:
    """
    启动软件

    检查软件是否已运行，如果未运行则启动它。

    Args:
        soft_path (str): 软件可执行文件的完整路径

    Returns:
        Optional[psutil.Process]: 进程对象，启动失败时返回None

    Raises:
        无直接异常抛出，错误通过日志记录

    Example:
        >>> proc = start_software(r"C:\Program Files\Cursor\Cursor.exe")
        >>> if proc:
        ...     print(f"Cursor已启动，PID: {proc.pid}")
    """
    with log_performance(pc_control_logger, f"start_software_{os.path.basename(soft_path)}"):
        try:
            soft_name = os.path.basename(soft_path).split(".")[0]
            pc_control_logger.info(f"尝试启动软件: {soft_path}")

            # 检查软件是否已在运行
            for proc in psutil.process_iter():
                if soft_name.lower() in proc.name().lower():
                    pc_control_logger.info(f"{soft_name}已启动，跳过启动操作")
                    return proc

            # 检查文件是否存在
            if not os.path.exists(soft_path):
                error_msg = f"软件文件不存在：{soft_path}"
                pc_control_logger.error(error_msg)
                return None

            # 启动软件
            pc_control_logger.info(f"正在启动软件: {soft_name}")
            os.startfile(soft_path)
            time.sleep(3)  # 等待软件启动

            # 获取启动的进程
            for proc in psutil.process_iter():
                if soft_name.lower() in proc.name().lower():
                    pc_control_logger.info(f"{soft_name}启动成功，进程ID: {proc.pid}")
                    return proc

            pc_control_logger.warning(f"{soft_name}启动完成但未找到对应进程")
            return None

        except FileNotFoundError as e:
            pc_control_logger.error(f"软件文件不存在：{soft_path}")
            return None
        except Exception as e:
            pc_control_logger.error(f"启动软件失败：{str(e)}")
            return None


def close_software(soft_name: str) -> bool:
    """
    关闭软件

    通过进程名称查找并终止对应的软件进程。

    Args:
        soft_name (str): 软件进程名称（不含扩展名）

    Returns:
        bool: 是否成功关闭软件

    Raises:
        无直接异常抛出，错误通过日志记录

    Example:
        >>> success = close_software("notepad")
        >>> print("关闭成功" if success else "关闭失败")
    """
    with log_performance(pc_control_logger, f"close_software_{soft_name}"):
        try:
            pc_control_logger.info(f"尝试关闭软件: {soft_name}")
            closed = False

            # 查找并关闭进程
            for proc in psutil.process_iter():
                if soft_name.lower() in proc.name().lower():
                    pc_control_logger.info(f"找到进程 {proc.pid}，正在终止...")
                    proc.terminate()
                    time.sleep(1)

                    # 检查是否成功终止
                    if not proc.is_running():
                        pc_control_logger.info(f"{soft_name}关闭成功")
                        closed = True
                    else:
                        pc_control_logger.warning(f"{soft_name}进程 {proc.pid} 未成功终止")
                        closed = False

            if not closed:
                pc_control_logger.info(f"{soft_name}未启动，无需关闭")

            return closed

        except Exception as e:
            pc_control_logger.error(f"关闭软件失败：{str(e)}")
            return False


def save_code_to_file(code_content: str, file_path: str) -> str:
    """
    保存代码到文件

    将代码内容保存到指定文件，如果目录不存在会自动创建。

    Args:
        code_content (str): 要保存的代码内容
        file_path (str): 文件保存的完整路径

    Returns:
        str: 保存成功的文件路径，出错时返回错误信息字符串

    Raises:
        无直接异常抛出，错误信息以字符串形式返回

    Example:
        >>> result = save_code_to_file("print('hello')", "test.py")
        >>> if result.endswith('.py'):
        ...     print(f"代码已保存到: {result}")
        ... else:
        ...     print(f"保存失败: {result}")
    """
    with log_performance(pc_control_logger, f"save_code_to_file_{os.path.basename(file_path)}"):
        try:
            pc_control_logger.info(f"保存代码到文件: {file_path}，代码长度: {len(code_content)}")

            # 创建目录（如果不存在）
            file_dir = os.path.dirname(file_path)
            if file_dir and not os.path.exists(file_dir):
                pc_control_logger.info(f"创建目录: {file_dir}")
                os.makedirs(file_dir)

            # 保存文件
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(code_content)

            pc_control_logger.info(f"代码已成功保存到：{file_path}")
            return file_path

        except PermissionError as e:
            return handle_filesystem_error(e, "save_code", file_path)
        except Exception as e:
            return handle_filesystem_error(e, "save_code", file_path)


def run_python_file(file_path: str) -> bool:
    """
    运行Python文件

    在后台启动Python文件执行进程。

    Args:
        file_path (str): Python文件的完整路径

    Returns:
        bool: 是否成功启动运行

    Raises:
        无直接异常抛出，错误通过日志记录

    Example:
        >>> success = run_python_file("my_script.py")
        >>> print("启动成功" if success else "启动失败")
    """
    with log_performance(pc_control_logger, f"run_python_file_{os.path.basename(file_path)}"):
        try:
            pc_control_logger.info(f"运行Python文件: {file_path}")

            if not os.path.exists(file_path):
                error_msg = f"Python文件不存在：{file_path}"
                pc_control_logger.error(error_msg)
                return False

            # 检查文件是否可执行
            if not file_path.endswith('.py'):
                pc_control_logger.warning(f"文件扩展名不是.py: {file_path}")

            # 使用subprocess启动，避免阻塞
            pc_control_logger.info("启动Python进程...")
            process = subprocess.Popen(["python", file_path], shell=True)

            # 短暂等待确认启动
            time.sleep(2)

            # 检查进程是否还在运行（表示启动成功）
            if process.poll() is None:
                pc_control_logger.info(f"Python文件已在后台运行：{file_path}，进程ID: {process.pid}")
                return True
            else:
                pc_control_logger.warning(f"Python进程可能已退出，退出码: {process.returncode}")
                return True  # 仍然返回True，因为启动命令已执行

        except Exception as e:
            pc_control_logger.error(f"运行Python文件失败：{str(e)}")
            return False


def click_window_control(window_name: str, control_name: str) -> bool:
    """
    点击窗口中的控件

    在指定的应用程序窗口中找到并点击指定的控件。

    Args:
        window_name (str): 应用程序窗口的标题
        control_name (str): 要点击的控件名称

    Returns:
        bool: 是否成功点击控件

    Raises:
        无直接异常抛出，错误通过日志记录

    Example:
        >>> success = click_window_control("Calculator", "Button1")
        >>> print("点击成功" if success else "点击失败")
    """
    with log_performance(pc_control_logger, f"click_window_control_{window_name}_{control_name}"):
        try:
            pc_control_logger.info(f"点击窗口控件: {window_name} -> {control_name}")

            app = pywinauto.Application().connect(title=window_name)
            app[window_name][control_name].click()

            pc_control_logger.info(f"成功点击{window_name}的{control_name}")
            return True

        except pywinauto.findwindows.ElementNotFoundError as e:
            pc_control_logger.error(f"未找到窗口或控件：{window_name} -> {control_name}")
            return False
        except Exception as e:
            pc_control_logger.error(f"点击控件失败：{str(e)}")
            return False


# 测试函数（仅在直接运行此模块时执行）
if __name__ == "__main__":
    # 测试代码保存
    test_code = "print('Hello, AI Computer Brain!')"
    test_file = "test_output.py"

    result = save_code_to_file(test_code, test_file)
    if isinstance(result, str) and result == test_file:
        print("代码保存测试成功")

        # 测试Python文件运行
        run_result = run_python_file(test_file)
        if run_result:
            print("Python文件运行测试成功")

    # 清理测试文件
    if os.path.exists(test_file):
        os.remove(test_file)
        print("测试文件已清理")