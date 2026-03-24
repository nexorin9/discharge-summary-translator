"""
出院小结结构化解析模块

从出院小结文本中提取关键信息：诊断、手术、用药、出院注意事项等
"""

import json
import logging
import re
from typing import Dict, List, Any, Optional

from .prompts import EXTRACT_KEY_INFO_PROMPT

logger = logging.getLogger(__name__)


def parse_discharge_summary(text: str, llm_client) -> Dict[str, Any]:
    """
    解析出院小结文本，提取关键信息

    Args:
        text: 出院小结原始文本
        llm_client: LLMClient 实例

    Returns:
        包含以下字段的字典：
        - diagnoses: 诊断列表
        - surgeries: 手术列表
        - medications: 用药列表
        - instructions: 出院注意事项列表
        - admission_date: 入院日期
        - discharge_date: 出院日期
        - patient_basic_info: 患者基本信息
        - raw_text: 原始文本

    Raises:
        ValueError: 输入文本为空或长度不合理
        Exception: LLM 调用失败
    """
    # 输入验证
    if not text or not text.strip():
        raise ValueError("出院小结文本不能为空")

    text = text.strip()

    # 长度验证：50-10000 字
    char_count = len(text)
    if char_count < 50:
        raise ValueError(f"出院小结文本过短（{char_count}字），请提供完整的出院小结（至少50字）")
    if char_count > 10000:
        raise ValueError(f"出院小结文本过长（{char_count}字），请控制在10000字以内")

    logger.info(f"开始解析出院小结，文本长度：{char_count} 字")

    # 调用 LLM 提取关键信息
    try:
        prompt = EXTRACT_KEY_INFO_PROMPT.format(discharge_text=text)
        response = llm_client.call_llm(
            prompt=prompt,
            system_prompt="你是一位医学信息提取专家。请从出院小结中准确提取关键信息，以 JSON 格式输出。",
            temperature=0.3,
            max_tokens=4096,
        )
        logger.debug(f"LLM 原始响应：{response[:500]}...")
    except Exception as e:
        logger.error(f"LLM 调用失败：{e}")
        raise Exception(f"解析出院小结失败：{e}")

    # 解析 JSON 响应
    parsed_data = _parse_json_response(response)

    # 构建返回结果
    result = {
        "diagnoses": parsed_data.get("diagnoses", []),
        "surgeries": parsed_data.get("surgeries", []),
        "medications": parsed_data.get("medications", []),
        "instructions": parsed_data.get("instructions", []),
        "admission_date": parsed_data.get("admission_date", ""),
        "discharge_date": parsed_data.get("discharge_date", ""),
        "patient_basic_info": parsed_data.get("patient_basic_info", {}),
        "raw_text": text,
    }

    logger.info(
        f"解析完成：{len(result['diagnoses'])} 个诊断，"
        f"{len(result['surgeries'])} 个手术，"
        f"{len(result['medications'])} 个用药，"
        f"{len(result['instructions'])} 个注意事项"
    )

    return result


def _parse_json_response(response: str) -> Dict[str, Any]:
    """
    解析 LLM 返回的 JSON 响应

    Args:
        response: LLM 返回的文本

    Returns:
        解析后的字典
    """
    # 尝试提取 JSON 块
    json_str = _extract_json(response)

    if not json_str:
        logger.warning("无法从响应中提取 JSON，尝试直接解析")
        # 尝试直接解析整个响应
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"响应不是有效的 JSON：{response[:200]}...")
            raise Exception("LLM 返回格式错误，无法解析为 JSON")

    try:
        data = json.loads(json_str)
        return data
    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析失败：{e}，原始内容：{json_str[:200]}...")
        raise Exception(f"JSON 解析失败：{e}")


def _extract_json(text: str) -> Optional[str]:
    """
    从文本中提取 JSON 字符串

    支持多种格式：
    - ```json ... ```
    - ``` ... ```
    - 纯 JSON
    """
    # 尝试提取 ```json ... ``` 块
    json_block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if json_block_match:
        return json_block_match.group(1).strip()

    # 尝试提取 ``` ... ``` 块（不带 json 标记）
    code_block_match = re.search(r"```\s*([\s\S]*?)\s*```", text)
    if code_block_match:
        content = code_block_match.group(1).strip()
        # 检查是否像 JSON
        if content.startswith("{") or content.startswith("["):
            return content

    # 尝试直接解析整个文本
    text = text.strip()
    if (text.startswith("{") and text.endswith("}")) or (
        text.startswith("[") and text.endswith("]")
    ):
        return text

    return None


def extract_structured_info(parsed: Dict[str, Any]) -> str:
    """
    将解析后的结构化信息格式化为易读的文本

    Args:
        parsed: parse_discharge_summary 返回的字典

    Returns:
        格式化后的文本
    """
    lines = []

    # 患者基本信息
    basic_info = parsed.get("patient_basic_info", {})
    if basic_info:
        lines.append("【患者基本信息】")
        for key, value in basic_info.items():
            lines.append(f"  {key}：{value}")
        lines.append("")

    # 入院/出院日期
    if parsed.get("admission_date"):
        lines.append(f"入院日期：{parsed['admission_date']}")
    if parsed.get("discharge_date"):
        lines.append(f"出院日期：{parsed['discharge_date']}")
    if parsed.get("admission_date") or parsed.get("discharge_date"):
        lines.append("")

    # 诊断
    diagnoses = parsed.get("diagnoses", [])
    if diagnoses:
        lines.append(f"【诊断】（共 {len(diagnoses)} 项）")
        for i, diag in enumerate(diagnoses, 1):
            lines.append(f"  {i}. {diag}")
        lines.append("")

    # 手术
    surgeries = parsed.get("surgeries", [])
    if surgeries:
        lines.append(f"【手术】（共 {len(surgeries)} 项）")
        for i, surgery in enumerate(surgeries, 1):
            lines.append(f"  {i}. {surgery}")
        lines.append("")

    # 用药
    medications = parsed.get("medications", [])
    if medications:
        lines.append(f"【用药】（共 {len(medications)} 项）")
        for i, med in enumerate(medications, 1):
            lines.append(f"  {i}. {med}")
        lines.append("")

    # 出院注意事项
    instructions = parsed.get("instructions", [])
    if instructions:
        lines.append(f"【出院注意事项】（共 {len(instructions)} 项）")
        for i, inst in enumerate(instructions, 1):
            lines.append(f"  {i}. {inst}")

    return "\n".join(lines)