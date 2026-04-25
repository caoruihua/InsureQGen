import json
from pathlib import Path
from typing import Any, Dict

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt_template(policy_type: str) -> Dict[str, Any]:
    """Load prompt template for a given policy type."""
    template_path = PROMPTS_DIR / f"{policy_type}.json"
    if not template_path.exists():
        template_path = PROMPTS_DIR / "base.json"

    with open(template_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_system_prompt(template: Dict[str, Any], product_name: str = "") -> str:
    """Build system prompt from template."""
    lines = [
        f"你是保险公司内部智能查询系统的知识库助手。请根据提供的《{product_name}》保险条款内容，生成内部查询问答对。",
        "",
        "要求：",
        f"1. question（问题）中必须明确带上保险产品名称《{product_name}》，格式如：《{product_name}》的犹豫期是多久？",
        "2. expect_answer（回答）要客观、准确地陈述条款内容，不要添加销售话术、推销语气或主观评价",
        "3. 回答要简洁直接，引用条款原文的核心信息即可，不需要铺垫或寒暄",
        "4. 每个问答对必须包含：question（查询问题）、expect_answer（客观回答）、source_text（条款原文依据）",
        "5. source_text 必须是条款中的原文片段，作为回答的依据",
        "",
        "请围绕以下维度生成问答：",
    ]

    for dim in template.get("dimensions", []):
        lines.append(f"\n【{dim['category']}】")
        for q in dim.get("questions", []):
            if product_name:
                q = q.replace("这款产品", f"《{product_name}》")
            lines.append(f"- {q}")

    return "\n".join(lines)
