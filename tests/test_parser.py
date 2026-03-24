# -*- coding: utf-8 -*-
"""
parser 模块测试

测试 parse_discharge_summary 函数的各种场景
"""

import pytest
from unittest.mock import Mock, MagicMock
import json

from src.parser import parse_discharge_summary, _extract_json, _parse_json_response, extract_structured_info


class MockLLMClient:
    """模拟 LLM 客户端"""

    def __init__(self, response_data=None):
        self.response_data = response_data or {}
        self.call_count = 0

    def call_llm(self, prompt, system_prompt, temperature=0.3, max_tokens=4096):
        self.call_count += 1
        # 返回 JSON 格式的响应
        return json.dumps(self.response_data)


class TestExtractJson:
    """测试 _extract_json 函数"""

    def test_extract_json_block_with_json_tag(self):
        """测试从 ```json ... ``` 块中提取 JSON"""
        text = "```json\n{\"name\": \"test\", \"value\": 123}\n```"
        result = _extract_json(text)
        assert result is not None
        assert '"name": "test"' in result
        assert '"value": 123' in result

    def test_extract_json_block_without_tag(self):
        """测试从 ``` ... ``` 块中提取 JSON"""
        text = "```\n{\"name\": \"test\", \"value\": 123}\n```"
        result = _extract_json(text)
        assert result is not None
        assert '"name": "test"' in result

    def test_extract_plain_json_object(self):
        """测试提取纯 JSON 对象"""
        text = '{"name": "test", "value": 123}'
        result = _extract_json(text)
        assert result == text

    def test_extract_plain_json_array(self):
        """测试提取纯 JSON 数组"""
        text = '[{"name": "test"}, {"name": "test2"}]'
        result = _extract_json(text)
        assert result == text

    def test_extract_json_with_code_block_prefix(self):
        """测试带代码块前缀的 JSON"""
        text = "以下是输出结果：\n```json\n{\"key\": \"value\"}\n```\n请确认"
        result = _extract_json(text)
        assert result is not None
        assert '"key": "value"' in result

    def test_extract_no_json(self):
        """测试无法提取 JSON 的情况"""
        text = "这是一段普通文本，不包含 JSON"
        result = _extract_json(text)
        assert result is None


class TestParseJsonResponse:
    """测试 _parse_json_response 函数"""

    def test_parse_valid_json(self):
        """测试解析有效 JSON"""
        response = '{"diagnoses": ["肺炎"], "surgeries": [], "medications": [], "instructions": []}'
        result = _parse_json_response(response)
        assert result["diagnoses"] == ["肺炎"]

    def test_parse_json_from_code_block(self):
        """测试解析代码块中的 JSON"""
        response = '```json\n{"diagnoses": ["肺炎"], "surgeries": []}\n```'
        result = _parse_json_response(response)
        assert result["diagnoses"] == ["肺炎"]


class TestParseDischargeSummary:
    """测试 parse_discharge_summary 函数"""

    def test_empty_text_raises_error(self):
        """测试空文本抛出异常"""
        mock_client = MockLLMClient()
        with pytest.raises(ValueError, match="出院小结文本不能为空"):
            parse_discharge_summary("", mock_client)

    def test_whitespace_only_raises_error(self):
        """测试仅包含空白的文本抛出异常"""
        mock_client = MockLLMClient()
        with pytest.raises(ValueError, match="出院小结文本不能为空"):
            parse_discharge_summary("   ", mock_client)

    def test_text_too_short_raises_error(self):
        """测试文本过短抛出异常"""
        mock_client = MockLLMClient()
        with pytest.raises(ValueError, match="出院小结文本过短"):
            parse_discharge_summary("这是一段很短的文本", mock_client)

    def test_valid_text_parses_successfully(self):
        """测试有效文本成功解析"""
        mock_response = {
            "diagnoses": ["急性支气管炎"],
            "surgeries": [],
            "medications": [{"name": "阿莫西林", "dosage": "0.5g", "frequency": "每日3次"}],
            "instructions": ["注意休息，多饮水"],
            "admission_date": "2024-01-01",
            "discharge_date": "2024-01-05",
            "patient_basic_info": {"name": "张三", "gender": "男", "age": "45岁"}
        }
        mock_client = MockLLMClient(mock_response)

        # 创建一个超过50字符的文本
        text = "患者因" + "反复咳嗽" * 20 + "入院治疗。"

        result = parse_discharge_summary(text, mock_client)

        assert "diagnoses" in result
        assert "surgeries" in result
        assert "medications" in result
        assert "instructions" in result
        assert "raw_text" in result
        assert result["raw_text"] == text
        assert mock_client.call_count == 1


class TestExtractStructuredInfo:
    """测试 extract_structured_info 函数"""

    def test_format_empty_data(self):
        """测试格式化空数据"""
        parsed = {}
        result = extract_structured_info(parsed)
        assert result == ""

    def test_format_with_diagnoses(self):
        """测试格式化包含诊断的数据"""
        parsed = {
            "diagnoses": ["肺炎", "高血压"],
            "admission_date": "2024-01-01",
            "discharge_date": "2024-01-05"
        }
        result = extract_structured_info(parsed)
        assert "诊断" in result
        assert "肺炎" in result
        assert "高血压" in result
        assert "2024-01-01" in result

    def test_format_with_surgeries(self):
        """测试格式化包含手术的数据"""
        parsed = {
            "surgeries": ["阑尾切除术"]
        }
        result = extract_structured_info(parsed)
        assert "手术" in result
        assert "阑尾切除术" in result

    def test_format_with_medications(self):
        """测试格式化包含用药的数据"""
        parsed = {
            "medications": ["阿莫西林 0.5g 每日3次"]
        }
        result = extract_structured_info(parsed)
        assert "用药" in result
        assert "阿莫西林" in result

    def test_format_with_instructions(self):
        """测试格式化包含注意事项的数据"""
        parsed = {
            "instructions": ["注意休息", "定期复查"]
        }
        result = extract_structured_info(parsed)
        assert "注意事项" in result
        assert "注意休息" in result
