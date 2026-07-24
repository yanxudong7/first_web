import os

config_path = os.path.expanduser('~/.codex/config.toml')
config = '''[model_providers.openai]
name = "T粒加油站"
base_url = "https://api.wiselink.cc/v1"
wire_api = "chat"
api_key = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

model = "deepseek-v4-pro"

[windows]
sandbox = "unelevated"

[projects.'d:\\c++text']
trust_level = "trusted"

[projects.'c:\\users\\suandetian\\.openclaw\\workspace']
trust_level = "trusted"
'''

with open(config_path, 'w') as f:
    f.write(config)
print("Updated config with proper TOML format")
print(config)
