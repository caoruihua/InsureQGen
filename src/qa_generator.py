import json
import time
from typing import List, Dict


def generate_qa_for_chapter(
    client,
    model: str,
    chapter_title: str,
    chapter_content: str,
    system_prompt: str,
    questions_count: int = 5,
    qps_limit: int = 2,
) -> List[Dict[str, str]]:
    """Generate Q&A pairs for a single chapter using LLM API."""
    user_prompt = f"""请根据以下保险条款章节内容，生成 {questions_count} 个销售话术问答对。

章节标题：{chapter_title}

条款内容：
{chapter_content}

请以 JSON 数组格式输出，每个元素包含 question、expect_answer、source_text 三个字段。
确保 source_text 是条款中的原文依据。"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
        )

        content = response.choices[0].message.content
        # Try to extract JSON from markdown code block if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        qa_list = json.loads(content)
        if isinstance(qa_list, list):
            # Enforce source_text from chapter content
            for qa in qa_list:
                if "source_text" not in qa or not qa["source_text"]:
                    qa["source_text"] = chapter_content[:200]
            return qa_list
        return []

    except Exception as e:
        print(f"Error generating QA for chapter '{chapter_title}': {e}")
        return []

    finally:
        # Rate limiting: sleep to respect QPS limit
        if qps_limit > 0:
            time.sleep(1.0 / qps_limit)
