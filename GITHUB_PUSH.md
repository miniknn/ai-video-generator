# 如何推送到GitHub

## 方法1：手动创建GitHub仓库并推送

### 步骤：

1. **登录GitHub创建仓库**
   - 访问 https://github.com/new
   - 仓库名：`ai-video-generator`
   - 设置为Public或Private
   - 不要初始化README、.gitignore或license
   - 点击"Create repository"

2. **复制仓库URL**
   ```
   https://github.com/你的用户名/ai-video-generator.git
   ```

3. **添加远程仓库**
   ```bash
   cd /home/mbsjsss/.npm-global/lib/node_modules/openclaw/skills/ai-video-generator
   git remote add origin https://github.com/你的用户名/ai-video-generator.git
   ```

4. **推送到GitHub**
   ```bash
   git branch -M main
   git push -u origin main
   ```

## 方法2：使用GitHub CLI（如果可用）

1. **登录GitHub**
   ```bash
   gh auth login
   ```

2. **创建仓库**
   ```bash
   cd /home/mbsjsss/.npm-global/lib/node_modules/openclaw/skills/ai-video-generator
   gh repo create ai-video-generator --public --source=. --remote=origin --description="AI Video Generator" --confirm
   ```

3. **推送代码**
   ```bash
   git push -u origin main
   ```

## 验证推送成功

访问 https://github.com/你的用户名/ai-video-generator 应该能看到：

- ✅ ai_video_generator.py
- ✅ SKILL.md
- ✅ README.md
- ✅ requirements.txt
- ✅ .env.example
- ✅ LICENSE
- ✅ .gitignore

## 后续更新

```bash
# 修改代码后
git add .
git commit -m "Update: your message"
git push
```
