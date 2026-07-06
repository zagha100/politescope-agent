import os
import sys
import argparse
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.models import ClassificationInput
from app.agents.orchestrator import PoliteScopeOrchestrator
from app.sample_data import SAMPLE_POSTS

# Dynamic base directory resolution
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(
    title="PoliteScope AI Agent Prototype",
    description="A safe, research-oriented local agent pipeline for classifying text abuse and context.",
    version="1.0.0"
)

# Mount static and templates
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Initialize orchestrator
orchestrator = PoliteScopeOrchestrator()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Renders the PoliteScope researcher dashboard."""
    return templates.TemplateResponse(request, "index.html", {"samples": SAMPLE_POSTS})

@app.get("/api/samples")
async def get_samples():
    """Returns preloaded synthetic social-media-style sample texts."""
    return JSONResponse(content=SAMPLE_POSTS)

@app.post("/api/classify")
async def classify_text(payload: ClassificationInput):
    """Executes the multi-agent classification pipeline on custom text and context."""
    report = orchestrator.run_pipeline(payload)
    return report.model_dump()

# CLI Demo Functionality
def run_cli_demo():
    print("=" * 60)
    print("          POLITESCOPE MULTI-AGENT PIPELINE DEMO          ")
    print("      (Safe, local research & educational prototype)     ")
    print("=" * 60)
    
    while True:
        print("\nChoose an option:")
        print("1. Select a preloaded synthetic sample text")
        print("2. Enter a custom text and context")
        print("3. Exit")
        
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == "3":
            print("\nExiting. Thank you for using PoliteScope!")
            break
            
        elif choice == "1":
            print("\nAvailable Synthetic Samples:")
            for idx, sample in enumerate(SAMPLE_POSTS):
                print(f"  {idx + 1}. [{sample['label']}] -> '{sample['text'][:50]}...'")
                
            sample_choice = input(f"\nSelect sample (1-{len(SAMPLE_POSTS)}): ").strip()
            try:
                s_idx = int(sample_choice) - 1
                if 0 <= s_idx < len(SAMPLE_POSTS):
                    sample = SAMPLE_POSTS[s_idx]
                    inp = ClassificationInput(
                        text=sample["text"],
                        platform_context=sample.get("platform_context"),
                        previous_post_or_thread_context=sample.get("previous_post_or_thread_context"),
                        speaker_role=sample.get("speaker_role"),
                        target_context=sample.get("target_context")
                    )
                else:
                    print("Invalid selection.")
                    continue
            except ValueError:
                print("Invalid input.")
                continue
                
        elif choice == "2":
            print("\n--- Enter Custom Text & Context ---")
            text = input("Text (Post/Comment/Reply): ").strip()
            if not text:
                print("Text cannot be empty.")
                continue
            
            print("\n(Press Enter to skip optional context fields)")
            platform = input("Platform Context (e.g. Neighborhood Chat): ").strip() or None
            prev_post = input("Previous Post/Thread Context: ").strip() or None
            speaker = input("Speaker Role (e.g. Survivor, Member): ").strip() or None
            target = input("Target Context (e.g. New resident): ").strip() or None
            
            inp = ClassificationInput(
                text=text,
                platform_context=platform,
                previous_post_or_thread_context=prev_post,
                speaker_role=speaker,
                target_context=target
            )
        else:
            print("Invalid selection.")
            continue
            
        print("\nRunning multi-agent analysis...")
        report = orchestrator.run_pipeline(inp)
        
        print("\n" + "=" * 50)
        print("                 CLASSIFICATION REPORT                 ")
        print("=" * 50)
        print(f"Input Text:        \"{inp.text}\"")
        print(f"Offense Status:    {report.offense_status.value}")
        print(f"Target Type:       {report.target_type.value}")
        print(f"Target Basis:      {report.target_basis.value}")
        print(f"Pragmatic Strategy: {report.pragmatic_strategy.value}")
        print(f"Explicitness:      {report.explicitness.value}")
        print(f"Severity Level:    {report.severity.value}")
        print(f"Human Review Reg:  {report.human_review}")
        print(f"Injection Attempt: {report.prompt_injection_attempt}")
        
        print("\n--- Visible Classification Explanation ---")
        print(report.explanation)
        
        if report.evidence_phrase:
            print(f"\nEvidence Snippet:  \"{report.evidence_phrase}\"")
            
        if report.human_review_reason:
            print(f"Human Review Reason: {report.human_review_reason}")
            
        if report.safer_rewrite:
            print(f"\n--- Suggested Safer Rewrite ---")
            print(report.safer_rewrite)
            
        print("\n--- Agent Audit Trail (Decision Traces) ---")
        for audit in report.audit_trail:
            print(f"\n[{audit.agent_name}]")
            print(f"  Decision Trace:  {audit.decision_trace}")
            print(f"  Short Rationale: {audit.short_rationale_summary}")
        print("\n" + "=" * 50)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PoliteScope Agent Pipeline")
    parser.add_argument("--cli", action="store_true", help="Launch command line interface interactive mode.")
    parser.add_argument("--server", action="store_true", help="Start the FastAPI web server.")
    parser.add_argument("--port", type=int, default=8000, help="Web server port (default: 8000).")
    
    args = parser.parse_args()
    
    # Default behavior: run server if no arguments are passed, or if explicitly requested.
    # If CLI is requested, start interactive terminal.
    if args.cli:
        run_cli_demo()
    else:
        print(f"Starting PoliteScope web server on http://127.0.0.1:{args.port}...")
        uvicorn.run("app.main:app", host="127.0.0.1", port=args.port, reload=True)
