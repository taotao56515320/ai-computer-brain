"""
AI Computer Brain 审计日志系统

提供完整的审计日志功能：
- 关键操作记录
- 安全事件监控
- 合规报告生成
- 审计数据保护
- 性能监控
"""

import os
import json
import time
import hashlib
import threading
from enum import Enum
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from pathlib import Path
import logging.handlers

from .logging_config import main_logger


class AuditEventType(Enum):
    """审计事件类型"""
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_CREATE = "user_create"
    USER_DELETE = "user_delete"
    USER_UPDATE = "user_update"

    FILE_ACCESS = "file_access"
    FILE_MODIFY = "file_modify"
    FILE_DELETE = "file_delete"
    FILE_CREATE = "file_create"

    COMMAND_EXECUTE = "command_execute"
    PLUGIN_LOAD = "plugin_load"
    PLUGIN_UNLOAD = "plugin_unload"
    PLUGIN_EXECUTE = "plugin_execute"

    PERMISSION_CHANGE = "permission_change"
    CONFIG_CHANGE = "config_change"
    SYSTEM_UPDATE = "system_update"

    SECURITY_EVENT = "security_event"
    AUTHENTICATION_FAILURE = "auth_failure"
    AUTHORIZATION_FAILURE = "authz_failure"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"

    SYSTEM_ERROR = "system_error"
    SYSTEM_STARTUP = "system_startup"
    SYSTEM_SHUTDOWN = "system_shutdown"

    API_ACCESS = "api_access"
    NETWORK_ACTIVITY = "network_activity"


class AuditEvent:
    """审计事件"""

    def __init__(self,
                 event_type: AuditEventType,
                 user_id: str,
                 resource: str,
                 action: str,
                 status: str,
                 details: Optional[Dict[str, Any]] = None,
                 timestamp: Optional[float] = None,
                 session_id: Optional[str] = None,
                 ip_address: Optional[str] = None,
                 user_agent: Optional[str] = None):
        """
        初始化审计事件

        Args:
            event_type: 事件类型
            user_id: 用户ID
            resource: 操作资源
            action: 操作动作
            status: 操作状态
            details: 详细数据
            timestamp: 时间戳
            session_id: 会话ID
            ip_address: IP地址
            user_agent: 用户代理
        """
        self.id = hashlib.md5(f"{time.time()}_{user_id}_{resource}_{action}".encode()).hexdigest()[:16]
        self.event_type = event_type
        self.user_id = user_id
        self.resource = resource
        self.action = action
        self.status = status
        self.details = details or {}
        self.timestamp = timestamp or time.time()
        self.session_id = session_id
        self.ip_address = ip_address
        self.user_agent = user_agent

        # 计算事件哈希（用于完整性验证）
        self.hash = self._calculate_hash()

    def _calculate_hash(self) -> str:
        """计算事件哈希"""
        data = {
            "id": self.id,
            "event_type": self.event_type.value,
            "user_id": self.user_id,
            "resource": self.resource,
            "action": self.action,
            "status": self.status,
            "details": json.dumps(self.details, sort_keys=True),
            "timestamp": str(self.timestamp)
        }
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "event_type": self.event_type.value,
            "user_id": self.user_id,
            "resource": self.resource,
            "action": self.action,
            "status": self.status,
            "details": self.details,
            "timestamp": self.timestamp,
            "session_id": self.session_id,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "hash": self.hash
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditEvent':
        """从字典创建事件"""
        event = cls(
            event_type=AuditEventType(data["event_type"]),
            user_id=data["user_id"],
            resource=data["resource"],
            action=data["action"],
            status=data["status"],
            details=data.get("details", {}),
            timestamp=data.get("timestamp"),
            session_id=data.get("session_id"),
            ip_address=data.get("ip_address"),
            user_agent=data.get("user_agent")
        )
        event.id = data["id"]
        event.hash = data.get("hash", event._calculate_hash())
        return event

    def verify_integrity(self) -> bool:
        """验证数据完整性"""
        return self.hash == self._calculate_hash()


