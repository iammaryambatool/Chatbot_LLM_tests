import csv
import json
from datetime import datetime

import pytest

from src.chatbot_page import ChatbotPage
from src.config import ROOT, load_config
from src.driver import create_driver
import os

from src.metrics import Evaluator, NullEvaluator
from src.navigator import navigate_to_chatbot
from src.reporting import append_row, write_summary

RESULTS: list[dict] = []
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")


@pytest.fixture(scope="session")
def cfg():
    return load_config()


@pytest.fixture(scope="session")
def test_cases(cfg):
    with open(ROOT / cfg["evaluation"]["data_file"], encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="session")
def chatbot(cfg):
    driver = create_driver()
    navigate_to_chatbot(driver, cfg)
    yield ChatbotPage(driver, cfg)
    driver.quit()


@pytest.fixture(scope="session")
def evaluator():
    return NullEvaluator() if os.getenv("JUDGE_MODE", "llm").lower() == "off" else Evaluator()


@pytest.fixture(scope="session")
def record():
    def _record(row: dict) -> None:
        RESULTS.append(row)
        append_row(ROOT / "reports" / f"results_{STAMP}.csv", row)  # flushed per test
    return _record


def pytest_generate_tests(metafunc):
    if "case" in metafunc.fixturenames:
        cfg = load_config()
        with open(ROOT / cfg["evaluation"]["data_file"], encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        metafunc.parametrize("case", rows, ids=[r["id"] for r in rows])


def pytest_sessionfinish(session, exitstatus):
    if not RESULTS:
        return
    out = ROOT / "reports"
    summary = write_summary(out / f"summary_{STAMP}.json", RESULTS)
    print(f"\n=== Chatbot eval summary ===\n{json.dumps(summary, indent=2)}\nReports in {out}")
