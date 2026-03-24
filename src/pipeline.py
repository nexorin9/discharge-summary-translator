# -*- coding: utf-8 -*-
"""
核心翻译流程编排器

编排 parse → translate → score → export 全流程
"""

import logging
from typing import Dict, Any, Optional

from .parser import parse_discharge_summary
from .translator import translate_to_dual_version
from .readability import calculate_readability_score
from .validators import validate_input
from .exporters import HTMLExporter, MarkdownExporter, TextExporter
from .cache import CacheManager

logger = logging.getLogger(__name__)


class DischargeSummaryPipeline:
    """
    出院小结翻译流程编排器

    负责管理整个翻译流程：
    1. 解析：parse_discharge_summary - 从原始文本提取关键信息
    2. 翻译：translate_to_dual_version - 生成医生版和患者版
    3. 评分：calculate_readability_score - 计算患者版可读性
    4. 导出：export_html/markdown/text - 输出不同格式
    """

    def __init__(self, llm_client):
        """
        初始化流程编排器

        Args:
            llm_client: LLMClient 实例，用于调用 LLM API
        """
        self.llm_client = llm_client
        self.result_dict: Dict[str, Any] = {}

        # 初始化导出器
        self.html_exporter = HTMLExporter()
        self.markdown_exporter = MarkdownExporter()
        self.text_exporter = TextExporter()

        # 初始化缓存管理器
        self.cache_manager = CacheManager()

        logger.info("出院小结翻译流程编排器初始化完成")

    def run(self, text: str) -> Dict[str, Any]:
        """
        执行完整的翻译流程

        流程：验证 → 解析 → 翻译 → 评分

        Args:
            text: 出院小结原始文本

        Returns:
            包含所有结果的字典，包含以下字段：
            - key_info: 解析后的关键信息
            - translation_result: 翻译结果（doctor_version, patient_version, patient_readability_score）
            - readability_score: 可读性评分
            - readability_level: 可读性等级

        Raises:
            ValueError: 输入文本无效
            Exception: 流程执行过程中出错
        """
        logger.info("开始执行翻译流程")

        # Step 0: 验证输入文本
        logger.info("Step 0: 验证输入文本...")
        is_valid, error_msg = validate_input(text)
        if not is_valid:
            logger.error(f"输入验证失败：{error_msg}")
            raise ValueError(f"输入验证失败：{error_msg}")
        logger.info("输入验证通过")

        # Step 0.5: 检查缓存
        logger.info("Step 0.5: 检查缓存...")
        cached_result = self.cache_manager.load(text)
        if cached_result:
            logger.info("使用缓存结果")
            self.result_dict = cached_result
            return self.result_dict
        logger.info("缓存未命中，继续执行流程")

        # Step 1: 解析出院小结，提取关键信息
        logger.info("Step 1: 解析出院小结...")
        try:
            key_info = parse_discharge_summary(text, self.llm_client)
            logger.info("解析完成")
        except Exception as e:
            logger.error(f"解析失败：{e}")
            raise Exception(f"解析出院小结失败：{e}")

        # Step 2: 翻译为医生版和患者版
        logger.info("Step 2: 翻译为双语版本...")
        try:
            translation_result = translate_to_dual_version(key_info, self.llm_client)
            logger.info("翻译完成")
        except Exception as e:
            logger.error(f"翻译失败：{e}")
            raise Exception(f"翻译失败：{e}")

        # Step 3: 计算患者版可读性评分（使用更精确的本地评分算法）
        logger.info("Step 3: 计算可读性评分...")
        patient_version = translation_result.get('patient_version', '')
        readability_score, readability_level = calculate_readability_score(patient_version)
        translation_result['patient_readability_score'] = readability_score
        logger.info(f"可读性评分：{readability_score}（{readability_level}）")

        # 保存中间结果
        self.result_dict = {
            'key_info': key_info,
            'translation_result': translation_result,
            'readability_score': readability_score,
            'readability_level': readability_level,
            'original_text': text,
        }

        # Step 4: 保存结果到缓存
        logger.info("Step 4: 保存结果到缓存...")
        self.cache_manager.save(text, self.result_dict)

        logger.info("翻译流程执行完成")
        return self.result_dict

    def export_html(self, output_path: Optional[str] = None) -> str:
        """
        导出为 HTML 格式

        Args:
            output_path: 输出文件路径，如果为 None 则只返回 HTML 字符串

        Returns:
            HTML 字符串
        """
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")

        logger.info(f"导出 HTML 格式，输出路径：{output_path}")
        return self.html_exporter.export(
            translation_result=self.result_dict['translation_result'],
            key_info=self.result_dict['key_info'],
            output_path=output_path
        )

    def export_markdown(self, output_path: Optional[str] = None) -> str:
        """
        导出为 Markdown 格式

        Args:
            output_path: 输出文件路径，如果为 None 则只返回 Markdown 字符串

        Returns:
            Markdown 字符串
        """
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")

        logger.info(f"导出 Markdown 格式，输出路径：{output_path}")
        return self.markdown_exporter.export(
            translation_result=self.result_dict['translation_result'],
            key_info=self.result_dict['key_info'],
            output_path=output_path
        )

    def export_text(self, output_path: Optional[str] = None) -> str:
        """
        导出为纯文本格式

        Args:
            output_path: 输出文件路径，如果为 None 则只返回文本字符串

        Returns:
            纯文本字符串
        """
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")

        logger.info(f"导出纯文本格式，输出路径：{output_path}")
        return self.text_exporter.export(
            translation_result=self.result_dict['translation_result'],
            key_info=self.result_dict['key_info'],
            output_path=output_path
        )

    def get_doctor_version(self) -> str:
        """获取医生版文本"""
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")
        return self.result_dict['translation_result'].get('doctor_version', '')

    def get_patient_version(self) -> str:
        """获取患者版文本"""
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")
        return self.result_dict['translation_result'].get('patient_version', '')

    def get_readability_score(self) -> float:
        """获取可读性评分"""
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")
        return self.result_dict.get('readability_score', 0)

    def get_readability_level(self) -> str:
        """获取可读性等级"""
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")
        return self.result_dict.get('readability_level', '未知')

    def get_key_info(self) -> Dict[str, Any]:
        """获取解析后的关键信息"""
        if not self.result_dict:
            raise ValueError("请先调用 run() 方法执行翻译流程")
        return self.result_dict.get('key_info', {})