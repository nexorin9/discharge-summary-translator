# -*- coding: utf-8 -*-
"""
纯文本导出模块

生成纯文本格式，用于短信或简单推送
"""

import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


class TextExporter:
    """纯文本格式导出器"""

    def __init__(self):
        """初始化纯文本导出器"""
        pass

    def export(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any],
        output_path: str = None
    ) -> str:
        """
        导出为纯文本格式

        Args:
            translation_result: 翻译结果，包含 doctor_version、patient_version、patient_readability_score
            key_info: 原始关键信息，包含 patient_basic_info、admission_date、discharge_date 等
            output_path: 输出文件路径，如果为 None 则只返回文本字符串

        Returns:
            纯文本字符串
        """
        text_content = self._generate_text(translation_result, key_info)

        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)
            logger.info(f"纯文本导出成功：{output_path}")

        return text_content

    def _generate_text(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any]
    ) -> str:
        """生成纯文本内容"""
        doctor_version = translation_result.get('doctor_version', '')
        patient_version = translation_result.get('patient_version', '')

        # 获取患者基本信息
        patient_info = key_info.get('patient_basic_info', {})
        patient_name = patient_info.get('姓名', '患者')
        admission_date = key_info.get('admission_date', '')
        discharge_date = key_info.get('discharge_date', '')

        # 生成时间
        generated_time = datetime.now().strftime('%Y-%m-%d %H:%M')

        # 分隔线
        separator = "=" * 50

        # 生成文本
        lines = []

        # 标题
        lines.append(separator)
        lines.append("出院小结（患者版）")
        lines.append(separator)
        lines.append("")

        # 基本信息
        lines.append(f"患者：{patient_name}")
        if admission_date:
            lines.append(f"入院：{admission_date}")
        if discharge_date:
            lines.append(f"出院：{discharge_date}")
        lines.append(f"生成：{generated_time}")
        lines.append("")
        lines.append(separator)
        lines.append("")

        # 患者版内容
        lines.append("【出院告知】")
        lines.append("")
        lines.append(patient_version)
        lines.append("")
        lines.append(separator)
        lines.append("")
        lines.append("【医生版备注】")
        lines.append("")
        lines.append(doctor_version)
        lines.append("")
        lines.append(separator)
        lines.append("")
        lines.append("如有任何疑问，请咨询您的主治医生。")

        return "\n".join(lines)

    def export_sms_version(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any],
        max_length: int = 500
    ) -> str:
        """
        导出为短信版本（精简版）

        Args:
            translation_result: 翻译结果
            key_info: 原始关键信息
            max_length: 最大字符数，默认 500

        Returns:
            精简的短信文本
        """
        patient_version = translation_result.get('patient_version', '')

        # 获取患者基本信息
        patient_info = key_info.get('patient_basic_info', {})
        patient_name = patient_info.get('姓名', '患者')
        discharge_date = key_info.get('discharge_date', '')

        # 提取关键用药和注意事项
        medications = key_info.get('medications', [])
        instructions = key_info.get('instructions', [])

        lines = []

        # 简短标题
        lines.append(f"【出院告知】尊敬的 {patient_name} 患者：")

        # 截取患者版本的前 max_length 字符
        if len(patient_version) > max_length:
            truncated = patient_version[:max_length] + "..."
        else:
            truncated = patient_version

        lines.append(truncated)

        # 如果有短信长度限制，可能需要进一步简化
        sms_text = "\n".join(lines)

        # 如果仍然过长，继续截断
        if len(sms_text) > max_length + 50:  # 留一些余量
            # 提取核心句子
            sentences = patient_version.replace('\n', ' ').split('。')
            core_content = ""
            for sentence in sentences:
                if len(core_content) + len(sentence) + 2 < max_length - 50:
                    core_content += sentence + "。"
                else:
                    break

            lines = [
                f"【出院告知】{patient_name} {discharge_date}",
                core_content + "详情请见出院小结。"
            ]
            sms_text = "\n".join(lines)

        return sms_text