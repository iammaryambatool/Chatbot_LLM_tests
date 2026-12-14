"""promptfoo provider: sends each question to the real chatbot through Appium.

Reuses the same driver / navigation / ChatbotPage as the pytest suite. Run promptfoo
with `-j 1` (one emulator = one conversation at a time).
"""
import atexit
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.chatbot_page import ChatbotPage  # noqa: E402
from src.config import load_config  # noqa: E402  (also loads .env)
from src.driver import create_driver  # noqa: E402
from src.navigator import navigate_to_chatbot  # noqa: E402

_state: dict = {}


def _page() -> ChatbotPage:
    if "page" not in _state:
        cfg = load_config()
        driver = create_driver()
        atexit.register(driver.quit)
        navigate_to_chatbot(driver, cfg)
        _state["page"] = ChatbotPage(driver, cfg)
    return _state["page"]


def call_api(prompt, options, context):
    try:
        reply = _page().ask(prompt)
    except Exception as e:  # surfaces as an error row in promptfoo, run continues
        return {"error": f"{type(e).__name__}: {e}"}
    if reply.timed_out:
        return {"error": "bot reply timed out", "output": reply.text}
    return {
        "output": reply.text,
        "latencyMs": int(reply.latency_s * 1000),  # send -> reply complete, excludes navigation
        "metadata": {"latency_s": reply.latency_s},
    }
