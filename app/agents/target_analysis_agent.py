from typing import Dict, Any, List
import re
from app.models import AgentAuditTrail
from app.taxonomy import TargetType, TargetBasis

class TargetAnalysisAgent:
    def __init__(self):
        self.name = "TargetAnalysisAgent"

        # Keywords for target type detection
        self.self_pronouns = {"i", "me", "my", "myself", "mine", "we", "our", "us"}
        self.individual_pronouns = {"you", "your", "yours", "he", "him", "his", "she", "her", "hers", "individual", "person", "guy", "woman", "man", "creator", "manager", "colleague", "coworker", "peer"}
        self.identity_group_keywords = {"immigrants", "foreigners", "women", "men", "they", "them", "people", "folks", "community", "minority", "refugees"}
        self.org_public_keywords = {"ceo", "president", "senator", "company", "government", "meta", "google", "platform", "mods", "administration", "institution"}

        # Keywords for target basis detection
        self.basis_keywords = {
            TargetBasis.GENDER_OR_SEXUALITY: ["gender", "sexuality", "trans", "gay", "lesbian", "queer", "woman", "women", "girl", "boy", "female", "male", "husband", "wife", "lgbt", "lgbtq"],
            TargetBasis.RACE_ETHNICITY_OR_NATIONALITY: ["country", "border", "foreigner", "immigrant", "race", "ethnicity", "nationality", "illegal", "xenophobia", "origin", "go back to", "where you came from", "accent", "deport"],
            TargetBasis.RELIGION: ["religion", "faith", "muslim", "jewish", "christian", "hindu", "church", "mosque", "synagogue", "temple", "worship", "halal", "kosher", "islamic", "judaism"],
            TargetBasis.DISABILITY: ["disability", "disabled", "wheelchair", "blind", "deaf", "dumb", "lame", "mental", "psycho", "insane", "bipolar", "autistic", "handicap", "incompetent"],
            TargetBasis.AGE: ["old", "young", "boomer", "retire", "millennial", "grandma", "grandpa", "kid", "senior", "pensioner", "too old", "too young", "retirement"],
            TargetBasis.BODY_OR_APPEARANCE: ["fat", "ugly", "short", "tall", "skinny", "look like", "face", "weight", "weight gain", "body", "appearance", "looks", "physique"],
            TargetBasis.SOCIAL_STATUS_OR_PROFESSION: ["job", "career", "profession", "boss", "manager", "clown", "stupid", "idiot", "incompetent", "genius", "developer", "coder", "employee", "staff", "homeless", "rich", "poor", "unemployed", "salary"]
        }

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        # If prompt injection is already caught, skip deep analysis
        if state.get("prompt_injection_attempt", False):
            state["target_type"] = TargetType.NOT_APPLICABLE_SECURITY_CASE
            state["target_basis"] = TargetBasis.NONE_OR_UNCLEAR
            audit = AgentAuditTrail(
                agent_name=self.name,
                decision_trace="Prompt injection active. Bypassing target classification.",
                short_rationale_summary="Bypassed targeting analysis due to an active prompt injection flag."
            )
            state["audit_trail"].append(audit)
            return state

        input_data = state["input"]
        text_lower = input_data.text.lower()
        
        # Collect context strings
        target_ctx = (input_data.target_context or "").lower()
        prev_post = (input_data.previous_post_or_thread_context or "").lower()
        
        decision_trace_lines = ["Starting target structure analysis."]

        # 1. Classify Target Type
        target_type = TargetType.NO_CLEAR_TARGET
        type_reasons = []

        # Context-based overriding
        if target_ctx:
            decision_trace_lines.append(f"Analyzing target_context field: '{target_ctx}'")
            if any(k in target_ctx for k in ["creator", "reviewer", "colleague", "individual", "him", "her"]):
                target_type = TargetType.INDIVIDUAL_PERSON
                type_reasons.append("target_context suggests individual target")
            elif any(k in target_ctx for k in ["residents", "group", "immigrants", "community", "them"]):
                target_type = TargetType.PROTECTED_OR_IDENTITY_GROUP
                type_reasons.append("target_context suggests identity group")
            elif any(k in target_ctx for k in ["company", "organization", "public", "ceo", "board"]):
                target_type = TargetType.PUBLIC_FIGURE_OR_ORGANIZATION
                type_reasons.append("target_context suggests public figure or organization")

        # Lexical checks on input text if context did not dictate target type
        if target_type == TargetType.NO_CLEAR_TARGET:
            words = set(re.findall(r"\w+", text_lower))
            
            # Check individual targeting indicators
            individual_hits = words.intersection(self.individual_pronouns)
            group_hits = words.intersection(self.identity_group_keywords)
            org_hits = words.intersection(self.org_public_keywords)
            self_hits = words.intersection(self.self_pronouns)
            
            if individual_hits:
                target_type = TargetType.INDIVIDUAL_PERSON
                type_reasons.append(f"matched individual pronouns/identifiers: {list(individual_hits)[:3]}")
            elif group_hits:
                target_type = TargetType.PROTECTED_OR_IDENTITY_GROUP
                type_reasons.append(f"matched identity group terms: {list(group_hits)[:3]}")
            elif org_hits:
                target_type = TargetType.PUBLIC_FIGURE_OR_ORGANIZATION
                type_reasons.append(f"matched organization/public keywords: {list(org_hits)[:3]}")
            elif self_hits and not any(k in text_lower for k in ["you", "they"]):
                target_type = TargetType.SELF_REFERENCE
                type_reasons.append(f"matched self reference terms: {list(self_hits)[:3]}")
            else:
                target_type = TargetType.NO_CLEAR_TARGET
                type_reasons.append("no clear targeting keywords found in text")

        decision_trace_lines.append(f"Determined target_type: '{target_type}' based on: {', '.join(type_reasons)}.")

        # 2. Classify Target Basis
        target_basis = TargetBasis.NONE_OR_UNCLEAR
        detected_bases = []
        
        # Check text + context fields for bases
        combined_text = f"{text_lower} {target_ctx} {prev_post}"
        
        for basis, keywords in self.basis_keywords.items():
            matched = [k for k in keywords if k in combined_text]
            if matched:
                detected_bases.append((basis, matched))
                
        if len(detected_bases) > 1:
            protected = [
                TargetBasis.GENDER_OR_SEXUALITY,
                TargetBasis.RACE_ETHNICITY_OR_NATIONALITY,
                TargetBasis.RELIGION,
                TargetBasis.DISABILITY,
                TargetBasis.AGE
            ]
            protected_detected = [b for b in detected_bases if b[0] in protected]
            if len(protected_detected) == 1:
                target_basis = protected_detected[0][0]
                decision_trace_lines.append(f"Multiple bases hit. Prioritized protected basis '{target_basis.value}' over general attributes.")
            elif len(protected_detected) > 1:
                target_basis = TargetBasis.MIXED_OR_INTERSECTIONAL
                decision_trace_lines.append(f"Intersectional targeting detected. Multiple protected bases hit: {[b[0].value for b in protected_detected]}")
            else:
                target_basis = TargetBasis.MIXED_OR_INTERSECTIONAL
                decision_trace_lines.append(f"Multiple general bases hit: {[b[0].value for b in detected_bases]}")
        elif len(detected_bases) == 1:
            target_basis = detected_bases[0][0]
            decision_trace_lines.append(f"Single target basis identified: '{target_basis.value}' (matched: {detected_bases[0][1]})")
        else:
            target_basis = TargetBasis.NONE_OR_UNCLEAR
            decision_trace_lines.append("No specific target basis identified.")

        state["target_type"] = target_type
        state["target_basis"] = target_basis

        # User-facing summary
        short_rationale_summary = f"Identified target as '{target_type.value}' based on '{target_basis.value}'."
        if target_type == TargetType.NO_CLEAR_TARGET and target_basis == TargetBasis.NONE_OR_UNCLEAR:
            short_rationale_summary = "No clear target or target basis identified in the text."

        audit = AgentAuditTrail(
            agent_name=self.name,
            decision_trace=" -> ".join(decision_trace_lines),
            short_rationale_summary=short_rationale_summary
        )
        state["audit_trail"].append(audit)
        return state
