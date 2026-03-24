# -*- coding: utf-8 -*-
"""
HTML 导出模块

生成带样式的 HTML，支持医生版/患者版双栏显示和打印功能
"""

import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


class HTMLExporter:
    """HTML 格式导出器"""

    def __init__(self, template_path: str = None):
        """
        初始化 HTML 导出器

        Args:
            template_path: Jinja2 模板路径，如果为 None 则使用内置模板
        """
        self.template_path = template_path

    def export(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any],
        output_path: str = None
    ) -> str:
        """
        导出为 HTML 格式

        Args:
            translation_result: 翻译结果，包含 doctor_version、patient_version、patient_readability_score
            key_info: 原始关键信息，包含 patient_basic_info、admission_date、discharge_date 等
            output_path: 输出文件路径，如果为 None 则只返回 HTML 字符串

        Returns:
            HTML 字符串
        """
        html_content = self._generate_html(translation_result, key_info)

        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"HTML 导出成功：{output_path}")

        return html_content

    def _generate_html(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any]
    ) -> str:
        """生成 HTML 内容"""
        doctor_version = translation_result.get('doctor_version', '')
        patient_version = translation_result.get('patient_version', '')
        readability_score = translation_result.get('patient_readability_score', 0)

        # 获取患者基本信息
        patient_info = key_info.get('patient_basic_info', {})
        patient_name = patient_info.get('姓名', '患者')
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

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>出院小结 - {patient_name}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: #fff;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            overflow: hidden;
        }}

        .header {{
            background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
            color: white;
            padding: 24px 32px;
            text-align: center;
        }}

        .header h1 {{
            font-size: 24px;
            margin-bottom: 8px;
        }}

        .header .patient-info {{
            font-size: 14px;
            opacity: 0.9;
        }}

        .meta-info {{
            background: #fafafa;
            padding: 16px 32px;
            border-bottom: 1px solid #eee;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 14px;
            color: #666;
        }}

        .content {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0;
        }}

        @media (max-width: 768px) {{
            .content {{
                grid-template-columns: 1fr;
            }}
        }}

        .version-panel {{
            padding: 24px 32px;
            border-right: 1px solid #eee;
        }}

        .version-panel:last-child {{
            border-right: none;
            background: #fafafa;
        }}

        .version-title {{
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 16px;
            padding-bottom: 8px;
            border-bottom: 2px solid;
        }}

        .doctor-panel .version-title {{
            color: #1890ff;
            border-color: #1890ff;
        }}

        .patient-panel .version-title {{
            color: #52c41a;
            border-color: #52c41a;
        }}

        .version-content {{
            font-size: 14px;
            line-height: 1.8;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}

        .doctor-panel .version-content {{
            font-family: "Courier New", Courier, monospace;
        }}

        .readability-section {{
            background: #fffbe6;
            border: 1px solid #ffe58f;
            border-radius: 4px;
            padding: 12px 16px;
            margin-top: 16px;
            font-size: 13px;
        }}

        .readability-score {{
            font-weight: 600;
            color: #faad14;
        }}

        .footer {{
            background: #fafafa;
            padding: 16px 32px;
            text-align: center;
            font-size: 12px;
            color: #999;
            border-top: 1px solid #eee;
        }}

        .print-btn {{
            display: inline-block;
            background: #1890ff;
            color: white;
            padding: 10px 24px;
            border: none;
            border-radius: 4px;
            font-size: 14px;
            cursor: pointer;
            margin-top: 16px;
        }}

        .print-btn:hover {{
            background: #096dd9;
        }}

        @media print {{
            body {{
                background: white;
                padding: 0;
            }}

            .container {{
                box-shadow: none;
            }}

            .print-btn {{
                display: none;
            }}

            .version-panel {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>出院小结双语版</h1>
            <div class="patient-info">{patient_name} - 出院告知文书</div>
        </div>

        <div class="meta-info">
            <span>入院日期：{admission_date or '未记录'}</span>
            <span>出院日期：{discharge_date or '未记录'}</span>
            <span>生成时间：{generated_time}</span>
        </div>

        <div class="content">
            <div class="version-panel doctor-panel">
                <div class="version-title">医生版（标准医学用语）</div>
                <div class="version-content">{doctor_version}</div>
            </div>

            <div class="version-panel patient-panel">
                <div class="version-title">患者版（通俗易懂）</div>
                <div class="version-content">{patient_version}</div>
                <div class="readability-section">
                    可读性评分：<span class="readability-score">{readability_score}</span>（{readability_level}）
                </div>
            </div>
        </div>

        <div class="footer">
            <p>本文件由出院小结双向翻译器自动生成</p>
            <button class="print-btn" onclick="window.print()">打印此文件</button>
        </div>
    </div>
</body>
</html>"""

        return html

    def export_with_template(
        self,
        translation_result: Dict[str, Any],
        key_info: Dict[str, Any],
        output_path: str = None
    ) -> str:
        """
        使用 Jinja2 模板导出 HTML（如果模板文件存在）

        Args:
            translation_result: 翻译结果
            key_info: 原始关键信息
            output_path: 输出文件路径

        Returns:
            HTML 字符串
        """
        if self.template_path:
            try:
                from jinja2 import Environment, FileSystemLoader
                import os

                template_dir = os.path.dirname(self.template_path)
                template_name = os.path.basename(self.template_path)

                env = Environment(loader=FileSystemLoader(template_dir))
                template = env.get_template(template_name)

                patient_info = key_info.get('patient_basic_info', {})

                html = template.render(
                    hospital_name=key_info.get('hospital_name', '医院名称'),
                    patient_name=patient_info.get('姓名', '患者'),
                    admission_date=key_info.get('admission_date', ''),
                    discharge_date=key_info.get('discharge_date', ''),
                    doctor_version=translation_result.get('doctor_version', ''),
                    patient_version=translation_result.get('patient_version', ''),
                    readability_score=translation_result.get('patient_readability_score', 0),
                    generated_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                )

                if output_path:
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(html)
                    logger.info(f"HTML 导出成功（使用模板）：{output_path}")

                return html

            except Exception as e:
                logger.warning(f"模板渲染失败，使用内置样式：{e}")

        # 回退到内置样式
        return self.export(translation_result, key_info, output_path)