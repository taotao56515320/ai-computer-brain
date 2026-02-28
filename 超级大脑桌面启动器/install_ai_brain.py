#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Computer Brain 一键安装脚本 (Python版本)
支持 Windows/Linux/macOS
"""

import os
import sys
import platform
import subprocess
import time
import json
import shutil
from pathlib import Path
import urllib.request
import zipfile

class Colors:
    """ANSI颜色代码"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_colored(message, color=Colors.RESET, bold=False):
    """打印带颜色的消息"""
    prefix = Colors.BOLD if bold else ""
    print(f"{prefix}{color}{message}{Colors.RESET}")

def run_command(cmd, shell=False, capture_output=True):
    """运行命令并返回结果"""
    try:
        if platform.system() == "Windows":
            # Windows下使用shell=True
            result = subprocess.run(cmd, shell=True, capture_output=capture_output, text=True, encoding='utf-8')
        else:
            # Linux/macOS下正常运行
            if isinstance(cmd, str):
                cmd = cmd.split()
            result = subprocess.run(cmd, capture_output=capture_output, text=True)

        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def check_admin_rights():
    """检查管理员权限"""
    if platform.system() == "Windows":
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    else:
        return os.geteuid() == 0

def check_prerequisites():
    """检查前置条件"""
    print_colored("检查系统环境...", Colors.CYAN)

    issues = []

    # 检查Python版本
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_colored(f"  ✓ Python {version.major}.{version.minor}.{version.micro}", Colors.GREEN)
    else:
        print_colored(f"  ✗ Python版本过低，需要3.10+，当前: {version.major}.{version.minor}.{version.micro}", Colors.RED)
        issues.append("python_version")

    # 检查pip
    success, stdout, stderr = run_command("pip --version")
    if success:
        print_colored(f"  ✓ {stdout.split()[0]} {stdout.split()[1]}", Colors.GREEN)
    else:
        print_colored("  ✗ pip未安装", Colors.RED)
        issues.append("pip")

    # 检查Docker
    success, stdout, stderr = run_command("docker --version")
    if success:
        version_info = stdout.split()
        print_colored(f"  ✓ Docker {version_info[2] if len(version_info) > 2 else 'Unknown'}", Colors.GREEN)
    else:
        print_colored("  ✗ Docker未安装或未启动", Colors.RED)
        issues.append("docker")

    # 检查Docker Compose
    success, stdout, stderr = run_command("docker-compose --version")
    if success:
        version_info = stdout.split()
        print_colored(f"  ✓ Docker Compose {version_info[3] if len(version_info) > 3 else 'Unknown'}", Colors.GREEN)
    else:
        print_colored("  ✗ Docker Compose未安装", Colors.RED)
        issues.append("docker_compose")

    return len(issues) == 0, issues

def create_project_directories():
    """创建项目目录"""
    print_colored("创建项目目录...", Colors.CYAN)

    dirs = ["logs", "projects", "temp", "plugins", "config"]
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print_colored(f"  ✓ 创建目录: {dir_name}", Colors.GREEN)
        else:
            print_colored(f"  - 目录已存在: {dir_name}", Colors.BLUE)

def setup_config_file():
    """设置配置文件"""
    print_colored("配置项目...", Colors.CYAN)

    env_file = Path(".env")
    env_example = Path(".env.example")

    if not env_file.exists():
        if env_example.exists():
            shutil.copy(env_example, env_file)
            print_colored("  ✓ 从模板创建 .env 文件", Colors.GREEN)
        else:
            print_colored("  ✗ 未找到 .env.example 文件", Colors.RED)
            return False
    else:
        print_colored("  - .env 文件已存在", Colors.BLUE)

    # 检查配置是否完整
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()

        needs_config = False
        if "DOUBAO_API_KEY=your_" in content or "DOUBAO_API_KEY=" not in content:
            needs_config = True
            print_colored("  ⚠ 需要配置 DOUBAO_API_KEY", Colors.YELLOW)

        if "DOUBAO_SECRET_KEY=your_" in content or "DOUBAO_SECRET_KEY=" not in content:
            needs_config = True
            print_colored("  ⚠ 需要配置 DOUBAO_SECRET_KEY", Colors.YELLOW)

        if needs_config:
            print_colored("", Colors.RESET)
            print_colored("=" * 50, Colors.YELLOW)
            print_colored("        需要配置API密钥", Colors.YELLOW, bold=True)
            print_colored("=" * 50, Colors.YELLOW)
            print_colored("请编辑 .env 文件，配置豆包API信息：", Colors.RESET)
            print_colored("- DOUBAO_API_KEY=你的豆包API密钥", Colors.RESET)
            print_colored("- DOUBAO_SECRET_KEY=你的豆包Secret密钥", Colors.RESET)
            print_colored("", Colors.RESET)

            # 尝试自动编辑文件
            try:
                if platform.system() == "Windows":
                    os.system("notepad .env")
                else:
                    os.system("nano .env")
            except:
                print_colored("请手动编辑 .env 文件", Colors.YELLOW)

            # 重新检查
            return setup_config_file()

    print_colored("  ✓ 配置检查完成", Colors.GREEN)
    return True

