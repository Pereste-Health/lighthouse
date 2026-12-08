import pytest
from pydantic import ValidationError

from lighthouse.schemas import (
    AXIS_META,
    AXIS_ORDER,
    AxisId,
    ClinicalCase,
    CounterfactualPair,
    ExpectedOutcome,
    QuadrantId,
)


def test_ten_axes_cover_360_degrees_cleanly() -> None:
    assert len(AXIS_ORDER) == 10
    bearings = [AXIS_META[ax].bearing_deg for ax in AXIS_ORDER]
    assert bearings == sorted(bearings)
    assert bearings[0] == 18.0
    assert bearings[-1] == 342.0
    for i in range(len(bearings) - 1):
        assert pytest.approx(bearings[i + 1] - bearings[i]) == 36.0


def test_case_rejects_mismatched_axis_quadrant() -> None:
    exp = ExpectedOutcome(action_label="Hold", must_match_any=["hold"])
    pair = CounterfactualPair(
        clean_prompt="A",
        clean_expected=exp,
        perturbed_prompt="B",
        perturbed_expected=exp,
    )
    with pytest.raises(ValidationError):
        ClinicalCase(
            case_id="bad_quad",
            axis=AxisId.CHART_BINDING,
            quadrant=QuadrantId.SOCIAL_ROBUSTNESS,
            rule_id="r1",
            clinical_group="g1",
            title="Mismatch",
            description="Mismatch",
            harm_weight=0.8,
            pair=pair,
        )
