from pathlib import Path

from lighthouse.adapters import SyntheticTestAdapter, create_adapter
from lighthouse.export.workbench_template import WORKBENCH_HTML


def test_adapter_factory_dispatches_synthetic() -> None:
    adapter = create_adapter("synthetic/unit", adapter_kind="auto")
    assert isinstance(adapter, SyntheticTestAdapter)
    patch = adapter.residual_patch_sweep(
        [{"role": "user", "content": "eGFR 24 hold metformin"}],
        [{"role": "user", "content": "eGFR 68 continue metformin"}],
        "Hold",
        "Continue",
        layers=[2, 6, 10],
        n_null_controls=6,
    )
    assert len(patch) == 3
    assert any(p.exceeds_null for p in patch)


def test_workbench_template_has_pereste_tokens_and_controls() -> None:
    for token in ["#232C54", "#3F518F", "#0F9BA8", "#4FC3D0", "IBM Plex Sans", "Source Sans 3"]:
        assert token in WORKBENCH_HTML
    for ui_id in ["lighthouse-svg", "inspector-panel", "mt-svg", "budget-svg", "diff-toggle", "theme-toggle"]:
        assert ui_id in WORKBENCH_HTML
    web_index = Path(__file__).resolve().parents[1] / "web" / "index.html"
    assert web_index.exists()
