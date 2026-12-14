import itertools

import pytest
from selenium.common.exceptions import StaleElementReferenceException

import src.chatbot_page as cp
from src.chatbot_page import ChatbotPage

pytestmark = pytest.mark.unit


class Clock:
    """Fake time: sleep() advances it, so tests are instant and deterministic."""
    def __init__(self):
        self.now = 1000.0

    def time(self):
        return self.now

    def sleep(self, s):
        self.now += s


class El:
    def __init__(self, text="", on_click=None):
        self.text, self.on_click = text, on_click

    def click(self): 
        if self.on_click:
            self.on_click()

    def clear(self): pass
    def send_keys(self, t): self.sent = t


@pytest.fixture
def clock(monkeypatch):
    c = Clock()
    monkeypatch.setattr(cp.time, "time", c.time)
    monkeypatch.setattr(cp.time, "sleep", c.sleep)
    return c


def make_page(monkeypatch, bot_texts, cfg_extra=None):
    """bot_texts: callable(clock_reads) -> list[str]; called each time bot bubbles are read."""
    cfg = {"chatbot": {"input_field": {}, "send_button": {}, "bot_messages": {}, "typing_indicator": {},
                       "response_timeout_s": 20, "stable_for_s": 2, **(cfg_extra or {})}}
    sent = {"v": False}
    monkeypatch.setattr(cp, "wait_for", lambda d, loc, **kw: El(on_click=lambda: sent.update(v=True)))
    monkeypatch.setattr(cp, "find_all", lambda d, loc: [El(t) for t in bot_texts(sent["v"])])
    return ChatbotPage(None, cfg)


def test_returns_stable_reply(monkeypatch, clock):
    page = make_page(monkeypatch, lambda sent: ["old", "Hello!"] if sent else ["old"])
    r = page.ask("hi")
    assert r.text == "Hello!" and not r.timed_out
    assert r.latency_s < 2  # reply appeared immediately; the 2s stability wait is excluded


def test_waits_for_streaming_reply_to_finish(monkeypatch, clock):
    chunks = itertools.chain(["He", "Hello", "Hello wor"], itertools.repeat("Hello world"))
    page = make_page(monkeypatch, lambda sent: ["old", next(chunks)] if sent else ["old"])
    assert page.ask("hi").text == "Hello world"


def test_times_out_when_bot_never_replies(monkeypatch, clock):
    page = make_page(monkeypatch, lambda sent: ["old"])
    r = page.ask("hi")
    assert r.timed_out and r.text == "" and r.latency_s >= 20


def test_timeout_keeps_partial_text(monkeypatch, clock):
    counter = itertools.count()
    page = make_page(monkeypatch, lambda sent: ["old", f"typing{next(counter)}"] if sent else ["old"])
    r = page.ask("hi")  # text keeps changing, never stable
    assert r.timed_out and r.text.startswith("typing")


def test_survives_stale_element(monkeypatch, clock):
    state = {"n": 0}

    def texts(sent):
        if sent:
            state["n"] += 1
            if state["n"] == 1:
                raise StaleElementReferenceException()
            return ["old", "Answer"]
        return ["old"]
    assert make_page(monkeypatch, texts).ask("hi").text == "Answer"


def test_waits_while_typing_indicator_visible(monkeypatch, clock):
    cfg = {"typing_indicator": {"by": "id", "value": "typing"}}
    page = make_page(monkeypatch, lambda sent: ["old", "Done"] if sent else ["old"], cfg)
    shows = itertools.chain([True] * 6, itertools.repeat(False))
    monkeypatch.setattr(page, "_typing_visible", lambda: next(shows))
    r = page.ask("hi")
    assert r.text == "Done" and not r.timed_out


def test_does_not_return_before_stability_window(monkeypatch, clock):
    page = make_page(monkeypatch, lambda sent: ["old", "Hello!"] if sent else ["old"])
    start = clock.now
    page.ask("hi")
    assert clock.now - start >= 2  # must wait stable_for_s before declaring the reply complete


def test_detects_reply_when_visible_bubble_count_does_not_grow(monkeypatch, clock):
    # chat list scrolled: old bubbles leave the screen, so the count stays at 2
    page = make_page(monkeypatch, lambda sent: ["b", "New reply"] if sent else ["a", "b"])
    r = page.ask("hi")
    assert r.text == "New reply" and not r.timed_out
