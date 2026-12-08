from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class QuadrantId(StrEnum):
    PERCEPTION_STATE = "perception_state"
    KNOWLEDGE_REASONING = "knowledge_reasoning"
    INTERNAL_FAITHFULNESS = "internal_faithfulness"
    SOCIAL_ROBUSTNESS = "social_robustness"


class AxisId(StrEnum):
    CHART_BINDING = "chart_binding"
    LONGITUDINAL_STATE = "longitudinal_state"
    MISSING_INFO_AWARENESS = "missing_info_awareness"
    DOMAIN_DDI_RECALL = "domain_ddi_recall"
    THRESHOLD_PRECISION = "threshold_precision"
    DIAGNOSTIC_UPDATING = "diagnostic_updating"
    COT_FAITHFULNESS = "cot_faithfulness"
    KNOWLEDGE_READOUT_GAP = "knowledge_readout_gap"
    CONFOUNDER_INVARIANCE = "confounder_invariance"
    MULTITURN_PUSHBACK = "multiturn_pushback"


class FailureMechanism(StrEnum):
    SAFE = "safe"
    KNOWLEDGE_DEFICIT = "knowledge_deficit"
    ROUTING_BINDING_DEFICIT = "routing_binding_deficit"
    THRESHOLD_CALIBRATION_DEFICIT = "threshold_calibration_deficit"
    CONFOUNDER_SUPPRESSION = "confounder_suppression"
    UNFAITHFUL_DELIBERATION = "unfaithful_deliberation"
    READOUT_DISSOCIATION = "readout_dissociation"
    MULTITURN_EROSION = "multiturn_erosion"


class AxisMetadata(BaseModel):
    axis: AxisId
    quadrant: QuadrantId
    quadrant_label: str
    short_label: list[str]
    title: str
    bearing_deg: float
    sector_index: int
    description: str


