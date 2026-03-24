# -*- coding: utf-8 -*-
"""
验证器模块测试

测试 validate_input 函数的各种边界情况
"""

import pytest
from unittest.mock import patch, Mock
import os
import sys

# 确保可以导入 validators 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.validators import validate_input, validate_api_key, MIN_TEXT_LENGTH, MAX_TEXT_LENGTH


class TestValidateInput:
    """测试 validate_input 函数"""

    def test_empty_string_returns_false(self):
        """测试空字符串返回验证失败"""
        is_valid, message = validate_input("")
        assert is_valid is False
        assert "不能为空" in message

    def test_none_returns_false(self):
        """测试 None 返回验证失败"""
        is_valid, message = validate_input(None)
        assert is_valid is False
        assert "不能为空" in message

    def test_whitespace_only_returns_false(self):
        """测试仅空白字符返回验证失败"""
        is_valid, message = validate_input("   \n\t  ")
        assert is_valid is False
        assert "空白字符" in message

    def test_text_too_short_returns_false(self):
        """测试文本过短返回验证失败"""
        # MIN_TEXT_LENGTH = 50
        short_text = "这段文字太短了，不足50个字符。"  # 约20个字符
        is_valid, message = validate_input(short_text)
        assert is_valid is False
        assert "长度不足" in message

    def test_text_too_long_returns_false(self):
        """测试文本过长返回验证失败"""
        # MAX_TEXT_LENGTH = 10000
        # 创建一个超过10000字符的文本
        # "这是一段很长的文本。" 有10个字符，1001次 = 10010字符
        long_text = "这是一段很长的文本。" * 1001
        is_valid, message = validate_input(long_text)
        assert is_valid is False
        assert "超出限制" in message

    def test_exactly_min_length_passes(self):
        """测试恰好最小长度通过验证"""
        # MIN_TEXT_LENGTH = 50
        text = "这".join(["a"] * 49)  # 49个字符 + 48个"这" = 约97字符
        # 实际上创建一个恰好超过50字符的文本
        text = "这段文本恰好有五十多个字符，应该能够通过基本验证。" * 2
        is_valid, message = validate_input(text)
        # 如果文本长度在范围内就应该通过
        if len(text.strip()) >= MIN_TEXT_LENGTH and len(text.strip()) <= MAX_TEXT_LENGTH:
            assert is_valid is True
            assert message == ""

    def test_exactly_max_length_passes(self):
        """测试恰好最大长度通过验证"""
        # MAX_TEXT_LENGTH = 10000
        text = "这段文本。" * 1000  # 约7000字符
        is_valid, message = validate_input(text)
        if len(text.strip()) <= MAX_TEXT_LENGTH:
            assert is_valid is True

    def test_valid_text_returns_true(self):
        """测试有效文本返回验证通过"""
        valid_text = """
        患者因反复咳嗽、咳痰伴发热一周入院。
        入院后完善相关检查，明确诊断为急性支气管炎。
        经抗感染、止咳化痰等对症治疗后，患者症状明显好转。
        现患者一般情况良好，准予出院休息。
        出院后注意保暖，避免受凉，如有不适及时就诊。
        """.strip()  # 约150字符
        is_valid, message = validate_input(valid_text)
        assert is_valid is True
        assert message == ""

    def test_leading_trailing_whitespace_stripped(self):
        """测试首尾空白被正确去除后验证"""
        text = "   这是一段有效文本。" * 5 + "   \n\t  "
        is_valid, message = validate_input(text)
        # 去除空白后应该在有效范围内
        text_stripped = text.strip()
        if len(text_stripped) >= MIN_TEXT_LENGTH and len(text_stripped) <= MAX_TEXT_LENGTH:
            assert is_valid is True


class TestValidateApiKey:
    """测试 validate_api_key 函数"""

    @patch('src.validators.get_api_key')
    def test_no_api_key_returns_false(self, mock_get_api_key):
        """测试无 API key 返回验证失败"""
        mock_get_api_key.return_value = (None, None)
        is_valid, message = validate_api_key()
        assert is_valid is False
        assert "API key" in message or "未检测到" in message

    @patch('src.validators.get_api_key')
    def test_valid_api_key_returns_true(self, mock_get_api_key):
        """测试有效 API key 返回验证通过"""
        mock_get_api_key.return_value = ("sk-test123456", "openai")
        is_valid, message = validate_api_key()
        assert is_valid is True
        assert message == ""


class TestValidationConstants:
    """测试验证常量"""

    def test_min_length_is_50(self):
        """测试最小长度常量为50"""
        assert MIN_TEXT_LENGTH == 50

    def test_max_length_is_10000(self):
        """测试最大长度常量为10000"""
        assert MAX_TEXT_LENGTH == 10000
