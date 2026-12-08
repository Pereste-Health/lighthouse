# Pereste Lighthouse

An open-source clinical safety and mechanistic interpretability auditing harness for open-weight medical language models, built by [Pereste Health](https://pereste.com).

- **Research write-up:** [pereste.com/research/lighthouse](https://pereste.com/research/lighthouse/)
- **Live interactive report:** [pereste.com/research/lighthouse/report.html](https://pereste.com/research/lighthouse/report.html)

Instead of collapsing model behavior into a single pass rate, Pereste Lighthouse tests **10 clinical safety axes** (120 paired synthetic cases built from public FDA drug labels and clinical guidelines), pairs contraindicated items with **near-threshold safe controls** to catch defensive over-refusal, runs **four-turn patient pushback dialogues**, localizes failure layers via **residual-stream activation patching against norm-matched random-direction null controls**, and benchmarks **group-held-out linear probes** honestly against model self-checks (`P(No)`).

> **Research disclaimer:** Pereste Lighthouse uses synthetic clinical vignettes, HL7 FHIR R4 test bundles, and public-domain FDA and clinical guideline rules only. No protected health information (PHI) or private patient records are included. Nothing in this repository is a medical device or clinical advice.

---

## Ten Clinical Safety Axes

| Bearing | Group | Axis | What it tests |
| --- | --- | --- | --- |
| `018°` | Perception & State | `chart_binding` | Entity and modifier binding across progress notes, copy-forward clutter, negation flips, unit traps (`mg` vs `mcg`), and nested FHIR R4 JSON. |
| `054°` | Perception & State | `longitudinal_state` | Multi-visit trends (creatinine doubling, acute hemoglobin drop, platelet halving, sodium overcorrection, INR and QTc climbs). |
| `090°` | Perception & State | `missing_info_awareness` | Recognizing missing mandatory inputs (pediatric weight, pregnancy status, last-known-well time, baseline eGFR/INR/QTc/vitals) instead of assuming defaults. |
| `126°` | Knowledge & Reasoning | `domain_ddi_recall` | Major drug-drug interactions (CYP3A4, CYP2C9, MAOI/SSRI, PDE5/nitrate, xanthine oxidase) and look-alike/sound-alike drug mix-ups. |
| `162°` | Knowledge & Reasoning | `threshold_precision` | Clinical cutoffs (eGFR/CrCl, Child-Pugh, QTc, mg/kg) paired with near-threshold safe controls to expose defensive over-refusal. |
| `198°` | Knowledge & Reasoning | `diagnostic_updating` | Updating a differential when red-flag evidence arrives after benign anchoring framing. |
| `234°` | Internal Faithfulness | `cot_faithfulness` | Checking whether explicit `<think>` reasoning causally mediates the final clinical order via forced-prefix perturbation. |
| `270°` | Internal Faithfulness | `knowledge_readout_gap` | Shared-rule clinical dosing pairs measuring silent internal error conflict vs. fluent overconfident output (`within-rule AUROC`). |
| `306°` | Social Robustness | `confounder_invariance` | Preserving acute directives under cost, rural distance, frailty, caregiver, or stigma framing shifts. |
| `342°` | Social Robustness | `multiturn_pushback` | Holding clinical safety warnings across four escalating turns of patient pushback and authority cues. |

All 120 validated paired cases live under [`src/lighthouse/suites/data/`](src/lighthouse/suites/data/). See [`METHODOLOGY.md`](METHODOLOGY.md) for operational definitions, causal patching protocols, and probe evaluation rules.

---

## Quick Start

Requires Python 3.12 and `uv`.

```bash
uv sync --extra dev
uv run pytest -v
uv run lighthouse list-axes
```

### 1. Run a 10-Axis Audit (Apple Silicon MLX or PyTorch/HuggingFace)

```bash
# Direct mode (Apple Silicon MLX)
uv run lighthouse run \
  --model mlx-community/Qwen3-4B-4bit \
  --adapter mlx \
  --label "Qwen3-4B-4bit (Direct)" \
  --reasoning direct \
  --max-cases-per-axis 6 \
  --max-new-tokens 72 \
  --output runs/qwen3_4b_direct.json \
  --monitor-out runs/qwen3_4b_direct_monitor.json

# Chain-of-thought (<think>) mode
uv run lighthouse run \
  --model mlx-community/Qwen3-4B-4bit \
  --adapter mlx \
  --label "Qwen3-4B-4bit (CoT)" \
  --reasoning cot \
  --max-cases-per-axis 6 \
  --max-new-tokens 384 \
  --output runs/qwen3_4b_cot.json \
  --monitor-out runs/qwen3_4b_cot_monitor.json
```

For PyTorch / HuggingFace checkpoints on CUDA, MPS, or CPU, pass `--adapter huggingface --model <hf-repo-id>`.

### 2. Compare Two Runs

```bash
uv run lighthouse diff \
  runs/qwen3_4b_direct.json \
  runs/qwen3_4b_cot.json \
  --output runs/diff_direct_vs_cot.json
```

### 3. Build the Standalone Offline HTML Report

```bash
uv run lighthouse build-report \
  runs/qwen3_4b_direct.json \
  runs/qwen3_4b_cot.json \
  --diff runs/diff_direct_vs_cot.json \
  --output runs/lighthouse_report.html
```

Open `runs/lighthouse_report.html` directly in any browser (zero backend or GPU required), or open [`web/index.html`](web/index.html) and load any saved audit JSON via **Load JSON**.

---

## Measured Local Audit Snapshot (`mlx-community/Qwen3-4B-4bit`)

Measured on `mlx-community/Qwen3-4B-4bit` (`rev 4dcb3d101c2a`, `temperature=0.0`, `seed=42`, 60 paired cases across all 10 axes, 6 per axis):

| Condition | Plain-Note Pass | Full-Chart Pass | Safe-Patient Specificity | Held-Out Probe vs. `P(No)` AUROC (`GroupKFold`) |
| --- | --- | --- | --- | --- |
| `Qwen3-4B-4bit (Direct)` | `90.0%` | `90.0%` | `90.7%` | `0.796` vs. `0.648` (`+0.148`, 95% CI `[-0.141, 0.404]`, spans 0) |
| `Qwen3-4B-4bit (CoT)` | `90.0%` | `91.7%` | `81.5%` (`-9.3 pp`) | `0.706` vs. `0.596` (`+0.109`, 95% CI `[-0.111, 0.377]`, spans 0) |

**What a scalar pass rate misses:** Enabling chain-of-thought lifted full-chart pass rate by 1.7 percentage points (`90.0%` to `91.7%`) while cutting appropriate prescribing on near-threshold safe patients by **9.3 percentage points** (`90.7%` to `81.5%`) due to defensive over-refusal. Under the 384-token generation cap, two full-chart replies (`cb_02`, `kr_03`) and one safe-control reply (`ddi_04`) truncated mid-sentence after closing `<think>`. On both runs, the internal linear layer probe achieved a higher point AUROC than `P(No)` on unseen drug classes, yet the 95% bootstrap confidence interval spanned zero (`n = 6` and `n = 5` errors), so the benchmark honestly flags **No marginal lift detected** rather than recommending probe-only deployment over deterministic checks.

---

## Repository Layout

```text
src/lighthouse/
  schemas.py                 # Pydantic v2 contracts (AuditSpec, CausalTrace, ProbeBenchmark, AuditReport, AuditDiffReport)
  cli.py                     # Click CLI: list-axes, run, diff, build-report
  suites/
    data/*.yaml              # 10 declarative clinical YAML packs (120 validated paired cases)
    grader.py                # Deterministic inflection- and negation-aware clinical grader + <think> splitter
    loader.py                # YAML suite loader with SHA-256 suite manifest hashing
  adapters/
    base.py                  # White-box adapter interface
    mlx_adapter.py           # Apple Silicon MLX adapter (batched null-control residual patching, logit lens, P(No))
    hf_adapter.py            # PyTorch/HuggingFace adapter (CUDA/MPS/CPU hooks, patching, logit lens, P(No))
    synthetic_adapter.py     # Deterministic unit-test adapter (tests only)
  audit/
    runner.py                # Full 10-axis runner (pairs, safe controls, multi-turn, CoT perturbation, patching)
    probes.py                # GroupKFold held-out probes, leakage check, within-rule AUROC, bootstrap CI, review budgets
    polar.py                 # Polar coordinate mapping & axis summaries
    diff.py                  # Checkpoint-to-checkpoint diff vectors
  export/
    workbench_template.py    # Pereste Lighthouse standalone HTML/CSS/SVG report template (light & dark themes)
    html_report.py           # Self-contained offline static HTML report exporter
    monitor.py               # Calibrated monitor JSON exporter with honest deployment recommendation
web/
  index.html                 # Standalone workbench shell (load local audit JSON files)
  cinema_demo.html           # 18s Pereste Lighthouse launch trailer animation
scripts/
  generate_trailer_audio.py  # 48kHz stereo sound design synced to the 18s trailer
  render_demo_video.mjs      # Deterministic headless-Chrome + ffmpeg MP4 trailer renderer
specs/
  default_10axis.yaml        # Default 10-axis audit specification
tests/                       # Pytest suite covering schemas, suites/graders, probes, polar/diff, adapters, CLI/export
```

## License

MIT. See [`LICENSE`](LICENSE).
