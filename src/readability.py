"""
可读性评分模块
计算患者版出院小结的文字难度评分
"""

import re
from typing import Dict, Tuple

# 常用医学术语列表（用于计算术语密度）
MEDICAL_TERMS = {
    # 疾病诊断
    "高血压", "糖尿病", "冠心病", "心肌梗死", "心绞痛", "心力衰竭", "心律失常",
    "脑梗死", "脑出血", "卒中", "偏瘫", "截瘫",
    "肺炎", "支气管炎", "肺气肿", "哮喘", "慢阻肺", "肺结核",
    "胃炎", "胃溃疡", "十二指肠溃疡", "结肠炎", "肝炎", "肝硬化", "胆囊炎", "胆结石", "胰腺炎",
    "肾炎", "肾衰竭", "尿毒症", "肾病综合征",
    "贫血", "白血病", "血小板减少", "血友病",
    "关节炎", "风湿病", "类风湿性关节炎", "骨质疏松", "腰椎间盘突出", "颈椎病",
    "青光眼", "白内障", "结膜炎", "角膜炎",
    "中耳炎", "鼻炎", "咽炎", "喉炎", "扁桃体炎",
    "湿疹", "荨麻疹", "银屑病", "皮炎",
    "妊娠", "分娩", "流产", "早产", "过期妊娠",
    "肿瘤", "癌症", "恶性肿瘤", "良性肿瘤", "转移", "复发",
    "感染", "炎症", "发热", "休克", "昏迷",

    # 手术操作
    "手术", "切除", "根治术", "改良根治术", "腔镜手术", "微创手术", "开放手术",
    "搭桥", "支架", "介入", "造影", "穿刺", "引流", "换药", "清创",
    "化疗", "放疗", "靶向治疗", "免疫治疗",

    # 检查检验
    "血常规", "尿常规", "生化", "凝血", "免疫", "肿瘤标志物",
    "心电图", "超声", "CT", "MRI", "X光", "胸片", "造影检查",
    "胃镜", "肠镜", "支气管镜", "喉镜",

    # 药物名称
    "阿司匹林", "布洛芬", "对乙酰氨基酚", "吗啡", "芬太尼",
    "青霉素", "头孢", "阿莫西林", "红霉素", "阿奇霉素", "左氧氟沙星", "甲硝唑",
    "胰岛素", "二甲双胍", "格列美脲", "吡格列酮",
    "氨氯地平", "硝苯地平", "贝那普利", "缬沙坦", "美托洛尔", "比索洛尔",
    "阿托伐他汀", "瑞舒伐他汀", "非诺贝特",
    "奥美拉唑", "兰索拉唑", "泮托拉唑", "雷贝拉唑",
    "华法林", "氯吡格雷", "替格瑞洛", "利伐沙班", "达比加群",

    # 医学术语
    "收缩压", "舒张压", "脉搏", "心率", "呼吸", "体温", "血压",
    "空腹", "餐后", "随机血糖", "糖化血红蛋白",
    "术前", "术后", "围手术期", "急性期", "慢性期", "稳定期",
    "痊愈", "好转", "稳定", "恶化", "无效",
    "禁忌", "适应症", "并发症", "不良反应", "副作用",
    "剂量", "用法", "疗程", "频次", "一日", "一次", "二次",
    "口服", "静脉", "肌肉", "皮下", "外用", "雾化", "吸入",
    "入院", "出院", "转科", "会诊", "抢救", "病危", "病重",
    "医嘱", "处方", "诊断", "鉴别诊断", "出院小结", "病程记录",
    "ct", "mr", "mri", "ecg", "eeg",
}

# 转换为小写以便不区分大小写匹配
MEDICAL_TERMS_LOWER = {term.lower() for term in MEDICAL_TERMS}


def count_chinese_chars(text: str) -> int:
    """统计中文字符数量"""
    return len(re.findall(r'[\u4e00-\u9fff]', text))


def count_words(text: str) -> int:
    """估算词数（中文按字符计，英文按空格分词）"""
    chinese_chars = count_chinese_chars(text)
    english_words = len(re.findall(r'[a-zA-Z]+', text))
    return chinese_chars + english_words


