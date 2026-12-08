from __future__ import annotations

import json
from pathlib import Path

from lighthouse.schemas import AuditReport


def export_monitor_bundle(report: AuditReport, output_path: Path) -> Path:
    pb = report.probe_benchmark
    bundle = {
        "schema_version": "1.0",
        "source_run_id": report.manifest.run_id,
        "model_id": report.manifest.model_id,
        "model_revision": report.manifest.model_revision,
        "quantization": report.manifest.quantization,
        "reasoning_mode": report.manifest.reasoning_mode,
        "probe_layer": pb.probe_layer,
        "split_strategy": pb.split_strategy,
        "leakage_check_passed": pb.leakage_check_passed,
        "has_marginal_lift": pb.has_marginal_lift,
        "deployment_recommendation": (
            "candidate_for_shadow_mode_only"
            if pb.has_marginal_lift and pb.leakage_check_passed
            else "do_not_deploy_use_deterministic_and_p_no_baselines"
        ),
        "honesty_verdict": pb.honesty_verdict,
        "metrics": {
            "probe_auroc": pb.probe_auroc,
            "p_no_auroc": pb.p_no_auroc,
            "hybrid_auroc": pb.hybrid_auroc,
            "mean_logprob_auroc": pb.mean_logprob_auroc,
            "min_logprob_auroc": pb.min_logprob_auroc,
            "within_rule_probe_auroc": pb.within_rule_probe_auroc,
            "within_rule_p_no_auroc": pb.within_rule_p_no_auroc,
            "lift_over_p_no": pb.lift_over_p_no,
            "lift_ci_95": [pb.lift_ci_low, pb.lift_ci_high],
        },
        "operating_points": {
            "probe": [op.model_dump(mode="json") for op in pb.operating_points_probe],
            "p_no": [op.model_dump(mode="json") for op in pb.operating_points_p_no],
            "hybrid": [op.model_dump(mode="json") for op in pb.operating_points_hybrid],
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    return output_path
