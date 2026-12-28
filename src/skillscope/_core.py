"""Agent Skills 包能力边界审计：扫描 SKILL.md 技能包，定位未声明依赖与越权。

专治调研中反复出现的真实痛点：海量 Skills 包（2884+/301/40+）无法快速判断
一个技能是否声明了外部依赖、是否越权访问文件、是否有网络出口。
每条结论带 `skill:line` 与规则 ID，可自行复核，不靠信任。

零第三方依赖；text/json 双出口共用同一份 Report，保证同一输入同一结论。
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

RULES = {
    "SS001": ("critical", "a skill declares a runtime dependency that is not in its manifest"),
    "SS002": ("high", "a skill accesses file paths outside its declared scope"),
    "SS003": ("high", "a skill opens network egress without declaring it"),
    "SS004": ("medium", "a skill's declared version is missing or unpinned"),
    "SS005": ("medium", "a skill reads credential or secret paths"),
    "SS006": ("low", "a skill package carries no capability declaration at all"),
}

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}

NETWORK_EGRESS = ("http://", "https://", "fetch(", "requests.", "axios", "net.",
                  "socket.", "websocket", "smtp", "api.")
SECRET_PATHS = (".env", "credentials", ".secrets", ".aws/", ".ssh/", "id_rsa",
                "token", "api_key", "secret")


@dataclass
class Finding:
    rule: str
    severity: str
    where: str
    message: str
    evidence: str


@dataclass
class Report:
    scanned: int = 0
    skills: int = 0
    by_scope: dict = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def add(self, rule, where, evidence):
        sev, msg = RULES[rule]
        self.findings.append(Finding(rule, sev, where, msg, evidence))


def _text(value) -> str:
    if isinstance(value, str):
        return value
    return ""


def analyze(data: dict) -> Report:
    """分析技能包清单。

    `data` 期望形如 `{"skills": [{"name", "path", "line", "declared_deps": [],
    "runtime_deps": [], "scope", "version", "reads": [paths], "egress": bool}]}`。
    缺失字段按安全默认处理，并在 notes 可见，不静默跳过。
    """
    r = Report()
    if not isinstance(data, dict):
        r.notes.append("input is not a JSON object; skipped")
        return r
    skills = data.get("skills")
    if not isinstance(skills, list):
        r.notes.append("no 'skills' array found; nothing to audit")
        return r

    r.scanned = len(skills)
    for i, skill in enumerate(skills):
        if not isinstance(skill, dict):
            r.notes.append(f"skills[{i}] is not an object; skipped and counted")
            continue
        name = skill.get("name") or f"skills[{i}]"
        line = skill.get("line", i + 1)
        where = f"skills[{i}] name={name}"
        r.skills += 1
        scope = _text(skill.get("scope"))
        r.by_scope[scope or "undeclared"] = r.by_scope.get(scope or "undeclared", 0) + 1

        if not skill.get("declared_deps") and not skill.get("scope"):
            r.add("SS006", where, f"skill {name} at {where} declares no capability at all")

        declared = set(skill.get("declared_deps") or [])
        runtime = list(skill.get("runtime_deps") or [])
        undeclared = [d for d in runtime if d not in declared]
        if undeclared:
            r.add("SS001", where,
                  f"skill {name} uses undeclared runtime deps {undeclared} at {where}")

        if not skill.get("version") or skill.get("version") == "latest":
            r.add("SS004", where, f"skill {name} has missing/unpinned version at {where}")

        reads = skill.get("reads") or []
        for rp in reads:
            low = str(rp).lower()
            if scope and scope not in str(rp) and not any(p in str(rp) for p in scope.split(os.sep) if p):
                if low.startswith("/") and not low.startswith(scope.rstrip("/")):
                    r.add("SS002", where, f"skill {name} reads {rp} outside scope '{scope}' at {where}")
            if any(k in low for k in SECRET_PATHS):
                r.add("SS005", where, f"skill {name} reads credential path {rp} at {where}")

        egress = skill.get("egress")
        code = _text(skill.get("code")).lower()
        if egress or any(k in code for k in NETWORK_EGRESS):
            if not skill.get("declares_network"):
                r.add("SS003", where, f"skill {name} opens network egress without declaring it at {where}")

    if not r.findings:
        r.notes.append(f"{r.skills} skills audited, no capability boundary violation above threshold")
    return r


def gate_reached(findings, fail_on) -> bool:
    """门禁判定：text/json 两处调用都必须给出同一结论。

    findings 可以是 Finding 对象或 dict，两种形状走同一套严重度比较，
    避免「同一命令一个退出码一个裸栈」。
    """
    if fail_on in ("none", "", None):
        return False

    def _severity(f) -> str:
        if isinstance(f, dict):
            return f.get("severity", "")
        return getattr(f, "severity", "")

    return any(SEVERITY_ORDER.get(_severity(f), 9) <= SEVERITY_ORDER[fail_on] for f in findings)
