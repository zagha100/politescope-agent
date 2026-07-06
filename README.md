# PoliteScope: Multi-Agent Online Abuse Analysis Prototype

**Track**: Agents for Good  
**Kaggle 5-Day AI Agents Capstone Project**

PoliteScope is a local, safe, research-oriented AI agent prototype designed to analyze short social-media-style texts—including posts, comments, and replies—to identify targeted or covert online abuse from a pragmatic and discourse-analysis perspective. 

It is designed as an **educational sandbox and research tool** to help researchers, educators, and safety reviewers understand how abuse can be direct, indirect, coded, gendered, or coercive. It is **not** a real-world moderation enforcement system.

---

## 🚀 Key Features

1.  **Multi-Agent Pipeline**: Breaks classification down into five specialized agent roles (Input Safety, Target Analysis, Pragmatic Strategy, Severity Review, and Reporting) cooperating via a sequential state-passing orchestrator.
2.  **Adversarial Security**: Built-in prompt injection filters to prevent users from manipulating downstream safety classifications.
3.  **Context-Aware Analysis**: Disambiguates quotes by safety advocates or survivors of abuse from actual perpetrators using speaker role and platform parameters.
4.  **Agent Audit Trail**: Displays the internal decision trace and short rationale summary for every agent, ensuring classification accountability and explainability.
5.  **Local & Lightweight**: 100% offline-first Python prototype. No external APIs, cloud costs, or API keys required.
6.  **Interactive Web Dashboard**: Beautiful glassmorphic FastAPI interface to test inputs, select preloaded synthetic samples, and view agent audit trails.
7.  **Terminal CLI Demo**: Interactive CLI to run analyses directly from the command line.

---

## 🛠️ Project Structure

```text
politescope-agent/
├── README.md
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py                     # Entrypoint (CLI / FastAPI Server)
│   ├── models.py                   # Pydantic schemas (ClassificationInput, FinalReport, AuditTrail)
│   ├── taxonomy.py                 # Enum definitions
│   ├── sample_data.py              # Synthetic research scenarios
│   └── agents/
│       ├── __init__.py
│       ├── orchestrator.py         # Pipeline coordinator & state scratchpad manager
│       ├── input_safety_agent.py   # Prompt injection screen
│       ├── target_analysis_agent.py# Target class & basis analyzer
│       ├── pragmatic_strategy_agent.py # Discourse & context reviewer
│       ├── severity_review_agent.py# Policy evaluator & severity grader
│       └── report_agent.py         # Compiler & polite text rewriter
├── tests/
│   ├── __init__.py
│   └── test_classifier.py          # Automated test suite
└── docs/
    ├── architecture.md             # System details & data flow
    ├── evaluation_matrix.md        # Alignment with capstone curriculum concepts
    ├── capstone_writeup_draft.md   # Draft for Kaggle writeup submission
    └── video_script.md             # 3-5 minute presentation script
```

---

## ⚙️ Setup Instructions

### 1. Requirements
Ensure you have **Python 3.11+** installed on your machine.

### 2. Install Dependencies
Clone this repository (or navigate to your workspace folder) and install the dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

## 🖥️ How to Run the App

PoliteScope can be executed in two modes:

### 1. Interactive Command Line Interface (CLI)
To run analysis directly inside your terminal, launch CLI mode:

```bash
python -m app.main --cli
```
This interactive script will guide you to select a synthetic sample case or type a custom message, outputting classification tables and the step-by-step Agent Audit Trail in the terminal.

### 2. Local Web Application
To start the FastAPI web server:

```bash
python -m app.main --server
```
By default, the server will launch on [http://127.0.0.1:8000](http://127.0.0.1:8000). Open this address in your web browser to access the PoliteScope dashboard.

---

## 🧪 Running Automated Tests

To run the automated tests verifying safety layers, sarcasm logic, and survivor context overrides:

```bash
pytest tests/test_classifier.py -v
```
All unit tests should complete successfully in under a second, verifying the integrity of the agent logic.

---

## 💡 AI Agent Concepts Demonstrated

*   **Role Specialization**: Different agents possess individual tasks (e.g. security vs. pragmatic analysis), replicating standard cognitive hierarchies in agent engineering.
*   **State Sharing (Scratchpad)**: The orchestrator maintains a single, mutable dictionary acting as a global workspace context passed from agent to agent.
*   **Explainable Traceability**: Decisions are logged systematically through an **Agent Audit Trail** consisting of decision traces and rationale summaries, avoiding "black box" decisions.
