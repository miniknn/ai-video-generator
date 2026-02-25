#!/usr/bin/env python3
"""
AI视频生成器 - 完整的视频生成流程
"""

import os
import sys
import re
import json
import logging
import traceback
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests
from concurrent.futures import ThreadPoolExecutor
import platform
import multiprocessing

# 尝试导入torch，如果失败则继续（GPU功能将不可用）
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None

import gradio as gr
from openai import OpenAI
from anthropic import Anthropic
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_video_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ModelManager:
    """模型管理器 - 支持API和本地模型"""

    # 常见API模型列表
    OPENAI_MODELS = [
        {"name": "gpt-4o", "provider": "OpenAI", "type": "api"},
        {"name": "gpt-4o-mini", "provider": "OpenAI", "type": "api"},
        {"name": "gpt-4-turbo", "provider": "OpenAI", "type": "api"},
        {"name": "gpt-3.5-turbo", "provider": "OpenAI", "type": "api"},
        {"name": "claude-3-5-sonnet-20241022", "provider": "Anthropic", "type": "api"},
        {"name": "claude-3-opus-20240229", "provider": "Anthropic", "type": "api"},
        {"name": "claude-3-haiku-20240307", "provider": "Anthropic", "type": "api"},
        {"name": "deepseek-chat", "provider": "DeepSeek", "type": "api"},
        {"name": "deepseek-coder", "provider": "DeepSeek", "type": "api"},
        {"name": "qwen-turbo", "provider": "Qwen", "type": "api"},
        {"name": "qwen-plus", "provider": "Qwen", "type": "api"},
        {"name": "qwen-max", "provider": "Qwen", "type": "api"},
    ]

    # 常见本地模型列表（Ollama等）
    LOCAL_MODELS = [
        {"name": "llama2", "provider": "Ollama", "type": "local"},
        {"name": "llama3", "provider": "Ollama", "type": "local"},
        {"name": "mistral", "provider": "Ollama", "type": "local"},
        {"name": "codellama", "provider": "Ollama", "type": "local"},
        {"name": "vicuna", "provider": "Ollama", "type": "local"},
        {"name": "gemma", "provider": "Ollama", "type": "local"},
        {"name": "yi", "provider": "Ollama", "type": "local"},
        {"name": "command-r", "provider": "Ollama", "type": "local"},
        {"name": "command-r-plus", "provider": "Ollama", "type": "local"},
        {"name": "qwen2.5:7b", "provider": "Ollama", "type": "local"},
        {"name": "qwen2.5:14b", "provider": "Ollama", "type": "local"},
        {"name": "qwen2.5:32b", "provider": "Ollama", "type": "local"},
        {"name": "deepseek-coder:6.7b", "provider": "Ollama", "type": "local"},
        {"name": "deepseek-coder:33b", "provider": "Ollama", "type": "local"},
        {"name": "neural-chat", "provider": "Ollama", "type": "local"},
        {"name": "wizardlm2", "provider": "Ollama", "type": "local"},
    ]

    # HuggingFace热门模型
    HF_MODELS = [
        {"name": "meta-llama/Llama-2-7b-chat-hf", "provider": "HuggingFace", "type": "download"},
        {"name": "meta-llama/Llama-3-8B-Instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "meta-llama/Meta-Llama-3-70B-Instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "microsoft/Phi-3-medium-4k-instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "mistralai/Mistral-7B-Instruct-v0.2", "provider": "HuggingFace", "type": "download"},
        {"name": "Qwen/Qwen2-7B-Instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "Qwen/Qwen2.5-7B-Instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "deepseek-ai/deepseek-coder-33b-instruct", "provider": "HuggingFace", "type": "download"},
        {"name": "THUDM/glm-4-9b-chat", "provider": "HuggingFace", "type": "download"},
    ]

    def __init__(self):
        self.current_model = os.getenv("DEFAULT_MODEL", "gpt-4o-mini")
        self.model_type = "api"  # api, local, download
        self.api_key = None
        self.api_base = None

    def detect_model_type(self, model_name: str) -> str:
        """检测模型类型"""
        if model_name in [m["name"] for m in self.LOCAL_MODELS]:
            return "local"
        elif model_name in [m["name"] for m in self.OPENAI_MODELS]:
            return "api"
        elif model_name in [m["name"] for m in self.HF_MODELS]:
            return "download"
        return "api"

    def get_available_models(self) -> List[Dict]:
        """获取所有可用模型"""
        return {
            "API模型": self.OPENAI_MODELS,
            "本地模型": self.LOCAL_MODELS,
            "下载模型": self.HF_MODELS
        }

    def fetch_hf_models(self, search_query: str = "") -> List[Dict]:
        """从HuggingFace检索模型"""
        url = "https://huggingface.co/api/models"
        headers = {
            "Accept": "application/json",
            "User-Agent": "AI-Video-Generator/1.0"
        }

        try:
            # 搜索HuggingFace模型
            if search_query:
                response = requests.get(
                    f"{url}?search={search_query}",
                    headers=headers,
                    timeout=10
                )
            else:
                # 获取热门模型
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=10
                )

            if response.status_code == 200:
                results = response.json()
                # 筛选聊天模型
                models = []
                for repo in results.get("objectList", [])[:50]:
                    name = repo.get("id", "")
                    author = repo.get("author", "")
                    downloads = repo.get("downloads", 0)

                    # 筛选热门聊天模型
                    if any(keyword in name.lower() for keyword in ["chat", "instruct", "v1.5"]):
                        models.append({
                            "name": name,
                            "author": author,
                            "provider": "HuggingFace",
                            "type": "download",
                            "downloads": downloads,
                            "stars": repo.get("thumbsUp", 0)
                        })

                return sorted(models, key=lambda x: x.get("downloads", 0), reverse=True)

        except Exception as e:
            print(f"检索HuggingFace模型失败: {e}")
            self.log_error("HuggingFace检索失败", str(e))

        return []

    def get_system_config(self) -> Dict:
        """获取系统配置"""
        try:
            config = {
                "os": platform.system(),
                "os_version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": sys.version,
                "cpu_cores": multiprocessing.cpu_count(logical=False),
                "cpu_cores_logical": multiprocessing.cpu_count(logical=True),
                "memory_gb": round(self._get_memory_gb(), 2),
                "gpu_available": False,
                "gpu_info": {},
                "torch_available": TORCH_AVAILABLE,
            }

            # 检测GPU（仅在torch可用时）
            if TORCH_AVAILABLE and torch.cuda.is_available():
                config["gpu_available"] = True
                config["gpu_info"] = {
                    "device_count": torch.cuda.device_count(),
                    "current_device": torch.cuda.current_device() if torch.cuda.device_count() > 0 else None,
                    "device_name": torch.cuda.get_device_name(0) if torch.cuda.device_count() > 0 else None,
                    "device_capability": torch.cuda.get_device_capability(0) if torch.cuda.device_count() > 0 else None,
                    "total_memory_gb": round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 3), 2),
                }
                logger.info(f"检测到GPU: {config['gpu_info']['device_name']}, 显存: {config['gpu_info']['total_memory_gb']}GB")
            else:
                if not TORCH_AVAILABLE:
                    logger.info("PyTorch未安装，GPU功能不可用")
                else:
                    logger.info("未检测到GPU，将使用CPU")

            return config

        except Exception as e:
            logger.error(f"获取系统配置失败: {e}")
            return {
                "error": f"获取系统配置失败: {str(e)}",
                "os": platform.system(),
                "cpu_cores": multiprocessing.cpu_count(logical=False),
                "cpu_cores_logical": multiprocessing.cpu_count(logical=True),
                "memory_gb": round(self._get_memory_gb(), 2),
            }

    def _get_memory_gb(self) -> float:
        """获取内存大小（GB）"""
        try:
            import resource
            # 获取系统内存（字节）
            total_memory = resource.getrlimit(resource.RLIMIT_AS)[1]
            if total_memory == resource.RLIM_INFINITY:
                # 如果获取失败，返回一个默认值
                return 8.0  # 默认8GB
            return total_memory / (1024 ** 3)
        except:
            # 如果获取失败，返回一个默认值
            return 8.0  # 默认8GB

    def get_recommendations(self, system_config: Dict) -> List[Dict]:
        """根据系统配置推荐合适的模型"""
        recommendations = []

        try:
            # CPU配置
            cpu_cores = system_config.get("cpu_cores", 0)
            cpu_cores_logical = system_config.get("cpu_cores_logical", 0)
            memory_gb = system_config.get("memory_gb", 0)
            has_gpu = system_config.get("gpu_available", False)
            gpu_memory_gb = system_config.get("gpu_info", {}).get("total_memory_gb", 0) if has_gpu else 0

            logger.info(f"系统配置: CPU={cpu_cores}核, 逻辑CPU={cpu_cores_logical}核, 内存={memory_gb}GB, GPU={has_gpu}")

            # 根据配置推荐模型
            if has_gpu:
                # 有GPU - 推荐大模型
                recommendations.extend([
                    {"model": "llama3", "reason": "Llama 3支持GPU加速，推理速度快", "difficulty": "中等"},
                    {"model": "deepseek-coder:33b", "reason": "大参数量，代码和推理能力强", "difficulty": "高"},
                    {"model": "qwen2.5:32b", "reason": "中文能力优秀，支持GPU加速", "difficulty": "高"},
                    {"model": "mistral", "reason": "轻量级大模型，推理效率高", "difficulty": "中等"},
                ])
            else:
                # 无GPU - 推荐小模型
                if memory_gb >= 32:
                    # 32GB+内存 - 可以运行中等大小模型
                    recommendations.extend([
                        {"model": "llama2", "reason": "轻量级，适合CPU推理", "difficulty": "低"},
                        {"model": "mistral", "reason": "性能优秀，内存占用低", "difficulty": "低"},
                        {"model": "deepseek-coder:6.7b", "reason": "代码能力强，占用内存适中", "difficulty": "低"},
                        {"model": "vicuna", "reason": "开源社区流行，社区支持好", "difficulty": "低"},
                    ])
                elif memory_gb >= 16:
                    # 16-32GB内存
                    recommendations.extend([
                        {"model": "llama2", "reason": "轻量级，适合CPU推理", "difficulty": "低"},
                        {"model": "mistral", "reason": "性能优秀，内存占用低", "difficulty": "低"},
                        {"model": "gemma", "reason": "Google开源，内存占用小", "difficulty": "低"},
                    ])
                else:
                    # <16GB内存 - 只推荐非常小的模型
                    recommendations.extend([
                        {"model": "llama2", "reason": "最小参数量，适合低配电脑", "difficulty": "低"},
                        {"model": "mistral", "reason": "非常轻量，推理速度快", "difficulty": "低"},
                        {"model": "codellama", "reason": "代码优化，占用内存少", "difficulty": "低"},
                    ])

            logger.info(f"生成推荐: {len(recommendations)}个推荐模型")
            return recommendations

        except Exception as e:
            logger.error(f"生成推荐失败: {e}")
            return [{"model": "llama2", "reason": "默认推荐", "difficulty": "低"}]

    def check_model_compatibility(self, model_name: str, system_config: Dict) -> Dict:
        """检查模型是否兼容当前系统"""
        result = {
            "compatible": False,
            "reason": "",
            "requirements": {
                "min_cpu_cores": 1,
                "min_memory_gb": 8,
                "min_gpu": False,
                "recommended_gpu_memory": 0,
            },
            "suggestion": ""
        }

        try:
            # 根据模型名称判断需求
            if model_name in ["llama2", "codellama", "vicuna", "mistral", "gemma"]:
                result["requirements"] = {
                    "min_cpu_cores": 4,
                    "min_memory_gb": 8,
                    "min_gpu": False,
                    "recommended_gpu_memory": 0,
                }
                result["reason"] = "这些模型参数量较小，适合大多数电脑"
                result["compatible"] = True

            elif model_name in ["llama3", "deepseek-coder:6.7b", "deepseek-coder:33b"]:
                result["requirements"] = {
                    "min_cpu_cores": 8,
                    "min_memory_gb": 16,
                    "min_gpu": False,
                    "recommended_gpu_memory": 0,
                }
                result["reason"] = "中等参数量，建议8核CPU和16GB+内存"

            elif model_name in ["qwen2.5:32b", "command-r-plus", "gemma2"]:
                result["requirements"] = {
                    "min_cpu_cores": 16,
                    "min_memory_gb": 32,
                    "min_gpu": True,
                    "recommended_gpu_memory": 8,
                }
                if TORCH_AVAILABLE:
                    result["reason"] = "大参数量，强烈建议GPU和32GB+内存"
                else:
                    result["reason"] = "大参数量，强烈建议32GB+内存（GPU检测不可用）"

            else:
                result["reason"] = "未知的模型，请确保模型已下载"
                result["compatible"] = False

            # 检查实际配置
            cpu_cores = system_config.get("cpu_cores", 0)
            memory_gb = system_config.get("memory_gb", 0)
            has_gpu = system_config.get("gpu_available", False)
            gpu_memory_gb = system_config.get("gpu_info", {}).get("total_memory_gb", 0) if has_gpu else 0

            # 评估兼容性
            cpu_ok = cpu_cores >= result["requirements"]["min_cpu_cores"]
            memory_ok = memory_gb >= result["requirements"]["min_memory_gb"]

            if cpu_ok and memory_ok:
                if result["requirements"]["min_gpu"]:
                    if has_gpu and gpu_memory_gb >= result["requirements"]["recommended_gpu_memory"]:
                        result["compatible"] = True
                        result["reason"] = f"✅ 配置满足要求！CPU: {cpu_cores}核, 内存: {memory_gb}GB, GPU: {gpu_memory_gb}GB"
                        result["suggestion"] = "你的配置非常适合运行此模型！"
                    else:
                        result["compatible"] = True  # 有GPU最好，没有也可以运行
                        result["reason"] = f"⚠️ 推荐GPU但你的配置：CPU: {cpu_cores}核, 内存: {memory_gb}GB, GPU: {'支持' if has_gpu else '不支持'}"
                        result["suggestion"] = "虽然推荐GPU，但你的配置也可以运行此模型，只是速度可能较慢"
                else:
                    result["compatible"] = True
                    result["reason"] = f"✅ 配置满足要求！CPU: {cpu_cores}核, 内存: {memory_gb}GB"
                    result["suggestion"] = "你的配置非常适合运行此模型！"
            else:
                result["compatible"] = False
                result["reason"] = f"❌ 配置不足！需要至少 {result['requirements']['min_cpu_cores']}核CPU和{result['requirements']['min_memory_gb']}GB内存"

                if not cpu_ok:
                    result["suggestion"] = f"你的CPU只有{cpu_cores}核，推荐至少{result['requirements']['min_cpu_cores']}核"
                if not memory_ok:
                    result["suggestion"] += f", 内存只有{memory_gb}GB，推荐至少{result['requirements']['min_memory_gb']}GB"

            return result

        except Exception as e:
            logger.error(f"检查模型兼容性失败: {e}")
            return {
                "compatible": False,
                "reason": f"检查失败: {str(e)}",
                "requirements": {},
                "suggestion": "无法自动检测，请手动检查配置"
            }

    def log_error(self, error_type: str, error_message: str, context: Dict = None):
        """记录错误日志"""
        log_entry = {
            "timestamp": logging.Formatter().formatTime(logging.Formatter()),
            "error_type": error_type,
            "message": error_message,
            "context": context or {},
            "traceback": traceback.format_exc()
        }

        # 写入日志文件
        with open('ai_video_generator_errors.log', 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')

        logger.error(f"[{error_type}] {error_message}")
        if context:
            logger.error(f"Context: {context}")

    def log_info(self, message: str, context: Dict = None):
        """记录信息日志"""
        log_entry = {
            "timestamp": logging.Formatter().formatTime(logging.Formatter()),
            "message": message,
            "context": context or {}
        }

        with open('ai_video_generator.log', 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')

        logger.info(message)
        if context:
            logger.debug(f"Context: {context}")

    def get_error_logs(self, limit: int = 100) -> List[Dict]:
        """获取错误日志"""
        error_logs = []
        try:
            if os.path.exists('ai_video_generator_errors.log'):
                with open('ai_video_generator_errors.log', 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    error_logs = [json.loads(line) for line in lines[-limit:]]
        except Exception as e:
            logger.error(f"读取错误日志失败: {e}")

        return error_logs

    def download_model(self, model_name: str, provider: str = "Ollama") -> Dict:
        """下载模型"""
        try:
            if provider == "Ollama":
                return self._download_ollama_model(model_name)
            elif provider == "HuggingFace":
                return self._download_hf_model(model_name)
            else:
                return {
                    "success": False,
                    "message": f"不支持的下载提供商: {provider}"
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"下载失败: {e}"
            }

    def _download_ollama_model(self, model_name: str) -> Dict:
        """通过Ollama下载模型"""
        try:
            # 检查Ollama是否运行
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code != 200:
                return {
                    "success": False,
                    "message": "Ollama服务未运行，请先启动Ollama"
                }

            # 拉取模型
            pull_url = "http://localhost:11434/api/pull"
            payload = {"name": model_name}

            with requests.Session() as session:
                response = session.post(pull_url, json=payload, stream=True, timeout=120)

                if response.status_code == 200:
                    for line in response.iter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                progress = data.get("status", "")
                                if "success" in data:
                                    return {
                                        "success": True,
                                        "message": f"模型下载完成: {model_name}"
                                    }
                            except json.JSONDecodeError:
                                pass

                    return {
                        "success": False,
                        "message": "下载完成但未返回成功状态"
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Ollama下载失败: {response.text}"
                    }
        except Exception as e:
            return {
                "success": False,
                "message": f"Ollama下载失败: {e}"
            }

    def _download_hf_model(self, model_name: str) -> Dict:
        """从HuggingFace下载模型"""
        try:
            # 下载到本地
            download_url = f"https://huggingface.co/{model_name}/resolve/main"

            # 这里只是示例，实际需要使用git lfs或huggingface_hub库
            return {
                "success": False,
                "message": "HuggingFace下载需要使用huggingface_hub库，请使用Ollama方式下载"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"HuggingFace下载失败: {e}"
            }


class ScriptParser:
    """剧本解析器 - 识别章节和内容"""

    # 章节标题正则模式
    CHAPTER_PATTERNS = [
        r'^第[一二三四五六七八九十百千0-9]+章\s+',  # 第一章、第一章
        r'^Chapter\s+\d+',  # Chapter 1
        r'^\d+\.\s+',  # 1. 标题
        r'^([A-Z][a-z]+\s*)+\d+\.\s+',  # Part I, Section 1
    ]

    def __init__(self):
        self.chapters = []
        self.content = []

    def parse_text(self, text: str) -> Tuple[List[Dict], str]:
        """解析文本，识别章节和内容"""
        self.chapters = []
        self.content = []

        lines = text.split('\n')
        current_chapter = None
        current_content = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检查是否是章节标题
            is_chapter = False
            chapter_num = None

            for pattern in self.CHAPTER_PATTERNS:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    # 提取章节号
                    if pattern.startswith('^第'):
                        chapter_num = re.findall(r'\d+', line)[0]

                    # 保存当前章节
                    if current_chapter:
                        self.chapters.append(current_chapter)
                    else:
                        current_chapter = {
                            "number": chapter_num,
                            "title": line,
                            "content": ""
                        }

                    current_content = []
                    is_chapter = True
                    break

            if is_chapter:
                continue

            # 如果在章节内
            if current_chapter:
                current_content.append(line)
                current_chapter["content"] = '\n'.join(current_content)
            else:
                # 保存为纯内容
                self.content.append(line)

        # 保存最后一个章节
        if current_chapter:
            self.chapters.append(current_chapter)

        # 返回解析结果
        return self.chapters, '\n'.join(self.content) if not self.chapters else self.chapters[0]["content"]

    def parse_paste(self, paste_text: str) -> Tuple[List[Dict], str]:
        """解析粘贴的文本"""
        if not paste_text.strip():
            return [], "请输入或粘贴剧本内容"

        # 先尝试按章节解析
        chapters, content = self.parse_text(paste_text)

        if chapters:
            return chapters, f"成功识别 {len(chapters)} 个章节"
        else:
            # 没有识别到章节，作为普通内容
            return [], f"未识别到章节，已保存为普通内容\n\n{paste_text[:500]}..."


# 导入项目模块
sys.path.insert(0, str(Path(__file__).parent))

from workflow import VideoGenerator
from script_manager import ScriptManager
from character_generator import CharacterGenerator
from hd_video_generator import HDVideoGenerator, Resolution, Quality


class AIVideoGenerator:
    """AI视频生成器核心"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.video_gen = VideoGenerator()
        self.script_manager = ScriptManager()
        self.character_generator = CharacterGenerator()
        self.hd_generator = HDVideoGenerator(Resolution.FULL_HD_1080P)

        # 加载配置
        load_dotenv()
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

    def create_new_script(self, title: str, description: str, genre: str) -> str:
        """创建新剧本"""
        return self.script_manager.create_script(title, description, genre)

    def get_all_scripts(self) -> List[Dict]:
        """获取所有剧本"""
        return self.script_manager.get_all_scripts()

    def create_chapter(
        self,
        script_id: str,
        title: str,
        content: str,
        scene_description: str = ""
    ) -> str:
        """创建章节"""
        return self.script_manager.create_chapter(script_id, title, content, scene_description)

    def generate_characters_from_chapter(
        self,
        script_id: str,
        chapter_content: str
    ) -> Dict:
        """根据章节内容生成角色"""
        # 创建虚拟章节对象
        chapter = {
            "id": f"temp_{os.urandom(4).hex()}",
            "sequence": 1,
            "content": chapter_content
        }

        characters = self.character_generator.generate_characters_from_chapters(
            script_id,
            [chapter]
        )

        return characters

    def generate_video_from_script(
        self,
        script_id: str,
        resolution: str,
        quality: str,
        chapters: List[Dict]
    ) -> Dict:
        """根据剧本生成视频"""
        # 1. 生成角色
        characters = self.character_generator.generate_characters_from_chapters(
            script_id,
            chapters
        )

        # 2. 为每个章节创建分镜
        shots = []
        for chapter in chapters:
            shot = {
                "prompt": chapter.get('content', '')[:200],
                "duration": 10,
                "character_ids": list(characters.keys())[:2]  # 只取前2个角色
            }
            shots.append(shot)

        # 3. 生成视频
        output_path = f"output_{script_id}.mp4"

        result = self.hd_generator.generate_video_from_scenes(
            scenes=shots,
            output_path=output_path,
            quality=Quality.HIGH,
            resolution=Resolution.FULL_HD_1080P
        )

        return {
            "success": result["success"],
            "output_path": result.get("output_path", ""),
            "resolution": result.get("resolution", ""),
            "fps": result.get("fps", 0),
            "duration": result.get("duration", 0),
            "characters_count": len(characters)
        }


class AIEditorChat:
    """AI对话"""

    def __init__(self, generator: AIVideoGenerator, model_manager: ModelManager):
        self.generator = generator
        self.model_manager = model_manager
        self.conversation_history = []

    def get_context(self) -> str:
        """获取对话上下文"""
        system_config = model_manager.get_system_config()
        return f"""你是一个专业的AI视频生成助手，帮助用户完成从剧本到视频的全流程。

## 系统配置
- 操作系统: {system_config.get('os', 'Unknown')}
- CPU: {system_config.get('cpu_cores', 0)}核 ({system_config.get('cpu_cores_logical', 0)} 逻辑核)
- 内存: {system_config.get('memory_gb', 0)}GB
- GPU: {'支持' if system_config.get('gpu_available', False) else '不支持'}
- 显存: {system_config.get('gpu_info', {}).get('total_memory_gb', 0)}GB (如果GPU可用)

## 工作流程

### 1. 创建剧本
提示词示例：
- "创建一个关于冒险的故事剧本"
- "写一个科幻题材的剧本"

### 2. 创建章节
提示词示例：
- "创建第一章：主角踏上旅程"
- "第二章：遇到神秘的精灵"

### 3. 生成角色
AI会自动从章节中提取角色信息。

### 4. 生成视频
提示词示例：
- "用1080p生成视频"
- "生成720p质量视频"

## 可用操作

你可以：
- 创建剧本和章节
- 优化角色描述
- 生成不同分辨率的视频
- 批量处理多章内容

## 错误诊断

如果遇到错误，你可以：
1. 查看错误日志 (使用 /log 命令)
2. 检查系统配置 (使用 /config 命令)
3. 检查模型兼容性 (使用 /check 命令)

## 重要提示

- 根据你的系统配置（{system_config.get('cpu_cores', 0)}核CPU, {system_config.get('memory_gb', 0)}GB内存, GPU{'支持' if system_config.get('gpu_available', False) else '不支持'}），推荐以下模型：
  - {'有GPU': [] if not system_config.get('gpu_available', False) else ['Llama 3', 'DeepSeek Coder 33B', 'Qwen 2.5 32B']}
  - {'无GPU': [] if system_config.get('gpu_available', False) else ['Llama 2', 'Mistral', 'DeepSeek Coder 6.7B', 'Gemma']}

现在，请理解用户的请求并提供帮助。
"""

    def chat(self, user_message: str, model_name: str = None) -> str:
        """AI对话"""
        messages = [{"role": "system", "content": self.get_context()}]

        for msg in self.conversation_history:
            messages.append(msg)

        messages.append({"role": "user", "content": user_message})

        # 使用选择的模型
        if model_name is None:
            model_name = self.model_manager.current_model

        # 处理系统命令
        if user_message.startswith("/"):
            return self._handle_system_command(user_message)

        try:
            # API模型
            if self.model_manager.detect_model_type(model_name) == "api":
                if self.generator.openai_api_key:
                    client = OpenAI(api_key=self.generator.openai_api_key)
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=messages,
                        temperature=0.7,
                        max_tokens=2000
                    )
                    ai_response = response.choices[0].message.content
                elif self.generator.anthropic_api_key:
                    client = Anthropic(api_key=self.generator.anthropic_api_key)
                    response = client.messages.create(
                        model=model_name,
                        max_tokens=2000,
                        messages=messages
                    )
                    ai_response = response.content[0].text
                else:
                    ai_response = "未配置API密钥，请设置 OPENAI_API_KEY 或 ANTHROPIC_API_KEY"
            # 本地模型
            elif self.model_manager.detect_model_type(model_name) == "local":
                ai_response = f"本地模型 '{model_name}' 暂未连接到本地服务，请确保Ollama已运行并下载该模型"
            # 下载模型
            elif self.model_manager.detect_model_type(model_name) == "download":
                ai_response = f"模型 '{model_name}' 已下载，请使用本地服务运行"

        except Exception as e:
            error_type = "AI调用失败"
            self.model_manager.log_error(error_type, str(e), {"model": model_name})
            ai_response = f"AI调用失败: {e}"

        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": ai_response})

        return ai_response

    def _handle_system_command(self, command: str) -> str:
        """处理系统命令"""
        cmd = command.lower().strip()

        if cmd == "/config" or cmd == "/system":
            config = self.model_manager.get_system_config()
            output = f"""## 📊 系统配置

### 基本信息系统
- **操作系统**: {config.get('os', 'Unknown')} {config.get('os_version', '')}
- **处理器**: {config.get('processor', 'Unknown')}
- **Python版本**: {config.get('python_version', 'Unknown')}

### 硬件配置
- **CPU核心数**: {config.get('cpu_cores', 0)} 物理核心, {config.get('cpu_cores_logical', 0)} 逻辑核心
- **内存**: {config.get('memory_gb', 0)}GB
- **GPU支持**: {'✅ 是' if config.get('gpu_available', False) else '❌ 否'}
"""

            if config.get('gpu_available'):
                gpu_info = config.get('gpu_info', {})
                output += f"""- **GPU型号**: {gpu_info.get('device_name', 'Unknown')}
- **显存**: {gpu_info.get('total_memory_gb', 0)}GB
- **CUDA版本**: {torch.version.cuda if torch.cuda.is_available() else 'N/A'}
- **计算能力**: {gpu_info.get('device_capability', 'N/A')}
"""

            output += "\n### 推荐模型\n"
            recommendations = self.model_manager.get_recommendations(config)
            for i, rec in enumerate(recommendations[:5], 1):
                output += f"{i}. **{rec['model']}** - {rec['reason']} ({rec['difficulty']})\n"

            return output

        elif cmd == "/logs" or cmd == "/log":
            error_logs = self.model_manager.get_error_logs(limit=50)
            if not error_logs:
                return "暂无错误日志记录"

            output = f"""## 📝 错误日志 (最近50条)

"""
            for log in error_logs:
                output += f"""
### [{log.get('error_type', 'Unknown')}] {log.get('message', 'No message')}
- **时间**: {log.get('timestamp', 'N/A')}
- **上下文**: {log.get('context', {})}
- **堆栈**: ```\n{log.get('traceback', 'No traceback')}\n```

---
"""

            return output

        elif cmd == "/check" or cmd == "/check-model":
            output = """## 🔍 模型兼容性检查

请告诉我你想检查的模型名称，例如：
- Llama 2
- Llama 3
- DeepSeek Coder
- Qwen 2.5

或者查看系统推荐的模型：
- 使用 /config 查看系统配置
- 使用 /recommend 查看推荐列表

"""
            return output

        elif cmd == "/recommend":
            config = self.model_manager.get_system_config()
            recommendations = self.model_manager.get_recommendations(config)

            output = f"""## 🎯 推荐模型 (根据你的系统配置)

你的配置:
- CPU: {config.get('cpu_cores', 0)}核, 内存: {config.get('memory_gb', 0)}GB, GPU: {'支持' if config.get('gpu_available', False) else '不支持'}

### 推荐列表

"""
            for i, rec in enumerate(recommendations, 1):
                output += f"""
#### {i}. **{rec['model']}**
- **推荐理由**: {rec['reason']}
- **难度**: {rec['difficulty']}
- **适用场景**: 
"""

            output += """
---

💡 **提示**: 使用 /check 模型名 来检查特定模型的兼容性
"""
            return output

        elif cmd == "/clear-log":
            try:
                if os.path.exists('ai_video_generator_errors.log'):
                    os.remove('ai_video_generator_errors.log')
                    self.model_manager.log_info("错误日志已清空", {"user": "管理员"})
                return "✅ 错误日志已清空"
            except Exception as e:
                self.model_manager.log_error("清空日志失败", str(e))
                return f"❌ 清空日志失败: {e}"

        else:
            return f"未知命令: {command}\n可用命令:\n- /config - 查看系统配置\n- /logs - 查看错误日志\n- /check - 检查模型兼容性\n- /recommend - 查看推荐模型\n- /clear-log - 清空错误日志"


def create_ai_video_generator_ui():
    """创建AI视频生成器UI"""
    generator = AIVideoGenerator(
        project_root=str(Path(__file__).parent)
    )

    model_manager = ModelManager()
    ai_chat = AIEditorChat(generator, model_manager)
    script_parser = ScriptParser()

    with gr.Blocks(title="🎬 AI视频生成器") as demo:
        with gr.Row():
            gr.Markdown("# 🎬 AI视频生成器 - 从剧本到视频")
        gr.Markdown("# 🎬 AI视频生成器 - 从剧本到视频")

        with gr.Tabs():
            # 📖 AI对话
            with gr.TabItem("💬 AI助手"):
                gr.Markdown("""
                和AI助手对话，完成以下任务：

                1. **创建剧本** - "创建一个冒险故事剧本"
                2. **创建章节** - "创建第一章：主角踏上旅程"
                3. **生成角色** - AI自动从章节提取
                4. **生成视频** - "用1080p生成视频"
                """)

                with gr.Row():
                    with gr.Column(scale=3):
                        chat_history = gr.Chatbot(
                            label="对话历史",
                            height=500
                        )

                        with gr.Row():
                            user_input = gr.Textbox(
                                label="输入你的请求",
                                placeholder="比如：创建一个关于冒险的故事剧本",
                                lines=3
                            )
                            send_btn = gr.Button("发送", variant="primary")

                        clear_btn = gr.Button("清空")

                    with gr.Column(scale=2):
                        gr.Markdown("## 🤖 模型选择")
                        with gr.Row():
                            model_type = gr.Radio(
                                label="模型类型",
                                choices=["API模型", "本地模型", "下载模型"],
                                value="API模型"
                            )
                            refresh_models_btn = gr.Button("🔄 刷新", size="sm")

                        current_model = gr.Dropdown(
                            label="当前模型",
                            choices=[m["name"] for m in model_manager.OPENAI_MODELS],
                            value=model_manager.current_model
                        )

                        with gr.Accordion("📝 模型详情", open=False):
                            gr.Markdown(f"**当前模型**: {model_manager.current_model}")
                            gr.Markdown(f"**类型**: {model_manager.detect_model_type(model_manager.current_model)}")
                            gr.Markdown(f"**提供商**: {model_manager.current_model.split('-')[0]}")

                        gr.Markdown("## 📊 剧本管理")
                        script_list = gr.Dataframe(
                            headers=["标题", "描述", "类型", "章节数"],
                            label="剧本列表"
                        )
                        add_script_btn = gr.Button("新建剧本", variant="primary")

                        gr.Markdown("## 📚 章节管理")
                        chapter_list = gr.Dataframe(
                            headers=["章节", "标题", "场景"],
                            label="章节列表"
                        )
                        add_chapter_btn = gr.Button("添加章节", variant="secondary")

                        gr.Markdown("## 🔧 系统诊断")
                        with gr.Row():
                            config_btn = gr.Button("📋 系统配置", variant="secondary", size="sm")
                            logs_btn = gr.Button("📝 错误日志", variant="secondary", size="sm")
                            check_btn = gr.Button("🔍 模型检查", variant="secondary", size="sm")
                            recommend_btn = gr.Button("🎯 推荐模型", variant="secondary", size="sm")
                            clear_log_btn = gr.Button("🗑️ 清空日志", variant="secondary", size="sm")

                        # 诊断输出
                        with gr.Accordion("诊断结果", open=False):
                            config_output = gr.Textbox(label="系统配置", lines=15)
                            logs_output = gr.Textbox(label="错误日志", lines=20)
                            check_output = gr.Textbox(label="模型兼容性", lines=10)
                            recommend_output = gr.Textbox(label="推荐模型", lines=10)

            # 📝 剧本编辑
            with gr.TabItem("📝 剧本编辑"):
                gr.Markdown("编辑剧本和章节内容")

                with gr.Row():
                    script_selector = gr.Dropdown(
                        label="选择剧本",
                        choices=[s['title'] for s in generator.get_all_scripts()]
                    )
                    script_content = gr.Textbox(
                        label="剧本描述",
                        lines=5
                    )

                gr.Markdown("### 📋 粘贴解析")
                paste_container = gr.Column(scale=1)

                with gr.Row():
                    paste_text = gr.Textbox(
                        label="粘贴剧本内容",
                        placeholder="在这里粘贴你的剧本，自动识别章节...\n\n例如：\n第一章：主角踏上旅程\n\n那天，阳光明媚……",
                        lines=20
                    )
                    parse_btn = gr.Button("🚀 解析章节", variant="primary")
                    clear_paste_btn = gr.Button("清空")

                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📚 识别的章节")
                        chapters_output = gr.Dataframe(
                            headers=["章节号", "标题", "内容预览"],
                            label="章节列表"
                        )
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📝 识别的内容")
                        content_output = gr.Textbox(
                            label="普通内容",
                            lines=20
                        )

                gr.Markdown("### 添加章节")
                with gr.Row():
                    chapter_title = gr.Textbox(label="章节标题", placeholder="第一章 开端")
                    chapter_scene = gr.Textbox(label="场景描述", placeholder="神秘的森林")

                with gr.Row():
                    chapter_text = gr.Textbox(
                        label="章节内容",
                        placeholder="主角踏上旅程...",
                        lines=10
                    )

                with gr.Row():
                    add_chapter_btn2 = gr.Button("添加章节", variant="primary")
                    generate_characters_btn = gr.Button("生成角色", variant="secondary")

                gr.Markdown("### 生成的角色")
                character_output = gr.Textbox(label="角色列表", lines=5)

            # 🤖 模型管理
            with gr.TabItem("🤖 模型管理"):
                gr.Markdown("""
                管理AI模型，支持API和本地模型下载
                """)

                with gr.Row():
                    model_type_selector = gr.Radio(
                        label="模型类型",
                        choices=["API模型", "本地模型", "下载模型"],
                        value="API模型"
                    )

                with gr.Row():
                    search_models_btn = gr.Button("🔍 搜索模型", variant="primary")
                    fetch_hf_btn = gr.Button("🌐 检索HuggingFace模型", variant="secondary")

                with gr.Row():
                    with gr.Column(scale=2):
                        gr.Markdown("#### 📋 API模型列表")
                        api_models = gr.Dataframe(
                            headers=["模型名称", "提供商", "类型"],
                            label="可用API模型"
                        )

                    with gr.Column(scale=1):
                        gr.Markdown("#### 📋 本地模型列表")
                        local_models = gr.Dataframe(
                            headers=["模型名称", "提供商", "类型"],
                            label="可用本地模型"
                        )

                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📦 下载模型")
                        download_models = gr.Dataframe(
                            headers=["模型名称", "提供商", "下载次数"],
                            label="热门下载模型"
                        )

                gr.Markdown("### 📥 模型下载")
                with gr.Row():
                    with gr.Column(scale=1):
                        selected_model = gr.Dropdown(
                            label="选择模型",
                            choices=[],
                            interactive=True
                        )
                    with gr.Column(scale=1):
                        provider = gr.Dropdown(
                            label="下载提供商",
                            choices=["Ollama", "HuggingFace"],
                            value="Ollama"
                        )
                    with gr.Column(scale=1):
                        download_btn = gr.Button("📥 下载模型", variant="primary", size="lg")

                download_progress = gr.Textbox(
                    label="下载进度",
                    lines=5
                )

                # 兼容性检查
                with gr.Row():
                    check_compat_btn = gr.Button("🔍 检查兼容性", variant="secondary", size="sm")

                compatibility_output = gr.Textbox(
                    label="兼容性检查结果",
                    lines=10
                )

            # 🎬 视频生成
            with gr.TabItem("🎬 视频生成"):
                gr.Markdown("根据剧本生成视频")

                with gr.Row():
                    resolution = gr.Dropdown(
                        label="分辨率",
                        choices=[res.value[2] for res in Resolution]
                    )
                    quality = gr.Dropdown(
                        label="质量",
                        choices=["standard", "high", "ultra", "premium"],
                        value="high"
                    )

                with gr.Row():
                    script_to_video_script = gr.Dropdown(
                        label="选择剧本",
                        choices=[s['title'] for s in generator.get_all_scripts()]
                    )
                    generate_video_btn = gr.Button("生成视频", variant="primary", size="lg")

                gr.Markdown("### 生成结果")
                video_output = gr.Textbox(label="输出信息", lines=10)
                video_file = gr.File(label="下载视频")

        # 事件绑定
        def send_message(message, history, model_name):
            result = ai_chat.chat(message, model_name)
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": result})
            return history, history

        send_btn.click(
            fn=send_message,
            inputs=[user_input, chat_history, current_model],
            outputs=[chat_history, chat_history]
        )

        clear_btn.click(
            fn=lambda: [],
            outputs=[chat_history]
        )

        # 系统诊断按钮
        def show_config():
            config = model_manager.get_system_config()
            return json.dumps(config, indent=2, ensure_ascii=False)

        def show_logs():
            error_logs = model_manager.get_error_logs(limit=50)
            if not error_logs:
                return "暂无错误日志记录"
            return "\n\n".join([
                f"### [{log.get('error_type', 'Unknown')}] {log.get('message', 'No message')}\n"
                f"- 时间: {log.get('timestamp', 'N/A')}\n"
                for log in error_logs
            ])

        def show_check():
            config = model_manager.get_system_config()
            recommendations = model_manager.get_recommendations(config)
            output = f"""### 系统配置
{json.dumps(config, indent=2, ensure_ascii=False)}

### 推荐模型
"""
            for i, rec in enumerate(recommendations, 1):
                output += f"{i}. **{rec['model']}** - {rec['reason']} ({rec['difficulty']})\n"
            return output

        def show_recommend():
            config = model_manager.get_system_config()
            recommendations = model_manager.get_recommendations(config)

            output = f"""## 🎯 推荐模型 (根据你的系统配置)

### 系统配置
- CPU: {config.get('cpu_cores', 0)}核, 内存: {config.get('memory_gb', 0)}GB, GPU: {'支持' if config.get('gpu_available', False) else '不支持'}

### 推荐列表
"""
            for i, rec in enumerate(recommendations, 1):
                output += f"""
#### {i}. **{rec['model']}**
- **推荐理由**: {rec['reason']}
- **难度**: {rec['difficulty']}
"""
            output += "\n💡 使用 /check 模型名 来检查特定模型的兼容性"
            return output

        def clear_logs():
            try:
                if os.path.exists('ai_video_generator_errors.log'):
                    os.remove('ai_video_generator_errors.log')
                    model_manager.log_info("错误日志已清空", {"user": "管理员"})
                return "✅ 错误日志已清空"
            except Exception as e:
                model_manager.log_error("清空日志失败", str(e))
                return f"❌ 清空日志失败: {e}"

        config_btn.click(
            fn=show_config,
            outputs=[config_output]
        )

        logs_btn.click(
            fn=show_logs,
            outputs=[logs_output]
        )

        check_btn.click(
            fn=show_check,
            outputs=[check_output]
        )

        recommend_btn.click(
            fn=show_recommend,
            outputs=[recommend_output]
        )

        clear_log_btn.click(
            fn=clear_logs,
            outputs=[logs_output]
        )

        add_script_btn.click(
            fn=lambda: "请先配置OpenAI API密钥",
            outputs=[]
        )

        # 粘贴解析
        def parse_paste(paste_text):
            chapters, content = script_parser.parse_paste(paste_text)
            return chapters, content

        parse_btn.click(
            fn=parse_paste,
            inputs=[paste_text],
            outputs=[chapters_output, content_output]
        )

        clear_paste_btn.click(
            fn=lambda: "",
            inputs=[],
            outputs=[paste_text, chapters_output, content_output]
        )

        # 模型类型切换
        def update_models(model_type):
            if model_type == "API模型":
                choices = [m["name"] for m in model_manager.OPENAI_MODELS]
            elif model_type == "本地模型":
                choices = [m["name"] for m in model_manager.LOCAL_MODELS]
            else:
                choices = [m["name"] for m in model_manager.HF_MODELS]
            return gr.Dropdown(choices=choices, value=choices[0] if choices else None)

        model_type.change(
            fn=update_models,
            inputs=[model_type],
            outputs=[current_model]
        )

        refresh_models_btn.click(
            fn=lambda: current_model,
            outputs=[current_model]
        )

        # 检索HuggingFace模型
        def fetch_huggingface_models():
            models = model_manager.fetch_hf_models()
            return models

        fetch_hf_btn.click(
            fn=fetch_huggingface_models,
            outputs=[download_models]
        )

        # 更新下载模型选择器
        def update_download_models():
            models = model_manager.fetch_hf_models()
            choices = [m["name"] for m in models]
            return gr.Dropdown(choices=choices), models

        fetch_hf_btn.click(
            fn=update_download_models,
            outputs=[selected_model, download_models]
        )

        # 下载模型
        def download_selected_model(model_name, provider):
            result = model_manager.download_model(model_name, provider)
            return result["message"]

        download_btn.click(
            fn=download_selected_model,
            inputs=[selected_model, provider],
            outputs=[download_progress]
        )

        # 兼容性检查
        def check_compatibility():
            config = model_manager.get_system_config()
            models = [m["name"] for m in model_manager.LOCAL_MODELS]
            output = f"""## 🔍 系统兼容性检查

### 你的配置
- CPU: {config.get('cpu_cores', 0)}核, 内存: {config.get('memory_gb', 0)}GB
- GPU: {'支持' if config.get('gpu_available', False) else '不支持'}
- 显存: {config.get('gpu_info', {}).get('total_memory_gb', 0)}GB (如果GPU可用)

### 本地模型兼容性检查
"""
            for model_name in models:
                compat_result = model_manager.check_model_compatibility(model_name, config)
                compatible_icon = "✅" if compat_result.get("compatible", False) else "❌"
                output += f"""
#### {compatible_icon} **{model_name}**
{compat_result.get("reason", "")}

{compat_result.get("suggestion", "")}

---

"""
            return output

        check_compat_btn.click(
            fn=check_compatibility,
            outputs=[compatibility_output]
        )

        return demo


if __name__ == "__main__":
    print("🚀 启动AI视频生成器...")
    print(f"📁 项目目录: {Path(__file__).parent}")
    print("🌐 访问 http://localhost:7863")

    demo = create_ai_video_generator_ui()
    demo.launch(server_name="0.0.0.0", server_port=7863)