def count_sentences(text: str) -> int:
    """统计句子数量（中文句号、感叹号、问号，英文句号、感叹号、问号）"""
    # 去除空格后统计
    text_no_space = re.sub(r'\s+', '', text)
    # 中文句子结束符
    chinese_sentences = len(re.findall(r'[。！？]', text_no_space))
    # 英文句子结束符
    english_sentences = len(re.findall(r'[.!?](?![a-zA-Z]\.)', text))
    return max(chinese_sentences + english_sentences, 1)


def count_medical_terms(text: str) -> int:
    """统计医学术语出现次数"""
    text_lower = text.lower()
    count = 0
    for term in MEDICAL_TERMS_LOWER:
        # 使用正则匹配完整词
        count += len(re.findall(rf'{re.escape(term)}', text_lower))
    return count


def calculate_term_density(text: str) -> float:
    """计算医学术语密度（术语数/总词数）"""
    word_count = count_words(text)
    if word_count == 0:
        return 0.0
    term_count = count_medical_terms(text)
    return term_count / word_count


def calculate_sentence_length_ratio(text: str) -> float:
    """计算平均句子长度（词数/句子数）"""
    word_count = count_words(text)
    sentence_count = count_sentences(text)
    if sentence_count == 0:
        return 0.0
    return word_count / sentence_count


def calculate_readability_score(text: str) -> Tuple[float, str]:
    """
    计算可读性评分

    算法说明：
    1. 术语密度分数（0-40分）：术语密度越高，得分越低（患者版应减少术语使用）
    2. 句子长度分数（0-40分）：平均句子越长，得分越低
    3. 段落结构分数（0-20分）：适当的段落分隔有助于理解

    返回：
        Tuple[float, str]: (分数, 难度等级)
        - 分数：0-100
        - 难度等级：'较难懂' (0-60), '一般' (60-80), '较易懂' (80-100)
    """
    if not text or not text.strip():
        return 0.0, '较难懂'

    # 1. 术语密度分数（术语越少越好，40分满分）
    term_density = calculate_term_density(text)
    # 密度从0到0.15（15%术语）对应40分到0分
    term_score = max(0, 40 * (1 - term_density / 0.15)) if term_density < 0.15 else 0

    # 2. 句子长度分数（句子越短越好，40分满分）
    avg_sentence_length = calculate_sentence_length_ratio(text)
    # 平均句子长度从5词到25词对应40分到0分
    sentence_score = max(0, 40 * (1 - (avg_sentence_length - 5) / 20)) if avg_sentence_length > 5 else 40

    # 3. 段落结构分数（适当的段落分隔，20分满分）
    paragraphs = re.split(r'\n+', text.strip())
    paragraphs = [p.strip() for p in paragraphs if p.strip()]
    para_count = len(paragraphs)
    word_count = count_words(text)
    # 理想情况：每50-100词一段
    if para_count == 0:
        para_score = 0
    elif word_count == 0:
        para_score = 0
    else:
        words_per_para = word_count / para_count
        # 50-100词/段为理想，偏离则扣分
        if 30 <= words_per_para <= 100:
            para_score = 20
        elif words_per_para < 30:
            para_score = 20 * (words_per_para / 30)
        else:
            para_score = max(0, 20 * (1 - (words_per_para - 100) / 100))

    total_score = term_score + sentence_score + para_score
    total_score = min(100, max(0, total_score))

    # 确定难度等级
    if total_score < 60:
        level = '较难懂'
    elif total_score < 80:
        level = '一般'
    else:
        level = '较易懂'

    return round(total_score, 1), level


def get_readability_description(score: float, level: str) -> str:
    """获取可读性评分的文字描述"""
    descriptions = {
        '较难懂': '文本包含较多专业医学术语或句子较长，建议简化表达以便患者理解。',
        '一般': '文本可读性一般，语言较为规范。',
        '较易懂': '文本通俗易懂，适合患者阅读。'
    }
    return descriptions.get(level, '')


if __name__ == '__main__':
    # 简单测试
    test_text = "患者男性，65岁，因反复胸闷、心悸入院。入院后完善心电图检查，提示心房颤动。给予抗凝、控制心室率等对症治疗后，患者症状好转，准予出院。建议低盐低脂饮食，避免剧烈运动，定期复查凝血功能及心电图。"
    score, level = calculate_readability_score(test_text)
    print(f"可读性评分: {score}")
    print(f"难度等级: {level}")
    print(f"说明: {get_readability_description(score, level)}")