import os

config = '''[model_providers.openai]
name = "T粒加油站"
base_url = "https://api.wiselink.cc/v1"
wire_api = "chat"
api_key = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

model = "deepseek-v4-pro"

[windows]
sandbox = "unelevated"
'''

config_path = os.path.expanduser('~/.codex/config.toml')
with open(config_path, 'w', encoding='utf-8') as f:
    f.write(config)
print("Done!")
