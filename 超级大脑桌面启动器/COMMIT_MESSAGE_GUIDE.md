# 📝 Git提交信息填写指南

## 🎯 为什么提交信息很重要？

良好的提交信息可以：
- ✅ 让其他开发者快速了解变更内容
- ✅ 帮助追踪项目发展历史
- ✅ 便于代码审查和问题排查
- ✅ 生成清晰的变更日志

## 📋 提交信息格式

### 推荐格式：类型 + 简述

```
类型: 简要描述变更内容
```

### 常用类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新功能 | `feat: 添加钉钉机器人集成功能` |
| `fix` | 修复bug | `fix: 修复API请求超时问题` |
| `docs` | 文档更新 | `docs: 更新安装指南` |
| `style` | 代码格式调整 | `style: 格式化Python代码` |
| `refactor` | 代码重构 | `refactor: 重构任务管理模块` |
| `test` | 测试相关 | `test: 添加API接口测试` |
| `chore` | 构建/工具配置 | `chore: 更新依赖版本` |
| `perf` | 性能优化 | `perf: 优化数据库查询性能` |

## 💡 AI Computer Brain项目提交信息示例

### 初始提交
```
Initial commit: AI Computer Brain desktop automation system
```

### 功能开发
```
feat: 实现豆包API自然语言处理接口
feat: 添加多模态文件处理功能（图片/文档/视频）
feat: 集成钉钉企业机器人Webhook
feat: 实现插件系统架构
feat: 添加工作流引擎支持
feat: 集成审计日志功能
```

### 修复问题
```
fix: 修复Flask路由冲突问题
fix: 解决Docker容器内存泄漏
fix: 修复文件上传大小限制bug
fix: 解决并发任务死锁问题
```

### 文档更新
```
docs: 添加详细的API文档
docs: 创建部署和运维指南
docs: 编写用户使用手册
docs: 添加故障排除指南
```

### 测试相关
```
test: 添加单元测试覆盖核心功能
test: 集成测试API端点
test: 端到端测试工作流执行
```

### 配置和工具
```
chore: 配置Docker多阶段构建
chore: 添加GitHub Actions CI/CD
chore: 更新Python依赖到最新版本
chore: 配置日志轮转和监控
```

## 🔍 详细填写指南

### 1. 保持简洁明了
- **长度控制**：50字符以内为佳
- **首字母大写**：每个单词首字母大写
- **动词开头**：使用主动语态

### 2. 具体描述变更
❌ 不好的示例：
```
修改了一些代码
修复bug
更新文档
```

✅ 好的示例：
```
feat: 添加用户会话管理功能
fix: 修复登录时密码验证错误
docs: 补充API接口使用说明
```

### 3. 包含上下文信息
对于复杂变更，可以添加更多细节：
```
feat: 实现智能错误修复模块

- 添加错误模式识别
- 实现自动修复建议
- 支持用户确认修复方案
```

## 🚀 快速填写模板

### 针对AI Computer Brain项目

**核心功能**
```
feat: 实现[具体功能名称]
fix: 修复[问题描述]
docs: [文档类型][文档名称]
```

**具体场景**
```
# AI功能
feat: 集成豆包API对话接口
feat: 添加多模态内容解析

# 自动化功能
feat: 实现文件批量操作
feat: 添加系统监控面板

# 企业集成
feat: 支持钉钉消息推送
feat: 添加飞书Webhook集成

# 系统架构
feat: 重构插件加载机制
feat: 优化任务调度算法
```

## ⚡ 脚本使用方法

### 方法1：使用批处理脚本
```cmd
upload_to_github.bat
```
脚本会询问：`是否自定义提交信息? (y/n, 默认: n):`

选择 `y` 然后输入你的提交信息。

### 方法2：使用PowerShell脚本
```powershell
# 使用默认信息
.\github_upload.ps1 -RepoUrl "https://github.com/username/repo.git"

# 自定义提交信息
.\github_upload.ps1 -RepoUrl "https://github.com/username/repo.git" -CommitMessage "feat: 添加新功能模块"
```

### 方法3：手动Git命令
```bash
# 添加文件
git add .

# 提交时指定信息
git commit -m "feat: 实现智能文件分类功能"

# 推送到GitHub
git push origin main
```

## 🎨 最佳实践

### 1. 及时提交
- 功能完成后立即提交
- 不要积累太多变更再提交

### 2. 逻辑分组
- 相关变更放在一起提交
- 不同功能分开提交

### 3. 描述准确
- 准确描述实际做的变更
- 避免使用模糊的词语

### 4. 团队协作
- 与团队成员讨论提交信息规范
- 保持一致的格式风格

## 🔧 工具和技巧

### 使用Git别名
```bash
# 设置快捷别名
git config --global alias.ci "commit -m"
git config --global alias.st "status"

# 使用别名
git ci "feat: 添加新功能"
```

### 使用编辑器编辑提交信息
```bash
# 使用默认编辑器编辑
git commit

# 或者指定编辑器
git commit -e
```

### 查看提交历史
```bash
# 查看最近提交
git log --oneline -5

# 查看某个文件的提交历史
git log --oneline -- src/main.py
```

## ❓ 常见问题

### Q: 提交信息写错了怎么办？
```bash
# 修改最后一次提交信息
git commit --amend -m "新的提交信息"

# 如果已推送，需要强制推送
git push --force-with-lease origin main
```

### Q: 如何写好技术性变更的提交信息？
- 说明变更的目的和影响
- 提及相关的issue或PR
- 描述测试或验证方式

### Q: 中英文混用怎么办？
建议使用英文提交信息，便于国际化协作：
```
feat: Implement intelligent file classification feature
fix: Resolve API timeout issue in batch processing
```

---

## 📚 参考资料

- [Conventional Commits](https://www.conventionalcommits.org/) - 约定式提交规范
- [Angular提交信息规范](https://github.com/angular/angular/blob/main/CONTRIBUTING.md#commit)
- [Git最佳实践](https://git-scm.com/book/zh/v2/Git-工具-重写历史)

---

记住：**好的提交信息是项目维护的重要组成部分**！🎯