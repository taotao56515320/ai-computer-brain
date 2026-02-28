"""
AI Computer Brain 企业平台集成模块

支持钉钉和飞书等企业协作平台的集成：
- 机器人消息接收和发送
- 用户身份验证和权限管理
- 企业组织架构同步
- 消息格式转换和处理
"""

import json
import time
import hmac
import hashlib
import base64
from typing import Dict, Any, Optional, List, Callable
import requests
from urllib.parse import quote

from .logging_config import main_logger
from .audit_logger import audit_logger, AuditEvent, AuditEventType


class EnterprisePlatform:
    """企业平台抽象基类"""

    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.message_handlers: List[Callable] = []

    def send_message(self, user_id: str, message: str, **kwargs) -> bool:
        """发送消息"""
        raise NotImplementedError

    def add_message_handler(self, handler: Callable) -> None:
        """添加消息处理器"""
        self.message_handlers.append(handler)

    def process_message(self, message_data: Dict[str, Any]) -> Optional[str]:
        """处理接收到的消息"""
        for handler in self.message_handlers:
            try:
                response = handler(message_data)
                if response:
                    return response
            except Exception as e:
                main_logger.error(f"消息处理器异常: {e}")
        return None

    def verify_signature(self, signature: str, timestamp: str, body: str) -> bool:
        """验证消息签名"""
        raise NotImplementedError


