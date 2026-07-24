# MEMORY

## 已安装工具

### Ponytail (v4.8.4)
- 仓库: https://github.com/DietrichGebert/ponytail
- 本地: `skills/ponytail/`
- 6 个 Skill 已注册: ponytail、ponytail-audit、ponytail-debt、ponytail-gain、ponytail-help、ponytail-review
- 命令: `/ponytail lite|full|ultra`
- 作用: 强制 Agent 优先用标准库/现有功能，避免过度设计（代码量 -54%）

### reducethemtokens / rtt (v0.6.1)
- 仓库: https://github.com/yttrium400/reducethemtokens
- 安装: pip（Python 3.10+）
- 用法: `cd project && rtt install .`
- 作用: 生成代码骨架，减少 90% token 消耗

### 最佳组合
Ponytail（管行为）+ rtt（管输入），互补不冲突。
