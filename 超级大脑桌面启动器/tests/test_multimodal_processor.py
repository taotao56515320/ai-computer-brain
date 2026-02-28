"""
多模态处理器测试用例

测试覆盖：
- 文件类型检测和验证
- 图片处理功能
- 文档处理功能（如果支持相应库）
- 视频处理功能
- 文件信息获取
- 错误处理
"""

import pytest
import os
import tempfile
import sys
from unittest.mock import Mock, patch

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestMultimodalProcessor:
    """多模态处理器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.multimodal_processor import multimodal_processor
        self.processor = multimodal_processor

        # 创建临时目录用于测试
        self.temp_dir = tempfile.mkdtemp()
        self.test_image_path = None
        self.test_text_path = None

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def create_test_files(self):
        """创建测试文件"""
        # 创建测试文本文件
        self.test_text_path = os.path.join(self.temp_dir, "test.txt")
        with open(self.test_text_path, 'w', encoding='utf-8') as f:
            f.write("这是测试文本文件的内容\n包含多行文本")

        # 创建测试图片文件（模拟）
        self.test_image_path = os.path.join(self.temp_dir, "test.png")
        # 注意：实际测试中需要真实的图片文件，这里只测试文件路径验证

    @pytest.mark.unit
    def test_supported_formats(self):
        """测试获取支持的文件格式"""
        formats = self.processor.get_supported_formats()

        assert isinstance(formats, dict)
        assert 'images' in formats
        assert 'documents' in formats
        assert 'videos' in formats

        assert '.jpg' in formats['images']
        assert '.txt' in formats['documents']
        assert '.mp4' in formats['videos']

    @pytest.mark.unit
    def test_get_file_info_text(self):
        """测试获取文本文件信息"""
        self.create_test_files()

        info = self.processor._get_file_info(self.test_text_path)

        assert info['name'] == 'test.txt'
        assert info['extension'] == '.txt'
        assert info['type'] == 'document'
        assert info['size'] > 0

    @pytest.mark.unit
    def test_validate_file_exists(self):
        """测试验证存在的文件"""
        self.create_test_files()

        is_valid, error_msg = self.processor.validate_file(self.test_text_path)

        assert is_valid is True
        assert error_msg is None

    @pytest.mark.unit
    def test_validate_file_not_exists(self):
        """测试验证不存在的文件"""
        nonexistent_path = os.path.join(self.temp_dir, "nonexistent.txt")

        is_valid, error_msg = self.processor.validate_file(nonexistent_path)

        assert is_valid is False
        assert "不存在" in error_msg

    @pytest.mark.unit
    def test_validate_file_too_large(self):
        """测试验证过大的文件"""
        # 临时修改处理器设置
        original_limit = self.processor.max_file_size
        self.processor.max_file_size = 100  # 设置很小的限制

        self.create_test_files()
        is_valid, error_msg = self.processor.validate_file(self.test_text_path)

        assert is_valid is False
        assert "过大" in error_msg or "大小" in error_msg

        # 恢复原始设置
        self.processor.max_file_size = original_limit

    @pytest.mark.unit
    def test_process_text_document(self):
        """测试处理文本文档"""
        self.create_test_files()

        result = self.processor._process_document(self.test_text_path)

        assert result['content_type'] == 'document'
        assert result['format'] == 'text'
        assert "测试文本文件" in result['content']
        assert "字符" in result['description']

    @pytest.mark.unit
    def test_process_document_unsupported_type(self):
        """测试处理不支持的文档类型"""
        # 创建一个未知扩展名的文件
        unknown_file = os.path.join(self.temp_dir, "test.unknown")
        with open(unknown_file, 'w') as f:
            f.write("test content")

        result = self.processor._process_document(unknown_file)

        assert result['content_type'] == 'document'
        assert result['format'] == 'unknown'
        assert result['content']  # 应该有回退处理的内容

    @pytest.mark.unit
    def test_extract_text_content_utf8(self):
        """测试UTF-8文本内容提取"""
        utf8_file = os.path.join(self.temp_dir, "utf8.txt")
        test_content = "这是UTF-8编码的中文内容 🌍"
        with open(utf8_file, 'w', encoding='utf-8') as f:
            f.write(test_content)

        content = self.processor._extract_text_content(utf8_file)

        assert content == test_content

    @pytest.mark.unit
    def test_extract_text_content_gbk(self):
        """测试GBK文本内容提取"""
        gbk_file = os.path.join(self.temp_dir, "gbk.txt")
        test_content = "这是GBK编码的内容"
        with open(gbk_file, 'w', encoding='gbk') as f:
            f.write(test_content)

        content = self.processor._extract_text_content(gbk_file)

        assert content == test_content

    @pytest.mark.unit
    def test_get_file_content_preview(self):
        """测试文件内容预览"""
        self.create_test_files()

        preview = self.processor.get_file_content_preview(self.test_text_path, max_lines=2)

        lines = preview.split('\n')
        assert len(lines) <= 3  # 最多2行内容 + 可能的分隔符
        assert "测试文本文件" in preview

    @pytest.mark.unit
    def test_get_file_content_preview_not_exists(self):
        """测试预览不存在的文件"""
        nonexistent = os.path.join(self.temp_dir, "not_exists.txt")

        preview = self.processor.get_file_content_preview(nonexistent)

        assert "文件不存在" in preview

    @pytest.mark.unit
    def test_get_file_content_preview_binary_file(self):
        """测试预览二进制文件"""
        binary_file = os.path.join(self.temp_dir, "binary.dat")
        with open(binary_file, 'wb') as f:
            f.write(b'\x00\x01\x02\x03\xFF\xFE\xFD')

        preview = self.processor.get_file_content_preview(binary_file)

        assert "读取文件失败" in preview or "无法解码" in preview

    @pytest.mark.unit
    @patch('src.multimodal_processor.docx')
    def test_extract_docx_content(self, mock_docx):
        """测试Word文档内容提取（模拟）"""
        # 模拟python-docx库
        mock_doc = Mock()
        mock_doc.paragraphs = [Mock(text="第一段内容"), Mock(text="第二段内容")]
        mock_docx.Document.return_value = mock_doc

        self.processor._extract_docx_content("fake.docx")

        mock_docx.Document.assert_called_once_with("fake.docx")

    @pytest.mark.unit
    @patch('src.multimodal_processor.PyPDF2')
    def test_extract_pdf_content(self, mock_pypdf2):
        """测试PDF文档内容提取（模拟）"""
        # 模拟PyPDF2库
        mock_reader = Mock()
        mock_page = Mock()
        mock_page.extract_text.return_value = "PDF页面内容"
        mock_reader.pages = [mock_page]
        mock_pypdf2.PdfReader.return_value = mock_reader

        self.processor._extract_pdf_content("fake.pdf")

        mock_pypdf2.PdfReader.assert_called_once_with("fake.pdf")

    @pytest.mark.unit
    @patch('cv2.VideoCapture')
    def test_process_video_mock(self, mock_cv2):
        """测试视频处理（模拟）"""
        # 模拟OpenCV
        mock_cap = Mock()
        mock_cap.isOpened.return_value = True
        mock_cap.get.side_effect = [100.0, 30.0, 1920, 1080]  # total_frames, fps, width, height
        mock_cap.read.return_value = (True, Mock())  # ret, frame
        mock_cap.set.return_value = True
        mock_cv2.VideoCapture.return_value = mock_cap

        result = self.processor._process_video("fake_video.mp4")

        assert result['content_type'] == 'video'
        assert result['total_frames'] == 100.0
        assert result['fps'] == 30.0
        assert result['resolution'] == (1920, 1080)

    @pytest.mark.unit
    def test_list_directory(self):
        """测试列出目录内容"""
        self.create_test_files()

        items = self.processor.list_directory(self.temp_dir)

        assert isinstance(items, list)
        assert len(items) >= 1  # 至少有创建的文件

        # 检查是否有test.txt
        txt_files = [item for item in items if item['name'] == 'test.txt']
        assert len(txt_files) == 1

        txt_file = txt_files[0]
        assert txt_file['is_file'] is True
        assert txt_file['size'] > 0

    @pytest.mark.unit
    def test_list_directory_with_pattern(self):
        """测试带模式过滤的目录列出"""
        self.create_test_files()

        # 创建另一个文件
        other_file = os.path.join(self.temp_dir, "other.py")
        with open(other_file, 'w') as f:
            f.write("print('hello')")

        txt_files = self.processor.list_directory(self.temp_dir, "*.txt")

        assert len(txt_files) == 1
        assert txt_files[0]['name'] == 'test.txt'

    @pytest.mark.unit
    def test_list_directory_not_exists(self):
        """测试列出不存在的目录"""
        nonexistent_dir = os.path.join(self.temp_dir, "not_exists")

        items = self.processor.list_directory(nonexistent_dir)

        assert items == []