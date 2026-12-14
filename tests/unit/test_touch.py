import pytest

from src.touch import TouchListener

pytestmark = pytest.mark.unit
DEV = "/dev/input/event1"


def listener(events):
    return TouchListener("emulator-5554", (1000, 2000), lambda *a: events.append(a),
                         ranges={DEV: (1000, 2000)})


def feed(l, x0, y0, x1, y1):
    h = lambda n: format(n, "x")
    for line in [
        f"{DEV}: EV_KEY BTN_TOUCH DOWN",
        f"{DEV}: EV_ABS ABS_MT_POSITION_X {h(x0)}",
        f"{DEV}: EV_ABS ABS_MT_POSITION_Y {h(y0)}",
        f"{DEV}: EV_SYN SYN_REPORT 00000000",
        f"{DEV}: EV_ABS ABS_MT_POSITION_X {h(x1)}",
        f"{DEV}: EV_ABS ABS_MT_POSITION_Y {h(y1)}",
        f"{DEV}: EV_KEY BTN_TOUCH UP",
        f"{DEV}: EV_SYN SYN_REPORT 00000000",
    ]:
        l.feed_line(line)


def test_tap_detected():
    ev = []
    feed(listener(ev), 300, 500, 302, 501)
    assert [e[0] for e in ev] == ["tap"]
    assert ev[0][1] == pytest.approx((300, 500))


def test_swipe_detected():
    ev = []
    feed(listener(ev), 500, 1500, 500, 400)
    assert [e[0] for e in ev] == ["swipe"]


def test_unknown_device_and_short_lines_ignored():
    ev = []
    l = listener(ev)
    l.feed_line("/dev/input/other: EV_KEY BTN_TOUCH DOWN")
    l.feed_line("junk")
    assert ev == []
