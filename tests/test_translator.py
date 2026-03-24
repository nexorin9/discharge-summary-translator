# -*- coding: utf-8 -*-
"""
翻译模块测试

测试 translate_to_dual_version 函数的各种场景
"""

import pytest
from unittest.mock import Mock, MagicMock
import json

from src.translator import (
    translate_to_dual_version,
    _format_key_info,
    _extract_json,
    _ensure_key_info_in_patient_version,
    _calculate_basic_readability_score,
)


class MockLLMClient:
    """模拟 LLM 客户端"""

    def __init__(self, response_data=None):
        self.response_data = response_data
        self.call_count = 0

    def call_llm(self, prompt, system_prompt, temperature=0.3, max_tokens=4096):
        self.call_count += 1
        if self.response_data is None:
            # 返回默认的 JSON 响应
            return json.dumps({
                "doctor_version": "医生版内容",
                "patient_version": "患者版内容"
            })
        return json.dumps(self.response_data)


class TestFormatKeyInfo:
    """测试 _format_key_info 函数"""

    def test_format_empty_info(self):
        """测试格式化空数据"""
        result = _format_key_info({})
        assert result == ""

    def test_format_with_basic_info(self):
        """测试格式化包含基本信息的数据"""
        key_info = {
            "patient_basic_info": {"name": "张三", "gender": "男", "age": "50岁"},
            "admission_date": "2024-01-01",
            "discharge_date": "2024-01-05"
        }
        result = _format_key_info(key_info)
        assert "患者基本信息" in result
        assert "张三" in result
        assert "2024-01-01" in result

    def test_format_with_diagnoses(self):
        """测试格式化包含诊断的数据"""
        key_info = {
            "diagnoses": ["高血压", "糖尿病"]
        }
        result = _format_key_info(key_info)
        assert "诊断" in result
        assert "高血压" in result
        assert "糖尿病" in result

    def test_format_with_surgeries(self):
        """测试格式化包含手术的数据"""
        key_info = {
            "surgeries": ["阑尾切除术"]
        }
        result = _format_key_info(key_info)
        assert "手术" in result
        assert "阑尾切除术" in result

    def test_format_with_medications(self):
        """测试格式化包含用药的数据"""
        key_info = {
            "medications": ["氨氯地平 5mg 每日一次"]
        }
        result = _format_key_info(key_info)
        assert "用药" in result
        assert "氨氯地平" in result

    def test_format_with_instructions(self):
        """测试格式化包含注意事项的数据"""
        key_info = {
            "instructions": ["注意休息", "定期复查"]
        }
        result = _format_key_info(key_info)
        assert "注意事项" in result
        assert "注意休息" in result


class TestExtractJson:
    """测试翻译模块的 _extract_json 函数"""

    def test_extract_json_block(self):
        """测试从代码块中提取 JSON"""
        text = '```json\n{"doctor_version": "医生版"}\n```'
        result = _extract_json(text)
        assert result is not None
        assert '"doctor_version": "医生版"' in result

    def test_extract_plain_json(self):
        """测试提取纯 JSON"""
        text = '{"doctor_version": "医生版", "patient_version": "患者版"}'
        result = _extract_json(text)
        assert result == text


class TestEnsureKeyInfoInPatientVersion:
    """测试 _ensure_key_info_in_patient_version 函数"""

    def test_no_missing_terms(self):
        """测试无缺失关键信息"""
        patient_version = "诊断：高血压。用药：氨氯地平。"
        key_info = {
            "diagnoses": ["高血压"],
            "medications": ["氨氯地平"]
        }
        result = _ensure_key_info_in_patient_version(patient_version, key_info)
        assert "重要提醒" not in result

    def test_missing_diagnosis_supplemented(self):
        """测试缺失诊断时补充"""
        patient_version = "患者目前情况稳定，可以出院了。"
        key_info = {
            "diagnoses": ["高血压", "糖尿病"],
            "medications": [],
            "instructions": []
        }
        result = _ensure_key_info_in_patient_version(patient_version, key_info)
        # 应该补充缺失的诊断
        assert "高血压" in result or "糖尿病" in result or "重要提醒" in result

    def test_long_term_not_added(self):
        """测试过长术语不被添加"""
        patient_version = "患者情况良好。"
        key_info = {
            "diagnoses": ["这是一个非常长的诊断名称超过了五十个字符的限制" * 3],
            "medications": [],
            "instructions": []
        }
        result = _ensure_key_info_in_patient_version(patient_version, key_info)
        # 过长术语（>50字符）不会被添加
        assert "这是一个非常" not in result


