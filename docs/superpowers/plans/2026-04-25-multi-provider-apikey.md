# Multi-Provider API Key Config Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refactor API key management from env-var to YAML-based multi-provider config with active_provider selector.

**Architecture:** Move provider-specific settings (base_url, model, api_key) into a `providers` mapping in config.yaml. `create_api_client()` reads from the active provider. `process_single_pdf()` reads model from the same provider config.

**Tech Stack:** Python 3.11, PyYAML, OpenAI SDK, pytest

---

### Task 1: Update config.yaml

**Files:**
- Modify: `config.yaml`

- [ ] **Step 1: Rewrite config.yaml**

Replace the entire file with:

```yaml
api:
  active_provider: "deepseek"
  max_retries: 3
  qps_limit: 2

providers:
  deepseek:
    base_url: "https://api.deepseek.com/v1"
    model: "deepseek-chat"
    api_key: "sk-53d7889cd8d44490960deb0a6cd84520"
  kimi:
    base_url: "https://api.moonshot.cn/v1"
    model: "moonshot-v1-8k"
    api_key: ""

generation:
  output_mode: separate
  output_dir: ./output/
  questions_per_chapter: 5

logging:
  level: INFO
  file: logs/error.log
```

- [ ] **Step 2: Commit**

```bash
git add config.yaml
git commit -m "config: migrate to multi-provider API key structure"
```

---

### Task 2: Add tests for new config loading

**Files:**
- Create: `tests/test_main.py`

- [ ] **Step 1: Write failing test for create_api_client with provider config**

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_main.py -v
```

Expected: `KeyError` or `ValueError` because `create_api_client` still uses old env-var logic.

---

### Task 3: Implement new create_api_client and update process_single_pdf

**Files:**
- Modify: `main.py:38-47` (create_api_client)
- Modify: `main.py:103-106` (process_single_pdf model lookup)

- [ ] **Step 1: Rewrite create_api_client()**

Replace the function body:

```python
def create_api_client(config: dict) -> OpenAI:
    api_config = config.get("api", {})
    active_provider = api_config.get("active_provider")
    if not active_provider:
        raise ValueError("active_provider not set in config")

    provider_config = config.get("providers", {}).get(active_provider)
    if not provider_config:
        raise ValueError(f"provider '{active_provider}' not found in providers")

    api_key = provider_config.get("api_key", "")
    if not api_key:
        raise ValueError(f"api_key is empty for provider '{active_provider}'")

    return OpenAI(
        api_key=api_key,
        base_url=provider_config.get("base_url", "https://api.deepseek.com/v1"),
    )
```

- [ ] **Step 2: Update model lookup in process_single_pdf()**

In `process_single_pdf()`, replace:

```python
    api_config = config.get("api", {})
    model = api_config.get("model", "deepseek-chat")
    qps_limit = api_config.get("qps_limit", 2)
```

With:

```python
    api_config = config.get("api", {})
    active_provider = api_config.get("active_provider", "deepseek")
    provider_config = config.get("providers", {}).get(active_provider, {})
    model = provider_config.get("model", "deepseek-chat")
    qps_limit = api_config.get("qps_limit", 2)
```

- [ ] **Step 3: Run tests**

```bash
pytest tests/test_main.py -v
```

Expected: All 3 tests pass.

- [ ] **Step 4: Run full test suite**

```bash
pytest tests/ -v
```

Expected: All tests pass.

- [ ] **Step 5: Commit**

```bash
git add tests/test_main.py main.py
git commit -m "feat: implement multi-provider API key config"
```

---

## Self-Review Checklist

1. **Spec coverage:**
   - `active_provider` field added to config
   - `providers` mapping with base_url/model/api_key
   - `create_api_client` reads from active provider
   - Clear error messages for missing/empty provider config
   - `process_single_pdf` reads model from provider config

2. **Placeholder scan:** No placeholders found.

3. **Type consistency:** `create_api_client(config: dict) -> OpenAI` signature unchanged.
