from src.prompt_manager import load_prompt_template, build_system_prompt


def test_load_annuity_template():
    template = load_prompt_template("annuity")
    assert template["name"] == "annuity"
    assert "dimensions" in template


def test_load_base_fallback():
    template = load_prompt_template("nonexistent")
    assert template["name"] == "base"


def test_build_system_prompt():
    template = load_prompt_template("annuity")
    prompt = build_system_prompt(template, product_name="测试年金险")
    assert "测试年金险" in prompt
    assert "question" in prompt.lower()
    assert "客观" in prompt
