from unittest.mock import patch
import pytest
from main import create_api_client


def test_create_api_client_reads_from_active_provider():
    config = {
        "api": {"active_provider": "deepseek"},
        "providers": {
            "deepseek": {
                "base_url": "https://api.deepseek.com/v1",
                "model": "deepseek-chat",
                "api_key": "sk-test123"
            }
        }
    }
    with patch("main.OpenAI") as MockOpenAI:
        create_api_client(config)
        MockOpenAI.assert_called_once_with(
            api_key="sk-test123",
            base_url="https://api.deepseek.com/v1"
        )


def test_create_api_client_missing_provider_raises():
    config = {
        "api": {"active_provider": "unknown"},
        "providers": {}
    }
    with pytest.raises(ValueError, match="not found"):
        create_api_client(config)


def test_create_api_client_empty_key_raises():
    config = {
        "api": {"active_provider": "kimi"},
        "providers": {
            "kimi": {
                "base_url": "https://api.moonshot.cn/v1",
                "model": "moonshot-v1-8k",
                "api_key": ""
            }
        }
    }
    with pytest.raises(ValueError, match="empty"):
        create_api_client(config)
