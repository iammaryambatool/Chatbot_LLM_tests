import pytest

from src.metrics import JudgeError, Scores, check_latency, check_thresholds

pytestmark = pytest.mark.e2e  # needs emulator + Appium + app + ANTHROPIC_API_KEY


def test_chatbot_answer(case, chatbot, evaluator, cfg, record):
    reply = chatbot.ask(case["question"])
    fails: list[str] = []
    judge_error = ""

    if reply.timed_out:
        # No complete reply: don't spend a judge call on partial text.
        scores = Scores(latency_s=reply.latency_s, reason="bot reply timed out")
        fails.append("bot reply timed out")
    elif not reply.text.strip():
        scores = Scores(latency_s=reply.latency_s, reason="empty reply")
        fails.append("empty reply")
    else:
        try:
            scores = evaluator.evaluate(case["question"], case["ground_truth"], reply.text, reply.latency_s)
            fails = (check_thresholds if evaluator.enabled else check_latency)(scores, cfg["evaluation"]["thresholds"])
        except JudgeError as e:  # a judge problem is not a chatbot failure: report it separately
            judge_error = str(e)
            scores = Scores(latency_s=reply.latency_s, reason=judge_error)

    record({
        "id": case["id"], "category": case.get("category", ""),
        "question": case["question"], "ground_truth": case["ground_truth"],
        "answer": reply.text, **scores.as_dict(),
        "judged": int(evaluator.enabled and not judge_error and not reply.timed_out and bool(reply.text.strip())),
        "passed": int(not fails and not judge_error),
        "failures": "; ".join(fails), "judge_error": judge_error,
    })

    if judge_error:
        pytest.fail(f"[{case['id']}] JUDGE ERROR (not a chatbot verdict): {judge_error}")
    assert not fails, f"[{case['id']}] {'; '.join(fails)} | reason: {scores.reason}"
