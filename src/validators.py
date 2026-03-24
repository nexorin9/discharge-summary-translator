# -*- coding: utf-8 -*-
"""
输入数据验证模块

验证输入文本的有效性和 API key 配置
"""

import logging
from typing import Tuple

from .config import get_api_key

logger = logging.getLogger(__name__)

# 验证常量
MIN_TEXT_LENGTH = 50
MAX_TEXT_LENGTH = 10000


class ValidationError(Exception):
    """验证异常"""
    pass


def validate_input(text: str) -> Tuple[bool, str]:
    """
    验证输入文本是否有效

    检查项：
    1. 非空检查
    2. 长度范围检查（50-10000字）

    Args:
        text: 待验证的出院小结文本

    Returns:
        Tuple[bool, str]: (是否通过验证, 错误信息)

    Examples:
        >>> is_valid, msg = validate_input("这是一段有效的出院小结...")
        >>> is_valid
        True
    """
    # 非空检查
    if not text:
        logger.warning("输入验证失败：文本为空")
        return False, "输入文本不能为空"

    # 去除首尾空白后检查
    text_stripped = text.strip()
    if not text_stripped:
        logger.warning("输入验证失败：文本仅包含空白字符")
        return False, "输入文本不能仅为空白字符"

    text_length = len(text_stripped)

    # 长度范围检查
    if text_length < MIN_TEXT_LENGTH:
        logger.warning(f"输入验证失败：文本长度不足（{text_length} < {MIN_TEXT_LENGTH}）")
        return False, f"输入文本长度不足，最少需要 {MIN_TEXT_LENGTH} 个字符，当前仅 {text_length} 个字符"

    if text_length > MAX_TEXT_LENGTH:
        logger.warning(f"输入验证失败：文本长度超出限制（{text_length} > {MAX_TEXT_LENGTH}）")
        return False, f"输入文本长度超出限制，最多 {MAX_TEXT_LENGTH} 个字符，当前 {text_length} 个字符"

    logger.info(f"输入验证通过，文本长度：{text_length}")
    return True, ""


def validate_api_key() -> Tuple[bool, str]:
    """
    验证 API key 是否已配置

    检查 .env 文件中是否配置了有效的 API key
    支持 OpenAI、Anthropic、DashScope 三种 provider

    Returns:
        Tuple[bool, str]: (是否通过验证, 错误信息)
    """
    api_key, provider = get_api_key()

    if not api_key:
        logger.warning("API key 未配置")
        return False, (
            "未检测到有效的 API key。请在 .env 文件中配置以下任一 API key：\n"
            "  - OPENAI_API_KEY（OpenAI GPT 系列）\n"
            "  - ANTHROPIC_API_KEY（Anthropic Claude 系列）\n"
            "  - DASHSCOPE_API_KEY（阿里云 DashScope）\n"
            "或复制 .env.example 为 .env 并填入您的 API key。"
        )

    if not api_key.startswith(("sk-", "anthropic-", "sk-")):
        logger.warning(f"API key 格式可能无效，provider: {provider}")
        # 不拒绝，仅警告，因为不同 provider 的 key 格式可能不同

    logger.info(f"API key 验证通过，provider: {provider}")
    return True, ""
