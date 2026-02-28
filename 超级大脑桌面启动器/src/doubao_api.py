"""
豆包API调用模块

实现Python调用豆包Pro API，支持：
- 纯文字指令调用
- 多模态调用（图片/文件/视频）
- 错误处理和响应格式化
"""

import base64
import os
from typing import Optional, Dict, Any
from .logging_config import doubao_logger, log_api_call
from .error_handler import handle_api_error
from .api_client import doubao_client
from .audit_logger import audit_logger, AuditEvent, AuditEventType
from .multimodal_processor import multimodal_processor


# 豆包API配置（需要用户提供真实的API密钥）
API_KEY = os.getenv("DOUBAO_API_KEY", "your_api_key_here")
SECRET_KEY = os.getenv("DOUBAO_SECRET_KEY", "your_secret_key_here")
DOUBAO_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"


def call_doubao_text(prompt: str) -> str:
    """
    纯文字指令调用豆包API

    调用豆包Pro模型进行纯文字对话，支持需求分析、任务拆解等操作。

    Args:
        prompt (str): 用户指令文本，不能为空

    Returns:
        str: 豆包返回的响应内容，API调用失败时返回错误信息

    Raises:
        无直接异常抛出，错误信息以字符串形式返回

    Example:
        >>> result = call_doubao_text("分析Python函数的参数传递机制")
        >>> print(result)  # 豆包的分析结果
    """
    with log_api_call(doubao_logger, "doubao_api", "call_doubao_text"):
        try:
            doubao_logger.info(f"发送纯文字指令到豆包API，指令长度: {len(prompt)}")

            headers = {
                "Authorization": f"Bearer {API_KEY}:{SECRET_KEY}"
            }

            data = {
                "model": "doubao-pro",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1
            }

            response = doubao_client.post("chat/completions", json_data=data, headers=headers)

            if response["status_code"] == 200:
                response_content = response["data"]["choices"][0]["message"]["content"]
                doubao_logger.info(f"豆包API调用成功，返回内容长度: {len(response_content)}")

                # 记录API调用审计事件
                audit_logger.log_event(AuditEvent(
                    event_type=AuditEventType.API_ACCESS,
                    user_id="system",
                    resource="doubao_api",
                    action="text_call",
                    status="success",
                    details={
                        "prompt_length": len(prompt),
                        "response_length": len(response_content),
                        "response_time": response.get("response_time", 0)
                    }
                ))

                return response_content
            else:
                error_msg = f"豆包API调用失败：HTTP {response['status_code']}"
                doubao_logger.error(error_msg)
                return error_msg

        except Exception as e:
            return handle_api_error(e, "doubao", "text_call")


def call_doubao_multimodal(prompt: str, file_path: Optional[str] = None) -> str:
    """
    多模态调用豆包API（支持图片、文档、视频输入）

    调用豆包Pro多模态模型，支持文字+多媒体文件的联合分析。

    Args:
        prompt (str): 用户指令文本
        file_path (Optional[str]): 多媒体文件路径，支持图片、文档、视频

    Returns:
        str: 豆包返回的响应内容，API调用失败时返回错误信息

    Raises:
        无直接异常抛出，错误信息以字符串形式返回

    Example:
        >>> result = call_doubao_multimodal("分析这张图片的内容", "photo.png")
        >>> print(result)  # 豆包对图片的分析结果
        >>>
        >>> result = call_doubao_multimodal("总结这个文档", "report.docx")
        >>> print(result)  # 豆包对文档的分析结果
        >>>
        >>> result = call_doubao_multimodal("分析这个视频", "demo.mp4")
        >>> print(result)  # 豆包对视频的分析结果
    """
    with log_api_call(doubao_logger, "doubao_api", "call_doubao_multimodal"):
        try:
            doubao_logger.info(f"发送多模态指令到豆包API，指令长度: {len(prompt)}，文件路径: {file_path}")

            headers = {
                "Authorization": f"Bearer {API_KEY}:{SECRET_KEY}"
            }

            content = [{"type": "text", "text": prompt}]

            # 如果提供了文件路径，处理多模态内容
            if file_path:
                # 验证文件
                is_valid, error_msg = multimodal_processor.validate_file(file_path)
                if not is_valid:
                    doubao_logger.error(f"文件验证失败: {error_msg}")
                    return error_msg

                # 处理文件
                processed_data = multimodal_processor.process_file(file_path)
                if not processed_data.get('success', False):
                    error_msg = processed_data.get('error', '文件处理失败')
                    doubao_logger.error(f"文件处理失败: {error_msg}")
                    return error_msg

                file_info = processed_data['file_info']
                content_type = processed_data['content_type']

                doubao_logger.info(f"处理{file_info['type']}文件: {file_info['name']}，大小: {file_info['size_mb']:.2f}MB")

                if content_type == 'image':
                    # 图片直接使用base64
                    content.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{processed_data['base64']}"}
                    })

                elif content_type == 'document':
                    # 文档内容作为文本添加到提示中
                    enhanced_prompt = f"{prompt}\n\n文档内容：\n{processed_data['content']}"
                    content = [{"type": "text", "text": enhanced_prompt}]

                elif content_type == 'video':
                    # 视频使用关键帧
                    if processed_data.get('frames'):
                        # 只使用第一帧作为代表
                        first_frame = processed_data['frames'][0]
                        content.append({
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{first_frame['base64']}"}
                        })

                        # 在提示中添加视频信息
                        video_info = f"视频信息：总帧数{processed_data['total_frames']}，帧率{processed_data['fps']:.1f}，分辨率{processed_data['resolution'][0]}x{processed_data['resolution'][1]}"
                        content[0]['text'] += f"\n\n{video_info}"

            data = {
                "model": "doubao-pro",
                "messages": [{"role": "user", "content": content}],
                "temperature": 0.1
            }

            response = doubao_client.post("chat/completions", json_data=data, headers=headers)

            if response["status_code"] == 200:
                response_content = response["data"]["choices"][0]["message"]["content"]
                doubao_logger.info(f"豆包多模态API调用成功，返回内容长度: {len(response_content)}")

                # 记录多模态API调用审计事件
                audit_logger.log_event(AuditEvent(
                    event_type=AuditEventType.API_ACCESS,
                    user_id="system",
                    resource="doubao_api",
                    action="multimodal_call",
                    status="success",
                    details={
                        "prompt_length": len(prompt),
                        "file_path": file_path,
                        "response_length": len(response_content),
                        "response_time": response.get("response_time", 0)
                    }
                ))

                return response_content
            else:
                error_msg = f"豆包多模态API调用失败：HTTP {response['status_code']}"
                doubao_logger.error(error_msg)
                return error_msg

        except Exception as e:
            return handle_api_error(e, "doubao", "multimodal_call")


# 测试函数（仅在直接运行此模块时执行）
if __name__ == "__main__":
    # 测试纯文字调用
    test_prompt = "请简要介绍一下Python编程语言"
    result = call_doubao_text(test_prompt)
    print("豆包文字调用测试结果：", result)

    # 测试多模态调用（如果有测试图片的话）
    # test_image = "test_image.png"
    # if os.path.exists(test_image):
    #     result = call_doubao_multimodal("请描述这张图片的内容", test_image)
    #     print("豆包多模态调用测试结果：", result)