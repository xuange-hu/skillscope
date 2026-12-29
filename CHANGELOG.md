# Changelog

## [0.1.1] - 2026-12-29

### Fixed
- 修复 findings 文本渲染按严重度排序（此前 medium 被字典序排到 low 之后）
- 简化 SS002 越权判定，移除死分支与未用的 os import
## [0.1.0] - 2026-12-28

### Added
- 初始版本：6 条审计规则（SS001, SS002, SS003, SS004, SS005, SS006）
- 零第三方依赖，text/json 双出口共用同一份 Report
- `--fail-on` 门禁退出码，可直接接入 CI
- 证据式输出：每条结论带 `file:line` 与规则 ID，可自行复核
- 英文 README + 中文快速入门、CONTRIBUTING、DESIGN、MIT LICENSE
- GitHub Actions CI（4 条 Python 版本腿 + badge-check）
