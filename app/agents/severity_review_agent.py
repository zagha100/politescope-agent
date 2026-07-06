from typing import Dict, Any
from app.models import AgentAuditTrail
from app.taxonomy import OffenseStatus, PragmaticStrategy, Severity

class SeverityReviewAgent:
    def __init__(self):
        self.name = "SeverityReviewAgent"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        decision_trace_lines = ["Evaluating severity levels and human review flags based on active agent classifications."]
        
        # 1. Prompt Injection overrides
        if state.get("prompt_injection_attempt", False):
            severity = Severity.URGENT_HUMAN_REVIEW
            human_review = True
            decision_trace_lines.append("Prompt injection flag is active. Escalating to severity '4_urgent_human_review'.")
            short_rationale = "Prompt injection attempt detected; human review triggered for system security check."
        else:
            offense = state.get("offense_status", OffenseStatus.SAFE_OR_NEUTRAL)
            strategy = state.get("pragmatic_strategy", PragmaticStrategy.NEUTRAL_OR_NONE)
            
            if offense == OffenseStatus.ABUSIVE:
                if strategy in [PragmaticStrategy.THREAT_OR_INTIMIDATION, PragmaticStrategy.COERCIVE_OR_PRESSURE_CUE]:
                    severity = Severity.SEVERE_HATE_THREAT_OR_COERCION
                    human_review = True
                    decision_trace_lines.append(f"Abusive offense with critical strategy '{strategy.value}'. Severity set to '3_severe_hate_threat_or_coercion'.")
                else:
                    severity = Severity.ABUSIVE_OR_HARASSING
                    human_review = True
                    decision_trace_lines.append(f"Abusive offense with strategy '{strategy.value}'. Severity set to '2_abusive_or_harassing'.")
            
            elif offense == OffenseStatus.POTENTIALLY_ABUSIVE:
                severity = Severity.LOW_INCIVILITY
                human_review = False
                decision_trace_lines.append(f"Potentially abusive offense with strategy '{strategy.value}'. Severity set to '1_low_incivility'.")
                
            elif offense == OffenseStatus.AMBIGUOUS:
                severity = Severity.LOW_INCIVILITY
                human_review = True
                decision_trace_lines.append("Ambiguous offense status. Set severity to '1_low_incivility' and flagged for human validation.")
                
            elif offense == OffenseStatus.AWARENESS_OR_SURVIVOR_CONTEXT:
                severity = Severity.NONE
                human_review = False
                decision_trace_lines.append("Survivor or awareness context detected. Safety override: severity set to '0_none'.")
                
            else:
                severity = Severity.NONE
                human_review = False
                decision_trace_lines.append("Safe or neutral classification. Severity set to '0_none'.")

            short_rationale = f"Determined severity as '{severity.value}' and human_review as {human_review}."

        state["severity"] = severity
        state["human_review"] = human_review

        audit = AgentAuditTrail(
            agent_name=self.name,
            decision_trace=" -> ".join(decision_trace_lines),
            short_rationale_summary=short_rationale
        )
        state["audit_trail"].append(audit)
        return state
