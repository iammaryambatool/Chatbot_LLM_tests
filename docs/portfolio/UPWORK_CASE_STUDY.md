# Upwork case study draft (independent project)

**Title:** LLM chatbot evaluation framework: automated answer-quality scoring with an LLM judge

**Short description:** I built an evaluation framework for AI chatbots. It sends questions from a spreadsheet, uses Claude as a judge to score each answer (correctness, relevance, faithfulness, similarity) against the expected answer, enforces pass/fail thresholds and latency limits, and writes CSV/JSON reports. It tests chatbots that live inside a mobile app by driving the real Android UI with Appium, so no bot API is needed.

**Business problem:** Teams shipping AI chatbots can't catch wrong, off-topic, or slow answers with ordinary assertions, and manual testing after each change is slow and inconsistent.

**Approach:** Record the navigation once instead of hand-writing locators; replay it with fallbacks; detect when a streamed reply is complete; grade with an LLM judge against ground truth; fail builds on configurable thresholds; keep judge errors separate from chatbot defects; cover the logic with offline unit tests.

**Deliverables:** test framework, recorder tool, configurable thresholds, reports, 55 offline unit tests, architecture documentation.

**Skills shown:** QA automation, Appium, pytest, LLM evaluation, prompt design (incl. injection resistance), Python, API integration, test design, technical documentation.

**Honesty notes:** personal project, not a client engagement; no production deployment; results come from my own runs on an emulator. Do not name the tested app unless you are sure you may.
