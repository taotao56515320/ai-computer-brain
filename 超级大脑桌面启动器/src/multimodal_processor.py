"""
AI Computer Brain 多模态处理模块

提供对各种媒体文件的处理能力：
- 图片处理和分析
- 文档处理（Word、Excel、PDF、TXT）
- 视频处理和帧提取
- 文件格式自动识别
- 内容提取和预处理
"""

import os
import base64
import tempfile
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path
from PIL import Image
import cv2
import numpy as np

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    import openpyxl
    XLSX_AVAILABLE = True
except ImportError:
    XLSX_AVAILABLE = False

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

from .logging_config import main_logger
from .error_handler import handle_filesystem_error


class MultimodalProcessor:
    """多模态处理器"""

    # 支持的文件类型
    SUPPORTED_IMAGE_TYPES = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
    SUPPORTED_DOCUMENT_TYPES = {'.txt', '.docx', '.xlsx', '.pdf'}
    SUPPORTED_VIDEO_TYPES = {'.mp4', '.avi', '.mov', '.mkv', '.wmv'}

    def __init__(self, max_file_size: int = 50*1024*1024,  # 50MB
                 max_video_frames: int = 10,
                 temp_dir: Optional[str] = None):
        """
        初始化多模态处理器

        Args:
            max_file_size: 最大文件大小（字节）
            max_video_frames: 视频最大提取帧数
            temp_dir: 临时文件目录
        """
        self.max_file_size = max_file_size
        self.max_video_frames = max_video_frames
        self.temp_dir = temp_dir or tempfile.gettempdir()

        main_logger.info("多模态处理器初始化完成"        main_logger.info(f"- 最大文件大小: {max_file_size/1024/1024:.1f}MB")
        main_logger.info(f"- 视频最大帧数: {max_video_frames}")
        main_logger.info(f"- 临时目录: {self.temp_dir}")

    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        处理文件并返回结构化数据

        Args:
            file_path: 文件路径

        Returns:
            包含处理结果的字典
        """
        try:
            main_logger.info(f"开始处理文件: {file_path}")

            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")

            # 检查文件大小
            file_size = os.path.getsize(file_path)
            if file_size > self.max_file_size:
                raise ValueError(".1f")

            # 获取文件信息
            file_info = self._get_file_info(file_path)

            # 根据文件类型处理
            file_type = file_info['type']

            if file_type == 'image':
                result = self._process_image(file_path)
            elif file_type == 'document':
                result = self._process_document(file_path)
            elif file_type == 'video':
                result = self._process_video(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {file_info['extension']}")

            result.update({
                'file_info': file_info,
                'success': True
            })

            main_logger.info(f"文件处理完成: {file_path}")
            return result

        except Exception as e:
            error_msg = handle_filesystem_error(e, "process_file", file_path)
            main_logger.error(f"文件处理失败: {error_msg}")
            return {
                'success': False,
                'error': error_msg,
                'file_path': file_path
            }

    def _get_file_info(self, file_path: str) -> Dict[str, Any]:
        """获取文件基本信息"""
        path = Path(file_path)
        extension = path.suffix.lower()

        # 确定文件类型
        if extension in self.SUPPORTED_IMAGE_TYPES:
            file_type = 'image'
        elif extension in self.SUPPORTED_DOCUMENT_TYPES:
            file_type = 'document'
        elif extension in self.SUPPORTED_VIDEO_TYPES:
            file_type = 'video'
        else:
            file_type = 'unknown'

        return {
            'path': str(path),
            'name': path.name,
            'extension': extension,
            'type': file_type,
            'size': os.path.getsize(file_path),
            'size_mb': os.path.getsize(file_path) / 1024 / 1024
        }

    def _process_image(self, image_path: str) -> Dict[str, Any]:
        """处理图片文件"""
        try:
            with Image.open(image_path) as img:
                # 获取图片信息
                width, height = img.size
                format_name = img.format
                mode = img.mode

                # 转换为Base64用于API调用
                img.thumbnail((1024, 1024))  # 压缩图片
                temp_buffer = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                img.save(temp_buffer.name, 'PNG')
                temp_buffer.close()

                with open(temp_buffer.name, 'rb') as f:
                    base64_data = base64.b64encode(f.read()).decode('utf-8')

                # 清理临时文件
                os.unlink(temp_buffer.name)

                return {
                    'content_type': 'image',
                    'format': format_name,
                    'size': (width, height),
                    'mode': mode,
                    'base64': base64_data,
                    'description': f"{format_name}图片，尺寸{width}x{height}"
                }

        except Exception as e:
            raise Exception(f"图片处理失败: {str(e)}")

    def _process_document(self, doc_path: str) -> Dict[str, Any]:
        """处理文档文件"""
        path = Path(doc_path)
        extension = path.suffix.lower()

        try:
            if extension == '.txt':
                content = self._extract_text_content(doc_path)
                return {
                    'content_type': 'document',
                    'format': 'text',
                    'content': content[:5000],  # 限制内容长度
                    'description': f"文本文档，{len(content)}字符"
                }

            elif extension == '.docx' and DOCX_AVAILABLE:
                content = self._extract_docx_content(doc_path)
                return {
                    'content_type': 'document',
                    'format': 'docx',
                    'content': content[:5000],
                    'description': f"Word文档，{len(content)}字符"
                }

            elif extension == '.xlsx' and XLSX_AVAILABLE:
                content = self._extract_xlsx_content(doc_path)
                return {
                    'content_type': 'document',
                    'format': 'xlsx',
                    'content': content[:5000],
                    'description': f"Excel文档，{len(content)}字符"
                }

            elif extension == '.pdf' and PDF_AVAILABLE:
                content = self._extract_pdf_content(doc_path)
                return {
                    'content_type': 'document',
                    'format': 'pdf',
                    'content': content[:5000],
                    'description': f"PDF文档，{len(content)}字符"
                }

            else:
                # 回退到文本提取
                content = self._extract_text_content(doc_path)
                return {
                    'content_type': 'document',
                    'format': 'unknown',
                    'content': content[:5000],
                    'description': f"未知文档格式，{len(content)}字符"
                }

        except Exception as e:
            raise Exception(f"文档处理失败: {str(e)}")

    def _process_video(self, video_path: str) -> Dict[str, Any]:
        """处理视频文件"""
        try:
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                raise Exception("无法打开视频文件")

            # 获取视频信息
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = total_frames / fps if fps > 0 else 0

            # 提取关键帧
            frames_data = []
            frame_interval = max(1, total_frames // self.max_video_frames)

            for i in range(0, min(total_frames, self.max_video_frames * frame_interval), frame_interval):
                cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = cap.read()

                if ret:
                    # 压缩帧图像
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(frame_rgb)
                    pil_image.thumbnail((512, 512))

                    # 转换为base64
                    temp_buffer = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                    pil_image.save(temp_buffer.name, 'PNG')
                    temp_buffer.close()

                    with open(temp_buffer.name, 'rb') as f:
                        base64_data = base64.b64encode(f.read()).decode('utf-8')

                    frames_data.append({
                        'frame_number': i,
                        'timestamp': i / fps if fps > 0 else 0,
                        'base64': base64_data
                    })

                    os.unlink(temp_buffer.name)

            cap.release()

            return {
                'content_type': 'video',
                'total_frames': total_frames,
                'fps': fps,
                'resolution': (width, height),
                'duration': duration,
                'extracted_frames': len(frames_data),
                'frames': frames_data,
                'description': ".1f"
            }

        except Exception as e:
            raise Exception(f"视频处理失败: {str(e)}")

    def _extract_text_content(self, file_path: str) -> str:
        """提取文本文件内容"""
        try:
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'latin1']
            content = None

            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue

            if content is None:
                raise Exception("无法解码文件内容")

            return content

        except Exception as e:
            return f"[无法读取文件内容: {str(e)}]"

    def _extract_docx_content(self, file_path: str) -> str:
        """提取Word文档内容"""
        try:
            doc = docx.Document(file_path)
            content = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content.append(paragraph.text)

            return '\n'.join(content)

        except Exception as e:
            return f"[无法读取Word文档: {str(e)}]"

    def _extract_xlsx_content(self, file_path: str) -> str:
        """提取Excel文档内容"""
        try:
            wb = openpyxl.load_workbook(file_path, read_only=True)
            content = []

            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                content.append(f"=== {sheet_name} ===")

                for row in sheet.iter_rows(values_only=True):
                    row_data = [str(cell) if cell is not None else '' for cell in row]
                    if any(row_data):  # 跳过空行
                        content.append('\t'.join(row_data))

            wb.close()
            return '\n'.join(content)

        except Exception as e:
            return f"[无法读取Excel文档: {str(e)}]"

    def _extract_pdf_content(self, file_path: str) -> str:
        """提取PDF文档内容"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                content = []

                for page_num in range(min(len(pdf_reader.pages), 10)):  # 限制页数
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text.strip():
                        content.append(f"=== 第{page_num + 1}页 ===")
                        content.append(text)

                return '\n'.join(content)

        except Exception as e:
            return f"[无法读取PDF文档: {str(e)}]"

    def get_supported_formats(self) -> Dict[str, List[str]]:
        """获取支持的文件格式"""
        return {
            'images': sorted(self.SUPPORTED_IMAGE_TYPES),
            'documents': sorted(self.SUPPORTED_DOCUMENT_TYPES),
            'videos': sorted(self.SUPPORTED_VIDEO_TYPES)
        }

    def validate_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        验证文件是否可以处理

        Args:
            file_path: 文件路径

        Returns:
            (是否有效, 错误信息)
        """
        try:
            if not os.path.exists(file_path):
                return False, "文件不存在"

            file_size = os.path.getsize(file_path)
            if file_size > self.max_file_size:
                return False, ".1f"

            file_info = self._get_file_info(file_path)
            if file_info['type'] == 'unknown':
                return False, f"不支持的文件类型: {file_info['extension']}"

            return True, None

        except Exception as e:
            return False, f"文件验证失败: {str(e)}"


# 全局多模态处理器实例
multimodal_processor = MultimodalProcessor()