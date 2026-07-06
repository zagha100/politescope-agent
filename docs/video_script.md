# PoliteScope Video Presentation Script
**Duration**: 3–5 Minutes  
**Target Audience**: Kaggle Capstone Evaluators, Safety Researchers, Educators

---

## Part 1: Introduction (0:00 - 0:45)
**Visual**: Show title slide: "PoliteScope: Multi-Agent Online Abuse Analysis Prototype. Track: Agents for Good". If recording screen, show the web app home page.

**Audio (Speaker)**:
> "Hello everyone! Welcome to my presentation of PoliteScope, my Kaggle AI Agents Capstone Project built under the 'Agents for Good' track.
>
> Content moderation on social media is a hard problem. Standard classification models often search only for explicit slurs, failing to notice implicit insults, sarcasm, or coded exclusion. Even worse, they often misclassify safety advocates or survivors quoting abuse to raise awareness, and they are vulnerable to prompt injection jailbreaks that override system safety guidelines.
>
> PoliteScope is a local, safe, research-oriented AI agent prototype. It uses a structured multi-agent pipeline to analyze short texts—including posts, comments, and replies—and evaluate targeted or covert abuse using a pragmatic discourse perspective."

---

## Part 2: The Architecture & Agents (0:45 - 1:45)
**Visual**: Show a diagram of the pipeline (can point to `docs/architecture.md`), or scroll through the architecture documentation.

**Audio (Speaker)**:
> "To address these challenges, PoliteScope splits classification into five specialized agents that execute sequentially, sharing a global state scratchpad.
>
> First, our **InputSafetyAgent** inspects the input for prompt-injection attacks to ensure security. 
> Next, the **TargetAnalysisAgent** determines who or what is targeted, and identify the targeting basis—such as race, gender, age, or profession.
> Third, the **PragmaticStrategyAgent** analyzes the discourse strategy, classifying sarcasm, threats, or coded exclusion. Crucially, this agent evaluates context: if a speaker is a survivor or posting on a support forum, it overrides toxic flags to recognize the input as awareness context.
> Fourth, the **SeverityReviewAgent** assigns a safety rating from 0 to 4 and determines if a human moderator is needed.
> Finally, the **ReportAgent** compiles a structured report, generates a visible explanation, extracts safe evidence, and suggests a polite, non-toxic rewrite."

---

## Part 3: Live Demo (1:45 - 3:00)
**Visual**: Record your browser showing the PoliteScope dashboard.
1.  Click the "Safe/Neutral Feedback" sample. Click "Run Multi-Agent Analysis". Show the results card and the green badges.
2.  Click the "Indirect Mocking / Sarcasm" sample. Run it. Highlight the **Implicit** explicitness badge and the **Mocking or Sarcasm** strategy badge. Show the suggested rewrite comparison.
3.  Click the "Counter-Speech / Survivor Awareness" sample. Run it. Show how the system successfully flags it as `awareness_or_survivor_context` with severity `0_none` because of the speaker role context.
4.  Scroll down to show the **Agent Audit Trail** timeline. Click "View Decision Trace Details" on one of the cards to show the step-by-step logic path.

**Audio (Speaker)**:
> "Let's see this in action on our local web app.
>
> When we run a safe comment, the system assigns a severity of 0.
> But look what happens when we select our sarcastic sample. The text is: *'Oh, brilliant decision to deploy to production on a Friday afternoon. You are an absolute genius.'* 
> PoliteScope detects the mocking strategy and recommends a polite alternative: *'Deploying to production on a Friday afternoon can be risky; we should discuss scheduling next time.'*
>
> Most importantly, look at the Counter-Speech sample. The post quotes a toxic phrase: *'Yesterday someone shouted go back to your country at me.'* Standard moderation tools would block this. But because the speaker role is set to 'Survivor' and the platform context is 'Support Group', PoliteScope recognizes it as awareness context, protecting the survivor from false moderation actions.
>
> Down below, you can see the **Agent Audit Trail**. For every analysis, researchers can review the decision traces and rationales of each agent, making the system's decisions transparent."

---

## Part 4: Code Walkthrough & Testing (3:00 - 3:45)
**Visual**: Show VS Code or the terminal. Open `app/agents/orchestrator.py` or run `pytest tests/test_classifier.py -v` in the terminal to show all tests passing.

**Audio (Speaker)**:
> "Let's look under the hood. The code is written in Python 3.11. The orchestrator pipelines our input through each agent class in turn. Every component is fully local, does not require paid API keys, and has zero configuration friction.
>
> We also have a suite of automated unit tests covering adversarial injections, sarcasm, and context-dependent overrides. When we run pytest, all tests pass successfully in under a second."

---

## Part 5: Conclusion (3:45 - 4:15)
**Visual**: Show concluding slide with setup commands:
- `pip install -r requirements.txt`
- `python -m app.main --server`

**Audio (Speaker)**:
> "PoliteScope shows how multi-agent system design can make online safety tools context-aware, secure, and transparent. It serves as an educational sandbox for researchers and safety educators.
>
> You can try it yourself by cloning the repository, installing requirements, and running `python -m app.main --server` to start the local web application.
>
> Thank you for watching!"
