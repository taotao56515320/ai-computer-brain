# AI Computer Brain - 安装说明书

## 📋 目录

- [产品简介](#产品简介)
- [系统要求](#系统要求)
- [安装前准备](#安装前准备)
- [安装步骤](#安装步骤)
- [配置说明](#配置说明)
- [启动和使用](#启动和使用)
- [功能验证](#功能验证)
- [故障排除](#故障排除)
- [更新和维护](#更新和维护)
- [技术支持](#技术支持)

---

## 🎯 产品简介

**AI Computer Brain** 是一款本地部署的AI全自动控制大脑程序，具有以下核心特性：

### ✨ 核心功能
- 🤖 **AI指令处理**: 支持自然语言指令控制电脑
- 🎯 **多模态AI**: 文字、图片、文档、视频智能分析
- ⚙️ **自动化操作**: 50+种系统和文件操作
- 🧠 **智能学习**: AI学习用户习惯，提供个性化服务
- 🔌 **插件扩展**: 支持第三方功能扩展
- 📊 **工作流编排**: 自动化任务流程管理

### 🎨 技术特色
- **本地部署**: 无需云端，保护数据隐私
- **企业级安全**: 完整的审计和权限管理
- **高性能**: 并行处理，充分利用硬件资源
- **易于扩展**: 插件架构，功能无限扩展

---

## 💻 系统要求

### 最低系统要求
| 组件 | 要求 |
|------|------|
| **操作系统** | Windows 10+ / Ubuntu 18.04+ / CentOS 7+ |
| **处理器** | 双核CPU 2.0GHz以上 |
| **内存** | 4GB RAM |
| **磁盘空间** | 10GB 可用空间 |
| **网络** | 稳定的互联网连接 |

### 推荐系统配置
| 组件 | 推荐配置 |
|------|----------|
| **操作系统** | Windows 11 / Ubuntu 20.04+ |
| **处理器** | 四核CPU 3.0GHz以上 |
| **内存** | 8GB RAM 以上 |
| **磁盘空间** | 20GB SSD空间 |
| **网络** | 100Mbps带宽 |

### 依赖软件
- **Python**: 3.10.0 或更高版本
- **Git**: 用于代码获取（可选）
- **Docker**: 20.10+ （用于容器化部署）

---

## 🔧 安装前准备

### 步骤1: 检查系统环境

#### Windows系统
```cmd
# 检查Python版本
python --version
# 应显示: Python 3.10.0 或更高

# 检查pip
pip --version

# 检查磁盘空间
dir C:\
```

#### Linux系统
```bash
# 检查Python版本
python3 --version

# 检查可用内存
free -h

# 检查磁盘空间
df -h
```

### 步骤2: 获取豆包API密钥

1. 访问[火山引擎控制台](https://console.volcengine.com/)
2. 注册/登录账号，完成实名认证
3. 创建应用，选择"API调用"类型
4. 申请豆包Pro模型权限
5. 记录API Key和Secret Key

**重要**: 请妥善保管API密钥，不要在公共场合分享

### 步骤3: 准备安装包

#### 方式一: 下载源码
```bash
# 克隆项目
git clone <repository-url>
cd ai-computer-brain

# 或者下载ZIP包并解压
unzip ai-computer-brain.zip
cd ai-computer-brain
```

#### 方式二: 使用Docker（推荐）
```bash
# 确保Docker已安装
docker --version
docker-compose --version
```

---

## 📦 安装步骤

### 方式一: Docker部署（推荐）

#### 1. 配置环境变量
```bash
# 复制环境配置模板
cp .env.example .env

# 编辑配置文件
nano .env  # 或使用其他编辑器
```

在`.env`文件中设置：
```bash
# 豆包API配置（必需）
DOUBAO_API_KEY=your_actual_api_key_here
DOUBAO_SECRET_KEY=your_actual_secret_key_here

# 可选配置
CURSOR_PATH=C:\Program Files\Cursor\Cursor.exe
PROJECT_DIR=./projects
MOBILE_API_PORT=5000
```

#### 2. 启动服务
```bash
# 构建并启动（首次运行）
docker-compose up -d

# 查看启动日志
docker-compose logs -f ai-computer-brain
```

#### 3. 验证安装
```bash
# 检查服务状态
curl http://localhost:5000/system_status

# 应返回系统状态信息
```

### 方式二: 直接Python安装

#### 1. 创建虚拟环境
```bash
# Windows
python -m venv ai_brain_env
ai_brain_env\Scripts\activate

# Linux/Mac
python3 -m venv ai_brain_env
source ai_brain_env/bin/activate
```

#### 2. 安装依赖
```bash
# 安装Python包
pip install -r requirements.txt

# 验证安装
python -c "import flask, requests, pyautogui; print('依赖安装成功')"
```

#### 3. 配置环境变量
```bash
# Windows
set DOUBAO_API_KEY=your_api_key
set DOUBAO_SECRET_KEY=your_secret_key

# Linux/Mac
export DOUBAO_API_KEY=your_api_key
export DOUBAO_SECRET_KEY=your_secret_key
```

#### 4. 初始化系统
```bash
# 创建必要的目录
mkdir -p logs projects temp

# 验证配置
python -c "from src.environment_checker import env_checker; print(env_checker.run_checks()['summary'])"
```

---

## ⚙️ 配置说明

### 核心配置文件

#### 1. 环境变量配置 (.env)
```bash
# ==================================================
# 必需配置
# ==================================================
DOUBAO_API_KEY=your_doubao_api_key
DOUBAO_SECRET_KEY=your_doubao_secret_key

# ==================================================
# 可选配置
# ==================================================
# Cursor IDE路径
CURSOR_PATH=C:\Program Files\Cursor\Cursor.exe

# 项目文件存储目录
PROJECT_DIR=./projects

# 手机API服务端口
MOBILE_API_PORT=5000

# 日志级别
LOG_LEVEL=INFO

# 缓存设置
CACHE_ENABLED=true
MAX_CACHE_SIZE_MB=100

# 工作流引擎设置
MAX_WORKERS=3
MAX_QUEUE_SIZE=20
```

#### 2. 插件配置 (plugin_config.json)
```json
{
  "plugins": {
    "file_manager": {
      "enabled": true,
      "scan_interval": 300,
      "max_file_size": 104857600
    }
  }
}
```

### 高级配置

#### Docker配置 (docker-compose.yml)
```yaml
version: '3.8'
services:
  ai-computer-brain:
    environment:
      - LOG_LEVEL=DEBUG
      - MAX_WORKERS=5
    volumes:
      - ./custom_plugins:/app/src/plugins/custom
      - ./custom_logs:/app/logs
```

#### 系统配置优化

##### Windows性能优化
```cmd
# 禁用不必要的服务
sc config "SysMain" start= disabled
sc config "WSearch" start= disabled

# 调整虚拟内存
# 控制面板 -> 系统 -> 高级系统设置 -> 性能设置
```

##### Linux性能优化
```bash
# 增加文件句柄限制
echo "* soft nofile 65536" >> /etc/security/limits.conf
echo "* hard nofile 65536" >> /etc/security/limits.conf

# 优化内核参数
echo "vm.swappiness=10" >> /etc/sysctl.conf
sysctl -p
```

---

## 🚀 启动和使用

### 启动服务

#### Docker方式
```bash
# 启动服务
docker-compose up -d

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

#### 直接运行
```bash
# 激活虚拟环境
source ai_brain_env/bin/activate  # Linux/Mac
# 或 ai_brain_env\Scripts\activate  # Windows

# 启动程序
python -m src.main
```

### 连接和使用

#### 1. 手机连接
确保手机和电脑在同一网络，然后访问：
```
http://电脑IP:5000
```

#### 2. 发送指令
```bash
# 获取系统信息
curl "http://localhost:5000/send_command?prompt=获取系统信息"

# 执行文件操作
curl "http://localhost:5000/send_command?prompt=复制文件 test.txt 到 backup.txt"

# 创建工作流
curl "http://localhost:5000/send_command?prompt=创建工作流 'backup' '文件备份工作流'"
```

#### 3. 查看状态
```bash
# 系统状态
curl http://localhost:5000/system_status

# 支持的指令
curl http://localhost:5000/supported_commands
```

### Web界面使用

1. **打开浏览器**，访问 `http://localhost:5000`
2. **查看API文档**，了解所有可用接口
3. **测试功能**，使用提供的测试接口
4. **监控状态**，查看系统运行状态

---

## ✅ 功能验证

### 基本功能验证

#### 1. 服务连通性
```bash
# 测试API连通性
curl http://localhost:5000/system_status

# 预期响应
{
  "code": 200,
  "msg": "获取成功",
  "data": {
    "system": {...},
    "memory": {...},
    "disk": [...]
  }
}
```

#### 2. AI功能验证
```bash
# 测试豆包API连接
curl "http://localhost:5000/send_command?prompt=你好"

# 预期：收到AI回复
```

#### 3. 文件操作验证
```bash
# 创建测试文件
echo "test content" > test.txt

# 测试文件操作
curl "http://localhost:5000/send_command?prompt=查看文件 test.txt"

# 清理测试文件
rm test.txt
```

### 高级功能验证

#### 工作流功能
```bash
# 创建工作流
curl "http://localhost:5000/send_command?prompt=创建工作流 'test' '测试工作流'"

# 执行工作流
curl "http://localhost:5000/send_command?prompt=执行工作流 'test'"

# 查看结果
curl "http://localhost:5000/send_command?prompt=列出工作流"
```

#### 插件系统
```bash
# 检查插件状态
curl http://localhost:5000/system_status

# 查看已加载插件
curl "http://localhost:5000/send_command?prompt=列出工作流"
```

---

## 🔧 故障排除

### 常见问题

#### 1. 服务启动失败

**问题**: `docker-compose up` 失败
```bash
# 检查Docker状态
docker ps
docker-compose logs ai-computer-brain

# 检查端口占用
netstat -tlnp | grep 5000

# 检查环境变量
cat .env
```

**解决方法**:
```bash
# 重新构建镜像
docker-compose build --no-cache

# 清理并重启
docker-compose down -v
docker-compose up -d
```

#### 2. API密钥错误

**问题**: 豆包API调用失败
```bash
# 检查API密钥配置
echo $DOUBAO_API_KEY
echo $DOUBAO_SECRET_KEY

# 测试API连接
curl -X POST https://ark.cn-beijing.volces.com/api/v3/chat/completions \
  -H "Authorization: Bearer $DOUBAO_API_KEY:$DOUBAO_SECRET_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "doubao-pro", "messages": [{"role": "user", "content": "test"}]}'
```

**解决方法**:
1. 确认API密钥正确
2. 检查账户余额
3. 验证模型权限

#### 3. 内存不足

**问题**: 程序运行缓慢或崩溃
```bash
# 检查系统内存
free -h  # Linux
# 或任务管理器 # Windows

# 检查Docker内存限制
docker stats
```

**解决方法**:
```yaml
# 增加Docker内存限制
services:
  ai-computer-brain:
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 1G
```

#### 4. 网络连接问题

**问题**: 无法访问服务
```bash
# 检查防火墙
sudo ufw status  # Linux
# 或防火墙设置 # Windows

# 测试端口连通性
telnet localhost 5000

# 检查Docker网络
docker network ls
```

#### 5. 文件权限问题

**问题**: 文件操作失败
```bash
# 检查文件权限
ls -la projects/
ls -la logs/

# 修复权限
sudo chown -R $USER:$USER projects/ logs/
chmod 755 projects/ logs/
```

### 日志分析

#### 查看详细日志
```bash
# Docker日志
docker-compose logs -f ai-computer-brain

# 系统日志位置
# - ./logs/ai_computer_brain.log (主日志)
# - ./logs/audit.log (审计日志)
```

#### 常见日志错误
- `ConnectionError`: 网络连接问题
- `PermissionError`: 文件权限不足
- `TimeoutError`: 请求超时
- `APIQuotaExceeded`: API配额不足

### 性能优化

#### 系统级优化
```bash
# 增加系统文件句柄限制
echo "fs.file-max = 65536" >> /etc/sysctl.conf
sysctl -p

# 优化网络参数
echo "net.core.somaxconn = 65536" >> /etc/sysctl.conf
sysctl -p
```

#### 应用级优化
```bash
# 调整工作流并发数
export MAX_WORKERS=2  # 降低并发数
export MAX_QUEUE_SIZE=10  # 减少队列大小

# 启用性能监控
export ENABLE_PERFORMANCE_MONITORING=true
```

---

## 🔄 更新和维护

### 版本更新

#### Docker方式
```bash
# 停止服务
docker-compose down

# 拉取最新代码
git pull origin main

# 重新构建
docker-compose build --no-cache

# 启动新版本
docker-compose up -d

# 检查更新
curl http://localhost:5000/system_status
```

#### 直接更新
```bash
# 备份配置
cp .env .env.backup

# 更新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启服务
# 停止旧进程
pkill -f "python -m src.main"

# 启动新版本
python -m src.main
```

### 数据备份

#### 自动备份
```bash
# 创建备份脚本
cat > backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="./backup/$(date +%Y%m%d_%H%M%S)"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份项目文件
cp -r projects $BACKUP_DIR/

# 备份日志
cp -r logs $BACKUP_DIR/

# 备份配置
cp .env $BACKUP_DIR/

# 压缩备份
tar -czf ${BACKUP_DIR}.tar.gz -C ./backup $(basename $BACKUP_DIR)

# 清理临时文件
rm -rf $BACKUP_DIR

echo "备份完成: ${BACKUP_DIR}.tar.gz"
EOF

# 设置定时备份
crontab -e
# 添加：每天凌晨2点备份
# 0 2 * * * /path/to/ai-computer-brain/backup.sh
```

#### 恢复备份
```bash
# 解压备份
tar -xzf backup_20231201_020000.tar.gz

# 恢复文件
cp -r backup/projects/* projects/
cp -r backup/logs/* logs/
cp backup/.env .env

# 重启服务
docker-compose restart
```

### 监控和告警

#### 健康检查
```bash
# 设置定期健康检查
cat > health_check.sh << 'EOF'
#!/bin/bash
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/system_status)

if [ $STATUS -ne 200 ]; then
    echo "$(date): 服务异常 (HTTP $STATUS)" >> health.log
    # 发送告警邮件或其他通知
    echo "AI Computer Brain 服务异常" | mail -s "服务告警" admin@example.com
else
    echo "$(date): 服务正常" >> health.log
fi
EOF

# 每5分钟检查一次
*/5 * * * * /path/to/health_check.sh
```

#### 性能监控
```bash
# 监控CPU和内存使用
docker stats ai-computer-brain

# 查看详细性能指标
curl http://localhost:5000/performance_stats
```

### 安全维护

#### 定期更新
```bash
# 更新系统包
apt update && apt upgrade  # Ubuntu/Debian
yum update  # CentOS/RHEL

# 更新Python包
pip install --upgrade -r requirements.txt

# 更新Docker镜像
docker-compose pull
```

#### 安全检查
```bash
# 检查开放端口
netstat -tlnp

# 检查文件权限
find . -type f -perm /111 -exec ls -la {} \;  # 查找可执行文件

# 检查日志安全
# 确保敏感信息未记录在日志中
grep -r "password\|secret\|key" logs/
```

---

## 📞 技术支持

### 获取帮助

#### 1. 自助诊断
```bash
# 运行诊断脚本
python -c "from src.environment_checker import env_checker; print(env_checker.run_checks())"

# 查看系统状态
curl http://localhost:5000/system_status

# 分析日志文件
tail -f logs/ai_computer_brain.log
```

#### 2. 常见问题解答

**Q: 服务启动后无法访问？**
A: 检查防火墙设置和端口占用
```bash
sudo ufw allow 5000/tcp
netstat -tlnp | grep 5000
```

**Q: AI功能不工作？**
A: 验证API密钥和网络连接
```bash
curl -I https://ark.cn-beijing.volces.com
echo $DOUBAO_API_KEY
```

**Q: 内存使用过高？**
A: 调整Docker内存限制或减少并发数
```yaml
deploy:
  resources:
    limits:
      memory: 2G
```

#### 3. 联系支持

- **项目主页**: [GitHub Repository]
- **问题反馈**: [Issues页面]
- **邮件支持**: support@ai-computer-brain.com
- **社区论坛**: [社区讨论区]

### 支持信息

#### 系统信息收集
```bash
# 生成系统报告
cat > system_report.sh << 'EOF'
#!/bin/bash
echo "=== AI Computer Brain 系统报告 ==="
echo "生成时间: $(date)"
echo "主机名: $(hostname)"
echo "系统版本: $(uname -a)"
echo ""
echo "=== Docker信息 ==="
docker --version
docker-compose --version
docker ps
echo ""
echo "=== 网络信息 ==="
curl -s http://localhost:5000/system_status || echo "服务未运行"
echo ""
echo "=== 磁盘使用 ==="
df -h
echo ""
echo "=== 内存使用 ==="
free -h
EOF

bash system_report.sh > system_report_$(date +%Y%m%d_%H%M%S).txt
```

---

## 📋 安装清单

### ✅ 安装前检查
- [ ] 系统满足最低要求
- [ ] Python 3.10+ 已安装
- [ ] 豆包API密钥已获取
- [ ] 网络连接正常
- [ ] 防火墙配置正确

### ✅ 安装过程
- [ ] 下载/克隆项目代码
- [ ] 配置环境变量
- [ ] 安装依赖包
- [ ] 创建必要目录
- [ ] 启动服务
- [ ] 验证功能正常

### ✅ 基础配置
- [ ] API密钥配置正确
- [ ] 端口设置无冲突
- [ ] 目录权限正确
- [ ] 日志文件可写

### ✅ 功能测试
- [ ] 系统状态可获取
- [ ] AI指令可响应
- [ ] 文件操作正常
- [ ] 工作流可创建

---

**🎉 恭喜！您已完成 AI Computer Brain 的安装**

如有任何问题，请参考故障排除部分或联系技术支持。

**享受智能化办公的新体验！🚀**