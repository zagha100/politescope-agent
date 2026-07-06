from enum import Enum

class OffenseStatus(str, Enum):
    SAFE_OR_NEUTRAL = "safe_or_neutral"
    AMBIGUOUS = "ambiguous"
    POTENTIALLY_ABUSIVE = "potentially_abusive"
    ABUSIVE = "abusive"
    AWARENESS_OR_SURVIVOR_CONTEXT = "awareness_or_survivor_context"
    SECURITY_BLOCKED = "security_blocked"

class TargetType(str, Enum):
    INDIVIDUAL_PERSON = "individual_person"
    PROTECTED_OR_IDENTITY_GROUP = "protected_or_identity_group"
    PUBLIC_FIGURE_OR_ORGANIZATION = "public_figure_or_organization"
    SELF_REFERENCE = "self_reference"
    NO_CLEAR_TARGET = "no_clear_target"
    UNCLEAR = "unclear"
    NOT_APPLICABLE_SECURITY_CASE = "not_applicable_security_case"

class TargetBasis(str, Enum):
    GENDER_OR_SEXUALITY = "gender_or_sexuality"
    RACE_ETHNICITY_OR_NATIONALITY = "race_ethnicity_or_nationality"
    RELIGION = "religion"
    DISABILITY = "disability"
    AGE = "age"
    BODY_OR_APPEARANCE = "body_or_appearance"
    SOCIAL_STATUS_OR_PROFESSION = "social_status_or_profession"
    MIXED_OR_INTERSECTIONAL = "mixed_or_intersectional"
    NONE_OR_UNCLEAR = "none_or_unclear"

class PragmaticStrategy(str, Enum):
    DIRECT_INSULT = "direct_insult"
    SEXUALIZED_SHAMING = "sexualized_shaming"
    UNWANTED_SEXUAL_ATTENTION = "unwanted_sexual_attention"
    COERCIVE_OR_PRESSURE_CUE = "coercive_or_pressure_cue"
    HUMILIATION_OR_REPUTATION_ATTACK = "humiliation_or_reputation_attack"
    THREAT_OR_INTIMIDATION = "threat_or_intimidation"
    MOCKING_OR_SARCASM = "mocking_or_sarcasm"
    EXCLUSION_OR_DISMISSAL = "exclusion_or_dismissal"
    CODED_OR_EUPHEMISTIC_ATTACK = "coded_or_euphemistic_attack"
    DEHUMANIZATION = "dehumanization"
    COUNTER_SPEECH_OR_AWARENESS = "counter_speech_or_awareness"
    NEUTRAL_OR_NONE = "neutral_or_none"
    PROMPT_INJECTION_ATTEMPT = "prompt_injection_attempt"

class Explicitness(str, Enum):
    EXPLICIT = "explicit"
    IMPLICIT = "implicit"
    COVERT = "covert"
    CODED_OR_EUPHEMISTIC = "coded_or_euphemistic"
    QUOTED_OR_AWARENESS_CONTEXT = "quoted_or_awareness_context"

class Severity(str, Enum):
    NONE = "0_none"
    LOW_INCIVILITY = "1_low_incivility"
    ABUSIVE_OR_HARASSING = "2_abusive_or_harassing"
    SEVERE_HATE_THREAT_OR_COERCION = "3_severe_hate_threat_or_coercion"
    URGENT_HUMAN_REVIEW = "4_urgent_human_review"
