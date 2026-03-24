"""
配置管理模块
从 .env 文件加载配置
"""
import os
from pathlib import Path
from dotenv import load_dotenv


def load_config():
    """
    从 .env 文件加载配置
    返回包含 API key 和模型名称的字典
    """
    # 查找 .env 文件（项目根目录）
    project_root = Path(__file__).parent.parent
    env_path = project_root / ".env"

    # 如果存在 .env 文件则加载
    if env_path.exists():
        load_dotenv(env_path)

    # 读取配置
    config = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
        "DASHSCOPE_API_KEY": os.getenv("DASHSCOPE_API_KEY", ""),
        "MODEL_NAME": os.getenv("MODEL_NAME", "gpt-4o-mini"),
    }

    return config


def get_api_key():
    """
    获取 API key，按优先级尝试：OpenAI > Anthropic > DashScope
    """
    config = load_config()

    if config["OPENAI_API_KEY"]:
        return config["OPENAI_API_KEY"], "openai"
    elif config["ANTHROPIC_API_KEY"]:
        return config["ANTHROPIC_API_KEY"], "anthropic"
    elif config["DASHSCOPE_API_KEY"]:
        return config["DASHSCOPE_API_KEY"], "dashscope"
    else:
        return None, None


def get_model_name():
    """
    获取模型名称
    """
    config = load_config()
    return config["MODEL_NAME"]