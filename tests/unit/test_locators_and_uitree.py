import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from appium.webdriver.common.appiumby import AppiumBy

from src.locators import to_locator
from src.uitree import bounds, element_at, label_of, locators_for

pytestmark = pytest.mark.unit
FIX = Path(__file__).parent.parent / "fixtures"
ROOT = ET.fromstring((FIX / "chat_screen.xml").read_text(encoding="utf-8"))
SCREEN = 1000 * 2000


def find(**attr):
    return next(e for e in ROOT.iter() if all(e.attrib.get(k) == v for k, v in attr.items()))


# ---- to_locator
@pytest.mark.parametrize("by,expected", [
    ("id", AppiumBy.ID), ("xpath", AppiumBy.XPATH), ("desc", AppiumBy.ACCESSIBILITY_ID),
    ("text", AppiumBy.ANDROID_UIAUTOMATOR), ("uiselector", AppiumBy.ANDROID_UIAUTOMATOR)])
def test_locator_strategies(by, expected):
    assert to_locator(by, "v")[0] == expected


def test_locator_escapes_quotes():
    assert to_locator("text", 'say "hi"')[1] == r'new UiSelector().text("say \"hi\"")'


def test_unknown_locator_type_rejected():
    with pytest.raises(ValueError):
        to_locator("css", "x")


# ---- uitree
def test_bounds_parsing():
    assert bounds(find(text="Hi")) == (0, 200, 500, 300)
    assert bounds(ET.Element("n", bounds="garbage")) is None


def test_element_at_prefers_smallest_labelled():
    assert element_at(ROOT, 100, 250, SCREEN).attrib["text"] == "Hi"


def test_element_at_ignores_unlabelled_containers():
    assert element_at(ROOT, 900, 1000, SCREEN) is None  # only huge unlabelled containers there


def test_unique_id_gives_id_locator():
    assert locators_for(ROOT, find(text="Assistant"))[0] == {"by": "id", "value": "app:id/title"}


def test_duplicate_id_falls_back_to_text_xpath():
    loc = locators_for(ROOT, find(text="Hello there"))[0]
    assert loc["by"] == "xpath" and 'text="Hello there"' in loc["value"]


def test_content_desc_locator():
    assert locators_for(ROOT, find(**{"content-desc": "Send"})) == [{"by": "desc", "value": "Send"}]


def test_label_of():
    assert label_of(find(text="Hi")) == "Hi"
    assert label_of(find(**{"content-desc": "Send"})) == "Send"
    assert label_of(None) == "(unlabelled area)"
