# AI Computer Brain - 一键安装指南

## 🚀 快速开始

### 选择你的安装方式

根据你的技能水平和需求选择最适合的安装方法：

#### 🟢 新手友好 - 一键安装
```cmd
# 方法1: 批处理脚本 (推荐新手)
install_ai_brain.bat

# 方法2: 快速启动 (项目已安装)
quick_start.bat
```

#### 🟡 高级用户 - 自定义安装
```powershell
# 方法3: PowerShell脚本
.\install_ai_brain.ps1

# 方法4: 自动化部署
.\deploy.ps1 -ApiKey "your_key" -SecretKey "your_secret"
```

#### 🟠 开发者 - 跨平台安装
```bash
# 方法5: Python脚本 (跨平台)
python install_ai_brain.py
```

#### 🟣 现代化安装
```cmd
# 方法6: Winget包管理器
install_with_winget.bat
```

---

## 📋 系统要求

- **操作系统**: Windows 10+ / Linux / macOS
- **内存**: 4GB RAM 以上
- **磁盘**: 10GB 可用空间
- **网络**: 稳定的互联网连接

---

## ⚡ 安装步骤

### 步骤1: 获取项目文件
```bash
git clone <项目仓库地址>
cd ai-computer-brain
```

### 步骤2: 运行安装脚本
选择以下任一方法：

**Windows用户推荐**:
```cmd
# 双击运行或命令行执行
install_ai_brain.bat
```

**完整自动化**:
```powershell
# 从零开始的全自动安装
.\deploy.ps1
```

### 步骤3: 配置API密钥
安装脚本会自动打开 `.env` 文件，填入：
```
DOUBAO_API_KEY=你的豆包API密钥
DOUBAO_SECRET_KEY=你的豆包Secret密钥
```

### 步骤4: 启动服务
脚本自动启动服务，浏览器会自动打开：
- **Web界面**: http://localhost:5000
- **API文档**: http://localhost:5000/docs

---

## 🎯 功能测试

安装完成后，测试以下功能：

```bash
# 测试系统状态
curl http://localhost:5000/system_status

# 测试AI对话
curl "http://localhost:5000/send_command?prompt=你好"

# 测试文件操作
curl "http://localhost:5000/send_command?prompt=查看当前目录"
```

---

## 📚 详细文档

- **[完整安装指南](INSTALL.md)** - 详细的安装和配置说明
- **[安装方法总览](INSTALL_METHODS.md)** - 所有安装方法的详细介绍
- **[钉钉集成配置](DINGTALK_SETUP.md)** - 企业机器人集成指南

---

## 🆘 需要帮助？

### 快速检查
```cmd
# 检查安装状态
python --version
docker --version
curl http://localhost:5000/system_status
```

### 常见问题
- **权限问题**: 以管理员身份运行脚本
- **网络问题**: 检查防火墙和代理设置
- **依赖问题**: 重新运行 `pip install -r requirements.txt`

### 获取支持
1. 查看 **[故障排除](INSTALL.md#故障排除)** 章节
2. 检查日志: `docker-compose logs`
3. 重新安装: 删除容器后重新运行脚本

---

## 🎉 安装成功！

安装完成后，你将拥有一个功能强大的AI电脑助手，能够：

- 🤖 智能对话和指令处理
- 📁 文件和系统操作
- 🔧 应用程序管理
- 📊 系统监控
- 📱 移动端控制
- 🤝 企业集成

开始体验AI Computer Brain的强大功能吧！

---

*如有问题，请查看详细文档或寻求技术支持。*