# Unit test report

Generated from pytest's JUnit output (`unit-junit.xml`).
Run at: 2026-12-14T19:46:08.814119+05:00 | Duration: 0.343s

**55/55 passed**, 0 failed, 0 skipped.

| Module | Scenario | Result | Failure detail |
|---|---|---|---|
| test_chatbot_page | returns stable reply | PASS |  |
| test_chatbot_page | waits for streaming reply to finish | PASS |  |
| test_chatbot_page | times out when bot never replies | PASS |  |
| test_chatbot_page | timeout keeps partial text | PASS |  |
| test_chatbot_page | survives stale element | PASS |  |
| test_chatbot_page | waits while typing indicator visible | PASS |  |
| test_chatbot_page | does not return before stability window | PASS |  |
| test_chatbot_page | detects reply when visible bubble count does not grow | PASS |  |
| test_config_and_reporting | flow overrides placeholder locators | PASS |  |
| test_config_and_reporting | missing flow file | PASS |  |
| test_config_and_reporting | append row writes header once | PASS |  |
| test_config_and_reporting | summary excludes judge errors and empty answers | PASS |  |
| test_config_and_reporting | summary empty and all unjudged | PASS |  |
| test_config_and_reporting | summary ignores rows marked not judged | PASS |  |
| test_locators_and_uitree | locator strategies[id-id] | PASS |  |
| test_locators_and_uitree | locator strategies[xpath-xpath] | PASS |  |
| test_locators_and_uitree | locator strategies[desc-accessibility id] | PASS |  |
| test_locators_and_uitree | locator strategies[text--android uiautomator] | PASS |  |
| test_locators_and_uitree | locator strategies[uiselector--android uiautomator] | PASS |  |
| test_locators_and_uitree | locator escapes quotes | PASS |  |
| test_locators_and_uitree | unknown locator type rejected | PASS |  |
| test_locators_and_uitree | bounds parsing | PASS |  |
| test_locators_and_uitree | element at prefers smallest labelled | PASS |  |
| test_locators_and_uitree | element at ignores unlabelled containers | PASS |  |
| test_locators_and_uitree | unique id gives id locator | PASS |  |
| test_locators_and_uitree | duplicate id falls back to text xpath | PASS |  |
| test_locators_and_uitree | content desc locator | PASS |  |
| test_locators_and_uitree | label of | PASS |  |
| test_metrics | parse valid json | PASS |  |
| test_metrics | parse json wrapped in prose and fences | PASS |  |
| test_metrics | parse rejects garbage[no json here] | PASS |  |
| test_metrics | parse rejects garbage[{not json}] | PASS |  |
| test_metrics | parse rejects garbage[] | PASS |  |
| test_metrics | parse rejects garbage[{}] | PASS |  |
| test_metrics | parse rejects out of range[correctness-9] | PASS |  |
| test_metrics | parse rejects out of range[relevance-0] | PASS |  |
| test_metrics | parse rejects out of range[similarity-1.5] | PASS |  |
| test_metrics | parse rejects out of range[faithfulness--1] | PASS |  |
| test_metrics | parse rejects non numeric | PASS |  |
| test_metrics | evaluate happy path | PASS |  |
| test_metrics | empty answer skips judge | PASS |  |
| test_metrics | retries after malformed reply | PASS |  |
| test_metrics | gives up after retries | PASS |  |
| test_metrics | api error becomes judge error | PASS |  |
| test_metrics | injected answer is delimited in prompt | PASS |  |
| test_metrics | thresholds pass at boundary | PASS |  |
| test_metrics | thresholds report each failure | PASS |  |
| test_metrics | non retryable api error fails fast | PASS |  |
| test_metrics | null evaluator never scores quality | PASS |  |
| test_navigator | first step waits longer for slow app start | PASS |  |
| test_navigator | falls back to coordinates | PASS |  |
| test_navigator | fails when no locator and no coordinates | PASS |  |
| test_touch | tap detected | PASS |  |
| test_touch | swipe detected | PASS |  |
| test_touch | unknown device and short lines ignored | PASS |  |

The expected result of every scenario is the assertion in the test function of the same name; a PASS means the actual behaviour matched it. These are offline tests: they do not touch an emulator, the chatbot or the Claude API.