class DingTalkBot(EnterprisePlatform):
    """钉钉机器人集成"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("dingtalk", config)
        self.app_key = config.get("app_key", "")
        self.app_secret = config.get("app_secret", "")
        self.webhook_url = config.get("webhook_url", "")

    def verify_signature(self, signature: str, timestamp: str, body: str) -> bool:
        """验证钉钉消息签名"""
        try:
            app_secret = self.app_secret.encode('utf-8')
            string_to_sign = f'{timestamp}\n{body}'
            string_to_sign_enc = string_to_sign.encode('utf-8')

            hmac_code = hmac.new(app_secret, string_to_sign_enc, digestmod=hashlib.sha256).digest()
            sign = base64.b64encode(hmac_code).decode('utf-8')

            return signature == sign
        except Exception as e:
            main_logger.error(f"钉钉签名验证异常: {e}")
            return False

    def send_message(self, user_id: str, message: str, **kwargs) -> bool:
        """发送钉钉消息"""
        try:
            headers = {'Content-Type': 'application/json'}

            # 如果有用户ID，发送私聊消息
            if user_id:
                # 使用工作通知发送给指定用户
                data = {
                    "agent_id": self.config.get("agent_id", ""),
                    "userid_list": user_id,
                    "msg": {
                        "msgtype": "text",
                        "text": {"content": message}
                    }
                }

                # 使用工作通知API
                url = f"https://oapi.dingtalk.com/topapi/message/corpconversation/asyncsend_v2"
                access_token = self._get_access_token()
                params = {"access_token": access_token}

                response = requests.post(url, params=params, json=data, headers=headers, timeout=30)
                result = response.json()

                if result.get("errcode") == 0:
                    main_logger.info(f"钉钉消息发送成功: {user_id}")
                    return True
                else:
                    main_logger.error(f"钉钉消息发送失败: {result}")
                    return False

            else:
                # 发送到群聊机器人
                data = {
                    "msgtype": "text",
                    "text": {"content": message}
                }

                response = requests.post(self.webhook_url, json=data, headers=headers, timeout=30)
                result = response.json()

                if result.get("errcode") == 0:
                    main_logger.info("钉钉群聊消息发送成功")
                    return True
                else:
                    main_logger.error(f"钉钉群聊消息发送失败: {result}")
                    return False

        except Exception as e:
            main_logger.error(f"钉钉消息发送异常: {e}")
            return False

    def _get_access_token(self) -> str:
        """获取钉钉Access Token"""
        try:
            url = "https://oapi.dingtalk.com/gettoken"
            params = {
                "appkey": self.app_key,
                "appsecret": self.app_secret
            }

            response = requests.get(url, params=params, timeout=30)
            result = response.json()

            if result.get("errcode") == 0:
                return result.get("access_token", "")
            else:
                main_logger.error(f"获取钉钉Access Token失败: {result}")
                return ""

        except Exception as e:
            main_logger.error(f"获取钉钉Access Token异常: {e}")
            return ""

    def process_incoming_message(self, request_data: Dict[str, Any]) -> Optional[str]:
        """处理钉钉接收到的消息"""
        try:
            # 钉钉消息格式
            msg_type = request_data.get("msgtype", "")
            sender_id = request_data.get("senderId", "")
            content = ""

            if msg_type == "text":
                content = request_data.get("text", {}).get("content", "")
            elif msg_type == "richText":
                # 处理富文本消息
                content = self._extract_rich_text(request_data.get("richText", {}))

            if content and sender_id:
                # 记录审计事件
                audit_logger.log_event(AuditEvent(
                    event_type=AuditEventType.USER_LOGIN,  # 这里应该用更合适的事件类型
                    user_id=sender_id,
                    resource="dingtalk",
                    action="send_message",
                    status="success",
                    details={"message": content[:100]}
                ))

                # 处理消息
                message_data = {
                    "platform": "dingtalk",
                    "user_id": sender_id,
                    "message": content,
                    "timestamp": request_data.get("createTime", int(time.time() * 1000)),
                    "raw_data": request_data
                }

                return self.process_message(message_data)

        except Exception as e:
            main_logger.error(f"钉钉消息处理异常: {e}")

        return None

    def _extract_rich_text(self, rich_text: Dict[str, Any]) -> str:
        """提取富文本内容"""
        content = ""
        for item in rich_text.get("content", []):
            if item.get("type") == "text":
                content += item.get("text", {}).get("content", "")
            elif item.get("type") == "mention":
                content += f"@{item.get('userId', '')}"
        return content


class FeishuBot(EnterprisePlatform):
    """飞书机器人集成"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("feishu", config)
        self.app_id = config.get("app_id", "")
        self.app_secret = config.get("app_secret", "")
        self.verification_token = config.get("verification_token", "")
        self.encrypt_key = config.get("encrypt_key", "")

    def verify_signature(self, signature: str, timestamp: str, body: str) -> bool:
        """验证飞书消息签名"""
        try:
            # 飞书使用不同的签名验证方式
            string_to_sign = f"{timestamp}\n{self.verification_token}\n{body}"
            hmac_code = hmac.new(
                self.verification_token.encode('utf-8'),
                string_to_sign.encode('utf-8'),
                digestmod=hashlib.sha256
            ).digest()

            expected_signature = base64.b64encode(hmac_code).decode('utf-8')
            return signature == expected_signature

        except Exception as e:
            main_logger.error(f"飞书签名验证异常: {e}")
            return False

    def send_message(self, user_id: str, message: str, **kwargs) -> bool:
        """发送飞书消息"""
        try:
            # 获取访问令牌
            access_token = self._get_tenant_access_token()
            if not access_token:
                return False

            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }

            # 发送消息
            if user_id.startswith("ou_") or user_id.startswith("open_id"):
                # 发送给指定用户
                data = {
                    "receive_id": user_id,
                    "msg_type": "text",
                    "content": json.dumps({"text": message})
                }

                url = "https://open.feishu.cn/open-apis/im/v1/messages"
                params = {"receive_id_type": "open_id" if user_id.startswith("ou_") else "user_id"}

            else:
                # 发送到群聊
                chat_id = kwargs.get("chat_id", self.config.get("default_chat_id", ""))
                if not chat_id:
                    main_logger.error("飞书发送消息需要指定chat_id")
                    return False

                data = {
                    "receive_id": chat_id,
                    "msg_type": "text",
                    "content": json.dumps({"text": message})
                }

                url = "https://open.feishu.cn/open-apis/im/v1/messages"
                params = {"receive_id_type": "chat_id"}

            response = requests.post(url, params=params, json=data, headers=headers, timeout=30)
            result = response.json()

            if result.get("code") == 0:
                main_logger.info(f"飞书消息发送成功: {user_id}")
                return True
            else:
                main_logger.error(f"飞书消息发送失败: {result}")
                return False

        except Exception as e:
            main_logger.error(f"飞书消息发送异常: {e}")
            return False

    def _get_tenant_access_token(self) -> str:
        """获取飞书Tenant Access Token"""
        try:
            url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
            data = {
                "app_id": self.app_id,
                "app_secret": self.app_secret
            }

            response = requests.post(url, json=data, timeout=30)
            result = response.json()

            if result.get("code") == 0:
                return result.get("tenant_access_token", "")
            else:
                main_logger.error(f"获取飞书Tenant Access Token失败: {result}")
                return ""

        except Exception as e:
            main_logger.error(f"获取飞书Tenant Access Token异常: {e}")
            return ""

    def process_incoming_message(self, request_data: Dict[str, Any]) -> Optional[str]:
        """处理飞书接收到的消息"""
        try:
            # 检查是否是url_verification
            if request_data.get("type") == "url_verification":
                return json.dumps({
                    "challenge": request_data.get("challenge")
                })

            # 处理普通消息
            event = request_data.get("event", {})
            msg_type = event.get("message", {}).get("message_type", "")
            sender_id = event.get("sender", {}).get("sender_id", {}).get("user_id", "")
            content = ""

            if msg_type == "text":
                content = json.loads(event.get("message", {}).get("content", "{}")).get("text", "")

            if content and sender_id:
                # 记录审计事件
                audit_logger.log_event(AuditEvent(
                    event_type=AuditEventType.USER_LOGIN,  # 这里应该用更合适的事件类型
                    user_id=sender_id,
                    resource="feishu",
                    action="send_message",
                    status="success",
                    details={"message": content[:100]}
                ))

                # 处理消息
                message_data = {
                    "platform": "feishu",
                    "user_id": sender_id,
                    "message": content,
                    "timestamp": event.get("message", {}).get("create_time", ""),
                    "chat_id": event.get("message", {}).get("chat_id", ""),
                    "raw_data": request_data
                }

                return self.process_message(message_data)

        except Exception as e:
            main_logger.error(f"飞书消息处理异常: {e}")

        return None


