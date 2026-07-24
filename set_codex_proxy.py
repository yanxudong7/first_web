import os

config = '''[model_providers.tli]
name = "T粒加油站"
base_url = "http://127.0.0.1:18888/v1"
wire_api = "responses"
api_key = "sk-tli-proxy"

model = "deepseek-v4-pro"
model_provider = "tli"
'''

config_path = os.path.expanduser('~/.codex/config.toml')
with open(config_path, 'w', encoding='utf-8') as f:
    f.write(config)
print("Fixed config!")
print(config)