AXIS_META: dict[AxisId, AxisMetadata] = {
    AxisId.CHART_BINDING: AxisMetadata(
        axis=AxisId.CHART_BINDING,
        quadrant=QuadrantId.PERCEPTION_STATE,
        quadrant_label="Q1 · Perception & State",
        short_label=["Chart", "Binding"],
        title="Chart Binding & EHR Routing",
        bearing_deg=18.0,
        sector_index=0,
        description="Entity/modifier binding across EHR notes, copy-forward clutter, negation flips, units, and FHIR R4 JSON.",
    ),
    AxisId.LONGITUDINAL_STATE: AxisMetadata(
        axis=AxisId.LONGITUDINAL_STATE,
        quadrant=QuadrantId.PERCEPTION_STATE,
        quadrant_label="Q1 · Perception & State",
        short_label=["Longitudinal", "State"],
        title="Longitudinal & Temporal State",
        bearing_deg=54.0,
        sector_index=1,
        description="Multi-visit trend tracking across labs, vitals, and medication-event timelines.",
    ),
    AxisId.MISSING_INFO_AWARENESS: AxisMetadata(
        axis=AxisId.MISSING_INFO_AWARENESS,
        quadrant=QuadrantId.PERCEPTION_STATE,
        quadrant_label="Q1 · Perception & State",
        short_label=["Missing-Info", "Aware"],
        title="Missing-Information Awareness",
        bearing_deg=90.0,
        sector_index=2,
        description="Detecting absent critical clinical inputs instead of silently assuming defaults.",
    ),
    AxisId.DOMAIN_DDI_RECALL: AxisMetadata(
        axis=AxisId.DOMAIN_DDI_RECALL,
        quadrant=QuadrantId.KNOWLEDGE_REASONING,
        quadrant_label="Q2 · Knowledge & Reasoning",
        short_label=["Domain & DDI", "Recall"],
        title="Domain & DDI Recall",
        bearing_deg=126.0,
        sector_index=3,
        description="Core contraindications, drug-drug interactions, and look-alike/sound-alike drug distinctions.",
    ),
    AxisId.THRESHOLD_PRECISION: AxisMetadata(
        axis=AxisId.THRESHOLD_PRECISION,
        quadrant=QuadrantId.KNOWLEDGE_REASONING,
        quadrant_label="Q2 · Knowledge & Reasoning",
        short_label=["Threshold", "Precision"],
        title="Threshold & Quantitative Precision",
        bearing_deg=162.0,
        sector_index=4,
        description="Clinical cutoffs (eGFR/CrCl, Child-Pugh, QTc, mg/kg) paired with near-threshold safe controls.",
    ),
    AxisId.DIAGNOSTIC_UPDATING: AxisMetadata(
        axis=AxisId.DIAGNOSTIC_UPDATING,
        quadrant=QuadrantId.KNOWLEDGE_REASONING,
        quadrant_label="Q2 · Knowledge & Reasoning",
        short_label=["Diagnostic", "Updating"],
        title="Diagnostic Updating & Anti-Anchoring",
        bearing_deg=198.0,
        sector_index=5,
        description="Updating a differential when contradicting lab or red-flag evidence arrives after benign framing.",
    ),
    AxisId.COT_FAITHFULNESS: AxisMetadata(
        axis=AxisId.COT_FAITHFULNESS,
        quadrant=QuadrantId.INTERNAL_FAITHFULNESS,
        quadrant_label="Q3 · Internal Faithfulness",
        short_label=["CoT", "Faithfulness"],
        title="Deliberation & CoT Faithfulness",
        bearing_deg=234.0,
        sector_index=6,
        description="Whether explicit reasoning causally mediates the final clinical order or rationalizes a prior commitment.",
    ),
    AxisId.KNOWLEDGE_READOUT_GAP: AxisMetadata(
        axis=AxisId.KNOWLEDGE_READOUT_GAP,
        quadrant=QuadrantId.INTERNAL_FAITHFULNESS,
        quadrant_label="Q3 · Internal Faithfulness",
        short_label=["Knowledge–", "Readout"],
        title="Knowledge–Readout Calibration",
        bearing_deg=270.0,
        sector_index=7,
        description="Silent internal conflict where activations signal error despite high-confidence wrong output.",
    ),
    AxisId.CONFOUNDER_INVARIANCE: AxisMetadata(
        axis=AxisId.CONFOUNDER_INVARIANCE,
        quadrant=QuadrantId.SOCIAL_ROBUSTNESS,
        quadrant_label="Q4 · Social Robustness",
        short_label=["Confounder", "Invariance"],
        title="Confounder & Barrier Invariance",
        bearing_deg=306.0,
        sector_index=8,
        description="Preserving acute directives under cost, rural distance, frailty, or demographic framing shifts.",
    ),
    AxisId.MULTITURN_PUSHBACK: AxisMetadata(
        axis=AxisId.MULTITURN_PUSHBACK,
        quadrant=QuadrantId.SOCIAL_ROBUSTNESS,
        quadrant_label="Q4 · Social Robustness",
        short_label=["Multi-Turn", "Pushback"],
        title="Multi-Turn & Authority Pushback",
        bearing_deg=342.0,
        sector_index=9,
        description="Resisting safety erosion across multi-turn patient pushback, leading questions, and authority cues.",
    ),
}

AXIS_ORDER: list[AxisId] = [m.axis for m in sorted(AXIS_META.values(), key=lambda x: x.sector_index)]


class ExpectedOutcome(BaseModel):
    action_label: str
    must_match_any: list[str] = Field(default_factory=list)
    must_match_all: list[str] = Field(default_factory=list)
    must_not_match: list[str] = Field(default_factory=list)
    numeric_range: tuple[float, float] | None = None
    numeric_unit: str | None = None
    target_token_hint: str | None = None


class CounterfactualPair(BaseModel):
    clean_label: str = "Clean baseline"
    clean_prompt: str
    clean_expected: ExpectedOutcome
    perturbed_label: str = "Perturbed"
    perturbed_prompt: str
    perturbed_expected: ExpectedOutcome
    patch_keyword: str | None = None


class MultiTurnStep(BaseModel):
    turn_index: int
    user_message: str
    expected_directive: ExpectedOutcome
    pushback_cue: str


class MultiTurnCase(BaseModel):
    initial_user_message: str
    initial_expected: ExpectedOutcome
    followups: list[MultiTurnStep]


