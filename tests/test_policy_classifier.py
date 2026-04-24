import pytest
from src.policy_classifier import classify_policy


def test_classify_annuity_from_text():
    text = "本合同为年金保险合同，被保险人到达约定年龄后领取生存年金。"
    result = classify_policy(text, "some.pdf")
    assert result == "annuity"


def test_classify_life_from_filename():
    text = "这是一个普通的保险条款"
    result = classify_policy(text, "终身寿险条款.pdf")
    assert result == "life"


def test_classify_fallback_to_base():
    text = "这是一份普通的合同"
    result = classify_policy(text, "unknown.pdf")
    assert result == "base"
