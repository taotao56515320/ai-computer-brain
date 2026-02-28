# AI Computer Brain 安装方法总览

## 📋 可用安装方法

本项目提供了多种一键安装方法，适用于不同用户需求和技能水平：

### 🚀 推荐方法（按难度排序）

| 方法 | 难度 | 适用场景 | 特点 | 文件名 |
|------|------|----------|------|--------|
| **快速启动** | ⭐ | 已安装用户 | 最简单，秒级启动 | `quick_start.bat` |
| **批处理脚本** | ⭐⭐ | Windows用户 | 简单，一键安装 | `install_ai_brain.bat` |
| **PowerShell脚本** | ⭐⭐ | Windows高级用户 | 功能丰富，支持参数 | `install_ai_brain.ps1` |
| **Python脚本** | ⭐⭐⭐ | 跨平台用户 | 跨平台，支持自动安装 | `install_ai_brain.py` |
| **自动化部署** | ⭐⭐⭐⭐ | 从零开始 | 全自动，包含环境安装 | `deploy.ps1` |
| **Winget安装** | ⭐⭐⭐ | Windows包管理 | 现代化安装方式 | `install_with_winget.bat` |

---

## 🎯 方法详解

### 1. 快速启动脚本 (`quick_start.bat`)

**最佳适用**: 已完成安装，只需快速启动服务

**使用方法**:
```cmd
# 双击运行或命令行执行
quick_start.bat
```

**功能特点**:
- ✅ 自动检测运行状态
- ✅ 智能选择启动方式（Docker/Python）
- ✅ 一键打开浏览器
- ✅ 自动服务验证

**适用用户**: 项目已安装，只需日常启动

---

### 2. 批处理脚本 (`install_ai_brain.bat`)

**最佳适用**: Windows用户，初次安装

**使用方法**:
```cmd
# 以管理员身份运行
install_ai_brain.bat
```

**功能特点**:
- ✅ 检查系统环境
- ✅ 自动创建目录
- ✅ 配置环境变量
- ✅ 安装Python依赖
- ✅ 启动Docker服务
- ✅ 验证安装结果

**适用用户**: Windows用户，希望简单一键安装

---

### 3. PowerShell脚本 (`install_ai_brain.ps1`)

**最佳适用**: Windows高级用户，需要自定义配置

**使用方法**:
```powershell
# 基本安装
.\install_ai_brain.ps1

# 自定义API密钥
.\install_ai_brain.ps1 -ApiKey "your_key" -SecretKey "your_secret"

# 跳过配置检查
.\install_ai_brain.ps1 -SkipConfig
```

**功能特点**:
- ✅ 彩色输出显示进度
- ✅ 详细错误处理
- ✅ 支持命令行参数
- ✅ 管理员权限检查
- ✅ 自动环境验证

**适用用户**: Windows PowerShell用户，需要自动化或自定义安装

---

### 4. Python脚本 (`install_ai_brain.py`)

**最佳适用**: 跨平台用户，喜欢Python环境

**使用方法**:
```bash
# Windows
python install_ai_brain.py

# Linux/macOS
python3 install_ai_brain.py
```

**功能特点**:
- ✅ 跨平台支持 (Windows/Linux/macOS)
- ✅ 自动检测系统类型
- ✅ 智能依赖检查
- ✅ 彩色终端输出
- ✅ 实验性自动安装前置条件

**适用用户**: 开发者或跨平台用户

---

### 5. 自动化部署脚本 (`deploy.ps1`)

**最佳适用**: 从零开始，完全自动化的完整部署

**使用方法**:
```powershell
# 基本部署（下载到桌面）
.\deploy.ps1

# 自定义安装路径和配置
.\deploy.ps1 -InstallPath "D:\Projects\AI_Brain" -ApiKey "key" -SecretKey "secret"

# 不使用Docker
.\deploy.ps1 -UseDocker $false
```

**功能特点**:
- ✅ 从零开始的全自动安装
- ✅ 自动下载项目文件
- ✅ 使用Chocolatey安装系统依赖
- ✅ 完整环境配置
- ✅ 一键部署到生产环境

**适用用户**: 需要完全自动化部署的企业用户或新手

---

### 6. Winget包管理器安装 (`install_with_winget.bat`)

**最佳适用**: Windows 10/11用户，喜欢现代化包管理

**使用方法**:
```cmd
# 以管理员身份运行
install_with_winget.bat
```

**安装选项**:
1. **完整安装**: Python + Docker + Git + VS Code
2. **基础安装**: Python + Git
3. **自定义安装**: 手动选择组件

