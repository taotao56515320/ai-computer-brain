# 🔔 钉钉机器人集成快速配置指南

## 📋 配置清单

### ✅ 已完成
- [x] 获取钉钉机器人Webhook URL
- [x] 机器人URL: `https://oapi.dingtalk.com/robot/send?access_token=d9fcd3a7132e3113da49d9c9a763761023253726a851bcd4c6c3739250c8f86c`

### 🔧 需要配置
- [ ] 创建 `.env` 文件
- [ ] 添加钉钉配置
- [ ] 重启AI Computer Brain服务
- [ ] 测试钉钉集成

---

## ⚡ 快速配置步骤

### 步骤1: 创建环境配置文件

```bash
# 在项目根目录创建 .env 文件
cp .env.example .env
```

### 步骤2: 配置钉钉参数

在 `.env` 文件中添加以下配置：

```bash
# ==================================================
# 钉钉机器人配置
# ==================================================

# 机器人Webhook URL（必需）
DINGTALK_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=d9fcd3a7132e3113da49d9c9a763761023253726a851bcd4c6c3739250c8f86c

# 可选配置（如果需要私聊功能）
# DINGTALK_APP_KEY=your_app_key
# DINGTALK_APP_SECRET=your_app_secret
# DINGTALK_AGENT_ID=your_agent_id
```

### 步骤3: 重启服务

#### Docker方式
```bash
docker-compose down
docker-compose up -d
```

#### 直接运行方式
```bash
# 停止现有服务 (如果在运行)
pkill -f "python -m src.main"

# 重新启动
python -m src.main
```

### 步骤4: 验证配置

```bash
# 检查服务状态
curl http://localhost:5000/system_status

# 检查钉钉集成状态
curl http://localhost:5000/enterprise/platforms
```

---

## 💬 使用方法

### 在钉钉中使用

#### 群聊使用
1. 在钉钉群聊中添加机器人
2. 发送指令：`@AI助手 获取系统信息`
3. 机器人会回复系统状态信息

#### 支持的指令示例

##### 系统信息查询
```
@AI助手 获取系统信息
@AI助手 获取内存信息
@AI助手 获取磁盘信息
@AI助手 获取运行进程
```

##### 文件操作
```
@AI助手 复制文件 test.txt 到 backup.txt
@AI助手 查看文件 readme.md
@AI助手 列出目录 ./
```

##### 工作流管理
```
@AI助手 创建工作流 'backup' '文件备份工作流'
@AI助手 执行工作流 backup
@AI助手 列出工作流
```

##### 应用程序管理
```
@AI助手 启动 notepad
@AI助手 获取已安装应用
```

##### 系统控制
```
@AI助手 锁屏
@AI助手 关机
```

---

## 🔧 高级配置（可选）

### 添加私聊功能

如果你想给特定用户发送私聊消息，需要配置企业应用：

1. **创建企业应用**：
   - 访问[钉钉开放平台](https://open.dingtalk.com/)
   - 创建"企业内部应用"
   - 添加机器人和消息权限

2. **获取应用参数**：
   - AppKey
   - AppSecret
   - Agent ID

3. **更新配置**：
```bash
DINGTALK_APP_KEY=your_app_key
DINGTALK_APP_SECRET=your_app_secret
DINGTALK_AGENT_ID=your_agent_id
```

### 设置用户权限

```python
from src.enterprise_integration import enterprise_service

# 设置用户权限
enterprise_service.set_user_permission(
    "dingtalk",
    "user_id",  # 钉钉用户ID
    enabled=True,
    permissions=["admin", "file_system"]
)
```

---

## 🚨 故障排除

### 常见问题

#### 1. 机器人不回复消息
```bash
# 检查Webhook URL是否正确
curl -X POST "https://oapi.dingtalk.com/robot/send?access_token=d9fcd3a7132e3113da49d9c9a763761023253726a851bcd4c6c3739250c8f86c" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"text","text":{"content":"测试"}}'

# 检查服务日志
docker-compose logs ai-computer-brain | grep dingtalk
```

#### 2. 配置不生效
```bash
# 重新加载环境变量
source .env

# 检查环境变量
echo $DINGTALK_WEBHOOK_URL

# 重启服务
docker-compose restart
```

#### 3. 权限不足
```bash
# 检查机器人权限设置
# 确保机器人有发送消息权限

# 检查企业应用权限（如果配置了私聊）
# 确保应用有工作通知权限
```

---

## 📊 功能验证

### 测试脚本

创建一个测试脚本来验证钉钉集成：

```python
# test_dingtalk.py
import requests
import json

def test_dingtalk_webhook():
    """测试钉钉Webhook"""

    # 模拟钉钉消息
    message = {
        "msgtype": "text",
        "text": {"content": "获取系统信息"},
        "senderId": "test_user",
        "createTime": 1640995200000
    }

    # 发送到本地服务
    response = requests.post(
        "http://localhost:5000/webhook/dingtalk",
        json=message,
        headers={"Content-Type": "application/json"}
    )

    print(f"响应状态: {response.status_code}")
    print(f"响应内容: {response.text}")

if __name__ == "__main__":
    test_dingtalk_webhook()
```

### 运行测试

```bash
python test_dingtalk.py
```

---

## 🎯 功能特性

### ✅ 已支持功能
- **群聊消息接收**: 接收钉钉群聊中的@消息
- **智能指令解析**: 支持中文自然语言指令
- **实时响应**: 毫秒级响应速度
- **多指令支持**: 支持复杂指令组合
- **错误处理**: 完善的异常处理机制

### 🚀 即将支持
- **私聊消息**: 给特定用户发送私聊消息
- **文件传输**: 支持钉钉文件上传下载
- **语音指令**: 支持语音消息处理
- **批量操作**: 支持批量指令执行

---

## 📞 技术支持

### 获取帮助
- 查看日志: `docker-compose logs -f ai-computer-brain`
- 检查状态: `curl http://localhost:5000/enterprise/platforms`
- 测试连接: 使用上面的测试脚本

### 常见日志错误
```
# Webhook接收成功
INFO: 收到钉钉消息: {...}

# 配置错误
ERROR: 钉钉消息发送失败: {'errcode': 40001, 'errmsg': '无效的access_token'}

# 权限错误
ERROR: 钉钉消息发送失败: {'errcode': 43003, 'errmsg': '机器人被停用'}
```

---

## 🎉 配置完成！

**恭喜！你的钉钉机器人集成已经配置完成！**

现在你可以在钉钉中通过以下方式使用AI Computer Brain：

1. **在群聊中@机器人**: `@AI助手 获取系统信息`
2. **查看支持的指令**: `@AI助手 帮助`
3. **创建工作流**: `@AI助手 创建工作流 'backup' '文件备份'`
4. **执行任务**: `@AI助手 执行工作流 backup`

享受智能化的桌面自动化体验吧！🚀