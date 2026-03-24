# -*- coding: utf-8 -*-
"""
Markdown 导出模块

生成 Markdown 格式，便于数字存档
"""

import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


class MarkdownExporter:
    """Markdown 格式导出器"""

    def __init__(self):
        """初始化 Markdown 导出器"""
        pass

    def export(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any],
        output_path: str = None
    ) -> str:
        """
        导出为 Markdown 格式

        Args:
            translation_result: 翻译结果，包含 doctor_version、patient_version、patient_readability_score
            key_info: 原始关键信息，包含 patient_basic_info、admission_date、discharge_date 等
            output_path: 输出文件路径，如果为 None 则只返回 Markdown 字符串

        Returns:
            Markdown 字符串
        """
        markdown_content = self._generate_markdown(translation_result, key_info)

        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            logger.info(f"Markdown 导出成功：{output_path}")

        return markdown_content

    def _generate_markdown(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any]
    ) -> str:
        """生成 Markdown 内容"""
        doctor_version = translation_result.get('doctor_version', '')
        patient_version = translation_result.get('patient_version', '')
        readability_score = translation_result.get('patient_readability_score', 0)

        # 获取患者基本信息
        patient_info = key_info.get('patient_basic_info', {})
        patient_name = patient_info.get('姓名', '患者')
        patient_id = patient_info.get('住院号', patient_info.get('ID', ''))
        department = patient_info.get('科室', '')
        admission_date = key_info.get('admission_date', '')
        discharge_date = key_info.get('discharge_date', '')

        # 生成时间
        generated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # 可读性评分等级
        if readability_score >= 80:
            readability_level = '较易懂'
        elif readability_score >= 60:
            readability_level = '一般'
        else:
            readability_level = '较难懂'

        # 生成 Markdown
        lines = []

        # 标题
        lines.append("# 出院小结双语版")
        lines.append("")
        lines.append(f"**患者姓名**：{patient_name}")
        if patient_id:
            lines.append(f"**住院号**：{patient_id}")
        if department:
            lines.append(f"**科室**：{department}")
        lines.append("")

        # 基本信息表格
        lines.append("## 基本信息")
        lines.append("")
        lines.append("| 项目 | 内容 |")
        lines.append("|------|------|")
        lines.append(f"| 入院日期 | {admission_date or '未记录'} |")
        lines.append(f"| 出院日期 | {discharge_date or '未记录'} |")
        lines.append(f"| 生成时间 | {generated_time} |")
        lines.append("")

        # 诊断信息
        diagnoses = key_info.get('diagnoses', [])
        if diagnoses:
            lines.append("## 诊断信息")
            lines.append("")
            for i, diag in enumerate(diagnoses, 1):
                lines.append(f"{i}. {diag}")
            lines.append("")

        # 手术信息
        surgeries = key_info.get('surgeries', [])
        if surgeries:
            lines.append("## 手术信息")
            lines.append("")
            for i, surgery in enumerate(surgeries, 1):
                lines.append(f"{i}. {surgery}")
            lines.append("")

        # 用药信息
        medications = key_info.get('medications', [])
        if medications:
            lines.append("## 用药信息")
            lines.append("")
            for i, med in enumerate(medications, 1):
                lines.append(f"{i}. {med}")
            lines.append("")

        # 出院注意事项
        instructions = key_info.get('instructions', [])
        if instructions:
            lines.append("## 出院注意事项")
            lines.append("")
            for i, inst in enumerate(instructions, 1):
                lines.append(f"{i}. {inst}")
            lines.append("")

        # 双语版本
        lines.append("---")
        lines.append("")
        lines.append("## 医生版（标准医学用语）")
        lines.append("")
        lines.append(doctor_version)
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## 患者版（通俗易懂）")
        lines.append("")
        lines.append(patient_version)
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"**患者版可读性评分**：{readability_score}（{readability_level}）")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*本文件由出院小结双向翻译器自动生成*")

        return "\n".join(lines)