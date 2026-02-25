# 🚀 GitHub 自动上传设置指南

## 方法1：使用自动推送脚本（推荐）

### 1. 登录GitHub CLI

```bash
cd /home/mbsjsss/.npm-global/lib/node_modules/openclaw/skills/ai-video-generator
gh auth login
```

### 2. 运行推送脚本

```bash
bash scripts/push-to-github.sh
```

这个脚本会自动：
- ✅ 检查GitHub CLI是否安装
- ✅ 验证登录状态
- ✅ 创建GitHub仓库（如果不存在）
- ✅ 配置git远程仓库
- ✅ 推送代码到GitHub

### 3. 访问你的仓库

推送成功后，访问：
```
https://github.com/YOUR_USERNAME/ai-video-generator
```

## 方法2：手动推送

### 1. 创建GitHub仓库

访问 https://github.com/new 并创建：
- **仓库名**：`ai-video-generator`
- **描述**：AI Video Generator - Create videos from scripts with intelligent chapter parsing, model management, and system diagnostics
- **可见性**：Public（推荐）

### 2. 复制仓库URL

```
https://github.com/YOUR_USERNAME/ai-video-generator.git
```

### 3. 配置远程仓库

```bash
cd /home/mbsjsss/.npm-global/lib/node_modules/openclaw/skills/ai-video-generator
git remote add origin https://github.com/YOUR_USERNAME/ai-video-generator.git
```

### 4. 推送代码

```bash
git branch -M main
git push -u origin main
```

## 方法3：使用GitHub Actions（自动化）

### 启用GitHub Actions

1. 进入你的GitHub仓库
2. 点击 `Actions` 标签
3. 启用 `GitHub Actions`（如果需要）

### 自动化功能

你的仓库包含 `.github/workflows/push.yml` 工作流，会在以下情况自动执行：

- ✅ 推送到 `main` 或 `master` 分支
- ✅ 手动触发 (`workflow_dispatch`)
- ✅ 自动创建Release（当创建tag时）
- ✅ 自动创建Pull Request（当推送到其他分支时）

## 验证上传成功

访问你的GitHub仓库，应该能看到：

### 📁 文件列表
- ✅ `ai_video_generator.py`
- ✅ `SKILL.md`
- ✅ `README.md`
- ✅ `requirements.txt`
- ✅ `.env.example`
- ✅ `LICENSE`
- ✅ `.gitignore`
- ✅ `package.json`
- ✅ `.github/workflows/push.yml`

### ✨ Actions
在 `Actions` 标签页，可以看到：
- ✅ Workflow运行历史
- ✅ 自动化的推送和部署

## 后续维护

### 更新代码后

```bash
# 添加更改
git add .

# 提交更改
git commit -m "Update: your message"

# 推送到GitHub
git push
```

### 创建新版本

```bash
# 创建tag
git tag -a v2.1.0 -m "Version 2.1.0"

# 推送tag
git push origin v2.1.0
```

这会自动触发GitHub Actions创建Release。

## 🎯 推荐配置

### 环境变量（可选）

在GitHub仓库设置中配置以下环境变量：

```bash
# 在 GitHub Repository Settings > Secrets and variables > Actions
# 添加以下secrets（如果需要）
GITHUB_TOKEN  # 自动提供，不需要手动配置
```

### 仓库设置

建议配置：

- ✅ **Description**: AI Video Generator skill for OpenClaw
- ✅ **Topics**: ai, video-generation, gradio, openclaw, python
- ✅ **License**: MIT License
- ✅ **Wiki**: 可以创建使用文档
- ✅ **Discussions**: 启用社区讨论

## 📚 获取帮助

- GitHub Issues: https://github.com/openclaw/ai-video-generator/issues
- GitHub Discussions: https://github.com/openclaw/ai-video-generator/discussions
- OpenClaw Discord: https://discord.com/invite/clawd

## ✅ 快速检查清单

在推送前，确认：

- [ ] 所有文件已创建
- [ ] SKILL.md包含完整的描述
- [ ] README.md清晰易懂
- [ ] 代码已测试运行
- [ ] API密钥已添加到.env.example
- [ ] license文件已包含

## 🎉 完成！

现在你的AI视频生成器skill已经成功上传到GitHub！

分享你的技能：
```
https://github.com/YOUR_USERNAME/ai-video-generator
```

支持者可以：
- ⭐ Star the repository
- 🍴 Fork to your account
- 📝 Create issues and pull requests
- 📢 Share with the community
