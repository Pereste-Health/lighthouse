from __future__ import annotations

import json
from pathlib import Path

from lighthouse.audit.diff import compute_audit_diff
from lighthouse.export.workbench_template import WORKBENCH_HTML
from lighthouse.schemas import AuditDiffReport, AuditReport


def build_static_html_report(
    reports: list[AuditReport],
    output_path: Path,
    diff_report: AuditDiffReport | None = None,
    title: str = "Pereste Lighthouse | Clinical Safety Evaluation",
) -> Path:
    if not reports:
        raise ValueError("At least one AuditReport is required to build a report.")
    active_diff = diff_report
    if active_diff is None and len(reports) >= 2:
        active_diff = compute_audit_diff(reports[0], reports[1])

    payload = {
        "reports": [r.model_dump(mode="json") for r in reports],
        "diff": active_diff.model_dump(mode="json") if active_diff else None,
    }
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = WORKBENCH_HTML.replace("__PAGE_TITLE__", title, 1).replace("__EMBEDDED_DATA__", safe_json, 1)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path
