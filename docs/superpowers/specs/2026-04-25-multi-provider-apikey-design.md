# 多厂商 API Key YAML 配置设计

## 背景
当前 `config.yaml` 使用 `api_key_env` 引用环境变量名来读取 API key，不便于直接修改和切换模型厂商。

## 目标
- 将 API key 直接托管在 `config.yaml` 中
- 支持配置多个模型厂商（DeepSeek、Kimi 等），一键切换
- 保持向后切换的灵活性

## 设计方案

### 配置结构

```yaml
api:
  active_provider: "deepseek"
  max_retries: 3
  qps_limit: 2

providers:
  deepseek:
    base_url: "https://api.deepseek.com/v1"
    model: "deepseek-chat"
    api_key: "sk-xxx"
  kimi:
    base_url: "https://api.moonshot.cn/v1"
    model: "moonshot-v1-8k"
    api_key: "sk-yyy"

generation:
  output_mode: separate
  output_dir: ./output/
  questions_per_chapter: 5

logging:
  level: INFO
  file: logs/error.log
```

### 代码变更

**`main.py` — `create_api_client()`：**
1. 读取 `config["api"]["active_provider"]`
2. 从 `config["providers"][active_provider]` 获取 `base_url`、`model`、`api_key`
3. 如果 `active_provider` 缺失或对应 provider 不存在，抛出清晰的 `ValueError`
4. `api_key` 为空字符串时同样报错

### 错误处理

| 场景 | 行为 |
|---|---|
| `active_provider` 缺失 | `ValueError: active_provider not set in config` |
| provider 名不存在于 `providers` | `ValueError: provider 'xxx' not found in providers` |
| `api_key` 为空 | `ValueError: api_key is empty for provider 'xxx'` |

### 边界情况
- 保留 `model` 和 `qps_limit` 等参数按原逻辑透传
- `max_retries` 继续放在 `api` 下，不放入各 provider（全局共享）