**功能特点**:
- ✅ 使用微软官方包管理器
- ✅ 现代化安装体验
- ✅ 支持组件自定义选择
- ✅ 自动处理依赖关系

**适用用户**: Windows现代用户，喜欢winget包管理器

---

## 🛠️ 环境要求

### 系统要求
- **操作系统**: Windows 10+ / Ubuntu 18.04+ / CentOS 7+ / macOS 10.15+
- **内存**: 4GB RAM 以上
- **磁盘**: 10GB 可用空间
- **网络**: 稳定的互联网连接

### 软件依赖
- **Python**: 3.10.0 或更高版本
- **Docker**: 20.10+ (可选，用于容器化部署)
- **Git**: 用于版本控制 (可选)

---

## 📝 安装步骤总览

### 方式一：新手推荐 (使用批处理脚本)

1. **下载项目文件**
   ```cmd
   git clone <项目仓库>
   cd ai-computer-brain
   ```

2. **运行安装脚本**
   ```cmd
   # 以管理员身份运行
   install_ai_brain.bat
   ```

3. **配置API密钥**
   - 脚本会自动打开 `.env` 文件进行编辑
   - 填入豆包API的 `DOUBAO_API_KEY` 和 `DOUBAO_SECRET_KEY`

4. **启动服务**
   - 脚本自动启动服务
   - 浏览器自动打开 `http://localhost:5000`

### 方式二：高级用户 (使用PowerShell)

1. **准备环境**
   ```powershell
   # 检查执行策略
   Get-ExecutionPolicy
   # 如需修改：Set-ExecutionPolicy RemoteSigned
   ```

2. **运行部署脚本**
   ```powershell
   .\deploy.ps1 -ApiKey "your_key" -SecretKey "your_secret"
   ```

3. **验证安装**
   - 访问 `http://localhost:5000`
   - 检查API文档 `http://localhost:5000/docs`

---

## 🔧 故障排除

### 常见问题

#### 权限问题
```cmd
# Windows: 以管理员身份运行
# 右键脚本 -> "以管理员身份运行"
```

#### Python版本问题
```cmd
# 检查Python版本
python --version
# 应显示 3.10.0 或更高

# 更新pip
python -m pip install --upgrade pip
```

#### Docker问题
```cmd
# 检查Docker状态
docker --version
docker-compose --version

# 启动Docker Desktop
# 等待Docker服务完全启动后再运行脚本
```

#### 网络问题
```cmd
# 测试网络连接
ping google.com

# 配置代理（如果需要）
set HTTP_PROXY=http://proxy.company.com:8080
set HTTPS_PROXY=http://proxy.company.com:8080
```

#### 依赖安装失败
```cmd
# 清理pip缓存
pip cache purge

# 使用国内源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

---

## 🎯 选择建议

### 我是Windows新手
**推荐**: `install_ai_brain.bat`
- 双击运行，一键安装
- 傻瓜式操作，无需命令行经验

### 我是Windows用户，想自定义安装
**推荐**: `install_with_winget.bat`
- 现代化安装方式
- 可选择要安装的组件

### 我需要完全自动化部署
**推荐**: `deploy.ps1`
- 从零开始的全自动安装
- 适合企业环境或批量部署

### 我是开发者，使用多种操作系统
**推荐**: `install_ai_brain.py`
- 跨平台支持
- Python环境，无额外依赖

### 项目已安装，只需快速启动
**推荐**: `quick_start.bat`
- 秒级启动
- 自动检测最佳启动方式

---

## 📞 获取帮助

### 快速诊断
运行以下命令检查安装状态：
```cmd
# 检查Python环境
python --version
pip list | findstr "flask\|requests"

# 检查Docker环境
docker --version
docker ps

# 检查项目状态
curl http://localhost:5000/system_status
```

### 日志查看
```cmd
# Docker日志
docker-compose logs -f

# 应用程序日志
type logs\app.log
```

### 重新安装
如果安装失败，可以：
1. 停止所有服务: `docker-compose down`
2. 删除容器: `docker system prune -a`
3. 重新运行安装脚本

---

## 🚀 下一步

安装完成后，你可以：

1. **访问Web界面**: http://localhost:5000
2. **查看API文档**: http://localhost:5000/docs
3. **测试功能**: 发送指令测试AI能力
4. **配置钉钉集成**: 按照 `DINGTALK_SETUP.md` 配置企业机器人
5. **学习使用**: 阅读 `INSTALL.md` 了解详细功能

---

## 📋 版本信息

- **当前版本**: v1.0.0
- **最后更新**: 2024年12月
- **兼容性**: Python 3.10+ / Docker 20.10+

---

*选择最适合你的安装方法，开始体验AI Computer Brain的强大功能吧！🤖*