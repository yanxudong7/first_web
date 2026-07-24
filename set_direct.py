import os

config_path = os.path.expanduser('~/.codex/config.toml')
config = '''base_url = "https://api.wiselink.cc/v1"
wire_api = "responses"
model = "deepseek-v4-pro"
model_provider = "openai"
OPENAI_API_KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

[windows]
sandbox = "unelevated"

[projects.'d:\\c++text']
trust_level = "trusted"

[projects.'c:\\users\\suandetian\\.openclaw\\workspace']
trust_level = "trusted"
'''

with open(config_path, 'w') as f:
    f.write(config)
print(f"Written to {config_path}")
print(config)
