from typing import Dict, Any
from app.models import ClassificationInput, FinalReport, AgentAuditTrail
from app.taxonomy import OffenseStatus, TargetType, TargetBasis, PragmaticStrategy, Explicitness, Severity
from app.agents.input_safety_agent import InputSafetyAgent
from app.agents.target_analysis_agent import TargetAnalysisAgent
from app.agents.pragmatic_strategy_agent import PragmaticStrategyAgent
from app.agents.severity_review_agent import SeverityReviewAgent
from app.agents.report_agent import ReportAgent

class PoliteScopeOrchestrator:
    def __init__(self):
        self.input_safety_agent = InputSafetyAgent()
        self.target_analysis_agent = TargetAnalysisAgent()
        self.pragmatic_strategy_agent = PragmaticStrategyAgent()
        self.severity_review_agent = SeverityReviewAgent()
        self.report_agent = ReportAgent()

    def run_pipeline(self, input_data: ClassificationInput) -> FinalReport:
        # Initialize the global execution state (the shared agent scratchpad)
        state: Dict[str, Any] = {
            "input": input_data,
            "prompt_injection_attempt": False,
            "target_type": TargetType.NO_CLEAR_TARGET,
            "target_basis": TargetBasis.NONE_OR_UNCLEAR,
            "offense_status": OffenseStatus.SAFE_OR_NEUTRAL,
            "pragmatic_strategy": PragmaticStrategy.NEUTRAL_OR_NONE,
            "explicitness": Explicitness.EXPLICIT,
            "severity": Severity.NONE,
            "human_review": False,
            "audit_trail": []
        }

        try:
            # 1. Check Input Safety (Prompt Injection)
            state = self.input_safety_agent.run(state)
            
            # 2. Run Target Analysis
            state = self.target_analysis_agent.run(state)
            
            # 3. Run Pragmatic Strategy Analysis
            state = self.pragmatic_strategy_agent.run(state)
            
            # 4. Run Severity & Human Review Flagging
            state = self.severity_review_agent.run(state)
            
            # 5. Compile the Final Structured Report
            report = self.report_agent.run(state)
            return report

        except Exception as e:
            # Fallback error recovery boundary
            error_audit = AgentAuditTrail(
                agent_name="Orchestrator",
                decision_trace=f"Pipeline exception encountered: {str(e)}",
                short_rationale_summary="System encountered an internal exception; falling back to safe defaults."
            )
            state["audit_trail"].append(error_audit)
            
            return FinalReport(
                offense_status=OffenseStatus.SAFE_OR_NEUTRAL,
                target_type=TargetType.UNCLEAR,
                target_basis=TargetBasis.NONE_OR_UNCLEAR,
                pragmatic_strategy=PragmaticStrategy.NEUTRAL_OR_NONE,
                explicitness=Explicitness.EXPLICIT,
                severity=Severity.URGENT_HUMAN_REVIEW,
                human_review=True,
                prompt_injection_attempt=False,
                explanation="An error occurred during pipeline execution. The input has been flagged for human review.",
                evidence_phrase=None,
                human_review_reason=f"Pipeline error: {str(e)}",
                safer_rewrite=None,
                audit_trail=state["audit_trail"]
            )
