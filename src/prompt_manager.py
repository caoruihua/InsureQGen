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


def build_system_prompt(template: Dict[str, Any]) -> str:
    """Build system prompt from template."""
    lines = [
        f"你是一位专业的保险销售培训师。请根据提供的{template.get('name', '')}保险条款内容，生成销售话术问答对。",
        "",
        "要求：",
        "1. 问题要模拟客户真实提问的语气",
        "2. 回答要转化为业务员向客户讲解的口语化话术，不要照读条款",
        "3. 每个问答对必须包含：question（客户提问）、expect_answer（业务员回答）、source_text（条款原文依据）",
        "4. 回答要有温度，专业但不生硬",
        "",
        "请围绕以下维度生成问答：",
    ]

    for dim in template.get("dimensions", []):
        lines.append(f"\n【{dim['category']}】")
        for q in dim.get("questions", []):
            lines.append(f"- {q}")

    return "\n".join(lines)
