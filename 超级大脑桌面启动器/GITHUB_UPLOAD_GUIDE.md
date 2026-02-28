# 🚀 GitHub上传指南

## 📋 目录

- [准备工作](#准备工作)
- [GitHub仓库创建](#github仓库创建)
- [项目上传](#项目上传)
- [验证上传](#验证上传)
- [后续配置](#后续配置)
- [故障排除](#故障排除)

---

## 🔧 准备工作

### 1. 安装Git

**Windows:**
```cmd
# 下载安装Git for Windows
# https://git-scm.com/download/win
```

**验证安装:**
```cmd
git --version
# 应显示: git version 2.x.x
```

### 2. 配置Git用户信息

```bash
# 设置用户名
git config --global user.name "你的名字"

# 设置邮箱
git config --global user.email "你的邮箱@example.com"

# 查看配置
git config --list
```

---

## 🏗️ GitHub仓库创建

### 步骤1: 访问GitHub

1. 打开浏览器访问: https://github.com
2. 登录你的GitHub账户（没有账户先注册）

### 步骤2: 创建新仓库

1. 点击右上角 **"+"** → **"New repository"**
2. 填写仓库信息:
   - **Repository name**: `ai-computer-brain` 或 `超级大脑桌面启动器`
   - **Description**: `AI Computer Brain - 基于豆包API的智能桌面自动化系统`
   - **Visibility**: 选择 `Public`（公开）或 `Private`（私有）

3. **不要勾选**以下选项:
   - ❌ Add a README file
   - ❌ Add .gitignore
   - ❌ Choose a license

4. 点击 **"Create repository"**

### 步骤3: 获取仓库URL

创建完成后，在仓库页面复制URL:
- **HTTPS**: `https://github.com/你的用户名/ai-computer-brain.git`
- **SSH**: `git@github.com:你的用户名/ai-computer-brain.git` （需要SSH密钥）

---

## 📤 项目上传

### 方法一：自动化脚本（推荐）

#### 1. 运行上传脚本

```powershell
# 使用HTTPS URL（推荐）
.\github_upload.ps1 -RepoUrl "https://github.com/你的用户名/ai-computer-brain.git"

# 自定义提交信息
.\github_upload.ps1 -RepoUrl "https://github.com/你的用户名/ai-computer-brain.git" -CommitMessage "上传AI Computer Brain项目"

# 强制覆盖远程仓库
.\github_upload.ps1 -RepoUrl "https://github.com/你的用户名/ai-computer-brain.git" -Force
```

#### 2. 脚本执行过程

脚本会自动执行以下步骤:
1. ✅ 检查Git环境
2. ✅ 初始化Git仓库（如果需要）
3. ✅ 配置用户信息
4. ✅ 添加远程仓库
5. ✅ 添加项目文件
6. ✅ 提交代码
7. ✅ 推送到GitHub

### 方法二：手动上传

#### 1. 初始化Git仓库

```bash
# 初始化本地仓库
git init

# 查看状态
git status
```

#### 2. 添加文件

```bash
# 添加所有文件
git add .

# 查看将要提交的文件
git status
```

#### 3. 提交代码

```bash
# 提交到本地仓库
git commit -m "Initial commit: AI Computer Brain desktop automation system"
```

#### 4. 连接远程仓库

```bash
# 添加远程仓库
git remote add origin https://github.com/你的用户名/ai-computer-brain.git

# 验证远程仓库
git remote -v
```

#### 5. 推送到GitHub

```bash
# 推送主分支
git push -u origin main

# 如果推送失败，可能是分支名称问题
git branch -M main
git push -u origin main
```

---

## ✅ 验证上传

### 1. 检查GitHub仓库

1. 访问你的GitHub仓库页面
2. 确认所有文件都已上传
3. 查看提交历史

### 2. 验证本地仓库

```bash
# 查看仓库状态
git status

# 查看提交历史
git log --oneline

# 查看远程仓库信息
git remote -v
```

---

## 🎨 后续配置

### 1. 添加项目描述

在GitHub仓库页面:

1. 点击 **"Settings"** 标签
2. 在 **"Description"** 字段添加:
   ```
   🤖 AI Computer Brain - 基于豆包API的智能桌面自动化系统，支持自然语言控制电脑
   ```
3. 在 **"Website"** 字段可以添加项目演示地址（如果有）

### 2. 添加README

项目已经包含了详细的README.md文件，GitHub会自动显示。

### 3. 添加话题标签

在仓库设置中添加以下话题:
- `ai`
- `automation`
- `desktop`
- `python`
- `flask`
- `docker`
- `api`

### 4. 配置GitHub Pages（可选）

如果你想创建一个项目网站:

1. 进入仓库 **Settings** → **Pages**
2. **Source** 选择 **"Deploy from a branch"**
3. **Branch** 选择 **main** 分支和 **/docs** 文件夹
4. 保存后等待部署完成

---

## 🔧 项目管理

### 日常开发工作流

```bash
# 查看当前状态
git status

# 添加修改的文件
git add .

# 提交变更
git commit -m "描述你的修改"

# 推送更新
git push origin main
```

### 创建新功能分支

```bash
# 创建功能分支
git checkout -b feature/new-feature

# 开发完成后合并
git checkout main
git merge feature/new-feature

# 删除分支
git branch -d feature/new-feature
```

### 同步远程更新

```bash
# 拉取最新代码
git pull origin main

# 如果有冲突，手动解决后提交
git add .
git commit -m "解决合并冲突"
git push origin main
```

---

## 🚨 故障排除

### 问题1: 推送失败

**错误信息:** `fatal: remote origin already exists`

**解决方法:**
```bash
# 删除现有远程仓库
git remote remove origin

# 重新添加
git remote add origin https://github.com/你的用户名/ai-computer-brain.git
```

### 问题2: 分支名称问题

**错误信息:** `error: src refspec main does not match any`

**解决方法:**
```bash
# 重命名主分支
git branch -M main

# 或者推送到master分支
git push -u origin master
```

### 问题3: 权限问题

**错误信息:** `Permission denied (publickey)`

**解决方法:**
- 使用HTTPS URL而不是SSH URL
- 或者配置SSH密钥

### 问题4: 大文件上传问题

如果项目包含大文件，GitHub有100MB的限制。

**解决方法:**
1. 使用Git LFS管理大文件
2. 或者将大文件添加到.gitignore

### 问题5: 推送超时

**解决方法:**
```bash
# 增加超时时间
git config --global http.postBuffer 524288000

# 或者使用SSH
git remote set-url origin git@github.com:你的用户名/ai-computer-brain.git
```

---

## 📊 仓库统计

上传完成后，你的仓库将包含:

- **📁 61个文件**
- **📂 8个主要目录**:
  - `src/` - 核心源代码
  - `tests/` - 测试文件
  - `docs/` - 文档
  - `monitoring/` - 监控配置
  - 其他配置文件

- **🏷️ 技术栈标签**:
  - Python, Flask, Docker
  - AI, 自动化, API
  - 企业集成, 插件系统

---

## 🎯 最佳实践

### 1. 提交信息规范

```bash
# 好的提交信息
git commit -m "feat: 添加钉钉机器人集成功能"

git commit -m "fix: 修复API请求超时问题"

git commit -m "docs: 更新安装指南"

# 不好的提交信息
git commit -m "修改了一些东西"
git commit -m "fix bug"
```

### 2. 分支管理

- `main` - 主分支，稳定版本
- `develop` - 开发分支
- `feature/*` - 功能分支
- `hotfix/*` - 紧急修复分支

### 3. 定期备份

```bash
# 创建标签
git tag v1.0.0
git push origin v1.0.0
```

---

## 📞 获取帮助

### GitHub官方文档
- [创建仓库](https://docs.github.com/cn/repositories/creating-and-managing-repositories/creating-a-new-repository)
- [推送代码](https://docs.github.com/cn/get-started/importing-your-projects-to-github/importing-source-code-to-github/adding-locally-hosted-code-to-github)

### 常用命令速查

```bash
# 初始化仓库
git init

# 克隆仓库
git clone <仓库URL>

# 查看状态
git status

# 添加文件
git add .

# 提交变更
git commit -m "提交信息"

# 推送代码
git push origin main

# 拉取更新
git pull origin main

# 查看历史
git log --oneline
```

---

## 🎉 完成！

恭喜！你已经成功将AI Computer Brain项目上传到GitHub！

现在你的项目:
- ✅ 可以在GitHub上公开访问
- ✅ 可以邀请协作者一起开发
- ✅ 可以设置CI/CD自动测试
- ✅ 可以发布Release版本
- ✅ 可以接收社区贡献

开始你的开源之旅吧！🚀