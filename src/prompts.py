# -*- coding: utf-8 -*-
"""
翻译 Prompt 模板模块

定义出院小结翻译所需的各类 prompt 模板：
- 医生版 prompt（保留标准医学用语）
- 患者版 prompt（通俗易懂）
- 关键信息提取 prompt
"""

TRANSLATE_SYSTEM_PROMPT = """你是一位资深医学编辑，擅长将医疗文件在专业术语与通俗语言之间转换。

你的任务是：
1. 将出院小结转换为两个版本：医生版（保留标准医学用语）和患者版（通俗易懂）
2. 确保两个版本信息完整、准确
3. 患者版应使用普通百姓能理解的语言，避免过于专业的术语
4. 保持原文的诊断、手术、用药、注意事项等关键信息完整

输出格式必须为有效的 JSON 对象，包含 doctor_version 和 patient_version 两个字段。"""

TRANSLATE_USER_PROMPT_TEMPLATE = """请将以下出院小结翻译为医生版和患者版：

{discharge_text}

请以 JSON 格式输出，字段说明：
- doctor_version: 医生版，使用标准医学用语，保持专业表述
- patient_version: 患者版，使用通俗易懂的语言，让普通患者能理解

注意：
1. 两个版本都必须包含完整的诊断、手术、用药、注意事项信息
2. 患者版应适当拆分长句，使用常见词汇
3. JSON 输出，不要包含其他文字说明"""

EXTRACT_KEY_INFO_PROMPT = """你是一位医学信息提取专家。请从以下出院小结中提取关键信息：

{discharge_text}

请以 JSON 格式输出，字段说明：
- diagnoses: 主要诊断列表（包含诊断名称）
- surgeries: 手术列表（包含手术名称）
- medications: 用药列表（包含药品名称、剂量、用法）
- instructions: 出院注意事项列表
- admission_date: 入院日期
- discharge_date: 出院日期
- patient_basic_info: 患者基本信息（姓名、性别、年龄，可模糊化处理）

请确保提取的信息准确完整。"""
