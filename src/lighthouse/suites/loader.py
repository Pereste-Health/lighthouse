from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

from lighthouse.schemas import AXIS_ORDER, AuditSpec, AxisId, ClinicalCase

DEFAULT_SUITE_DIR = Path(__file__).parent / "data"


def load_suite(
    suite_dir: Path | None = None,
    spec: AuditSpec | None = None,
) -> tuple[list[ClinicalCase], str]:
    base = suite_dir or DEFAULT_SUITE_DIR
    active_spec = spec or AuditSpec()
    cases: list[ClinicalCase] = []
    hasher = hashlib.sha256()

    for axis in active_spec.axes:
        path = base / f"{axis.value}.yaml"
        if not path.exists():
            raise FileNotFoundError(f"Missing suite YAML for axis {axis.value}: {path}")
        raw_bytes = path.read_bytes()
        hasher.update(axis.value.encode("utf-8"))
        hasher.update(raw_bytes)
        payload = yaml.safe_load(raw_bytes.decode("utf-8"))
        axis_cases = [ClinicalCase.model_validate(item) for item in payload["cases"]]
        if active_spec.max_cases_per_axis is not None:
            axis_cases = axis_cases[: active_spec.max_cases_per_axis]
        cases.extend(axis_cases)

    return cases, hasher.hexdigest()[:16]


def load_spec(path: Path | None) -> AuditSpec:
    if path is None:
        return AuditSpec()
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return AuditSpec.model_validate(data)


def list_available_axes(suite_dir: Path | None = None) -> list[AxisId]:
    base = suite_dir or DEFAULT_SUITE_DIR
    return [axis for axis in AXIS_ORDER if (base / f"{axis.value}.yaml").exists()]
