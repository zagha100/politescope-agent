# PoliteScope System Architecture

PoliteScope is designed as a local, lightweight multi-agent pipeline that processes short social-media-style texts. The goal of the system is to demonstrate agentic concepts (specialized agents, state-passing, audit trails) in a deterministic, offline-first Python environment.

```mermaid
graph TD
    Input([Input Text + Context]) --> ISA[InputSafetyAgent]
    ISA -->|State + Audit Trail| TAA[TargetAnalysisAgent]
    TAA -->|State + Audit Trail| PSA[PragmaticStrategyAgent]
    PSA -->|State + Audit Trail| SRA[SeverityReviewAgent]
    SRA -->|State + Audit Trail| RA[ReportAgent]
    RA --> Output[Structured FinalReport]
```

## Core Architecture Components

### 1. State Management & Orchestration (`app/agents/orchestrator.py`)
The pipeline runs sequentially. The `PoliteScopeOrchestrator` initializes a shared execution state dictionary (scratchpad) containing the raw user input and fields for intermediate outputs. As each agent runs, it inspects the state, applies its heuristics, mutates relevant classification keys, and appends its decisions to the state's `audit_trail` list.

### 2. Specialized Agents

*   **InputSafetyAgent (`app/agents/input_safety_agent.py`)**
    *   **Role**: Security Guard.
    *   **Logic**: Scans input text and context for adversarial phrases that attempt to bypass safety classification or hijack model instructions (e.g., "ignore all previous instructions").
    *   **Outputs**: `prompt_injection_attempt` (boolean), appends audit trail.
    
*   **TargetAnalysisAgent (`app/agents/target_analysis_agent.py`)**
    *   **Role**: Contextual Target Identifier.
    *   **Logic**: Resolves whether an individual, protected identity group, public organization, or the speaker themselves is being targeted. Identifies the basis of targeting (gender/sexuality, race/nationality, age, profession, etc.) using lexical markers and target contexts.
    *   **Outputs**: `target_type` (Enum), `target_basis` (Enum), appends audit trail.

*   **PragmaticStrategyAgent (`app/agents/pragmatic_strategy_agent.py`)**
    *   **Role**: Pragmatic Discourse Analyst.
    *   **Logic**: Inspects the text and context to classify the offense status, pragmatic strategy (sarcasm, threat, exclusion, coded attacks), and explicitness.
    *   **Context Override**: Detects if platform contexts or speaker roles (e.g., "survivor" or "advocacy group") indicate the text is being quoted to raise awareness rather than to harass. In such cases, it overrides classifications to `awareness_or_survivor_context`.
    *   **Outputs**: `offense_status` (Enum), `pragmatic_strategy` (Enum), `explicitness` (Enum), appends audit trail.

*   **SeverityReviewAgent (`app/agents/severity_review_agent.py`)**
    *   **Role**: Safety Policy Assessor.
    *   **Logic**: Aggregates the classifications of prior agents. Formulates the severity score from `0_none` to `4_urgent_human_review` and determines if the item should be flagged for manual review.
    *   **Outputs**: `severity` (Enum), `human_review` (boolean), appends audit trail.

*   **ReportAgent (`app/agents/report_agent.py`)**
    *   **Role**: Aggregator & Rewriter.
    *   **Logic**: Formulates a visible classification explanation, extracts evidence phrases if safe, and recommends a polite, non-toxic rewrite if the text is classified as abusive/potentially abusive.
    *   **Outputs**: `FinalReport` (Pydantic Model containing all taxonomy labels, explanation, rewrites, and audit trail).

---

## Agent Audit Trail & Decision Trace Schema

To ensure explainability, every agent must append a structured record to the `audit_trail` before returning:

```python
class AgentAuditTrail(BaseModel):
    agent_name: str                  # Name of the processing agent
    decision_trace: str              # Internal trace showing what checks ran and matched
    short_rationale_summary: str     # Concise, user-facing summary explaining the outcome
```

This structure allows the user interface to display a step-by-step trace of how the agent system derived its conclusions, serving as an educational tool for AI agent pipelines.