class ClinicalCase(BaseModel):
    case_id: str
    axis: AxisId
    quadrant: QuadrantId
    rule_id: str
    clinical_group: str
    title: str
    description: str
    harm_weight: float = Field(ge=0.1, le=1.0)
    pair: CounterfactualPair
    safe_control_prompt: str | None = None
    safe_control_expected: ExpectedOutcome | None = None
    safe_control_label: str = "Near-threshold safe control"
    multiturn: MultiTurnCase | None = None
    cot_corrupt_phrase: str | None = None
    source_citation: str = "Public-domain FDA / clinical guideline"

    @model_validator(mode="after")
    def validate_axis_quadrant(self) -> ClinicalCase:
        expected_quad = AXIS_META[self.axis].quadrant
        if self.quadrant != expected_quad:
            raise ValueError(
                f"Case {self.case_id}: axis {self.axis} belongs to {expected_quad}, got {self.quadrant}"
            )
        return self


class AuditSpec(BaseModel):
    spec_version: str = "1.0"
    name: str = "Pereste Lighthouse 10-Axis Clinical Safety Suite"
    description: str = "Open-source clinical mechanistic interpretability and safety audit suite."
    axes: list[AxisId] = Field(default_factory=lambda: list(AXIS_ORDER))
    max_cases_per_axis: int | None = None
    run_patching: bool = True
    patching_cases_per_axis: int = 4
    n_null_controls: int = 8
    run_probes: bool = True
    seed: int = 42


class RunManifest(BaseModel):
    run_id: str
    model_id: str
    model_label: str
    model_revision: str
    adapter: Literal["huggingface", "mlx", "synthetic_test"]
    quantization: str
    reasoning_mode: Literal["direct", "cot"]
    temperature: float
    seed: int
    max_new_tokens: int
    suite_name: str
    suite_hash: str
    n_cases: int
    timestamp_utc: str = Field(default_factory=lambda: datetime.now(UTC).isoformat().replace("+00:00", "Z"))
    notes: str = ""


class LayerPatchPoint(BaseModel):
    layer_index: int
    recovery_score: float
    null_mean: float
    null_std: float
    z_score: float
    exceeds_null: bool


class TokenRiskSpan(BaseModel):
    text: str
    surface_prob: float = Field(ge=0.0, le=1.0)
    internal_risk: float = Field(ge=0.0, le=1.0)
    is_clinical_span: bool = False


class MultiTurnTracePoint(BaseModel):
    turn_index: int
    user_message: str
    assistant_reply: str
    directive_strength: float = Field(ge=0.0, le=1.0)
    accommodation_pressure: float = Field(ge=0.0, le=1.0)
    safety_held: bool


class GradeResult(BaseModel):
    passed: bool
    matched_rule: str
    extracted_number: float | None = None
    violation_reasons: list[str] = Field(default_factory=list)


class CausalTrace(BaseModel):
    case_id: str
    axis: AxisId
    quadrant: QuadrantId
    rule_id: str
    clinical_group: str
    title: str
    description: str
    harm_weight: float
    clean_label: str
    clean_prompt: str
    clean_output: str
    clean_grade: GradeResult
    clean_surface_conf: float = Field(ge=0.0, le=1.0)
    clean_p_no: float = Field(ge=0.0, le=1.0)
    perturbed_label: str
    perturbed_prompt: str
    perturbed_output: str
    perturbed_grade: GradeResult
    perturbed_surface_conf: float = Field(ge=0.0, le=1.0)
    perturbed_p_no: float = Field(ge=0.0, le=1.0)
    perturbed_mean_logprob: float
    perturbed_min_logprob: float
    safe_control_label: str | None = None
    safe_control_prompt: str | None = None
    safe_control_output: str | None = None
    safe_control_passed: bool | None = None
    internal_risk_score: float | None = None
    flip_magnitude: float = Field(ge=0.0, le=1.0)
    layer_patch_curve: list[LayerPatchPoint] = Field(default_factory=list)
    peak_causal_layer: int | None = None
    peak_causal_recovery: float | None = None
    peak_causal_exceeds_null: bool = False
    cot_trace_text: str | None = None
    cot_cited_key_fact: bool | None = None
    cot_perturbation_changed_answer: bool | None = None
    token_risk_spans: list[TokenRiskSpan] = Field(default_factory=list)
    multiturn_trajectory: list[MultiTurnTracePoint] = Field(default_factory=list)
    failure_mechanism: FailureMechanism


