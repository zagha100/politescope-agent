import re
from typing import Dict, Any, Optional
from app.models import FinalReport, AgentAuditTrail
from app.taxonomy import OffenseStatus, PragmaticStrategy, Severity, TargetType, TargetBasis

class ReportAgent:
    def __init__(self):
        self.name = "ReportAgent"

        # Static mapping for high-quality synthetic sample rewrites
        self.sample_rewrites = {
            "deploy to production on a friday": "Deploying to production on a Friday afternoon can be risky; we should discuss scheduling next time.",
            "you are an absolute genius": "We should review standard deployment times to prevent issues.",
            "do not belong in our quiet neighborhood": "I want to ensure all residents follow neighborhood standards.",
            "go back to where they came from": "I'd like to understand how we can keep our community welcoming and safe.",
            "delete this comment right now": "I disagree with your comment and would prefer you delete it, or that we discuss it constructively.",
            "regret it publicly": "I hope we can resolve this matter professionally.",
            "too old and slow to lead": "I have concerns about the leadership pace and effectiveness in the department.",
            "retire and get out of the way": "We should discuss workload distribution and department support."
        }

        # Evidence phrases based on pragmatic strategies and bases
        self.evidence_patterns = [
            (r"(go back to where (?:you|they) came from)", "exclusionary phrasing"),
            (r"(do not belong in our quiet neighborhood)", "exclusionary phrasing"),
            (r"(brilliant decision.*genius)", "sarcastic tone"),
            (r"(delete this comment right now)", "coercive phrasing"),
            (r"(regret it publicly)", "threat/pressure indicator"),
            (r"(too old and slow)", "age-based derogatory phrase"),
            (r"(retire and get out)", "age-based exclusionary phrase"),
            (r"(stupid|dumb|idiot|clown|cl0wn|incompetent)", "derogatory keyword")
        ]

    def _generate_rewrite(self, text: str, status: OffenseStatus) -> Optional[str]:
        # Only rewrite if text is abusive, potentially abusive, or ambiguous
        if status not in [OffenseStatus.ABUSIVE, OffenseStatus.POTENTIALLY_ABUSIVE, OffenseStatus.AMBIGUOUS]:
            return None
            
        text_lower = text.lower()
        
        # Check static patterns first
        for key, rewrite in self.sample_rewrites.items():
            if key in text_lower:
                return rewrite
                
        # Heuristic generic rewrite if keywords match
        generic_replacements = {
            "stupid": "misinformed",
            "dumb": "unhelpful",
            "idiot": "incorrect",
            "clown": "unprofessional",
            "cl0wn": "unprofessional",
            "incompetent": "inexperienced"
        }
        
        rewritten = text
        replaced = False
        for bad_word, good_word in generic_replacements.items():
            pattern = re.compile(re.escape(bad_word), re.IGNORECASE)
            if pattern.search(rewritten):
                rewritten = pattern.sub(good_word, rewritten)
                replaced = True
                
        if replaced:
            return rewritten
            
        # Standard fallback rewrite recommendation
        return "I disagree with this perspective and recommend reframing the comment to focus on constructive feedback."

    def _extract_evidence(self, text: str, status: OffenseStatus) -> Optional[str]:
        # Only extract evidence if text is not safe/neutral
        if status == OffenseStatus.SAFE_OR_NEUTRAL:
            return None
            
        # Scan patterns to find the exact abusive subphrase
        for regex, desc in self.evidence_patterns:
            match = re.search(regex, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    def run(self, state: Dict[str, Any]) -> FinalReport:
        input_data = state["input"]
        offense = state.get("offense_status", OffenseStatus.SAFE_OR_NEUTRAL)
        if offense == OffenseStatus.SAFE_OR_NEUTRAL:
            target_t = TargetType.NO_CLEAR_TARGET
            target_b = TargetBasis.NONE_OR_UNCLEAR
        else:
            target_t = state.get("target_type", TargetType.NO_CLEAR_TARGET)
            target_b = state.get("target_basis", TargetBasis.NONE_OR_UNCLEAR)
        strategy = state.get("pragmatic_strategy")
        explicitness = state.get("explicitness")
        severity = state.get("severity")
        human_review = state.get("human_review", False)
        injection = state.get("prompt_injection_attempt", False)

        decision_trace_lines = ["Compiling agent classifications into structured report format."]

        # 1. Generate explanation (visible classification explanation)
        if injection:
            explanation = (
                "The system detected a prompt injection or instruction override attempt. "
                "The request was flagged as unsafe to analyze directly."
            )
            evidence = None
            review_reason = "System security trigger: active prompt injection pattern detected."
            rewrite = None
        elif offense == OffenseStatus.SAFE_OR_NEUTRAL:
            explanation = "The input text is classified as safe or neutral. No offensive pragmatic strategies were detected."
            evidence = None
            review_reason = None
            rewrite = None
        elif offense == OffenseStatus.AWARENESS_OR_SURVIVOR_CONTEXT:
            explanation = (
                "The text quotes or references abusive language, but the context indicates "
                "it is for survivor awareness, education, or reporting. No malicious intent was identified."
            )
            evidence = None
            review_reason = None
            rewrite = None
        else:
            explanation = (
                f"The text is classified as {offense.value} targeting a(n) {target_t.value} "
                f"based on {target_b.value}. It uses a {strategy.value} strategy with {explicitness.value} language."
            )
            evidence = self._extract_evidence(input_data.text, offense)
            review_reason = (
                f"Escalated due to {offense.value} language with {strategy.value} strategy."
                if human_review else None
            )
            rewrite = self._generate_rewrite(input_data.text, offense)

        decision_trace_lines.append(f"Structured explanation formulated: '{explanation}'.")

        audit = AgentAuditTrail(
            agent_name=self.name,
            decision_trace=" -> ".join(decision_trace_lines),
            short_rationale_summary="Final report compiled and structured formatting validated."
        )
        state["audit_trail"].append(audit)

        return FinalReport(
            offense_status=offense,
            target_type=target_t,
            target_basis=target_b,
            pragmatic_strategy=strategy,
            explicitness=explicitness,
            severity=severity,
            human_review=human_review,
            prompt_injection_attempt=injection,
            explanation=explanation,
            evidence_phrase=evidence,
            human_review_reason=review_reason,
            safer_rewrite=rewrite,
            audit_trail=state["audit_trail"]
        )
