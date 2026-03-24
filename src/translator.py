# -*- coding: utf-8 -*-
"""
双语翻译核心模块

将出院小结关键信息翻译为医生版（标准医学用语）和患者版（通俗易懂）
"""

import json
import logging
import re
from typing import Dict, Any, Optional

from .prompts import TRANSLATE_SYSTEM_PROMPT, TRANSLATE_USER_PROMPT_TEMPLATE

logger = logging.getLogger(__name__)


def translate_to_dual_version(key_info: Dict[str, Any], llm_client) -> Dict[str, Any]:
    """
    将出院小结关键信息翻译为医生版和患者版

    Args:
        key_info: 解析后的关键信息字典，包含：
            - diagnoses: 诊断列表
            - surgeries: 手术列表
            - medications: 用药列表
            - instructions: 出院注意事项列表
            - admission_date: 入院日期
            - discharge_date: 出院日期
            - patient_basic_info: 患者基本信息
            - raw_text: 原始文本
        llm_client: LLMClient 实例

    Returns:
        包含以下字段的字典：
        - doctor_version: 医生版（标准医学用语）
        - patient_version: 患者版（通俗易懂）
        - patient_readability_score: 患者版可读性评分（0-100）

    Raises:
        ValueError: 输入数据无效
        Exception: LLM 调用失败
    """
    # 输入验证
    if not key_info:
        raise ValueError("关键信息不能为空")

    if not llm_client:
        raise ValueError("LLM 客户端不能为空")

    # 构建用于翻译的格式化文本
    formatted_text = _format_key_info(key_info)

    logger.info("开始翻译出院小结为医生版和患者版")

    # 调用 LLM 进行翻译
    try:
        prompt = TRANSLATE_USER_PROMPT_TEMPLATE.format(discharge_text=formatted_text)
        response = llm_client.call_llm(
            prompt=prompt,
            system_prompt=TRANSLATE_SYSTEM_PROMPT,
            temperature=0.3,
            max_tokens=4096,
        )
        logger.debug(f"翻译 LLM 原始响应：{response[:500]}...")
    except Exception as e:
        logger.error(f"翻译 LLM 调用失败：{e}")
        raise Exception(f"翻译失败：{e}")

    # 解析 JSON 响应
    translation_result = _parse_translation_response(response)

    # 验证翻译结果
    if not translation_result.get("doctor_version"):
        raise Exception("翻译结果缺少医生版内容")
    if not translation_result.get("patient_version"):
        raise Exception("翻译结果缺少患者版内容")

    # 确保患者版包含关键信息
    patient_version = translation_result["patient_version"]
    patient_version = _ensure_key_info_in_patient_version(
        patient_version, key_info
    )
    translation_result["patient_version"] = patient_version

    # 计算可读性评分
    readability_score = _calculate_basic_readability_score(patient_version)
    translation_result["patient_readability_score"] = readability_score

    logger.info(
        f"翻译完成，患者版可读性评分：{readability_score}"
    )

    return translation_result


def _format_key_info(key_info: Dict[str, Any]) -> str:
    """
    将关键信息格式化为易读的文本

    Args:
        key_info: 解析后的关键信息字典

    Returns:
        格式化后的文本
    """
    lines = []

    # 患者基本信息
    basic_info = key_info.get("patient_basic_info", {})
    if basic_info:
        lines.append("【患者基本信息】")
        for key, value in basic_info.items():
            lines.append(f"  {key}：{value}")
        lines.append("")

    # 入院/出院日期
    if key_info.get("admission_date"):
        lines.append(f"入院日期：{key_info['admission_date']}")
    if key_info.get("discharge_date"):
        lines.append(f"出院日期：{key_info['discharge_date']}")
    if key_info.get("admission_date") or key_info.get("discharge_date"):
        lines.append("")

    # 诊断
    diagnoses = key_info.get("diagnoses", [])
    if diagnoses:
        lines.append(f"【诊断】（共 {len(diagnoses)} 项）")
        for i, diag in enumerate(diagnoses, 1):
            lines.append(f"  {i}. {diag}")
        lines.append("")

    # 手术
    surgeries = key_info.get("surgeries", [])
    if surgeries:
        lines.append(f"【手术】（共 {len(surgeries)} 项）")
        for i, surgery in enumerate(surgeries, 1):
            lines.append(f"  {i}. {surgery}")
        lines.append("")

    # 用药
    medications = key_info.get("medications", [])
    if medications:
        lines.append(f"【用药】（共 {len(medications)} 项）")
        for i, med in enumerate(medications, 1):
            lines.append(f"  {i}. {med}")
        lines.append("")

    # 出院注意事项
    instructions = key_info.get("instructions", [])
    if instructions:
        lines.append(f"【出院注意事项】（共 {len(instructions)} 项）")
        for i, inst in enumerate(instructions, 1):
            lines.append(f"  {i}. {inst}")

    return "\n".join(lines)


