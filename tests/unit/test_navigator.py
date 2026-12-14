import pytest
from selenium.common.exceptions import TimeoutException

import src.navigator as nav

pytestmark = pytest.mark.unit
STEP = {"action": "tap", "label": "Search", "locators": [{"by": "text", "value": "Search"}], "x_pct": 0.3, "y_pct": 0.5}


class Driver:
    def __init__(self):
        self.gestures = []

    def get_window_size(self):
        return {"width": 1000, "height": 2000}

    def execute_script(self, name, args):
        self.gestures.append((name, args))


def test_first_step_waits_longer_for_slow_app_start(monkeypatch):
    seen = []
    monkeypatch.setattr(nav, "wait_for", lambda d, loc, timeout, clickable: (seen.append(timeout), type("E", (), {"click": lambda s: None})())[1])
    nav._tap(Driver(), STEP, 1)
    nav._tap(Driver(), STEP, 2)
    assert seen == [nav.FIRST_STEP_TIMEOUT_S, nav.STEP_TIMEOUT_S] and seen[0] > seen[1]


def test_falls_back_to_coordinates(monkeypatch):
    def boom(*a, **k):
        raise TimeoutException()
    monkeypatch.setattr(nav, "wait_for", boom)
    d = Driver()
    nav._tap(d, STEP, 2)
    assert d.gestures == [("mobile: clickGesture", {"x": 300, "y": 1000})]


def test_fails_when_no_locator_and_no_coordinates(monkeypatch):
    monkeypatch.setattr(nav, "wait_for", lambda *a, **k: (_ for _ in ()).throw(TimeoutException()))
    with pytest.raises(RuntimeError, match="nothing matched"):
        nav._tap(Driver(), {"action": "tap", "label": "x", "locators": []}, 2)
