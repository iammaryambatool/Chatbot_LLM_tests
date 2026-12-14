import csv
import json

import pytest

import src.config as config
from src.reporting import append_row, summarize, write_summary

pytestmark = pytest.mark.unit


def row(**kw):
    base = dict(id="T1", answer="a", correctness=4, relevance=5, faithfulness=4, similarity=0.8,
                latency_s=2.0, passed=1, judge_error="")
    return {**base, **kw}


# ---- config
def test_flow_overrides_placeholder_locators(tmp_path, monkeypatch):
    flow = tmp_path / "flow.json"
    flow.write_text(json.dumps({"navigation": [{"action": "tap"}],
                                "chatbot": {"input_field": {"by": "id", "value": "x"}}}))
    monkeypatch.setattr(config, "FLOW_FILE", flow)
    cfg = config.load_config()
    assert cfg["flow_loaded"] and cfg["chatbot"]["input_field"]["value"] == "x"
    assert set(config.unresolved_locators(cfg)) == {"send_button", "bot_messages"}


def test_missing_flow_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "FLOW_FILE", tmp_path / "nope.json")
    cfg = config.load_config()
    assert not cfg["flow_loaded"] and cfg["navigation"] == []
    assert len(config.unresolved_locators(cfg)) == 3


# ---- reporting
def test_append_row_writes_header_once(tmp_path):
    p = tmp_path / "r" / "out.csv"
    append_row(p, row(id="A"))
    append_row(p, row(id="B"))
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    assert [r["id"] for r in rows] == ["A", "B"]


def test_summary_excludes_judge_errors_and_empty_answers():
    s = summarize([row(correctness=4), row(correctness=2), row(correctness=0, judge_error="boom", passed=0),
                   row(correctness=0, answer="", passed=0)])
    assert s["correctness"] == 3.0 and s["judged"] == 2 and s["cases"] == 4 and s["pass_rate"] == 0.5


def test_summary_empty_and_all_unjudged(tmp_path):
    assert summarize([]) == {}
    assert summarize([row(judge_error="x", passed=0)])["correctness"] is None
    assert write_summary(tmp_path / "s.json", []) == {} and not (tmp_path / "s.json").exists()


def test_summary_ignores_rows_marked_not_judged():
    s = summarize([row(judged=0, correctness=0, passed=1), row(judged=0, correctness=0, passed=1)])
    assert s["correctness"] is None and s["judged"] == 0 and s["pass_rate"] == 1.0


def test_test_cases_file_env_override(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "FLOW_FILE", tmp_path / "none.json")
    monkeypatch.setenv("TEST_CASES_FILE", "data/local/x.csv")
    assert config.load_config()["evaluation"]["data_file"] == "data/local/x.csv"


def test_local_capabilities_file_takes_precedence(monkeypatch, tmp_path):
    import json as _j
    import src.env_manager as em
    (tmp_path / "capabilities.json").write_text(_j.dumps({"who": "public"}))
    monkeypatch.setattr(em, "CAPS_FILE", tmp_path / "capabilities.json")
    assert em.load_caps_file() == {"who": "public"}
    (tmp_path / "capabilities.local.json").write_text(_j.dumps({"who": "local"}))
    assert em.load_caps_file() == {"who": "local"}
