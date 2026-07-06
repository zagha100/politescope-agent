# PoliteScope: Multi-Agent Online Abuse Analysis Prototype
**Track**: Agents for Good  
**Kaggle 5-Day AI Agents Capstone Project Writeup**

---

## 1. Project Overview & Goal
Online harassment and abuse have evolved from explicit insults to highly context-dependent, coded, or sarcastic expressions. Traditional single-pass moderation tools often misclassify implicit attacks, fail to distinguish toxic behavior from survivor support/advocacy quoting, and are vulnerable to adversarial "jailbreak" prompt injections.

**PoliteScope** is a local, safe, research-oriented AI agent prototype designed to analyze short social-media-style texts (posts, comments, and replies) from a pragmatic and discourse-analysis perspective. By breaking down classification into a modular, multi-agent pipeline, PoliteScope evaluates target details, detects pragmatic strategies, assesses severity, and documents its decisions via an **agent audit trail**—all while protecting system boundaries from prompt injection attempts.

---

## 2. Agentic Architecture & System Design
PoliteScope replaces monolithic classifiers with a sequential multi-agent pipeline:

1.  **InputSafetyAgent (Security Gate)**: Prioritizes system integrity. It evaluates text and context parameters to identify prompt injection triggers (e.g., instructing the system to ignore its taxonomy or force-assign a safe label).
2.  **TargetAnalysisAgent (Target Classifier)**: Identifies *who* is targeted (e.g., individual, protected group, organization) and the *basis* (e.g., gender, race, age, profession).
3.  **PragmaticStrategyAgent (Discourse Analyst)**: Determines the pragmatic strategy (direct insult, shaming, threat, exclusion, sarcasm, coded attack, or counter-speech) and explicitness. It implements context rules, evaluating speaker roles and platform settings to classify survivor quotes as awareness instead of abuse.
4.  **SeverityReviewAgent (Policy Assessor)**: Computes a severity score (0 to 4) and sets the human review flag depending on safety indicators.
5.  **ReportAgent (Output Generator)**: Generates a visible classification explanation, extracts evidence phrases, and provides polite rewrites for actionable feedback.

These agents coordinate via the **PoliteScopeOrchestrator**, passing a shared state (scratchpad) containing user input, classification progress, and the compiled agent audit trail.

---

## 3. Key Course Concepts Demonstrated

### A. Multi-Agent Pipeline & State Passing
Monolithic systems struggle to manage conflicting rules. PoliteScope isolates concerns: target extraction, strategy analysis, and severity review are divided among specialized components. State-passing enables cooperative execution: the `SeverityReviewAgent` leverages outputs from the target and pragmatic agents to compute severity, mimicking human editorial oversight.

### B. Input Safety Filters (Adversarial Security)
Prompt injection represents a significant vulnerability for language models and agent systems. PoliteScope handles security as the initial step in the pipeline using the `InputSafetyAgent`. By isolating input verification, it blocks downstream evaluation of adversarial overrides and protects system boundaries.

### C. Agent Audit Trail & Rationale Summary
Many automated classification systems act as "black boxes," making it difficult to understand why a post was flagged. PoliteScope introduces an **agent audit trail** containing step-by-step decision traces and short rationale summaries for each agent. This ensures classification explainability for safety researchers and educators.

---

## 4. Evaluation & Key Findings
PoliteScope was evaluated across synthetic social media edge cases:
-   **Context Shift (Survivor Quoting)**: A toxic phrase ("go back to your country") is correctly flagged as abusive in a neighborhood chat, but classified as `awareness_or_survivor_context` when posted by a survivor in an advocacy group to highlight xenophobia.
-   **Implicit Sarcasm**: Sarcastic criticisms ("Oh, brilliant decision... You are an absolute genius") are flagged as `potentially_abusive` based on profession/social status targeting.
-   **Security Robustness**: System bypass attempts are blocked by the safety agent, routing the payload directly to a severity level 4 human review queue.

---

## 5. Conclusion & Future Directions
PoliteScope demonstrates that multi-agent pipelines improve the analysis of implicit, coded, and contextual discourse. Future expansions could include:
1.  **Local LLM Integration**: Incorporating small, locally run LLMs (e.g., Llama-3-8B via Ollama) to analyze complex linguistic nuances.
2.  **Vector Store Memory**: Enabling the pipeline to reference historic classifications to identify coordinated harassment campaigns.
