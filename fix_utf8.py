import os

config_path = os.path.expanduser('~/.codex/config.toml')

lines = [
    '[model_providers.openai]',
    'name = "T粒加油站"',
    'base_url = "https://api.wiselink.cc/v1"',
    'wire_api = "chat"',
    'api_key = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"',
    '',
    'model = "deepseek-v4-pro"',
    '',
    '[windows]',
    'sandbox = "unelevated"',
    '',
    "[projects.'d:\\c++text']",
    'trust_level = "trusted"',
    '',
    "[projects.'c:\\users\\suandetian\\.openclaw\\workspace']",
    'trust_level = "trusted"',
]

with open(config_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print("Written with proper UTF-8 encoding")
# Verify
with open(config_path, 'r', encoding='utf-8') as f:
    print(f.read())
