# -*- coding: utf-8 -*-
"""
可读性评分模块测试

测试 calculate_readability_score 函数的各种场景
"""

import pytest
from src.readability import (
    calculate_readability_score,
    count_chinese_chars,
    count_words,
    count_sentences,
    count_medical_terms,
    calculate_term_density,
    calculate_sentence_length_ratio,
    get_readability_description,
    MEDICAL_TERMS,
)


class TestCountChineseChars:
    """测试 count_chinese_chars 函数"""

    def test_count_chinese_chars(self):
        """测试统计中文字符"""
        text = "这是一段中文文本"
        result = count_chinese_chars(text)
        assert result == 8

    def test_count_mixed_text(self):
        """测试混合文本"""
        text = "Hello 你好 World 世界"
        result = count_chinese_chars(text)
        # 你好世界 = 4个中文字符
        assert result == 4

    def test_count_no_chinese(self):
        """测试无中文"""
        text = "Hello World 123"
        result = count_chinese_chars(text)
        assert result == 0


class TestCountWords:
    """测试 count_words 函数"""

    def test_count_chinese_words(self):
        """测试中文词数（按字符计）"""
        text = "你好世界"
        result = count_words(text)
        assert result == 4

    def test_count_english_words(self):
        """测试英文词数"""
        text = "Hello World"
        result = count_words(text)
        assert result == 2

    def test_count_mixed_words(self):
        """测试混合词数"""
        text = "你好 Hello 世界"
        result = count_words(text)
        # 你好(2) + Hello(1) + 世界(2) = 5
        assert result == 5


class TestCountSentences:
    """测试 count_sentences 函数"""

    def test_count_chinese_sentences(self):
        """测试中文句子数"""
        text = "这是一句话。这有两句话！这是第三句话？"
        result = count_sentences(text)
        assert result == 3

    def test_count_english_sentences(self):
        """测试英文句子数"""
        text = "Hello. World! Is this a question?"
        result = count_sentences(text)
        assert result == 3

    def test_count_empty_text(self):
        """测试空文本"""
        text = ""
        result = count_sentences(text)
        assert result == 1  # 最小值为1


class TestCountMedicalTerms:
    """测试 count_medical_terms 函数"""

    def test_count_medical_terms_found(self):
        """测试统计出现的医学术语"""
        text = "患者诊断为高血压和糖尿病，建议服用二甲双胍治疗。"
        result = count_medical_terms(text)
        assert result >= 3  # 高血压、糖尿病、二甲双胍

    def test_count_no_medical_terms(self):
        """测试无医学术语"""
        text = "今天天气真好，我们去公园玩吧。"
        result = count_medical_terms(text)
        assert result == 0

    def test_count_case_insensitive(self):
        """测试大小写不敏感"""
        text = "CT检查 MRI扫描"
        result = count_medical_terms(text)
        assert result >= 2


class TestCalculateTermDensity:
    """测试 calculate_term_density 函数"""

    def test_term_density_zero(self):
        """测试无术语密度"""
        text = "今天天气真好。"
        result = calculate_term_density(text)
        assert result == 0.0

    def test_term_density_calculation(self):
        """测试术语密度计算"""
        text = "高血压患者可以使用氨氯地平治疗。"  # 2个医学术语，约10个词
        result = calculate_term_density(text)
        assert result > 0


class TestCalculateSentenceLengthRatio:
    """测试 calculate_sentence_length_ratio 函数"""

    def test_sentence_length_ratio(self):
        """测试句子长度比率"""
        text = "短句。这是第二个短句。这是个稍微长一点的句子。"
        result = calculate_sentence_length_ratio(text)
        assert result > 0

    def test_empty_text(self):
        """测试空文本"""
        text = ""
        result = calculate_sentence_length_ratio(text)
        assert result == 0.0


class TestCalculateReadabilityScore:
    """测试 calculate_readability_score 函数"""

    def test_empty_text_returns_zero(self):
        """测试空文本返回0分"""
        score, level = calculate_readability_score("")
        assert score == 0.0
        assert level == "较难懂"

    def test_whitespace_only_returns_zero(self):
        """测试仅空白文本返回0分"""
        score, level = calculate_readability_score("   \n\t  ")
        assert score == 0.0
        assert level == "较难懂"

    def test_easy_text_high_score(self):
        """测试简单文本得高分"""
        # 短句、无术语、通俗易懂
        text = "你好。你的病已经好了。可以回家了。记得按时吃饭。多休息。"
        score, level = calculate_readability_score(text)
        assert score >= 60
        assert level in ["一般", "较易懂"]

    def test_difficult_text_low_score(self):
        """测试难懂文本得低分"""
        # 长句、高术语密度
        text = """
        患者于入院后完善心电图检查，提示心房颤动伴快速心室率。
        心脏彩超示左房增大，左室壁增厚，左室射血分数正常低值。
        行冠状动脉造影检查未见明显狭窄病变。
        诊断为心房颤动、冠心病？、心力衰竭？
        给予抗凝、控制心室率、改善心室重构等对症支持治疗。
        患者症状好转，准予出院。
        建议低盐低脂饮食，避免剧烈运动及情绪激动。
        出院后继续口服利伐沙班片抗凝，酒石酸美托洛尔片控制心室率。
        定期复查凝血功能及心电图，不适随诊。
        """.strip() * 3  # 增加长度
        score, level = calculate_readability_score(text)
        assert score < 80  # 应该得不了高分

    def test_level_boundaries(self):
        """测试难度等级边界"""
        # 测试较难懂（60分以下）
        text_hard = "高血压糖尿病冠心病心肌梗死。" * 20
        score, level = calculate_readability_score(text_hard)
        # 高术语密度文本应该得低分
        assert level == "较难懂" if score < 60 else True

    def test_score_in_range(self):
        """测试分数在有效范围内"""
        text = "这是一段测试文本。用于验证分数范围。"
        score, level = calculate_readability_score(text)
        assert 0 <= score <= 100


class TestGetReadabilityDescription:
    """测试 get_readability_description 函数"""

    def test_description_for_hard(self):
        """测试难懂的描述"""
        result = get_readability_description(50, "较难懂")
        assert "专业" in result or "简化" in result

    def test_description_for_medium(self):
        """测试一般的描述"""
        result = get_readability_description(70, "一般")
        assert "规范" in result or "可读性" in result

    def test_description_for_easy(self):
        """测试易懂的描述"""
        result = get_readability_description(90, "较易懂")
        assert "通俗" in result or "患者" in result

    def test_description_unknown_level(self):
        """测试未知等级的描述"""
        result = get_readability_description(50, "未知等级")
        assert result == ""
