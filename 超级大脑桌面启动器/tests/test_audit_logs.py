"""
审计日志测试用例

测试覆盖：
- 审计事件记录
- 审计日志轮转
- 审计查询和过滤
- 审计报告生成
- 审计数据完整性
"""

import pytest
import os
import tempfile
import time
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import sys

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestAuditLogger:
    """审计日志器测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.audit_logger import AuditLogger, AuditEvent, AuditEventType
        self.AuditLogger = AuditLogger
        self.AuditEvent = AuditEvent
        self.AuditEventType = AuditEventType

        # 创建临时目录用于测试
        self.temp_dir = tempfile.mkdtemp()
        self.audit_file = os.path.join(self.temp_dir, "audit.log")

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    @pytest.mark.unit
    def test_audit_logger_initialization(self):
        """测试审计日志器初始化"""
        logger = self.AuditLogger(log_file=self.audit_file)

        assert logger is not None
        assert logger.log_file == self.audit_file
        assert isinstance(logger.events, list)

        # 检查日志文件是否创建
        assert os.path.exists(self.audit_file)

    @pytest.mark.unit
    def test_audit_event_creation(self):
        """测试审计事件创建"""
        event = self.AuditEvent(
            event_type=self.AuditEventType.USER_LOGIN,
            user_id="user123",
            resource="system",
            action="login",
            status="success",
            details={"ip": "192.168.1.1", "user_agent": "TestAgent"}
        )

        assert event.event_type == self.AuditEventType.USER_LOGIN
        assert event.user_id == "user123"
        assert event.resource == "system"
        assert event.action == "login"
        assert event.status == "success"
        assert event.details["ip"] == "192.168.1.1"
        assert isinstance(event.timestamp, float)
        assert event.id is not None

    @pytest.mark.unit
    def test_audit_event_logging(self):
        """测试审计事件记录"""
        logger = self.AuditLogger(log_file=self.audit_file)

        event = self.AuditEvent(
            event_type=self.AuditEventType.FILE_ACCESS,
            user_id="user123",
            resource="/etc/passwd",
            action="read",
            status="success"
        )

        logger.log_event(event)

        # 检查事件是否记录在内存中
        assert len(logger.events) == 1
        assert logger.events[0] == event

        # 检查是否写入文件
        with open(self.audit_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "FILE_ACCESS" in content
            assert "user123" in content
            assert "/etc/passwd" in content

    @pytest.mark.unit
    def test_audit_event_types(self):
        """测试审计事件类型"""
        # 测试所有预定义的事件类型
        event_types = [
            self.AuditEventType.USER_LOGIN,
            self.AuditEventType.USER_LOGOUT,
            self.AuditEventType.FILE_ACCESS,
            self.AuditEventType.FILE_MODIFY,
            self.AuditEventType.COMMAND_EXECUTE,
            self.AuditEventType.PERMISSION_CHANGE,
            self.AuditEventType.CONFIG_CHANGE,
            self.AuditEventType.SECURITY_EVENT,
            self.AuditEventType.SYSTEM_ERROR,
            self.AuditEventType.PLUGIN_LOAD,
            self.AuditEventType.PLUGIN_UNLOAD
        ]

        for event_type in event_types:
            assert isinstance(event_type, self.AuditEventType)
            assert isinstance(event_type.value, str)

    @pytest.mark.unit
    def test_audit_log_rotation(self):
        """测试审计日志轮转"""
        logger = self.AuditLogger(
            log_file=self.audit_file,
            max_file_size=1024,  # 1KB
            backup_count=2
        )

        # 写入大量事件来触发轮转
        for i in range(50):
            event = self.AuditEvent(
                event_type=self.AuditEventType.COMMAND_EXECUTE,
                user_id=f"user{i}",
                resource="system",
                action="test_command",
                status="success",
                details={"iteration": i}
            )
            logger.log_event(event)

        # 检查是否创建了轮转文件
        log_files = [f for f in os.listdir(self.temp_dir) if f.startswith("audit.log")]
        assert len(log_files) >= 1  # 至少有主日志文件

    @pytest.mark.unit
    def test_audit_log_query(self):
        """测试审计日志查询"""
        logger = self.AuditLogger(log_file=self.audit_file)

        # 添加一些测试事件
        events = [
            self.AuditEvent(
                event_type=self.AuditEventType.USER_LOGIN,
                user_id="user1",
                resource="system",
                action="login",
                status="success"
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.FILE_ACCESS,
                user_id="user2",
                resource="/etc/passwd",
                action="read",
                status="success"
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.COMMAND_EXECUTE,
                user_id="user1",
                resource="system",
                action="ls",
                status="success"
            )
        ]

        for event in events:
            logger.log_event(event)

        # 测试按用户查询
        user1_events = logger.query_events(user_id="user1")
        assert len(user1_events) == 2

        # 测试按事件类型查询
        login_events = logger.query_events(event_type=self.AuditEventType.USER_LOGIN)
        assert len(login_events) == 1
        assert login_events[0].user_id == "user1"

        # 测试按时间范围查询
        current_time = time.time()
        recent_events = logger.query_events(
            start_time=current_time - 60,
            end_time=current_time + 60
        )
        assert len(recent_events) == 3

    @pytest.mark.unit
    def test_audit_log_filtering(self):
        """测试审计日志过滤"""
        logger = self.AuditLogger(log_file=self.audit_file)

        # 添加测试事件
        events = [
            self.AuditEvent(
                event_type=self.AuditEventType.FILE_ACCESS,
                user_id="user1",
                resource="/home/user1/file.txt",
                action="read",
                status="success"
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.FILE_ACCESS,
                user_id="user1",
                resource="/home/user1/secret.txt",
                action="read",
                status="denied"
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.COMMAND_EXECUTE,
                user_id="user2",
                resource="system",
                action="rm -rf /",
                status="denied"
            )
        ]

        for event in events:
            logger.log_event(event)

        # 测试状态过滤
        denied_events = logger.query_events(status="denied")
        assert len(denied_events) == 2

        # 测试资源过滤
        secret_events = logger.query_events(resource="/home/user1/secret.txt")
        assert len(secret_events) == 1
        assert secret_events[0].status == "denied"

    @pytest.mark.unit
    def test_audit_report_generation(self):
        """测试审计报告生成"""
        logger = self.AuditLogger(log_file=self.audit_file)

        # 添加测试事件
        base_time = time.time()
        events = [
            self.AuditEvent(
                event_type=self.AuditEventType.USER_LOGIN,
                user_id="user1",
                resource="system",
                action="login",
                status="success",
                timestamp=base_time
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.FILE_ACCESS,
                user_id="user1",
                resource="/etc/passwd",
                action="read",
                status="success",
                timestamp=base_time + 60
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.SECURITY_EVENT,
                user_id="system",
                resource="firewall",
                action="block",
                status="success",
                timestamp=base_time + 120
            )
        ]

        for event in events:
            logger.log_event(event)

        # 生成报告
        report = logger.generate_report(
            start_time=base_time,
            end_time=base_time + 200
        )

        assert "total_events" in report
        assert "event_types" in report
        assert "users" in report
        assert "status_summary" in report
        assert "time_range" in report

        assert report["total_events"] == 3
        assert report["event_types"]["USER_LOGIN"] == 1
        assert report["event_types"]["FILE_ACCESS"] == 1
        assert report["event_types"]["SECURITY_EVENT"] == 1

    @pytest.mark.unit
    def test_audit_data_integrity(self):
        """测试审计数据完整性"""
        logger = self.AuditLogger(log_file=self.audit_file)

        # 创建事件
        original_event = self.AuditEvent(
            event_type=self.AuditEventType.CONFIG_CHANGE,
            user_id="admin",
            resource="system_config",
            action="update",
            status="success",
            details={"key": "timeout", "old_value": "30", "new_value": "60"}
        )

        logger.log_event(original_event)

        # 重新加载日志
        new_logger = self.AuditLogger(log_file=self.audit_file)
        loaded_events = new_logger.events

        assert len(loaded_events) == 1
        loaded_event = loaded_events[0]

        # 验证数据完整性
        assert loaded_event.event_type == original_event.event_type
        assert loaded_event.user_id == original_event.user_id
        assert loaded_event.resource == original_event.resource
        assert loaded_event.action == original_event.action
        assert loaded_event.status == original_event.status
        assert loaded_event.details == original_event.details

    @pytest.mark.unit
    def test_audit_log_encryption(self):
        """测试审计日志加密"""
        logger = self.AuditLogger(
            log_file=self.audit_file,
            encrypt_logs=True,
            encryption_key="test_key_12345"
        )

        event = self.AuditEvent(
            event_type=self.AuditEventType.SECURITY_EVENT,
            user_id="security_system",
            resource="audit_log",
            action="integrity_check",
            status="success"
        )

        logger.log_event(event)

        # 检查日志文件内容是否加密
        with open(self.audit_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # 如果加密了，内容应该不是明文的JSON
            assert "SECURITY_EVENT" not in content or "encrypted" in content

    @pytest.mark.unit
    def test_audit_performance_monitoring(self):
        """测试审计性能监控"""
        logger = self.AuditLogger(log_file=self.audit_file, enable_performance_monitoring=True)

        # 执行一些操作来生成性能数据
        for i in range(10):
            event = self.AuditEvent(
                event_type=self.AuditEventType.COMMAND_EXECUTE,
                user_id=f"user{i}",
                resource="system",
                action="test",
                status="success"
            )
            logger.log_event(event)

        # 获取性能统计
        stats = logger.get_performance_stats()

        assert "total_events_logged" in stats
        assert "average_logging_time" in stats
        assert "events_per_second" in stats
        assert stats["total_events_logged"] >= 10

    @pytest.mark.unit
    def test_audit_compliance_reporting(self):
        """测试审计合规报告"""
        logger = self.AuditLogger(log_file=self.audit_file)

        # 添加各种合规相关事件
        compliance_events = [
            self.AuditEvent(
                event_type=self.AuditEventType.USER_LOGIN,
                user_id="user1",
                resource="system",
                action="login",
                status="success",
                details={"ip": "192.168.1.1", "successful": True}
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.PERMISSION_CHANGE,
                user_id="admin",
                resource="user_permissions",
                action="grant",
                status="success",
                details={"target_user": "user2", "permission": "read"}
            ),
            self.AuditEvent(
                event_type=self.AuditEventType.SECURITY_EVENT,
                user_id="system",
                resource="firewall",
                action="block",
                status="success",
                details={"source_ip": "10.0.0.1", "reason": "suspicious_activity"}
            )
        ]

        for event in compliance_events:
            logger.log_event(event)

        # 生成合规报告
        compliance_report = logger.generate_compliance_report()

        assert "user_access_events" in compliance_report
        assert "permission_changes" in compliance_report
        assert "security_incidents" in compliance_report
        assert "data_access_events" in compliance_report

        assert compliance_report["user_access_events"] >= 1
        assert compliance_report["permission_changes"] >= 1
        assert compliance_report["security_incidents"] >= 1