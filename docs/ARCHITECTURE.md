# Architecture

Every box below corresponds to a module in `src/` or `tests/`.

## 1. Components

```mermaid
flowchart LR
    subgraph Inputs
        CSV[data/test_cases.csv<br/>question + ground truth]
        CAPS[config/capabilities.json<br/>emulator, Appium, app package]
        CFG[config/config.yaml<br/>thresholds, timeouts]
        FLOW[flows/chatbot_flow.json<br/>recorded navigation + locators]
    end

    subgraph Framework["Framework (src/)"]
        ENV[env_manager<br/>start emulator + Appium]
        DRV[driver<br/>Appium session]
        NAV[navigator<br/>replay recorded flow]
        PAGE[chatbot_page<br/>ask + wait for stable reply]
        MET[metrics<br/>Claude judge + thresholds]
        REP[reporting<br/>CSV + JSON]
    end

    subgraph Runners
        PT[pytest<br/>tests/test_chatbot.py]
        PF[promptfoo<br/>optional UI]
    end

    CAPS --> ENV --> DRV
    DRV --> NAV
    FLOW --> NAV
    CFG --> PAGE
    NAV --> PAGE
    CSV --> PT --> PAGE
    CSV --> PF --> PAGE
    PAGE -->|question, reply, latency| MET
    CFG --> MET
    MET -->|API call| CLAUDE[(Claude API)]
    MET --> REP --> OUT[reports/*.csv, *.json]
    DRV <-->|UiAutomator2| EMU[Android emulator<br/>+ app under test]
```

## 2. Recording the flow (one-time, `python -m src.recorder`)

```mermaid
sequenceDiagram
    actor U as You
    participant R as recorder
    participant T as touch.py (adb getevent)
    participant A as Appium
    U->>R: start
    R->>A: launch app, snapshot UI XML in background
    loop Phase 1: tap through the app
        U->>T: tap in emulator
        T->>R: tap / swipe at (x, y)
        R->>R: uitree picks element, builds locator list
    end
    Note over U,R: Phase 2: calibration
    U->>R: send one message, type it into the terminal
    R->>R: diff screen before/after -> input box, send button, bot bubbles
    R->>R: write flows/chatbot_flow.json
```

## 3. One test case

```mermaid
sequenceDiagram
    participant PT as pytest
    participant P as ChatbotPage
    participant APP as Chatbot (via Appium)
    participant J as Evaluator
    participant C as Claude API
    PT->>P: ask(question)
    P->>APP: type question, tap send
    loop every 0.5 s until timeout
        P->>APP: read bot bubbles
    end
    Note over P: reply is complete when text is unchanged<br/>for stable_for_s and no typing indicator
    P-->>PT: BotReply(text, latency_s, timed_out)
    alt timed out
        PT->>PT: fail, judge is NOT called
    else reply received
        PT->>J: evaluate(question, ground truth, answer)
        J->>C: judge prompt (answer wrapped in untrusted-data tags)
        C-->>J: JSON scores
        J-->>PT: Scores, or JudgeError after retries
    end
    PT->>PT: compare with thresholds, append row to CSV
```

## 4. Failure handling

```mermaid
flowchart TD
    A[ask question] --> B{reply within<br/>response_timeout_s?}
    B -- no --> F1[FAIL: bot timed out<br/>partial text recorded, no judge call]
    B -- yes --> C[call judge]
    C --> D{valid JSON,<br/>scores in range?}
    D -- no --> E{retries left?}
    E -- yes --> C
    E -- no --> F2[FAIL: JUDGE ERROR<br/>reported separately, excluded from averages]
    D -- yes --> G{all thresholds met?}
    G -- no --> F3[FAIL: lists each metric below threshold]
    G -- yes --> P[PASS]
    A -. stale element while reading .-> A2[re-query up to 3 times]
    N[navigation step] --> N1{locator matches?}
    N1 -- no --> N2[next locator, then recorded coordinates]
    N2 -- none work --> NF[error: re-record flow]
```

## Design decisions

- **Record-and-replay instead of hand-written locators.** App navigation is captured by doing it once, so adapting to a different app is mostly re-recording.
- **LLM judge instead of exact match.** Chatbot output is non-deterministic, so answers are scored against ground truth on a 1-5 scale. This has limits (see README).
- **Reply completion by stability.** The bot streams or re-renders text, so "done" means unchanged for N seconds.
- **Judge failures are separate from bot failures**, so an API hiccup is not reported as a chatbot defect.
- **Offline unit tests** use a fake driver, a fake Claude client and fixture XML, so most of the logic is verifiable without hardware or API spend.