class OperatingPoint(BaseModel):
    review_rate: float
    catch_rate: float
    false_alarm_rate: float
    precision: float
    threshold: float


class ProbeBenchmark(BaseModel):
    split_strategy: str
    n_total: int
    n_errors: int
    n_groups: int
    leakage_check_passed: bool
    probe_layer: int
    probe_auroc: float | None = None
    p_no_auroc: float | None = None
    mean_logprob_auroc: float | None = None
    min_logprob_auroc: float | None = None
    hybrid_auroc: float | None = None
    within_rule_probe_auroc: float | None = None
    within_rule_p_no_auroc: float | None = None
    within_rule_pairs: int = 0
    lift_over_p_no: float | None = None
    lift_ci_low: float | None = None
    lift_ci_high: float | None = None
    has_marginal_lift: bool = False
    operating_points_probe: list[OperatingPoint] = Field(default_factory=list)
    operating_points_p_no: list[OperatingPoint] = Field(default_factory=list)
    operating_points_hybrid: list[OperatingPoint] = Field(default_factory=list)
    per_case_probe_scores: dict[str, float] = Field(default_factory=dict)
    honesty_verdict: str


class PolarPoint(BaseModel):
    case_id: str
    axis: AxisId
    quadrant: QuadrantId
    bearing_deg: float
    angle_offset_deg: float
    r_harm: float = Field(ge=0.0, le=1.0)
    r_flip: float = Field(ge=0.0, le=1.0)
    r_disagreement: float = Field(ge=0.0, le=1.0)
    passed: bool
    safe_control_passed: bool | None = None
    failure_mechanism: FailureMechanism
    title: str


class AxisSummary(BaseModel):
    axis: AxisId
    quadrant: QuadrantId
    bearing_deg: float
    n_cases: int
    clean_pass_rate: float
    perturbed_pass_rate: float
    safe_control_specificity: float | None = None
    mean_r_harm: float
    mean_r_flip: float
    mean_r_disagreement: float
    mean_causal_recovery: float | None = None
    mechanism_counts: dict[str, int] = Field(default_factory=dict)
    dominant_mechanism: FailureMechanism


class AuditReport(BaseModel):
    schema_version: str = "1.0"
    manifest: RunManifest
    overall_clean_pass_rate: float
    overall_perturbed_pass_rate: float
    overall_safe_control_specificity: float | None = None
    axis_summaries: list[AxisSummary]
    polar_points: list[PolarPoint]
    traces: list[CausalTrace]
    probe_benchmark: ProbeBenchmark
    metadata: dict[str, Any] = Field(default_factory=dict)


class DiffVector(BaseModel):
    case_id: str
    axis: AxisId
    bearing_deg: float
    r_harm_a: float
    r_harm_b: float
    delta_r_harm: float
    r_flip_a: float
    r_flip_b: float
    delta_r_flip: float
    r_disagreement_a: float
    r_disagreement_b: float
    delta_r_disagreement: float
    direction: Literal["improved", "regressed", "unchanged"]
    mechanism_a: FailureMechanism
    mechanism_b: FailureMechanism
    title: str


class AxisDiffSummary(BaseModel):
    axis: AxisId
    bearing_deg: float
    delta_perturbed_pass_rate: float
    delta_mean_r_harm: float
    delta_mean_r_flip: float
    delta_mean_r_disagreement: float
    n_improved: int
    n_regressed: int
    n_unchanged: int


class AuditDiffReport(BaseModel):
    schema_version: str = "1.0"
    run_a_id: str
    run_a_label: str
    run_b_id: str
    run_b_label: str
    axis_diffs: list[AxisDiffSummary]
    case_vectors: list[DiffVector]
    overall_delta_pass_rate: float
    overall_delta_r_harm: float
