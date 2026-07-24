import os

config = '''base_url = "http://127.0.0.1:18888/v1"
wire_api = "responses"
model = "deepseek-v4-pro"
OPENAI_API_KEY = "sk-tli-proxy"
experimental_bearer_token = "PROXY_MANAGED"
'''

config_path = os.path.expanduser('~/.codex/config.toml')
with open(config_path, 'w', encoding='utf-8') as f:
    f.write(config)
print("Config with experimental_bearer_token:")
print(config)