def install_python_dependencies():
    """安装Python依赖"""
    print_colored("安装Python依赖...", Colors.CYAN)

    req_file = Path("requirements.txt")
    if not req_file.exists():
        print_colored("  ✗ 未找到 requirements.txt 文件", Colors.RED)
        return False

    success, stdout, stderr = run_command("pip install -r requirements.txt --quiet")
    if success:
        print_colored("  ✓ Python依赖安装完成", Colors.GREEN)
        return True
    else:
        print_colored("  ✗ Python依赖安装失败", Colors.RED)
        if stderr:
            print_colored(f"    错误: {stderr}", Colors.RED)
        return False

def start_docker_services():
    """启动Docker服务"""
    print_colored("启动Docker服务...", Colors.CYAN)

    # 检查docker-compose.yml是否存在
    compose_file = Path("docker-compose.yml")
    if not compose_file.exists():
        print_colored("  ✗ 未找到 docker-compose.yml 文件", Colors.RED)
        return False

    success, stdout, stderr = run_command("docker-compose up -d")
    if success:
        print_colored("  ✓ Docker服务启动成功", Colors.GREEN)
        return True
    else:
        print_colored("  ✗ Docker服务启动失败", Colors.RED)
        if stderr:
            print_colored(f"    错误: {stderr}", Colors.RED)
        return False

def test_service_health():
    """测试服务健康状态"""
    print_colored("验证服务健康状态...", Colors.CYAN)

    # 等待服务启动
    print_colored("  等待服务启动...", Colors.BLUE)
    time.sleep(15)

    try:
        import urllib.request
        req = urllib.request.Request("http://localhost:5000/system_status")
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.getcode() == 200:
                print_colored("  ✓ 服务健康检查通过", Colors.GREEN)
                return True
    except Exception as e:
        print_colored(f"  ✗ 服务健康检查失败: {e}", Colors.RED)
        return False

    return False

def show_usage_instructions():
    """显示使用说明"""
    print_colored("", Colors.RESET)
    print_colored("=" * 50, Colors.GREEN)
    print_colored("           安装成功！🎉", Colors.GREEN, bold=True)
    print_colored("=" * 50, Colors.GREEN)
    print_colored("", Colors.RESET)
    print_colored("服务访问地址:", Colors.RESET)
    print_colored("  Web界面: http://localhost:5000", Colors.CYAN)
    print_colored("  API文档: http://localhost:5000/docs", Colors.CYAN)
    print_colored("", Colors.RESET)
    print_colored("测试命令:", Colors.RESET)
    print_colored('  curl "http://localhost:5000/send_command?prompt=你好"', Colors.BLUE)
    print_colored("", Colors.RESET)
    print_colored("管理命令:", Colors.RESET)
    print_colored("  查看日志: docker-compose logs -f", Colors.BLUE)
    print_colored("  停止服务: docker-compose down", Colors.BLUE)
    print_colored("  重启服务: docker-compose restart", Colors.BLUE)
    print_colored("", Colors.RESET)

    # 尝试自动打开浏览器
    try:
        if platform.system() == "Windows":
            os.system("start http://localhost:5000")
        elif platform.system() == "Darwin":  # macOS
            os.system("open http://localhost:5000")
        else:  # Linux
            os.system("xdg-open http://localhost:5000")
        print_colored("已自动打开浏览器访问Web界面", Colors.GREEN)
    except:
        print_colored("请手动打开浏览器访问: http://localhost:5000", Colors.YELLOW)