def _parse_translation_response(response: str) -> Dict[str, Any]:
    """
    解析 LLM 返回的翻译 JSON 响应

    Args:
        response: LLM 返回的文本

    Returns:
        解析后的字典

    Raises:
        Exception: JSON 解析失败
    """
    # 尝试提取 JSON 块
    json_str = _extract_json(response)

    if not json_str:
        logger.warning("无法从响应中提取 JSON，尝试直接解析")
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"响应不是有效的 JSON：{response[:200]}...")
            raise Exception("翻译结果 JSON 解析失败")

    try:
        data = json.loads(json_str)
        return data
    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析失败：{e}，原始内容：{json_str[:200]}...")
        raise Exception(f"翻译结果 JSON 解析失败：{e}")


def _extract_json(text: str) -> Optional[str]:
    """
    从文本中提取 JSON 字符串

    支持多种格式：
    - ```json ... ```
    - ``` ... ```
    - 纯 JSON
    """
    # 尝试提取 ```json ... ``` 块
    json_block_match = re.search(
        r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE
    )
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


def _ensure_key_info_in_patient_version(
    patient_version: str, key_info: Dict[str, Any]
) -> str:
    """
    确保患者版包含所有关键信息

    Args:
        patient_version: 患者版文本
        key_info: 原始关键信息

    Returns:
        补充关键信息后的患者版文本
    """
    # 提取关键信息标签
    key_terms = []

    diagnoses = key_info.get("diagnoses", [])
    if diagnoses:
        key_terms.extend([str(d) for d in diagnoses])

    medications = key_info.get("medications", [])
    if medications:
        key_terms.extend([str(m) for m in medications])

    instructions = key_info.get("instructions", [])
    if instructions:
        key_terms.extend([str(i) for i in instructions])

    # 检查患者版是否包含关键诊断
    missing_terms = []
    for term in key_terms[:10]:  # 只检查前10个重要项
        if term and term not in patient_version:
            missing_terms.append(term)

    # 如果有关键信息缺失，在末尾补充说明
    if missing_terms and len(missing_terms) <= 5:
        supplement = "\n\n【重要提醒】请遵医嘱用药，如有以下情况请及时就医："
        for term in missing_terms[:5]:
            if len(term) < 50:  # 只添加较短的明确项目
                supplement += f" {term}。"
        if supplement != "\n\n【重要提醒】请遵医嘱用药，如有以下情况请及时就医：":
            patient_version += supplement

    return patient_version


def _calculate_basic_readability_score(text: str) -> float:
    """
    计算文本的基础可读性评分

    这是一个简化的评分算法，基于：
    - 句子长度（越短越好）
    - 术语密度（术语越少越好）

    Args:
        text: 文本内容

    Returns:
        0-100 的评分
    """
    if not text:
        return 0.0

    # 基础评分从 70 开始
    score = 70.0

    # 1. 句子长度分析（越短越好）
    sentences = re.split(r'[。！？\n]', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if sentences:
        avg_sentence_len = sum(len(s) for s in sentences) / len(sentences)

        # 平均句子长度超过 30 字扣分
        if avg_sentence_len > 30:
            score -= min(15, (avg_sentence_len - 30) * 0.5)
        # 平均句子长度小于 15 字加分
        elif avg_sentence_len < 15:
            score += 5

    # 2. 专业术语密度（常见医学术语越多越难懂）
    medical_terms = [
        '注射', '皮下', '口服', '毫克', '剂量', '血糖', '血压',
        '糖尿病', '心脏病', '冠心病', '心肌梗死', '脑梗死',
        '手术', '麻醉', '术后', '术前', '并发症', '适应症',
        '禁忌', '检查', '检验', '影像', '超声', 'CT', 'MRI',
        '出院', '入院', '住院', '门诊', '急诊', '复诊',
        '医嘱', '处方', '药方', '服药', '用药', '停药',
        '疗效', '预后', '康复', '复查', '随访',
    ]

    term_count = 0
    for term in medical_terms:
        term_count += text.count(term)

    # 术语密度过高扣分
    term_density = term_count / max(len(text), 1) * 100
    if term_density > 10:
        score -= min(15, (term_density - 10) * 1.5)

    # 3. 英文和特殊符号密度（过高扣分）
    english_ratio = len(re.findall(r'[a-zA-Z]', text)) / max(len(text), 1) * 100
    if english_ratio > 5:
        score -= min(10, (english_ratio - 5) * 1.0)

    # 4. 数字和符号过多扣分
    number_ratio = len(re.findall(r'\d+', text)) / max(len(text), 1) * 100
    if number_ratio > 10:
        score -= min(10, (number_ratio - 10) * 0.5)

    # 确保分数在 0-100 范围内
    return max(0.0, min(100.0, round(score, 1)))