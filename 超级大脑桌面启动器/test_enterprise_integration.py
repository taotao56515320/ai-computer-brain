#!/usr/bin/env python3
"""
企业平台集成测试脚本

测试钉钉和飞书集成功能
"""

import os
import sys
import json
import time
from unittest.mock import Mock, patch

# 添加src路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_enterprise_integration():
    """测试企业平台集成"""
    print("🧪 测试企业平台集成功能")

    try:
        from src.enterprise_integration import (
            EnterpriseIntegrationService,
            DingTalkBot,
            FeishuBot,
            create_dingtalk_integration,
            create_feishu_integration
        )

        # 创建集成服务
        service = EnterpriseIntegrationService()
        print("✅ 企业集成服务创建成功")

        # 测试钉钉集成
        dingtalk_config = {
            "app_key": "test_app_key",
            "app_secret": "test_app_secret",
            "agent_id": "test_agent_id",
            "webhook_url": "https://test.dingtalk.com/webhook"
        }

        dingtalk_bot = DingTalkBot(dingtalk_config)
        service.register_platform(dingtalk_bot)
        print("✅ 钉钉机器人创建并注册成功")

        # 测试飞书集成
        feishu_config = {
            "app_id": "test_app_id",
            "app_secret": "test_app_secret",
            "verification_token": "test_token",
            "encrypt_key": "test_key"
        }

        feishu_bot = FeishuBot(feishu_config)
        service.register_platform(feishu_bot)
        print("✅ 飞书机器人创建并注册成功")

        # 测试平台状态
        status = service.get_platform_status()
        assert len(status) == 2
        assert "dingtalk" in status
        assert "feishu" in status
        print("✅ 平台状态获取成功")

        # 测试消息处理器
        def test_handler(message_data):
            if "test" in message_data.get("message", ""):
                return "测试响应"

        service.add_message_handler(test_handler)
        print("✅ 消息处理器添加成功")

        # 测试消息处理
        test_message = {
            "platform": "test",
            "user_id": "test_user",
            "message": "test message"
        }

        response = service.process_platform_message("dingtalk", test_message)
        assert response == "测试响应"
        print("✅ 消息处理测试成功")

        # 测试权限管理
        service.set_user_permission("dingtalk", "test_user", enabled=True)
        print("✅ 用户权限设置成功")

        print("\n🎉 企业平台集成测试全部通过！")
        return True

    except Exception as e:
        print(f"❌ 企业平台集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_webhook_interfaces():
    """测试Webhook接口"""
    print("\n🧪 测试Webhook接口功能")

    try:
        from src.mobile_api import app

        with app.test_client() as client:
            # 测试获取平台接口
            response = client.get('/enterprise/platforms')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data["code"] == 200
            print("✅ 获取平台接口测试成功")

            # 测试发送消息接口（缺少参数）
            response = client.post('/enterprise/send',
                                 json={},
                                 content_type='application/json')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data["code"] == 400  # 缺少必需参数
            print("✅ 发送消息接口参数验证测试成功")

        print("\n🎉 Webhook接口测试全部通过！")
        return True

    except Exception as e:
        print(f"❌ Webhook接口测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 AI Computer Brain - 企业平台集成测试")
    print("="*60)

    tests = [
        ("企业平台集成", test_enterprise_integration),
        ("Webhook接口", test_webhook_interfaces),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            print(f"\n执行测试: {test_name}")
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"💥 {test_name} 测试异常: {e}")

    print("\n" + "="*60)
    print("📊 测试结果统计")
    print(f"总测试数: {total}")
    print(f"通过测试: {passed}")
    print(f"失败测试: {total - passed}")

    if passed == total:
        print("\n🎉 所有测试均通过！企业平台集成功能正常！")
        print("🚀 现在可以通过钉钉和飞书控制AI Computer Brain了！")
        return True
    else:
        print(f"\n⚠️ {total - passed} 个测试失败，请检查相关功能")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)