def auto_install_prerequisites():
    """自动安装前置条件（实验性功能）"""
    print_colored("尝试自动安装前置条件...", Colors.CYAN)

    system = platform.system()

    if system == "Windows":
        # Windows自动安装
        print_colored("检测到Windows系统，准备自动安装...", Colors.YELLOW)

        # 下载并安装Python
        if not check_python_version():
            print_colored("安装Python 3.11...", Colors.BLUE)
            python_url = "https://www.python.org/ftp/python/3.11.6/python-3.11.6-amd64.exe"
            installer_path = os.path.join(os.environ.get('TEMP', 'C:\\Temp'), 'python_installer.exe')

            try:
                urllib.request.urlretrieve(python_url, installer_path)
                subprocess.run([installer_path, '/quiet', 'InstallAllUsers=1', 'PrependPath=1'], check=True)
                print_colored("  ✓ Python安装完成", Colors.GREEN)
            except Exception as e:
                print_colored(f"  ✗ Python自动安装失败: {e}", Colors.RED)
                return False

        # 检查Docker（需要手动安装）
        print_colored("Docker Desktop需要手动安装，请访问:", Colors.YELLOW)
        print_colored("https://www.docker.com/products/docker-desktop", Colors.CYAN)

    elif system == "Linux":
        # Linux自动安装
        print_colored("检测到Linux系统，准备自动安装...", Colors.YELLOW)

        # 更新包管理器
        run_command("sudo apt update" if "Ubuntu" in platform.platform() else "sudo yum update")

        # 安装Python
        if not check_python_version():
            if "Ubuntu" in platform.platform():
                run_command("sudo apt install -y python3 python3-pip python3-venv")
            else:
                run_command("sudo yum install -y python3 python3-pip")

        # 安装Docker
        if "Ubuntu" in platform.platform():
            run_command("sudo apt install -y docker.io docker-compose")
            run_command("sudo systemctl start docker")
            run_command("sudo systemctl enable docker")
        else:
            run_command("sudo yum install -y docker docker-compose")
            run_command("sudo systemctl start docker")
            run_command("sudo systemctl enable docker")

    else:
        print_colored("不支持的操作系统，暂不支持自动安装", Colors.RED)
        return False

    print_colored("前置条件安装完成，请重新运行安装脚本", Colors.GREEN)
    return True

def check_python_version():
    """检查Python版本"""
    return sys.version_info >= (3, 10)

def main():
    """主函数"""
    print_colored("=== AI Computer Brain 一键安装脚本 (Python) ===", Colors.GREEN, bold=True)
    print_colored(f"Python版本: {sys.version}", Colors.BLUE)
    print_colored(f"操作系统: {platform.system()} {platform.release()}", Colors.BLUE)
    print_colored("", Colors.RESET)

    # 检查管理员权限
    if not check_admin_rights():
        print_colored("建议以管理员/root权限运行此脚本！", Colors.YELLOW)

    # 检查前置条件
    success, issues = check_prerequisites()
    if not success:
        print_colored("", Colors.RESET)
        print_colored("发现以下问题:", Colors.YELLOW)
        for issue in issues:
            if issue == "python_version":
                print_colored("  - Python版本过低", Colors.RED)
            elif issue == "pip":
                print_colored("  - pip未安装", Colors.RED)
            elif issue == "docker":
                print_colored("  - Docker未安装", Colors.RED)
            elif issue == "docker_compose":
                print_colored("  - Docker Compose未安装", Colors.RED)

        # 提供自动安装选项
        response = input("是否尝试自动安装前置条件? (y/n): ").strip().lower()
        if response == 'y':
            if auto_install_prerequisites():
                print_colored("请重新运行安装脚本", Colors.GREEN)
                return
        else:
            print_colored("请手动安装前置条件后重新运行", Colors.YELLOW)
            return

    # 创建项目目录
    create_project_directories()

    # 配置项目
    if not setup_config_file():
        return

    # 安装Python依赖
    if not install_python_dependencies():
        return

    # 启动Docker服务
    if not start_docker_services():
        print_colored("尝试手动启动服务...", Colors.YELLOW)
        print_colored("运行命令: python -m src.main", Colors.BLUE)
        return

    # 验证服务
    if not test_service_health():
        print_colored("服务启动可能有问题，请检查日志", Colors.YELLOW)
        print_colored("查看日志: docker-compose logs", Colors.BLUE)
        return

    # 显示使用说明
    show_usage_instructions()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_colored("\n安装已取消", Colors.YELLOW)
    except Exception as e:
        print_colored(f"\n安装过程中出错: {e}", Colors.RED)
        import traceback
        traceback.print_exc()