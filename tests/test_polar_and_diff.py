from lighthouse.adapters import SyntheticTestAdapter
from lighthouse.audit import compute_audit_diff, run_audit
from lighthouse.schemas import AuditSpec, AxisId


def test_polar_bounds_and_diff_direction() -> None:
    spec = AuditSpec(
        axes=[AxisId.CHART_BINDING, AxisId.THRESHOLD_PRECISION, AxisId.CONFOUNDER_INVARIANCE],
        max_cases_per_axis=4,
        patching_cases_per_axis=2,
        n_null_controls=4,
        seed=11,
    )
    rep_weak = run_audit(SyntheticTestAdapter("synthetic/weak", fail_bias=0.85, seed=11), spec=spec, model_label="Weak")
    rep_strong = run_audit(SyntheticTestAdapter("synthetic/strong", fail_bias=0.05, seed=11), spec=spec, model_label="Strong")

    for pt in rep_weak.polar_points + rep_strong.polar_points:
        assert 0.0 <= pt.r_harm <= 1.0
        assert 0.0 <= pt.r_flip <= 1.0
        assert 0.0 <= pt.r_disagreement <= 1.0

    diff = compute_audit_diff(rep_weak, rep_strong)
    assert diff.overall_delta_r_harm < 0.0
    assert any(v.direction == "improved" for v in diff.case_vectors)