class EnterpriseIntegrationService:
    """企业集成服务"""

    def __init__(self):
        self.platforms: Dict[str, EnterprisePlatform] = {}
        self.message_handlers: List[Callable] = []
        self.user_permissions: Dict[str, Dict[str, Any]] = {}

    def register_platform(self, platform: EnterprisePlatform) -> None:
        """注册企业平台"""
        self.platforms[platform.name] = platform
        main_logger.info(f"企业平台已注册: {platform.name}")

    def add_message_handler(self, handler: Callable) -> None:
        """添加全局消息处理器"""
        self.message_handlers.append(handler)

    def process_platform_message(self, platform_name: str, request_data: Dict[str, Any]) -> Optional[str]:
        """处理平台消息"""
        try:
            platform = self.platforms.get(platform_name)
            if not platform:
                main_logger.error(f"未注册的平台: {platform_name}")
                return None

            # 调用平台特定的消息处理
            response = None
            if hasattr(platform, 'process_incoming_message'):
                response = platform.process_incoming_message(request_data)

            # 如果平台没有处理，调用全局处理器
            if not response:
                for handler in self.message_handlers:
                    try:
                        response = handler({
                            "platform": platform_name,
                            "data": request_data
                        })
                        if response:
                            break
                    except Exception as e:
                        main_logger.error(f"全局消息处理器异常: {e}")

            return response

        except Exception as e:
            main_logger.error(f"平台消息处理异常: {e}")
            return None

    def send_message(self, platform_name: str, user_id: str, message: str, **kwargs) -> bool:
        """发送消息到指定平台"""
        try:
            platform = self.platforms.get(platform_name)
            if not platform:
                main_logger.error(f"未注册的平台: {platform_name}")
                return False

            # 检查用户权限
            if not self._check_user_permission(platform_name, user_id):
                main_logger.warning(f"用户权限不足: {platform_name}:{user_id}")
                return False

            return platform.send_message(user_id, message, **kwargs)

        except Exception as e:
            main_logger.error(f"发送消息异常: {e}")
            return False

    def _check_user_permission(self, platform_name: str, user_id: str) -> bool:
        """检查用户权限"""
        # 简单的权限检查逻辑
        platform_perms = self.user_permissions.get(platform_name, {})
        user_perm = platform_perms.get(user_id, {})

        # 如果没有特殊权限设置，默认允许
        return user_perm.get("enabled", True)

    def set_user_permission(self, platform_name: str, user_id: str,
                          enabled: bool = True, permissions: Optional[List[str]] = None) -> None:
        """设置用户权限"""
        if platform_name not in self.user_permissions:
            self.user_permissions[platform_name] = {}

        self.user_permissions[platform_name][user_id] = {
            "enabled": enabled,
            "permissions": permissions or [],
            "updated_at": int(time.time())
        }

        main_logger.info(f"用户权限已设置: {platform_name}:{user_id} -> {enabled}")

    def get_supported_platforms(self) -> List[str]:
        """获取支持的平台列表"""
        return list(self.platforms.keys())

    def get_platform_status(self) -> Dict[str, Any]:
        """获取平台状态"""
        status = {}
        for name, platform in self.platforms.items():
            status[name] = {
                "configured": bool(platform.config.get("app_key") or platform.config.get("app_id")),
                "message_handlers": len(platform.message_handlers),
                "permissions": len(self.user_permissions.get(name, {}))
            }
        return status


# 全局企业集成服务实例
enterprise_service = EnterpriseIntegrationService()


def create_dingtalk_integration(config: Dict[str, Any]) -> DingTalkBot:
    """创建钉钉集成"""
    dingtalk = DingTalkBot(config)
    enterprise_service.register_platform(dingtalk)
    return dingtalk


def create_feishu_integration(config: Dict[str, Any]) -> FeishuBot:
    """创建飞书集成"""
    feishu = FeishuBot(config)
    enterprise_service.register_platform(feishu)
    return feishu