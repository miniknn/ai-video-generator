---
name: ai-video-generator
description: "AI video generator - create videos from scripts with intelligent chapter parsing, model management, and system diagnostics. Use when: user wants to create AI videos, generate scripts with AI, manage models, or diagnose system issues."
homepage: https://github.com/openclaw/ai-video-generator
metadata: { "openclaw": { "emoji": "🎬", "requires": { "bins": ["python3", "curl", "gh"], "python_packages": ["gradio", "openai", "anthropic", "python-dotenv", "requests"] }, "github": { "repo": "openclaw/ai-video-generator", "workflow": ".github/workflows/push.yml" } } }
---

# AI Video Generator Skill

Create AI videos from scripts with intelligent features including chapter parsing, model management, and system diagnostics.

## When to Use

✅ **USE this skill when:**

- "Create a video from a script"
- "Generate AI video"
- "Parse script with chapters"
- "Manage AI models"
- "Check system compatibility"
- "Download local models"
- "Fix AI generation errors"

## When NOT to Use

❌ **DON'T use this skill when:**

- General video editing (use video-frames, video-cutter, etc.)
- Real-time video streaming
- Client-side video processing without AI
- Commercial video production workflows

## Usage

### Start the AI Video Generator

```bash
cd /home/mbsjsss/.npm-global/lib/node_modules/openclaw/skills/ai-video-generator
python3 ai_video_generator.py
```

Access at: http://localhost:7863

### Basic Features

1. **💬 AI Assistant**
   - Chat with AI to create scripts, chapters, and generate videos
   - Use system commands: `/config`, `/logs`, `/check`, `/recommend`, `/clear-log`
   - Select from API models (GPT-4, Claude 3.5, DeepSeek, Qwen) or local models

2. **📝 Script Editing**
   - Paste script content with automatic chapter recognition
   - Supports multiple chapter formats:
     - `第一章、第二章...`
     - `Chapter 1, Chapter 2...`
     - `1. Title, 2. Title...`
   - Auto-parse and organize chapters

3. **🤖 Model Management**
   - Select from 15+ API models (OpenAI, Anthropic, DeepSeek, Qwen)
   - Download local models via Ollama
   - Check model compatibility with your system
   - Fetch and search HuggingFace models

4. **🔍 System Diagnostics**
   - View system configuration (CPU, RAM, GPU)
   - Check model compatibility
   - View and clear error logs
   - Get AI model recommendations

### System Commands

Use these commands in AI Assistant chat:

- **`/config`** or **`/system`** - View system configuration
- **`/logs`** or **`/log`** - View error logs
- **`/check`** or **`/check-model`** - Check model compatibility
- **`/recommend`** - Get model recommendations
- **`/clear-log`** - Clear error logs

### Examples

**"Create a video from this script"**

1. Switch to "📝 Script Editing" tab
2. Paste script in the text box
3. Click "🚀 Parse Chapters"
4. Go to "🎬 Video Generation" tab
5. Select resolution (1080p, 720p, etc.)
6. Click "Generate Video"

**"Check if my computer can run Llama 3"**

```bash
# Method 1: In AI Assistant chat
/chat

# Method 2: In Model Management tab
Click "🔍 Check Compatibility"
```

**"Download Mistral model for Ollama"**

1. Switch to "🤖 Model Management" tab
2. Click "🌐 Fetch HuggingFace Models"
3. Select "Mistral" from dropdown
4. Choose "Ollama" as provider
5. Click "📥 Download Model"

**"Fix AI generation errors"**

1. In AI Assistant tab, click "📝 Error Logs"
2. Review error messages
3. Check `/config` for system requirements
4. Try recommended models from `/recommend`
5. Use `/clear-log` if needed

## Dependencies

Required Python packages:

```bash
pip install gradio openai anthropic python-dotenv requests
```

Optional (for GPU support):

```bash
pip install torch psutil
```

System dependencies:

- Python 3.8+
- pip package manager
- curl (for model fetching)

## Configuration

Set API keys in `.env` file:

```
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
OPENAI_MODEL=gpt-4o-mini
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
DEFAULT_MODEL=gpt-4o-mini
```

## Features

### 🎬 Video Generation
- Multiple resolutions: 720p, 1080p, 2K, 4K
- Quality options: standard, high, ultra, premium
- Batch processing for multiple chapters
- Automatic character extraction

### 📝 Smart Script Parsing
- Multi-format chapter detection
- Automatic content organization
- Chapter and content separation
- Support for long scripts

### 🤖 Model Management
- 15+ API models supported
- Local model download via Ollama
- HuggingFace model integration
- Real-time compatibility checking

### 🔍 System Diagnostics
- CPU/RAM/GPU detection
- Model compatibility analysis
- Detailed error logging
- Performance recommendations

## Troubleshooting

**"AI not responding"**
1. Check if API key is configured
2. Verify internet connection
3. Try switching to a different model
4. Check system logs

**"Model download fails"**
1. Ensure Ollama is running (`ollama serve`)
2. Check available disk space
3. Try a smaller model first
4. Verify Ollama is running on localhost:11434

**"Chapter parsing doesn't work"**
1. Make sure chapters follow standard formats
2. Check for empty lines between chapters
3. Try the "Advanced Parsing" feature
4. Review parsed chapters in the output

**"GPU not detected"**
1. Install PyTorch with CUDA support
2. Verify GPU drivers are installed
3. Check CUDA compatibility

## Files

- `ai_video_generator.py` - Main application
- `.env` - Configuration (create from template)
- `ai_video_generator.log` - Application logs
- `ai_video_generator_errors.log` - Error logs

## Quick Start

```bash
# 1. Install dependencies
pip install gradio openai anthropic python-dotenv requests

# 2. Start the application
python3 ai_video_generator.py

# 3. Open browser
# Navigate to http://localhost:7863
```

## Advanced Usage

### Using as a Service

For production use, consider:

- Running behind a reverse proxy (Nginx)
- Adding authentication
- Using environment variables for API keys
- Running as a systemd service
- Containerizing with Docker

### Custom Models

Add custom models to the `OPENAI_MODELS`, `LOCAL_MODELS`, or `HF_MODELS` lists in `ai_video_generator.py`.

### Integration with Other Tools

- Use script output for other AI workflows
- Integrate with video editing tools
- Combine with character generation modules
- Extend with custom video generation pipelines

## Support

For issues and contributions, visit:
- GitHub: https://github.com/openclaw/ai-video-generator
- Issues: Report bugs and request features

## Version

Current version: 2.0.0
Last updated: 2026-02-25

## License

This skill is open-source and available under the MIT License.