class AuditLogger:
    """审计日志器"""

    def __init__(self,
                 log_file: str = None,
                 max_file_size: int = 100*1024*1024,  # 100MB
                 backup_count: int = 10,
                 encrypt_logs: bool = False,
                 encryption_key: Optional[str] = None,
                 enable_performance_monitoring: bool = True):
        """
        初始化审计日志器

        Args:
            log_file: 日志文件路径
            max_file_size: 最大文件大小
            backup_count: 备份文件数量
            encrypt_logs: 是否加密日志
            encryption_key: 加密密钥
            enable_performance_monitoring: 是否启用性能监控
        """
        if log_file is None:
            log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
            os.makedirs(log_dir, exist_ok=True)
            log_file = os.path.join(log_dir, "audit.log")

        self.log_file = log_file
        self.max_file_size = max_file_size
        self.backup_count = backup_count
        self.encrypt_logs = encrypt_logs
        self.encryption_key = encryption_key
        self.enable_performance_monitoring = enable_performance_monitoring

        # 内存缓存的事件
        self.events: List[AuditEvent] = []
        self.max_cache_size = 1000

        # 性能监控
        self.performance_stats = {
            "total_events_logged": 0,
            "logging_times": [],
            "start_time": time.time()
        }

        # 线程锁
        self.lock = threading.RLock()

        # 初始化日志文件
        self._ensure_log_file()

        # 记录系统启动事件
        self.log_event(AuditEvent(
            event_type=AuditEventType.SYSTEM_STARTUP,
            user_id="system",
            resource="audit_logger",
            action="initialize",
            status="success",
            details={"log_file": log_file, "encrypted": encrypt_logs}
        ))

        main_logger.info(f"审计日志器初始化完成: {log_file}")

    def _ensure_log_file(self):
        """确保日志文件存在"""
        log_dir = os.path.dirname(self.log_file)
        os.makedirs(log_dir, exist_ok=True)

        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("")  # 创建空文件

    def _encrypt_data(self, data: str) -> str:
        """加密数据"""
        if not self.encrypt_logs or not self.encryption_key:
            return data

        # 简单的XOR加密（生产环境建议使用更强的加密算法）
        key = self.encryption_key.encode()
        encrypted = bytearray()
        for i, byte in enumerate(data.encode()):
            encrypted.append(byte ^ key[i % len(key)])

        return f"ENCRYPTED:{encrypted.hex()}"

    def _decrypt_data(self, encrypted_data: str) -> str:
        """解密数据"""
        if not encrypted_data.startswith("ENCRYPTED:"):
            return encrypted_data

        if not self.encryption_key:
            raise ValueError("需要解密密钥")

        hex_data = encrypted_data[10:]  # 移除"ENCRYPTED:"前缀
        encrypted = bytearray.fromhex(hex_data)

        key = self.encryption_key.encode()
        decrypted = bytearray()
        for i, byte in enumerate(encrypted):
            decrypted.append(byte ^ key[i % len(key)])

        return decrypted.decode()

    def log_event(self, event: AuditEvent):
        """
        记录审计事件

        Args:
            event: 审计事件
        """
        with self.lock:
            start_time = time.time()

            # 添加到内存缓存
            self.events.append(event)
            if len(self.events) > self.max_cache_size:
                self.events.pop(0)  # 移除最旧的事件

            # 写入文件
            try:
                event_dict = event.to_dict()
                json_str = json.dumps(event_dict, ensure_ascii=False)

                if self.encrypt_logs:
                    json_str = self._encrypt_data(json_str)

                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(json_str + '\n')

                main_logger.debug(f"审计事件已记录: {event.event_type.value} - {event.user_id}")

            except Exception as e:
                main_logger.error(f"审计事件记录失败: {e}")

            # 性能监控
            if self.enable_performance_monitoring:
                end_time = time.time()
                self.performance_stats["total_events_logged"] += 1
                self.performance_stats["logging_times"].append(end_time - start_time)

                # 限制性能数据大小
                if len(self.performance_stats["logging_times"]) > 1000:
                    self.performance_stats["logging_times"] = self.performance_stats["logging_times"][-500:]

    def query_events(self,
                    event_type: Optional[AuditEventType] = None,
                    user_id: Optional[str] = None,
                    resource: Optional[str] = None,
                    action: Optional[str] = None,
                    status: Optional[str] = None,
                    start_time: Optional[float] = None,
                    end_time: Optional[float] = None,
                    limit: int = 100) -> List[AuditEvent]:
        """
        查询审计事件

        Args:
            event_type: 事件类型过滤
            user_id: 用户ID过滤
            resource: 资源过滤
            action: 动作过滤
            status: 状态过滤
            start_time: 开始时间
            end_time: 结束时间
            limit: 返回数量限制

        Returns:
            匹配的事件列表
        """
        with self.lock:
            # 从内存缓存查询（最近的事件）
            candidates = self.events

            # 从文件查询历史事件
            if not candidates or (start_time and start_time < self.events[0].timestamp):
                file_events = self._load_events_from_file(start_time, end_time)
                candidates.extend(file_events)

            # 应用过滤器
            filtered_events = []
            for event in candidates:
                if event_type and event.event_type != event_type:
                    continue
                if user_id and event.user_id != user_id:
                    continue
                if resource and resource not in event.resource:
                    continue
                if action and event.action != action:
                    continue
                if status and event.status != status:
                    continue
                if start_time and event.timestamp < start_time:
                    continue
                if end_time and event.timestamp > end_time:
                    continue

                filtered_events.append(event)

                if len(filtered_events) >= limit:
                    break

            return filtered_events

    def _load_events_from_file(self,
                              start_time: Optional[float] = None,
                              end_time: Optional[float] = None) -> List[AuditEvent]:
        """从文件加载事件"""
        events = []

        try:
            if not os.path.exists(self.log_file):
                return events

            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        if self.encrypt_logs:
                            line = self._decrypt_data(line)

                        event_dict = json.loads(line)
                        event = AuditEvent.from_dict(event_dict)

                        # 时间过滤
                        if start_time and event.timestamp < start_time:
                            continue
                        if end_time and event.timestamp > end_time:
                            continue

                        events.append(event)

                    except Exception as e:
                        main_logger.warning(f"解析审计日志行失败: {e}")
                        continue

        except Exception as e:
            main_logger.error(f"加载审计日志文件失败: {e}")

        return events

    def generate_report(self,
                       start_time: Optional[float] = None,
                       end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        生成审计报告

        Args:
            start_time: 开始时间
            end_time: 结束时间

        Returns:
            审计报告字典
        """
        events = self.query_events(start_time=start_time, end_time=end_time, limit=10000)

        report = {
            "time_range": {
                "start": start_time or events[0].timestamp if events else None,
                "end": end_time or events[-1].timestamp if events else None
            },
            "total_events": len(events),
            "event_types": {},
            "users": {},
            "status_summary": {},
            "resources": {},
            "hourly_distribution": {},
            "top_actions": []
        }

        for event in events:
            # 事件类型统计
            et = event.event_type.value
            report["event_types"][et] = report["event_types"].get(et, 0) + 1

            # 用户统计
            report["users"][event.user_id] = report["users"].get(event.user_id, 0) + 1

            # 状态统计
            report["status_summary"][event.status] = report["status_summary"].get(event.status, 0) + 1

            # 资源统计
            report["resources"][event.resource] = report["resources"].get(event.resource, 0) + 1

            # 小时分布
            hour = datetime.fromtimestamp(event.timestamp).hour
            report["hourly_distribution"][hour] = report["hourly_distribution"].get(hour, 0) + 1

        # 计算最常见的动作
        actions = {}
        for event in events:
            key = f"{event.resource}:{event.action}"
            actions[key] = actions.get(key, 0) + 1

        report["top_actions"] = sorted(actions.items(), key=lambda x: x[1], reverse=True)[:10]

        return report

    def generate_compliance_report(self) -> Dict[str, Any]:
        """
        生成合规报告

        Returns:
            合规报告字典
        """
        # 获取最近30天的事件
        end_time = time.time()
        start_time = end_time - (30 * 24 * 60 * 60)

        events = self.query_events(start_time=start_time, end_time=end_time, limit=50000)

        report = {
            "report_period": {
                "start": start_time,
                "end": end_time,
                "days": 30
            },
            "user_access_events": 0,
            "permission_changes": 0,
            "security_incidents": 0,
            "data_access_events": 0,
            "failed_authentications": 0,
            "suspicious_activities": 0,
            "compliance_score": 0,
            "recommendations": []
        }

        for event in events:
            if event.event_type in [AuditEventType.USER_LOGIN, AuditEventType.USER_LOGOUT]:
                report["user_access_events"] += 1

            elif event.event_type == AuditEventType.PERMISSION_CHANGE:
                report["permission_changes"] += 1

            elif event.event_type == AuditEventType.SECURITY_EVENT:
                report["security_incidents"] += 1

            elif event.event_type == AuditEventType.FILE_ACCESS:
                report["data_access_events"] += 1

            elif event.event_type in [AuditEventType.AUTHENTICATION_FAILURE, AuditEventType.AUTHORIZATION_FAILURE]:
                report["failed_authentications"] += 1

            elif event.event_type == AuditEventType.SUSPICIOUS_ACTIVITY:
                report["suspicious_activities"] += 1

        # 计算合规分数（简单算法）
        total_events = sum(report[k] for k in report.keys() if isinstance(report[k], int) and k.endswith('_events') or k.endswith('_incidents'))
        failed_events = report["failed_authentications"] + report["suspicious_activities"]

        if total_events > 0:
            report["compliance_score"] = max(0, 100 - (failed_events / total_events) * 100)

        # 生成建议
        if report["failed_authentications"] > 10:
            report["recommendations"].append("频繁的认证失败，建议检查用户凭据和访问控制")

        if report["suspicious_activities"] > 5:
            report["recommendations"].append("检测到可疑活动，建议加强安全监控")

        if report["security_incidents"] > 0:
            report["recommendations"].append("存在安全事件，建议审查安全策略")

        return report

    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        if not self.enable_performance_monitoring:
            return {"monitoring_disabled": True}

        times = self.performance_stats["logging_times"]
        stats = {
            "total_events_logged": self.performance_stats["total_events_logged"],
            "uptime_seconds": time.time() - self.performance_stats["start_time"]
        }

        if times:
            stats.update({
                "average_logging_time": sum(times) / len(times),
                "max_logging_time": max(times),
                "min_logging_time": min(times),
                "events_per_second": len(times) / (time.time() - self.performance_stats["start_time"])
            })

        return stats

    def verify_log_integrity(self) -> Dict[str, Any]:
        """验证日志完整性"""
        result = {
            "total_events": 0,
            "valid_events": 0,
            "corrupted_events": 0,
            "integrity_score": 100.0
        }

        try:
            if not os.path.exists(self.log_file):
                return result

            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue

                    result["total_events"] += 1

                    try:
                        if self.encrypt_logs:
                            line = self._decrypt_data(line)

                        event_dict = json.loads(line)
                        event = AuditEvent.from_dict(event_dict)

                        if event.verify_integrity():
                            result["valid_events"] += 1
                        else:
                            result["corrupted_events"] += 1
                            main_logger.warning(f"日志完整性验证失败: 行 {line_num}")

                    except Exception as e:
                        result["corrupted_events"] += 1
                        main_logger.warning(f"日志解析失败: 行 {line_num} - {e}")

            # 计算完整性分数
            if result["total_events"] > 0:
                result["integrity_score"] = (result["valid_events"] / result["total_events"]) * 100

        except Exception as e:
            main_logger.error(f"日志完整性验证异常: {e}")
            result["integrity_score"] = 0.0

        return result


# 全局审计日志器实例
audit_logger = AuditLogger()