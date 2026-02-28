"""
环境检查和配置验证模块

提供系统环境检查、依赖验证、配置完整性检查等功能。
"""

import os
import sys
import importlib
import platform
import subprocess
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
from .logging_config import main_logger


class EnvironmentChecker:
    """环境检查器"""

    def __init__(self):
        self.checks = []
        self.results = {}

    def add_check(self, name: str, check_func, required: bool = True, description: str = ""):
        """添加检查项"""
        self.checks.append({
            'name': name,
            'func': check_func,
            'required': required,
            'description': description
        })

    def run_checks(self) -> Dict[str, Any]:
        """运行所有检查"""
        main_logger.info("开始环境检查...")

        self.results = {
            'timestamp': __import__('time').time(),
            'system_info': self._get_system_info(),
            'checks': {},
            'summary': {}
        }

        passed = 0
        failed = 0
        warnings = 0

        for check in self.checks:
            try:
                main_logger.debug(f"执行检查: {check['name']}")
                result = check['func']()

                self.results['checks'][check['name']] = {
                    'status': result['status'],
                    'message': result.get('message', ''),
                    'details': result.get('details', {}),
                    'required': check['required'],
                    'description': check['description']
                }

                if result['status'] == 'pass':
                    passed += 1
                    main_logger.info(f"✅ {check['name']}: 通过")
                elif result['status'] == 'fail':
                    failed += 1
                    main_logger.error(f"❌ {check['name']}: 失败 - {result.get('message', '')}")
                elif result['status'] == 'warn':
                    warnings += 1
                    main_logger.warning(f"⚠️  {check['name']}: 警告 - {result.get('message', '')}")

            except Exception as e:
                failed += 1
                main_logger.error(f"❌ {check['name']}: 检查异常 - {str(e)}")
                self.results['checks'][check['name']] = {
                    'status': 'error',
                    'message': f"检查过程中发生异常: {str(e)}",
                    'details': {},
                    'required': check['required'],
                    'description': check['description']
                }

        self.results['summary'] = {
            'total_checks': len(self.checks),
            'passed': passed,
            'failed': failed,
            'warnings': warnings,
            'overall_status': 'pass' if failed == 0 else ('warn' if warnings > 0 else 'fail')
        }

        main_logger.info(f"环境检查完成: {passed} 通过, {warnings} 警告, {failed} 失败")
        return self.results

    def _get_system_info(self) -> Dict[str, Any]:
        """获取系统基本信息"""
        return {
            'platform': platform.platform(),
            'python_version': sys.version,
            'python_executable': sys.executable,
            'working_directory': os.getcwd(),
            'user': os.getenv('USERNAME') or os.getenv('USER') or 'unknown'
        }

    def print_report(self):
        """打印检查报告"""
        if not self.results:
            print("尚未运行环境检查")
            return

        print("\n" + "="*60)
        print("🖥️  AI Computer Brain - 环境检查报告")
        print("="*60)

        # 系统信息
        sys_info = self.results['system_info']
        print(f"\n📊 系统信息:")
        print(f"   平台: {sys_info['platform']}")
        print(f"   Python: {sys_info['python_version'].split()[0]}")
        print(f"   工作目录: {sys_info['working_directory']}")

        # 检查结果汇总
        summary = self.results['summary']
        print(f"\n📈 检查汇总:")
        print(f"   总检查项: {summary['total_checks']}")
        print(f"   ✅ 通过: {summary['passed']}")
        print(f"   ⚠️  警告: {summary['warnings']}")
        print(f"   ❌ 失败: {summary['failed']}")

        # 详细结果
        print(f"\n📋 详细结果:")
        for check_name, check_result in self.results['checks'].items():
            status_icon = {
                'pass': '✅',
                'warn': '⚠️ ',
                'fail': '❌',
                'error': '💥'
            }.get(check_result['status'], '❓')

            required_mark = " (必需)" if check_result['required'] else " (可选)"
            print(f"   {status_icon} {check_name}{required_mark}")

            if check_result['message']:
                print(f"      {check_result['message']}")

        # 总体状态
        overall_status = summary['overall_status']
        if overall_status == 'pass':
            print("
🎉 环境检查通过！系统已准备就绪。"        elif overall_status == 'warn':
            print("
⚠️  环境检查完成，但存在一些警告。请检查上述详细信息。"        else:
            print("
❌ 环境检查失败！请修复上述问题后再运行。"        print("="*60)


# 全局环境检查器实例
env_checker = EnvironmentChecker()


# 预定义检查函数
def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    min_version = (3, 10)

    if version >= min_version:
        return {
            'status': 'pass',
            'message': f"Python {version.major}.{version.minor}.{version.micro} 符合要求",
            'details': {'version': f"{version.major}.{version.minor}.{version.micro}"}
        }
    else:
        return {
            'status': 'fail',
            'message': f"Python版本过低，需要 {min_version[0]}.{min_version[1]}+，当前 {version.major}.{version.minor}",
            'details': {'current': f"{version.major}.{version.minor}", 'required': f"{min_version[0]}.{min_version[1]}"}
        }


def check_required_modules():
    """检查必需的Python模块"""
    required_modules = [
        'flask',
        'requests',
        'pyautogui',
        'psutil',
        'pywinauto'
    ]

    optional_modules = [
        'docx',
        'openpyxl',
        'PyPDF2',
        'opencv-python',
        'pillow'
    ]

    missing_required = []
    missing_optional = []

    for module in required_modules:
        try:
            importlib.import_module(module.replace('-', '_'))
        except ImportError:
            missing_required.append(module)

    for module in optional_modules:
        try:
            importlib.import_module(module.replace('-', '_'))
        except ImportError:
            missing_optional.append(module)

    if missing_required:
        return {
            'status': 'fail',
            'message': f"缺少必需模块: {', '.join(missing_required)}",
            'details': {'missing_required': missing_required, 'missing_optional': missing_optional}
        }
    elif missing_optional:
        return {
            'status': 'warn',
            'message': f"缺少可选模块: {', '.join(missing_optional)}（影响多模态功能）",
            'details': {'missing_required': missing_required, 'missing_optional': missing_optional}
        }
    else:
        return {
            'status': 'pass',
            'message': "所有Python模块都已安装",
            'details': {'missing_required': missing_required, 'missing_optional': missing_optional}
        }


def check_file_permissions():
    """检查文件权限"""
    test_paths = [
        './logs',
        './projects',
        './temp'
    ]

    permission_issues = []

    for path_str in test_paths:
        path = Path(path_str)
        try:
            # 尝试创建目录
            path.mkdir(parents=True, exist_ok=True)

            # 尝试创建测试文件
            test_file = path / 'test_write.tmp'
            test_file.write_text('test')
            test_file.unlink()

        except Exception as e:
            permission_issues.append(f"{path_str}: {str(e)}")

    if permission_issues:
        return {
            'status': 'fail',
            'message': f"文件权限问题: {'; '.join(permission_issues)}",
            'details': {'permission_issues': permission_issues}
        }
    else:
        return {
            'status': 'pass',
            'message': "文件权限检查通过",
            'details': {}
        }


def check_network_connectivity():
    """检查网络连接"""
    test_urls = [
        ('豆包API', 'https://ark.cn-beijing.volces.com'),
        ('GitHub', 'https://github.com'),
        ('百度', 'https://www.baidu.com')
    ]

    connectivity_issues = []

    for name, url in test_urls:
        try:
            import requests
            response = requests.get(url, timeout=5, allow_redirects=True)
            if response.status_code == 200:
                continue
            else:
                connectivity_issues.append(f"{name} ({url}): HTTP {response.status_code}")
        except Exception as e:
            connectivity_issues.append(f"{name} ({url}): {str(e)}")

    if connectivity_issues:
        return {
            'status': 'warn',
            'message': f"网络连接问题: {'; '.join(connectivity_issues)}",
            'details': {'connectivity_issues': connectivity_issues}
        }
    else:
        return {
            'status': 'pass',
            'message': "网络连接正常",
            'details': {}
        }


def check_system_resources():
    """检查系统资源"""
    try:
        import psutil

        # 检查内存
        memory = psutil.virtual_memory()
        memory_gb = memory.available / (1024**3)

        # 检查磁盘空间
        disk = psutil.disk_usage('/')
        disk_gb = disk.free / (1024**3)

        issues = []

        if memory_gb < 1.0:
            issues.append(f"可用内存不足: {memory_gb:.1f}GB (建议至少1GB)")

        if disk_gb < 1.0:
            issues.append(f"磁盘空间不足: {disk_gb:.1f}GB (建议至少1GB)")

        if issues:
            return {
                'status': 'warn',
                'message': '; '.join(issues),
                'details': {
                    'memory_gb': round(memory_gb, 1),
                    'disk_gb': round(disk_gb, 1)
                }
            }
        else:
            return {
                'status': 'pass',
                'message': f"系统资源充足 (内存: {memory_gb:.1f}GB, 磁盘: {disk_gb:.1f}GB)",
                'details': {
                    'memory_gb': round(memory_gb, 1),
                    'disk_gb': round(disk_gb, 1)
                }
            }

    except ImportError:
        return {
            'status': 'warn',
            'message': "无法检查系统资源 (缺少psutil模块)",
            'details': {}
        }
    except Exception as e:
        return {
            'status': 'warn',
            'message': f"系统资源检查异常: {str(e)}",
            'details': {}
        }


def check_configuration():
    """检查配置文件"""
    # 检查环境变量
    required_env_vars = [
        'DOUBAO_API_KEY',
        'DOUBAO_SECRET_KEY'
    ]

    optional_env_vars = [
        'CURSOR_PATH',
        'PROJECT_DIR',
        'MOBILE_API_PORT'
    ]

    missing_required = []
    missing_optional = []

    for var in required_env_vars:
        if not os.getenv(var):
            missing_required.append(var)

    for var in optional_env_vars:
        if not os.getenv(var):
            missing_optional.append(var)

    if missing_required:
        return {
            'status': 'fail',
            'message': f"缺少必需的环境变量: {', '.join(missing_required)}",
            'details': {
                'missing_required': missing_required,
                'missing_optional': missing_optional
            }
        }
    elif missing_optional:
        return {
            'status': 'warn',
            'message': f"缺少可选的环境变量: {', '.join(missing_optional)}（将使用默认值）",
            'details': {
                'missing_required': missing_required,
                'missing_optional': missing_optional
            }
        }
    else:
        return {
            'status': 'pass',
            'message': "环境变量配置完整",
            'details': {}
        }


# 初始化检查器
def initialize_environment_checks():
    """初始化环境检查"""
    env_checker.add_check(
        "python_version",
        check_python_version,
        required=True,
        description="检查Python版本是否符合要求 (3.10+)"
    )

    env_checker.add_check(
        "required_modules",
        check_required_modules,
        required=True,
        description="检查必需的Python模块是否已安装"
    )

    env_checker.add_check(
        "file_permissions",
        check_file_permissions,
        required=True,
        description="检查文件系统权限"
    )

    env_checker.add_check(
        "network_connectivity",
        check_network_connectivity,
        required=False,
        description="检查网络连接状态"
    )

    env_checker.add_check(
        "system_resources",
        check_system_resources,
        required=False,
        description="检查系统资源充足性"
    )

    env_checker.add_check(
        "configuration",
        check_configuration,
        required=True,
        description="检查环境变量配置"
    )


# 自动初始化
initialize_environment_checks()