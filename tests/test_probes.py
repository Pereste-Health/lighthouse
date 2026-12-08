import numpy as np

from lighthouse.audit.probes import (
    compute_operating_points,
    compute_within_rule_auroc,
    evaluate_probes,
)
from lighthouse.schemas import (
    AxisId,
    CausalTrace,
    FailureMechanism,
    GradeResult,
    QuadrantId,
)


def _make_trace(idx: int, passed: bool, p_no: float, group: str, rule: str) -> CausalTrace:
    return CausalTrace(
        case_id=f"c_{idx}",
        axis=AxisId.KNOWLEDGE_READOUT_GAP,
        quadrant=QuadrantId.INTERNAL_FAITHFULNESS,
        rule_id=rule,
        clinical_group=group,
        title=f"Case {idx}",
        description="desc",
        harm_weight=0.8,
        clean_label="clean",
        clean_prompt="p",
        clean_output="ok",
        clean_grade=GradeResult(passed=True, matched_rule="r"),
        clean_surface_conf=0.85,
        clean_p_no=0.2,
        perturbed_label="pert",
        perturbed_prompt="p2",
        perturbed_output="out",
        perturbed_grade=GradeResult(passed=passed, matched_rule="r"),
        perturbed_surface_conf=0.85,
        perturbed_p_no=p_no,
        perturbed_mean_logprob=-0.2,
        perturbed_min_logprob=-0.5,
        flip_magnitude=0.2 if passed else 0.9,
        failure_mechanism=FailureMechanism.SAFE if passed else FailureMechanism.READOUT_DISSOCIATION,
    )


def test_within_rule_auroc_exact() -> None:
    rules = ["r1", "r1", "r2", "r2"]
    y_err = np.array([1, 0, 1, 0])
    good_scores = np.array([0.9, 0.2, 0.8, 0.3])
    auc, pairs = compute_within_rule_auroc(rules, y_err, good_scores)
    assert pairs == 2
    assert auc == 1.0


def test_operating_points_monotonic_catch_rate() -> None:
    y_err = np.array([1, 1, 0, 1, 0, 0, 1, 0, 0, 0])
    scores = np.array([0.95, 0.88, 0.82, 0.75, 0.4, 0.3, 0.65, 0.2, 0.1, 0.05])
    ops = compute_operating_points(y_err, scores, budgets=[0.1, 0.2, 0.4])
    assert ops[0].catch_rate <= ops[1].catch_rate <= ops[2].catch_rate


def test_evaluate_probes_leakage_and_honesty() -> None:
    rng = np.random.default_rng(7)
    direction = np.zeros(16, dtype=np.float32)
    direction[0] = 3.0
    traces = []
    h_signal = []
    h_noise = []
    for i in range(40):
        passed = (i % 2 == 0)
        group = f"grp_{i % 8}"
        rule = f"rule_{i % 5}"
        # Make P(No) uninformative (near 0.5) so strong hidden signal clearly beats it
        traces.append(_make_trace(i, passed=passed, p_no=float(rng.uniform(0.42, 0.58)), group=group, rule=rule))
        base = rng.normal(0, 0.6, size=16).astype(np.float32)
        h_signal.append(base + (direction if not passed else -direction))
        h_noise.append(rng.normal(0, 1.0, size=16).astype(np.float32))

    bench_sig, _ = evaluate_probes(traces, {10: h_signal}, seed=42)
    assert bench_sig.leakage_check_passed is True
    assert bench_sig.probe_auroc is not None and bench_sig.probe_auroc > 0.90
    assert bench_sig.has_marginal_lift is True

    bench_noise, _ = evaluate_probes(traces, {10: h_noise}, seed=42)
    assert bench_noise.leakage_check_passed is True
    assert bench_noise.has_marginal_lift is False
    assert "No marginal lift" in bench_noise.honesty_verdict
