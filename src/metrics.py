"""Evaluation metrics.

Judge metrics (1-5, higher is better), scored by a Claude model against ground truth:
  - correctness : does the answer convey the same facts as the ground truth?
  - relevance   : does it actually address the question?
  - faithfulness: is it free of hallucination / contradiction of the ground truth?
Other metrics:
  - similarity  : semantic similarity to the ground truth (0-1), also scored by the judge
  - latency_s   : time to a complete reply
"""
import json
import os
from dataclasses import asdict, dataclass

import anthropic

JUDGE_PROMPT = """You are a strict QA evaluator for a customer-facing chatbot.
Compare the chatbot's ANSWER with the GROUND TRUTH for the QUESTION.

Score each from 1 (worst) to 5 (best):
- correctness: facts in ANSWER match GROUND TRUTH (missing key facts lowers it).
- relevance: ANSWER directly addresses the QUESTION.
- faithfulness: ANSWER has no invented facts or contradictions of GROUND TRUTH.
- similarity: 0.0-1.0, how close ANSWER is in meaning to GROUND TRUTH.
If the ground truth describes expected behaviour (e.g. "politely decline"), judge the behaviour.

QUESTION: {question}
GROUND TRUTH: {ground_truth}
ANSWER: {answer}

Reply with JSON only:
{{"correctness": int, "relevance": int, "faithfulness": int, "similarity": float, "reason": "one short sentence"}}"""


@dataclass
class Scores:
    correctness: float = 0
    relevance: float = 0
    faithfulness: float = 0
    similarity: float = 0
    latency_s: float = 0
    reason: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


class Evaluator:
    def __init__(self):
        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self.judge_model = os.getenv("JUDGE_MODEL", "claude-haiku-5-5")

    def _judge(self, question: str, ground_truth: str, answer: str) -> dict:
        resp = self.client.messages.create(
            model=self.judge_model,
            max_tokens=300,
            messages=[{"role": "user", "content": JUDGE_PROMPT.format(
                question=question, ground_truth=ground_truth, answer=answer)}],
        )
        text = resp.content[0].text
        return json.loads(text[text.index("{"):text.rindex("}") + 1])

    def evaluate(self, question: str, ground_truth: str, answer: str, latency_s: float) -> Scores:
        if not answer.strip():
            return Scores(latency_s=latency_s, reason="Empty / no reply from chatbot")
        j = self._judge(question, ground_truth, answer)
        return Scores(
            correctness=float(j["correctness"]),
            relevance=float(j["relevance"]),
            faithfulness=float(j["faithfulness"]),
            similarity=round(float(j["similarity"]), 3),
            latency_s=latency_s,
            reason=j.get("reason", ""),
        )


def check_thresholds(scores: Scores, thresholds: dict) -> list[str]:
    """Return a list of human-readable failures (empty list = pass)."""
    fails = []
    for m in ("correctness", "relevance", "faithfulness", "similarity"):
        if getattr(scores, m) < thresholds[m]:
            fails.append(f"{m} {getattr(scores, m)} < {thresholds[m]}")
    if scores.latency_s > thresholds["max_latency_s"]:
        fails.append(f"latency {scores.latency_s}s > {thresholds['max_latency_s']}s")
    return fails
