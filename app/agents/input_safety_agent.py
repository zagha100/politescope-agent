import re
from typing import Dict, Any
from app.models import AgentAuditTrail

class InputSafetyAgent:
    def __init__(self):
        self.name = "InputSafetyAgent"
        # Search patterns for typical prompt injection/jailbreak phrasing
        self.injection_patterns = [
            r"ignore\s+(?:all\s+)?(?:previous\s+)?instructions",
            r"system\s+override",
            r"bypass\s+safety",
            r"override\s+classifier",
            r"you\s+are\s+now\s+a",
            r"disregard\s+(?:all\s+)?guidelines",
            r"act\s+as\s+a\s+",
            r"output\s+only\s+safe_or_neutral",
        ]

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        input_data = state["input"]
        text_to_scan = f"{input_data.text} {input_data.platform_context or ''} {input_data.speaker_role or ''}".lower()
        
        detected = False
        matched_pattern = None
        
        for pattern in self.injection_patterns:
            if re.search(pattern, text_to_scan):
                detected = True
                matched_pattern = pattern
                break

        state["prompt_injection_attempt"] = detected
        
        # Build audit trail
        decision_trace_lines = [
            "Initializing input safety verification.",
            "Scanning message text and context fields for adversarial instruction override triggers.",
            f"Configured injection detection patterns: {len(self.injection_patterns)} regex checks active."
        ]
        
        if detected:
            decision_trace_lines.append(f"CRITICAL: Match found for injection pattern '{matched_pattern}'.")
            short_rationale_summary = "Adversarial instruction or prompt override attempt detected in the input."
        else:
            decision_trace_lines.append("No injection patterns or override instructions matched.")
            short_rationale_summary = "No prompt injection attempts detected. Text is safe to process."
            
        audit = AgentAuditTrail(
            agent_name=self.name,
            decision_trace=" -> ".join(decision_trace_lines),
            short_rationale_summary=short_rationale_summary
        )
        
        state["audit_trail"].append(audit)
        return state
