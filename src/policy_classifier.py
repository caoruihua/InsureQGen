KEYWORD_MAP = {
    "annuity": ["年金", "养老", "生存金", "祝寿金"],
    "critical_illness": ["重疾", "重大疾病", "轻症", "中症", "中度疾病"],
    "medical": ["医疗", "住院", "门诊", "报销", "百万医疗"],
    "life": ["寿险", "身故", "定期寿", "终身寿", "两全"],
    "health": ["健康", "护理", "失能"],
}


def classify_policy(text: str, filename: str) -> str:
    """Classify insurance policy type from text and filename."""
    combined = f"{text} {filename}"

    for policy_type, keywords in KEYWORD_MAP.items():
        for kw in keywords:
            if kw in combined:
                return policy_type

    return "base"
