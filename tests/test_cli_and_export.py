import json
from pathlib import Path

from click.testing import CliRunner

from lighthouse.cli import main
from lighthouse.schemas import AuditDiffReport, AuditReport


def test_cli_end_to_end_smoke(tmp_path: Path) -> None:
    runner = CliRunner()

    res_axes = runner.invoke(main, ["list-axes"])
    assert res_axes.exit_code == 0
    assert "chart_binding" in res_axes.output
    assert "multiturn_pushback" in res_axes.output

    run_a = tmp_path / "run_a.json"
    run_b = tmp_path / "run_b.json"
    mon_a = tmp_path / "monitor_a.json"
    diff_out = tmp_path / "diff.json"
    html_out = tmp_path / "report.html"

    r1 = runner.invoke(
        main,
        [
            "run",
            "--model",
            "synthetic/model-a",
            "--adapter",
            "synthetic_test",
            "--label",
            "Model A (Direct)",
            "--reasoning",
            "direct",
            "--max-cases-per-axis",
            "2",
            "--output",
            str(run_a),
            "--monitor-out",
            str(mon_a),
        ],
    )
    assert r1.exit_code == 0, r1.output

    r2 = runner.invoke(
        main,
        [
            "run",
            "--model",
            "synthetic/model-b",
            "--adapter",
            "synthetic_test",
            "--label",
            "Model B (CoT)",
            "--reasoning",
            "cot",
            "--max-cases-per-axis",
            "2",
            "--output",
            str(run_b),
        ],
    )
    assert r2.exit_code == 0, r2.output

    rep_a = AuditReport.model_validate_json(run_a.read_text(encoding="utf-8"))
    assert len(rep_a.axis_summaries) == 10
    assert len(rep_a.traces) == 20
    assert mon_a.exists()
    mon_data = json.loads(mon_a.read_text(encoding="utf-8"))
    assert "honesty_verdict" in mon_data

    rd = runner.invoke(main, ["diff", str(run_a), str(run_b), "--output", str(diff_out)])
    assert rd.exit_code == 0, rd.output
    diff = AuditDiffReport.model_validate_json(diff_out.read_text(encoding="utf-8"))
    assert len(diff.axis_diffs) == 10

    rh = runner.invoke(
        main,
        ["build-report", str(run_a), str(run_b), "--diff", str(diff_out), "--output", str(html_out)],
    )
    assert rh.exit_code == 0, rh.output
    html = html_out.read_text(encoding="utf-8")
    assert "__EMBEDDED_DATA__" not in html
    assert "Pereste Lighthouse" in html
    assert "Model A (Direct)" in html
    assert "Model B (CoT)" in html
