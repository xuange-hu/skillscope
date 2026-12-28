"""skillscope 回归：规则命中、双出口一致、门禁退出码、证据可复核。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skillscope._core import analyze, gate_reached  # noqa: E402

CFG = ROOT / "config" / "skillscope.json"
RULE_IDS = {"SS001", "SS002", "SS003", "SS004", "SS005", "SS006"}


def _data() -> dict:
    return json.loads(CFG.read_text(encoding="utf-8"))


def _rules(report):
    return {f.rule for f in report.findings}


def test_fixture_triggers_expected_findings():
    report = analyze(_data())
    assert len(report.findings) >= 4
    assert _rules(report) <= RULE_IDS
    assert "SS001" in _rules(report)
    assert "SS002" in _rules(report)
    assert "SS005" in _rules(report)


def test_aggregates_are_computed_not_hardcoded():
    report = analyze(_data())
    assert report.skills == 5
    assert report.scanned == 5
    assert report.by_scope["undeclared"] == 1


def test_network_egress_is_visible():
    report = analyze(_data())
    assert "SS003" in _rules(report)


def test_opaque_skill_is_visible():
    report = analyze(_data())
    assert "SS006" in _rules(report)


def test_non_dict_input_is_visible_and_safe():
    report = analyze(["not", "an", "object"])
    assert report.scanned == 0
    assert any("not a JSON object" in n for n in report.notes)


def test_no_skills_array_notes_explicitly():
    report = analyze({})
    assert any("no 'skills' array" in n for n in report.notes)


def test_gate_none_never_blocks():
    report = analyze(_data())
    assert gate_reached([f.__dict__ for f in report.findings], "none") is False


def test_gate_levels_block_only_at_or_above_threshold():
    report = analyze(_data())
    payload = [f.__dict__ for f in report.findings]
    for level in ("critical", "high", "medium", "low"):
        assert gate_reached(payload, level) is True


def test_gate_no_findings_never_blocks():
    report = analyze({"skills": [{"name": "ok", "declared_deps": ["json"],
                                 "runtime_deps": ["json"], "scope": "/p",
                                 "version": "1.0.0", "reads": ["/p/a"],
                                 "egress": False, "code": ""}]})
    assert report.findings == []
    for level in ("critical", "high", "medium", "low"):
        assert gate_reached([f.__dict__ for f in report.findings], level) is False


def test_every_finding_has_reproducible_evidence():
    report = analyze(_data())
    for f in report.findings:
        assert f.where, f"finding {f.rule} has no location"
        assert f.evidence, f"finding {f.rule} has no evidence"


def test_text_and_json_report_agree_on_counts():
    sys.path.insert(0, str(ROOT / "src"))
    from skillscope.__main__ import _render_json, _render_text

    report = analyze(_data())
    text = _render_text(report)
    parsed = json.loads(_render_json(report))
    assert parsed["skills"] == report.skills
    assert len(parsed["findings"]) == len(report.findings)
    assert f"skills      : {report.skills}" in text
