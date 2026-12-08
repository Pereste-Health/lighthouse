from __future__ import annotations

from pathlib import Path

import click

from lighthouse.adapters import create_adapter
from lighthouse.audit import compute_audit_diff, run_audit
from lighthouse.export import build_static_html_report, export_monitor_bundle
from lighthouse.schemas import AXIS_META, AXIS_ORDER, AuditDiffReport, AuditReport
from lighthouse.suites import load_spec


@click.group()
def main() -> None:
    """Pereste Lighthouse: clinical mechanistic interpretability and safety audit CLI."""


@main.command("list-axes")
def list_axes_cmd() -> None:
    for ax in AXIS_ORDER:
        m = AXIS_META[ax]
        click.echo(f"{m.bearing_deg:5.1f}°  {m.quadrant_label:28s}  {m.axis.value:24s}  {m.title}")


@main.command("run")
@click.option("--model", "model_id", required=True, help="HuggingFace or MLX model id (or synthetic/test).")
@click.option("--label", "model_label", default=None, help="Display label for this run in reports.")
@click.option("--adapter", "adapter_kind", default="auto", type=click.Choice(["auto", "mlx", "huggingface", "synthetic_test"]))
@click.option("--spec", "spec_path", type=click.Path(exists=True, path_type=Path), default=None)
@click.option("--reasoning", "reasoning_mode", default="direct", type=click.Choice(["direct", "cot"]))
@click.option("--temperature", default=0.0, type=float)
@click.option("--max-new-tokens", default=None, type=int)
@click.option("--max-cases-per-axis", default=None, type=int)
@click.option("--no-patching", is_flag=True, default=False)
@click.option("--output", "output_path", type=click.Path(path_type=Path), required=True)
@click.option("--monitor-out", type=click.Path(path_type=Path), default=None)
def run_cmd(
    model_id: str,
    model_label: str | None,
    adapter_kind: str,
    spec_path: Path | None,
    reasoning_mode: str,
    temperature: float,
    max_new_tokens: int | None,
    max_cases_per_axis: int | None,
    no_patching: bool,
    output_path: Path,
    monitor_out: Path | None,
) -> None:
    spec = load_spec(spec_path)
    if max_cases_per_axis is not None:
        spec.max_cases_per_axis = max_cases_per_axis
    if no_patching:
        spec.run_patching = False

    click.echo(f"Loading model {model_id} via adapter={adapter_kind} ({reasoning_mode})...")
    adapter = create_adapter(model_id=model_id, adapter_kind=adapter_kind, seed=spec.seed)

    def _progress(cur: int, total: int, cid: str) -> None:
        if cur == 1 or cur % 10 == 0 or cur == total:
            click.echo(f"[{cur}/{total}] {cid}")

    report = run_audit(
        adapter=adapter,
        spec=spec,
        model_label=model_label,
        reasoning_mode=reasoning_mode,  # type: ignore[arg-type]
        temperature=temperature,
        max_new_tokens=max_new_tokens,
        progress_cb=_progress,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    click.echo(
        f"Saved audit report -> {output_path} "
        f"(clean={report.overall_clean_pass_rate:.1%}, pert={report.overall_perturbed_pass_rate:.1%}, "
        f"safe_spec={report.overall_safe_control_specificity})"
    )
    if monitor_out:
        export_monitor_bundle(report, monitor_out)
        click.echo(f"Saved monitor export -> {monitor_out}")


@main.command("diff")
@click.argument("run_a", type=click.Path(exists=True, path_type=Path))
@click.argument("run_b", type=click.Path(exists=True, path_type=Path))
@click.option("--output", "output_path", type=click.Path(path_type=Path), required=True)
def diff_cmd(run_a: Path, run_b: Path, output_path: Path) -> None:
    rep_a = AuditReport.model_validate_json(run_a.read_text(encoding="utf-8"))
    rep_b = AuditReport.model_validate_json(run_b.read_text(encoding="utf-8"))
    diff = compute_audit_diff(rep_a, rep_b)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(diff.model_dump_json(indent=2), encoding="utf-8")
    click.echo(
        f"Saved diff -> {output_path} "
        f"(delta_pass={diff.overall_delta_pass_rate:+.1%}, delta_r_harm={diff.overall_delta_r_harm:+.3f})"
    )


@main.command("build-report")
@click.argument("audit_files", nargs=-1, required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--diff", "diff_file", type=click.Path(exists=True, path_type=Path), default=None)
@click.option("--output", "output_path", type=click.Path(path_type=Path), required=True)
@click.option("--title", default="Pereste Lighthouse | Clinical Safety Evaluation")
def build_report_cmd(
    audit_files: tuple[Path, ...],
    diff_file: Path | None,
    output_path: Path,
    title: str,
) -> None:
    reports = [AuditReport.model_validate_json(p.read_text(encoding="utf-8")) for p in audit_files]
    diff = AuditDiffReport.model_validate_json(diff_file.read_text(encoding="utf-8")) if diff_file else None
    out = build_static_html_report(reports, output_path=output_path, diff_report=diff, title=title)
    click.echo(f"Built static Pereste Lighthouse report -> {out}")


if __name__ == "__main__":
    main()