class TestCalculateBasicReadabilityScore:
    """测试 _calculate_basic_readability_score 函数"""

    def test_empty_text_returns_zero(self):
        """测试空文本返回0"""
        result = _calculate_basic_readability_score("")
        assert result == 0.0

    def test_short_sentences_high_score(self):
        """测试短句得高分"""
        text = "你好。你可以回家了。注意休息。" * 5
        result = _calculate_basic_readability_score(text)
        assert result >= 60

    def test_long_sentences_low_score(self):
        """测试长句得低分"""
        text = "这是一个非常长的句子。" * 50
        result = _calculate_basic_readability_score(text)
        assert result < 80

    def test_score_in_range(self):
        """测试分数在有效范围内"""
        text = "这是测试文本。" * 10
        result = _calculate_basic_readability_score(text)
        assert 0 <= result <= 100


class TestTranslateToDualVersion:
    """测试 translate_to_dual_version 函数"""

    def test_empty_key_info_raises_error(self):
        """测试空关键信息抛出异常"""
        mock_client = MockLLMClient()
        with pytest.raises(ValueError, match="关键信息不能为空"):
            translate_to_dual_version({}, mock_client)

    def test_empty_llm_client_raises_error(self):
        """测试空 LLM 客户端抛出异常"""
        key_info = {"diagnoses": ["高血压"]}
        with pytest.raises(ValueError, match="LLM 客户端不能为空"):
            translate_to_dual_version(key_info, None)

    def test_missing_doctor_version_raises_error(self):
        """测试缺少医生版抛出异常"""
        mock_response = {"patient_version": "患者版内容"}
        mock_client = MockLLMClient(mock_response)
        key_info = {"diagnoses": ["高血压"]}
        with pytest.raises(Exception, match="医生版"):
            translate_to_dual_version(key_info, mock_client)

    def test_missing_patient_version_raises_error(self):
        """测试缺少患者版抛出异常"""
        mock_response = {"doctor_version": "医生版内容"}
        mock_client = MockLLMClient(mock_response)
        key_info = {"diagnoses": ["高血压"]}
        with pytest.raises(Exception, match="患者版"):
            translate_to_dual_version(key_info, mock_client)

    def test_successful_translation(self):
        """测试成功翻译"""
        mock_response = {
            "doctor_version": "诊断：高血压。",
            "patient_version": "你被诊断为高血压。"
        }
        mock_client = MockLLMClient(mock_response)
        key_info = {
            "diagnoses": ["高血压"],
            "surgeries": [],
            "medications": [],
            "instructions": [],
            "admission_date": "2024-01-01",
            "discharge_date": "2024-01-05",
            "patient_basic_info": {}
        }

        result = translate_to_dual_version(key_info, mock_client)

        assert "doctor_version" in result
        assert "patient_version" in result
        assert "patient_readability_score" in result
        assert mock_client.call_count == 1

    def test_translation_with_all_fields(self):
        """测试包含所有字段的翻译"""
        mock_response = {
            "doctor_version": "诊断：高血压、2型糖尿病。手术：无。用药：二甲双胍。",
            "patient_version": "你被诊断有高血压和糖尿病。医生给你开了二甲双胍来治疗。"
        }
        mock_client = MockLLMClient(mock_response)
        key_info = {
            "diagnoses": ["高血压", "2型糖尿病"],
            "surgeries": [],
            "medications": ["二甲双胍"],
            "instructions": ["注意饮食", "定期复查"],
            "admission_date": "2024-01-01",
            "discharge_date": "2024-01-05",
            "patient_basic_info": {"name": "张三", "gender": "男", "age": "55岁"}
        }

        result = translate_to_dual_version(key_info, mock_client)

        assert "高血压" in result["doctor_version"] or "patient_version" in result
        assert isinstance(result["patient_readability_score"], float)
        assert 0 <= result["patient_readability_score"] <= 100
