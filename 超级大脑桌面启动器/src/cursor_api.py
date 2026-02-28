"""
Cursor API调用模块

实现Python调用Cursor本地API，支持：
- 代码生成
- 代码修改
- 错误处理和响应格式化
"""

import json
import os
from typing import Optional
from .logging_config import cursor_logger, log_api_call
from .error_handler import handle_api_error
from .api_client import cursor_client


# Cursor本地API配置
CURSOR_BASE_URL = os.getenv("CURSOR_API_URL", "http://127.0.0.1:3000")
GENERATE_URL = f"{CURSOR_BASE_URL}/api/generate/code"
MODIFY_URL = f"{CURSOR_BASE_URL}/api/modify/code"


def call_cursor_generate(
    code_prompt: str,
    language: str = "python",
    style: str = "standard",
    requirement: str = "可直接运行，无语法错误"
) -> str:
    """
    调用Cursor生成代码

    通过Cursor本地API生成指定语言的代码。

    Args:
        code_prompt (str): 代码生成指令，描述需要生成的代码功能
        language (str): 编程语言，默认为"python"
        style (str): 代码风格，默认为"standard"
        requirement (str): 代码要求，默认为"可直接运行，无语法错误"

    Returns:
        str: 生成的代码内容，API调用失败时返回错误信息

    Raises:
        无直接异常抛出，错误信息以字符串形式返回

    Example:
        >>> code = call_cursor_generate("写一个计算斐波那契数列的函数")
        >>> print(code)  # 生成的Python函数代码
    """
    with log_api_call(cursor_logger, "cursor_api", "call_cursor_generate"):
        try:
            cursor_logger.info(f"调用Cursor生成代码，指令长度: {len(code_prompt)}，语言: {language}")

            data = {
                "prompt": code_prompt,
                "language": language,
                "style": style,
                "requirement": requirement
            }

            response = cursor_client.post("api/generate/code", json_data=data)

            if response["status_code"] == 200:
                code_content = response["data"].get("code", "Cursor返回格式异常")
                cursor_logger.info(f"Cursor代码生成成功，代码长度: {len(code_content)}")
                return code_content
            else:
                error_msg = f"Cursor调用失败：HTTP {response['status_code']}"
                cursor_logger.error(error_msg)
                return error_msg

        except Exception as e:
            return handle_api_error(e, "cursor", "generate_code")


def call_cursor_modify(
    original_code: str,
    modify_prompt: str,
    requirement: str = "仅修改指定部分，其余代码不变，可直接运行"
) -> str:
    """
    调用Cursor修改代码

    通过Cursor本地API修改已有的代码。

    Args:
        original_code (str): 原始代码内容
        modify_prompt (str): 修改指令，描述需要如何修改代码
        requirement (str): 修改要求，默认为"仅修改指定部分，其余代码不变，可直接运行"

    Returns:
        str: 修改后的代码内容，API调用失败时返回错误信息

    Raises:
        无直接异常抛出，错误信息以字符串形式返回

    Example:
        >>> modified = call_cursor_modify("def hello(): pass", "添加参数name")
        >>> print(modified)  # 修改后的函数代码
    """
    with log_api_call(cursor_logger, "cursor_api", "call_cursor_modify"):
        try:
            cursor_logger.info(f"调用Cursor修改代码，原始代码长度: {len(original_code)}，修改指令长度: {len(modify_prompt)}")

            data = {
                "code": original_code,
                "prompt": modify_prompt,
                "requirement": requirement
            }

            response = cursor_client.post("api/modify/code", json_data=data)

            if response["status_code"] == 200:
                modified_code = response["data"].get("code", "Cursor返回格式异常")
                cursor_logger.info(f"Cursor代码修改成功，修改后代码长度: {len(modified_code)}")
                return modified_code
            else:
                error_msg = f"Cursor代码修改失败：HTTP {response['status_code']}"
                cursor_logger.error(error_msg)
                return error_msg

        except Exception as e:
            return handle_api_error(e, "cursor", "modify_code")


# 测试函数（仅在直接运行此模块时执行）
if __name__ == "__main__":
    # 测试代码生成
    test_prompt = "用Python写一个计算斐波那契数列的函数，要求包含类型注解"
    code = call_cursor_generate(test_prompt)
    print("Cursor代码生成测试结果：")
    print(code)

    # 测试代码修改（如果生成了代码）
    if not code.startswith("Cursor"):
        modify_prompt = "添加详细的文档字符串说明"
        modified_code = call_cursor_modify(code, modify_prompt)
        print("\nCursor代码修改测试结果：")
        print(modified_code)