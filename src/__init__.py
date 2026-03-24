"""
出院小结双向翻译器
Discharge Summary Bilingual Translator

将出院小结同时输出为医生版（标准医学用语）和患者版（通俗易懂）
"""

from . import config
from . import logging_config
from . import prompts
from . import parser
from . import translator
from . import readability
from . import validators
from . import exporters
from . import cache
from .llm_client import LLMClient

__version__ = "0.1.0"

__all__ = ["config", "logging_config", "prompts", "parser", "translator", "readability", "validators", "exporters", "cache", "LLMClient"]