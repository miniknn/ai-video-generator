# 🎬 AI Video Generator

一个功能强大的AI视频生成器，支持智能剧本解析、模型管理、系统诊断等功能。

## ✨ 主要功能

### 🎬 视频生成
- 多分辨率支持：720p, 1080p, 2K, 4K
- 质量选项：standard, high, ultra, premium
- 批量处理多个章节
- 自动角色提取

### 📝 智能剧本解析
- 自动识别章节格式
- 支持多种章节格式：
  - `第一章、第二章...`
  - `Chapter 1, Chapter 2...`
  - `1. 标题, 2. 标题...`
- 自动组织内容和章节
- 支持长剧本

### 🤖 模型管理
- 15+ API模型支持
- 本地模型下载（通过Ollama）
- HuggingFace模型集成
- 实时兼容性检查

### 🔍 系统诊断
- CPU/RAM/GPU检测
- 模型兼容性分析
- 详细错误日志
- 性能推荐

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置API密钥

```bash
cp .env.example .env
# 编辑.env文件，添加你的API密钥
```

### 启动应用

```bash
python3 ai_video_generator.py
```

访问：http://localhost:7863

## 📖 使用方法

### 1. AI助手对话
- 创建剧本、章节
- 生成角色
- 生成视频
- 使用系统命令：`/config`, `/logs`, `/check`, `/recommend`

### 2. 剧本编辑
- 粘贴剧本内容
- 点击"🚀 解析章节"
- 自动识别章节

### 3. 模型管理
- 选择API或本地模型
- 从HuggingFace检索模型
- 下载本地模型
- 检查兼容性

### 4. 系统诊断
- 查看系统配置
- 检查模型兼容性
- 查看错误日志
- 获取推荐模型

## 🔧 系统命令

在AI助手对话中使用：

- `/config` 或 `/system` - 查看系统配置
- `/logs` 或 `/log` - 查看错误日志
- `/check` 或 `/check-model` - 检查模型兼容性
- `/recommend` - 获取推荐模型
- `/clear-log` - 清空错误日志

## 📁 文件结构

```
ai-video-generator/
├── ai_video_generator.py  # 主程序
├── requirements.txt        # Python依赖
├── .env.example           # 配置模板
├── .env                   # 配置文件（需创建）
├── ai_video_generator.log        # 应用日志
├── ai_video_generator_errors.log  # 错误日志
└── README.md             # 本文件
```

## 🐛 故障排除

### AI无响应
1. 检查API密钥是否配置
2. 验证网络连接
3. 尝试切换到不同模型
4. 查看系统日志

### 模型下载失败
1. 确保Ollama已运行 (`ollama serve`)
2. 检查可用磁盘空间
3. 尝试较小的模型
4. 验证Ollama在localhost:11434运行

### 章节解析不工作
1. 确保章节遵循标准格式
2. 检查章节间是否有空行
3. 查看解析后的章节输出

### GPU未检测到
1. 安装PyTorch with CUDA支持
2. 验证GPU驱动
3. 检查CUDA兼容性

## 📚 更多信息

查看 [SKILL.md](SKILL.md) 了解详细使用说明。

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License
