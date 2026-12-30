# skillscope

![tests](https://img.shields.io/badge/tests-14%20passing-brightgreen)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

**30-second pitch (copy-paste)**
Know what an agent skill package can actually reach before you install it. skillscope audits SKILL.md packages for undeclared external dependencies, file access that escapes the declared scope, missing network-egress declarations, and version drift — each finding carries a rule ID and the exact line in the skill, so you can verify the boundary instead of trusting the author. Zero-dependency Python, one command, exit=1 on critical for CI.

> **审计 Agent Skills 包的能力边界与未声明依赖，在海量技能包里快速判断越权与风险。**

**解决谁的什么痛点**：2884+/301/40+ 个 Skills 包无法快速判断是否声明了外部依赖、是否越权访问文件、是否有网络出口。

## 为什么需要它

2884+/301/40+ 个 Skills 包无法快速判断是否声明了外部依赖、是否越权访问文件、是否有网络出口。

skillscope 把这些信号变成**可复核的证据**：每条结论带 `file:line` 与规则 ID，
你不必信任工具，可以自己验证。

## 快速开始（中文）

```bash
# 1. 安装（零依赖，Python 3.10+）
pip install -e .

# 2. 跑一次审计（用自带的真实夹具）
skillscope --input config/skillscope.json --fail-on none

# 3. 接入 CI 门禁
skillscope --input config/skillscope.json --fail-on critical
```

输出含 skills/by_scope/findings，每条带 skill:line 与规则 ID

## Installation

```bash
pip install -e .
```

Requires Python 3.10+. Zero third-party dependencies.

## Quick Start

```bash
skillscope --input config/skillscope.json --fail-on high
```

## Rules

| 规则 ID | 级别 | 说明 |
|---|---|---|
| `SS001` | critical | 技能使用了清单未声明的运行时依赖 |
| `SS002` | high | 技能访问声明范围之外的文件路径 |
| `SS003` | high | 技能未声明即开启网络出口 |
| `SS004` | medium | 技能版本缺失或未钉版本 |
| `SS005` | medium | 技能读取凭据或密钥路径 |
| `SS006` | low | 技能包无任何能力声明 |

## Design identity

- **Evidence-based output** — every finding carries a `file:line` and rule ID, reproducible not trusted.
- **Silence is failure** — skips and zero-results always emit a visible note.
- **text/json share one Report** — both exits give the same conclusion.
- **Zero dependencies** — standard library only.

## Limitations

- 输入格式为 JSON 台账/清单，不直接解析各 AI CLI 的原生日志格式。
- 阈值（ceiling/tolerance）为默认值，需按实际环境调参。
- 不做运行时拦截，只做离线审计与门禁判定。

## License

MIT
