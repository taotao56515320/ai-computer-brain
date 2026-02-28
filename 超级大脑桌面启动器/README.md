# AI Computer Brain - 超级大脑桌面启动器

一款部署在本地电脑的AI全自动控制大脑程序，以豆包API为总指挥、Cursor为专业代码执行工具，支持手机远程发语音/文字指令，让电脑全自动完成软件启动、代码开发、程序编译、部署测试、文件/图片/视频读取等全流程操作。

## 核心特性

- **远程控制**：手机端为指令入口，支持语音/文字下发任务，电脑端全自动执行
- **AI分层协作**：豆包做"技术总监"，负责需求理解、任务拆解、架构设计、代码审查、电脑控制；Cursor做"专业程序员"，严格按豆包指令完成代码编写/修改/补全
- **多模态能力**：支持读取本地图片、各类文件、视频，能识别电脑界面/报错/截图，适配可视化操作与内容分析
- **全流程自动化**：从指令接收→需求分析→代码开发→程序运行→调试打包→真机测试→结果反馈，全程无需人工干预
- **本地部署**：基于个人电脑开发，无云端高昂成本，兼顾数据安全与操作便捷性

## 项目结构

```
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── doubao_api.py       # 豆包API调用模块
│   ├── cursor_api.py       # Cursor API调用模块
│   ├── pc_control.py       # 电脑自动化控制模块
│   ├── mobile_api.py       # 手机远程指令模块
│   └── main.py            # 主程序入口
├── tests/                  # 测试目录
│   ├── __init__.py
│   ├── test_doubao_api.py
│   ├── test_cursor_api.py
│   ├── test_pc_control.py
│   ├── test_mobile_api.py
│   └── test_integration.py
├── docs/                   # 文档目录
├── requirements.txt        # 依赖包列表
├── pytest.ini             # 测试配置
└── README.md              # 项目说明
```

## 开发原则

严格遵循TDD（测试驱动开发）工作流：

1. **Phase 1**: 需求拆解与测试定义
2. **Phase 2**: 测试运行与确认
3. **Phase 3**: 最小化实现
4. **Phase 4**: 重构与优化

## 环境要求

- Python 3.10+
- Windows 10/11
- Cursor IDE（带本地API支持）
- 火山引擎豆包API权限

## 快速开始

### 方式一：Docker 部署（推荐）

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入豆包API密钥

# 2. 一键部署
chmod +x deploy.sh
./deploy.sh deploy

# 3. 检查服务
curl http://localhost:5000/system_status
```

### 方式二：Docker Compose

```bash
# 1. 配置环境变量
cp .env.example .env

# 2. 启动服务
docker-compose up -d

# 3. 查看日志
docker-compose logs -f
```

### 方式三：直接运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
export DOUBAO_API_KEY=your_key
export DOUBAO_SECRET_KEY=your_secret

# 3. 运行程序
python -m src.main
```

## 企业平台集成

支持钉钉和飞书等企业协作平台：

### 钉钉集成
```bash
# 配置环境变量
export DINGTALK_APP_KEY=your_app_key
export DINGTALK_APP_SECRET=your_app_secret

# 在钉钉中@机器人发送指令
@AI助手 获取系统信息
```

### 飞书集成
```bash
# 配置环境变量
export FEISHU_APP_ID=your_app_id
export FEISHU_APP_SECRET=your_app_secret

# 在飞书中发送指令
获取磁盘信息
```

📖 [详细集成指南](docs/企业平台集成指南.md)

## 功能演示

运行完整的功能演示：

```bash
python demo.py
```

演示内容包括：
- ✅ 环境检查
- ✅ 插件系统
- ✅ AI学习功能
- ✅ 审计日志
- ✅ 指令解析
- ✅ 多模态处理
- ✅ 任务管理
- ✅ 企业平台集成

## 项目架构

### 核心特性
- 🤖 **AI驱动**: 集成豆包多模态AI和Cursor代码生成
- 🔄 **全自动化**: 从指令到执行的完整自动化流程
- 📱 **远程控制**: 手机端实时指令控制
- 🧠 **智能化**: AI学习用户习惯，提供个性化服务
- 🔌 **插件扩展**: 支持第三方功能扩展
- 🛡️ **企业级安全**: 完整的审计和权限管理

### 技术栈
- **Python 3.10+**: 核心开发语言
- **Flask**: Web服务框架
- **OpenCV/Pillow**: 多模态处理
- **SQLite**: 数据存储（可选）
- **Docker**: 容器化部署

## 许可证

MIT License