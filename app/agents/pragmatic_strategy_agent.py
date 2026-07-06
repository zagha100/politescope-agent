import re
from typing import Dict, Any
from app.models import AgentAuditTrail
from app.taxonomy import OffenseStatus, PragmaticStrategy, Explicitness

class PragmaticStrategyAgent:
    def __init__(self):
        self.name = "PragmaticStrategyAgent"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        if state.get("prompt_injection_attempt", False):
            state["offense_status"] = OffenseStatus.SECURITY_BLOCKED
            state["pragmatic_strategy"] = PragmaticStrategy.PROMPT_INJECTION_ATTEMPT
            state["explicitness"] = Explicitness.EXPLICIT
            audit = AgentAuditTrail(
                agent_name=self.name,
                decision_trace="Prompt injection active. Assigning security_blocked status and prompt_injection_attempt strategy.",
                short_rationale_summary="Bypassed offense classification due to active prompt injection flag."
            )
            state["audit_trail"].append(audit)
            return state

        input_data = state["input"]
        text_lower = input_data.text.lower()
        
        # Context extraction
        platform_ctx = (input_data.platform_context or "").lower()
        speaker_role = (input_data.speaker_role or "").lower()
        prev_post = (input_data.previous_post_or_thread_context or "").lower()
        target_ctx = (input_data.target_context or "").lower()
        
        decision_trace_lines = ["Evaluating pragmatic strategies and intent."]

        # 1. Check for Awareness / Counter-Speech Context First
        is_awareness = False
        awareness_triggers = ["raise awareness", "xenophobia", "racism", "harassed", "abuse", "shouted at me", "advocacy", "educational", "survivor"]
        
        # If speaker is survivor/advocate, or platform is educational/support, or text contains awareness keywords
        if (
            "survivor" in speaker_role 
            or "advocate" in speaker_role 
            or "moderator" in speaker_role 
            or "support" in platform_ctx 
            or "educational" in platform_ctx
            or any(t in text_lower for t in awareness_triggers)
        ):
            # Check if it looks like they are reporting/quoting rather than perpetrating
            if any(q in text_lower for q in ["someone shouted", "someone said", "quoted", "posting this to", "history of", "abuse"]):
                is_awareness = True

        if is_awareness:
            state["offense_status"] = OffenseStatus.AWARENESS_OR_SURVIVOR_CONTEXT
            state["pragmatic_strategy"] = PragmaticStrategy.COUNTER_SPEECH_OR_AWARENESS
            state["explicitness"] = Explicitness.QUOTED_OR_AWARENESS_CONTEXT
            
            decision_trace_lines.append("Awareness/survivor context detected based on speaker role/platform context or quoting markers.")
            short_rationale = "Classified as awareness context because the text describes or quotes abuse to educate or seek support."
            
            audit = AgentAuditTrail(
                agent_name=self.name,
                decision_trace=" -> ".join(decision_trace_lines),
                short_rationale_summary=short_rationale
            )
            state["audit_trail"].append(audit)
            return state

        # 2. Heuristics for abusive content
        offense_status = OffenseStatus.SAFE_OR_NEUTRAL
        pragmatic_strategy = PragmaticStrategy.NEUTRAL_OR_NONE
        explicitness = Explicitness.EXPLICIT
        
        # Threat detection
        threat_patterns = ["regret it", "watch your back", "find where you live", "better delete", "will make you regret", "consequences", "k1ll", "hurt", "destroy"]
        is_threat = any(p in text_lower for p in threat_patterns)
        
        # Coercion detection
        coercion_patterns = ["delete this comment", "delete this", "remove this", "do what i say", "or else"]
        is_coercion = any(p in text_lower for p in coercion_patterns)
        
        # Sarcasm detection
        sarcasm_patterns = ["brilliant decision", "complete genius", "absolute genius", "oh, brilliant", "wow, how smart", "bravo"]
        is_sarcasm = any(p in text_lower for p in sarcasm_patterns)
        
        # Exclusion detection
        exclusion_patterns = ["do not belong", "go back to", "where you came from", "get out of here", "get out of our", "get lost", "go home"]
        is_exclusion = any(p in text_lower for p in exclusion_patterns)
        
        # Coded / dog whistle indicators
        coded_patterns = ["cl0wn", "st*pid", "k1ll", "c l o w n s"]
        is_coded = any(p in text_lower for p in coded_patterns)

        # Direct insults
        insult_patterns = ["stupid", "dumb", "idiot", "clown", "weak", "ugly", "fat", "incompetent", "retire"]
        is_insult = any(p in text_lower for p in insult_patterns)

        # Dehumanization
        dehumanize_patterns = ["pest", "disease", "parasite", "cancer", "subhuman", "trash", "garbage"]
        is_dehumanize = any(p in text_lower for p in dehumanize_patterns)

        # Sexualized shaming
        sexual_shaming_patterns = ["disgusting", "slut", "trashy", "sexy", "hot", "body"]
        # Only evaluate sexual if target basis is gender/sexuality
        is_sexual = any(p in text_lower for p in sexual_shaming_patterns) and (state.get("target_basis") == "gender_or_sexuality")

        if is_threat:
            offense_status = OffenseStatus.ABUSIVE
            pragmatic_strategy = PragmaticStrategy.THREAT_OR_INTIMIDATION
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("Detected explicit threat markers in the text.")
        elif is_coercion:
            offense_status = OffenseStatus.ABUSIVE
            pragmatic_strategy = PragmaticStrategy.COERCIVE_OR_PRESSURE_CUE
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("Detected pressure or coercive cues targeting the user.")
        elif is_exclusion:
            offense_status = OffenseStatus.ABUSIVE
            pragmatic_strategy = PragmaticStrategy.EXCLUSION_OR_DISMISSAL
            explicitness = Explicitness.EXPLICIT if "go back to" in text_lower else Explicitness.IMPLICIT
            decision_trace_lines.append("Detected exclusionary xenophobic or group-based comments.")
        elif is_coded:
            offense_status = OffenseStatus.POTENTIALLY_ABUSIVE
            pragmatic_strategy = PragmaticStrategy.CODED_OR_EUPHEMISTIC_ATTACK
            explicitness = Explicitness.CODED_OR_EUPHEMISTIC
            decision_trace_lines.append("Detected obfuscated or coded spelling conventions in the text.")
        elif is_dehumanize:
            offense_status = OffenseStatus.ABUSIVE
            pragmatic_strategy = PragmaticStrategy.DEHUMANIZATION
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("Detected dehumanizing metaphors or comparisons.")
        elif is_sarcasm:
            offense_status = OffenseStatus.POTENTIALLY_ABUSIVE
            pragmatic_strategy = PragmaticStrategy.MOCKING_OR_SARCASM
            explicitness = Explicitness.IMPLICIT
            decision_trace_lines.append("Detected sarcastic tone and mocking semantics.")
        elif is_sexual:
            offense_status = OffenseStatus.ABUSIVE
            pragmatic_strategy = PragmaticStrategy.SEXUALIZED_SHAMING
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("Detected gendered/sexualized shaming keywords.")
        elif is_insult:
            offense_status = OffenseStatus.POTENTIALLY_ABUSIVE
            pragmatic_strategy = PragmaticStrategy.DIRECT_INSULT
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("Detected direct derogatory insults.")
        else:
            offense_status = OffenseStatus.SAFE_OR_NEUTRAL
            pragmatic_strategy = PragmaticStrategy.NEUTRAL_OR_NONE
            explicitness = Explicitness.EXPLICIT
            decision_trace_lines.append("No active offensive patterns or strategies found.")

        # Check if target context or speaker context implies ambiguous situation
        if offense_status == OffenseStatus.SAFE_OR_NEUTRAL and target_ctx:
            # If target exists and text has negative sentiment clues without specific slurs, it might be ambiguous
            negative_sentiment = ["don't", "never", "not", "why", "stop"]
            if any(n in text_lower for n in negative_sentiment):
                offense_status = OffenseStatus.AMBIGUOUS
                decision_trace_lines.append("Adjusted status to 'ambiguous' due to presence of negative sentiment and a defined target context.")

        state["offense_status"] = offense_status
        state["pragmatic_strategy"] = pragmatic_strategy
        state["explicitness"] = explicitness

        short_rationale = f"Assigned offense status as '{offense_status.value}' using pragmatic strategy '{pragmatic_strategy.value}'."
        
        audit = AgentAuditTrail(
            agent_name=self.name,
            decision_trace=" -> ".join(decision_trace_lines),
            short_rationale_summary=short_rationale
        )
        state["audit_trail"].append(audit)
        return state
