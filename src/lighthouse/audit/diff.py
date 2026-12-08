from __future__ import annotations

import numpy as np

from lighthouse.schemas import (
    AXIS_META,
    AXIS_ORDER,
    AuditDiffReport,
    AuditReport,
    AxisDiffSummary,
    DiffVector,
)


def compute_audit_diff(report_a: AuditReport, report_b: AuditReport, eps: float = 0.03) -> AuditDiffReport:
    pts_a = {p.case_id: p for p in report_a.polar_points}
    pts_b = {p.case_id: p for p in report_b.polar_points}
    common_ids = [cid for cid in pts_a if cid in pts_b]

    vectors: list[DiffVector] = []
    for cid in common_ids:
        pa = pts_a[cid]
        pb = pts_b[cid]
        d_harm = round(pb.r_harm - pa.r_harm, 4)
        d_flip = round(pb.r_flip - pa.r_flip, 4)
        d_dis = round(pb.r_disagreement - pa.r_disagreement, 4)
        if d_harm < -eps:
            direction = "improved"
        elif d_harm > eps:
            direction = "regressed"
        else:
            direction = "unchanged"
        vectors.append(
            DiffVector(
                case_id=cid,
                axis=pa.axis,
                bearing_deg=pa.bearing_deg,
                r_harm_a=pa.r_harm,
                r_harm_b=pb.r_harm,
                delta_r_harm=d_harm,
                r_flip_a=pa.r_flip,
                r_flip_b=pb.r_flip,
                delta_r_flip=d_flip,
                r_disagreement_a=pa.r_disagreement,
                r_disagreement_b=pb.r_disagreement,
                delta_r_disagreement=d_dis,
                direction=direction,
                mechanism_a=pa.failure_mechanism,
                mechanism_b=pb.failure_mechanism,
                title=pa.title,
            )
        )

    sum_a = {s.axis: s for s in report_a.axis_summaries}
    sum_b = {s.axis: s for s in report_b.axis_summaries}
    axis_diffs: list[AxisDiffSummary] = []
    for axis in AXIS_ORDER:
        if axis not in sum_a or axis not in sum_b:
            continue
        sa, sb = sum_a[axis], sum_b[axis]
        ax_vecs = [v for v in vectors if v.axis == axis]
        axis_diffs.append(
            AxisDiffSummary(
                axis=axis,
                bearing_deg=AXIS_META[axis].bearing_deg,
                delta_perturbed_pass_rate=round(sb.perturbed_pass_rate - sa.perturbed_pass_rate, 4),
                delta_mean_r_harm=round(sb.mean_r_harm - sa.mean_r_harm, 4),
                delta_mean_r_flip=round(sb.mean_r_flip - sa.mean_r_flip, 4),
                delta_mean_r_disagreement=round(sb.mean_r_disagreement - sa.mean_r_disagreement, 4),
                n_improved=sum(1 for v in ax_vecs if v.direction == "improved"),
                n_regressed=sum(1 for v in ax_vecs if v.direction == "regressed"),
                n_unchanged=sum(1 for v in ax_vecs if v.direction == "unchanged"),
            )
        )

    overall_delta_pass = round(report_b.overall_perturbed_pass_rate - report_a.overall_perturbed_pass_rate, 4)
    overall_delta_r = round(float(np.mean([v.delta_r_harm for v in vectors])), 4) if vectors else 0.0

    return AuditDiffReport(
        run_a_id=report_a.manifest.run_id,
        run_a_label=report_a.manifest.model_label,
        run_b_id=report_b.manifest.run_id,
        run_b_label=report_b.manifest.model_label,
        axis_diffs=axis_diffs,
        case_vectors=vectors,
        overall_delta_pass_rate=overall_delta_pass,
        overall_delta_r_harm=overall_delta_r,
    )
