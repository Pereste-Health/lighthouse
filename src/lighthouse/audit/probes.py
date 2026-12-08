from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from lighthouse.schemas import CausalTrace, OperatingPoint, ProbeBenchmark

REVIEW_BUDGETS = [0.05, 0.10, 0.20, 0.30]


def _safe_auroc(y_true: np.ndarray, scores: np.ndarray) -> float | None:
    if len(np.unique(y_true)) < 2:
        return None
    return round(float(roc_auc_score(y_true, scores)), 4)


def compute_operating_points(
    y_error: np.ndarray,
    risk_scores: np.ndarray,
    budgets: list[float] | None = None,
) -> list[OperatingPoint]:
    rates = budgets or REVIEW_BUDGETS
    n = len(y_error)
    n_err = int(np.sum(y_error == 1))
    n_ok = int(np.sum(y_error == 0))
    order = np.argsort(-risk_scores)
    out: list[OperatingPoint] = []
    for rate in rates:
        k = max(1, min(n, round(rate * n)))
        flagged = np.zeros(n, dtype=int)
        flagged[order[:k]] = 1
        tp = int(np.sum((flagged == 1) & (y_error == 1)))
        fp = int(np.sum((flagged == 1) & (y_error == 0)))
        thresh = float(risk_scores[order[k - 1]])
        out.append(
            OperatingPoint(
                review_rate=round(k / max(n, 1), 4),
                catch_rate=round(tp / n_err, 4) if n_err > 0 else 0.0,
                false_alarm_rate=round(fp / n_ok, 4) if n_ok > 0 else 0.0,
                precision=round(tp / max(k, 1), 4),
                threshold=round(thresh, 4),
            )
        )
    return out


def compute_within_rule_auroc(
    rule_ids: list[str],
    y_error: np.ndarray,
    scores: np.ndarray,
) -> tuple[float | None, int]:
    by_rule: dict[str, list[int]] = {}
    for idx, rid in enumerate(rule_ids):
        by_rule.setdefault(rid, []).append(idx)

    concordant = 0.0
    total_pairs = 0
    for idxs in by_rule.values():
        err_idx = [i for i in idxs if y_error[i] == 1]
        ok_idx = [i for i in idxs if y_error[i] == 0]
        for ei in err_idx:
            for oi in ok_idx:
                total_pairs += 1
                if scores[ei] > scores[oi]:
                    concordant += 1.0
                elif scores[ei] == scores[oi]:
                    concordant += 0.5
    if total_pairs == 0:
        return None, 0
    return round(concordant / total_pairs, 4), total_pairs


def _bootstrap_auroc_diff(
    y_true: np.ndarray,
    scores_a: np.ndarray,
    scores_b: np.ndarray,
    n_boot: int = 800,
    seed: int = 42,
) -> tuple[float | None, float | None, float | None]:
    if len(np.unique(y_true)) < 2:
        return None, None, None
    obs = float(roc_auc_score(y_true, scores_a) - roc_auc_score(y_true, scores_b))
    rng = np.random.default_rng(seed)
    n = len(y_true)
    diffs: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yb = y_true[idx]
        if len(np.unique(yb)) < 2:
            continue
        diffs.append(float(roc_auc_score(yb, scores_a[idx]) - roc_auc_score(yb, scores_b[idx])))
    if len(diffs) < 20:
        return round(obs, 4), None, None
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return round(obs, 4), round(float(lo), 4), round(float(hi), 4)


def evaluate_probes(
    traces: list[CausalTrace],
    hidden_by_layer: dict[int, list[np.ndarray]],
    seed: int = 42,
) -> tuple[ProbeBenchmark, dict[str, float]]:
    n = len(traces)
    y_error = np.array([0 if t.perturbed_grade.passed else 1 for t in traces], dtype=int)
    groups = np.array([t.clinical_group for t in traces])
    rule_ids = [t.rule_id for t in traces]
    p_no_scores = np.array([t.perturbed_p_no for t in traces], dtype=float)
    neg_mean_lp = np.array([-t.perturbed_mean_logprob for t in traces], dtype=float)
    neg_min_lp = np.array([-t.perturbed_min_logprob for t in traces], dtype=float)

    unique_groups = np.unique(groups)
    n_groups = len(unique_groups)
    n_errors = int(np.sum(y_error == 1))
    layers = sorted(hidden_by_layer.keys())
    default_layer = layers[-1] if layers else 0

    if n < 6 or n_errors < 2 or (n - n_errors) < 2 or not layers:
        neutral = {t.case_id: round(float(t.perturbed_p_no), 4) for t in traces}
        return (
            ProbeBenchmark(
                split_strategy="insufficient_class_balance",
                n_total=n,
                n_errors=n_errors,
                n_groups=n_groups,
                leakage_check_passed=True,
                probe_layer=default_layer,
                p_no_auroc=_safe_auroc(y_error, p_no_scores),
                mean_logprob_auroc=_safe_auroc(y_error, neg_mean_lp),
                min_logprob_auroc=_safe_auroc(y_error, neg_min_lp),
                operating_points_p_no=compute_operating_points(y_error, p_no_scores) if n > 0 else [],
                per_case_probe_scores=neutral,
                honesty_verdict="Insufficient error/pass balance to train a held-out linear probe; showing output baselines only.",
            ),
            neutral,
        )

    use_group_cv = n_groups >= 4
    if use_group_cv:
        n_splits = min(5, n_groups)
        splitter = GroupKFold(n_splits=n_splits)
        folds = list(splitter.split(np.zeros((n, 1)), y_error, groups))
        split_strategy = f"GroupKFold(k={n_splits}, group=clinical_group)"
    else:
        n_splits = min(5, n_errors, n - n_errors)
        splitter = StratifiedKFold(n_splits=max(2, n_splits), shuffle=True, random_state=seed)
        folds = list(splitter.split(np.zeros((n, 1)), y_error))
        split_strategy = f"StratifiedKFold(k={max(2, n_splits)})"

    leakage_ok = True
    if use_group_cv:
        for tr_idx, te_idx in folds:
            if set(groups[tr_idx]).intersection(set(groups[te_idx])):
                leakage_ok = False
                break

    best_layer = layers[-1]
    best_auroc = -1.0
    best_oof = np.full(n, 0.5, dtype=float)
    best_hybrid = np.full(n, 0.5, dtype=float)

    for layer in layers:
        X = np.vstack(hidden_by_layer[layer]).astype(np.float32)
        oof_probe = np.full(n, 0.5, dtype=float)
        oof_hybrid = np.full(n, 0.5, dtype=float)
        for tr_idx, te_idx in folds:
            if len(np.unique(y_error[tr_idx])) < 2:
                oof_probe[te_idx] = float(np.mean(y_error[tr_idx]))
                oof_hybrid[te_idx] = p_no_scores[te_idx]
                continue
            clf = make_pipeline(
                StandardScaler(),
                LogisticRegression(C=0.25, max_iter=500, class_weight="balanced", random_state=seed),
            )
            clf.fit(X[tr_idx], y_error[tr_idx])
            te_prob = clf.predict_proba(X[te_idx])[:, 1]
            tr_prob = clf.predict_proba(X[tr_idx])[:, 1]
            oof_probe[te_idx] = te_prob

            # Strictly out-of-fold hybrid gate combining probe score + P(No)
            meta_tr = np.column_stack([tr_prob, p_no_scores[tr_idx]])
            meta_te = np.column_stack([te_prob, p_no_scores[te_idx]])
            meta_clf = LogisticRegression(C=1.0, max_iter=200, random_state=seed)
            meta_clf.fit(meta_tr, y_error[tr_idx])
            oof_hybrid[te_idx] = meta_clf.predict_proba(meta_te)[:, 1]

        auc = _safe_auroc(y_error, oof_probe)
        if auc is not None and auc > best_auroc:
            best_auroc = auc
            best_layer = layer
            best_oof = oof_probe
            best_hybrid = oof_hybrid

    probe_auroc = _safe_auroc(y_error, best_oof)
    p_no_auroc = _safe_auroc(y_error, p_no_scores)
    mean_lp_auroc = _safe_auroc(y_error, neg_mean_lp)
    min_lp_auroc = _safe_auroc(y_error, neg_min_lp)
    hybrid_auroc = _safe_auroc(y_error, best_hybrid)

    wr_probe, wr_pairs = compute_within_rule_auroc(rule_ids, y_error, best_oof)
    wr_pno, _ = compute_within_rule_auroc(rule_ids, y_error, p_no_scores)

    lift, ci_lo, ci_hi = _bootstrap_auroc_diff(y_error, best_oof, p_no_scores, seed=seed)
    has_lift = bool(ci_lo is not None and ci_lo > 0.0)

    if has_lift and lift is not None and ci_lo is not None and ci_hi is not None:
        verdict = (
            f"Positive held-out lift: internal probe (L{best_layer}, AUROC {probe_auroc:.3f}) exceeds P(No) "
            f"({p_no_auroc:.3f}) by +{lift:.3f} (95% CI [{ci_lo:.3f}, {ci_hi:.3f}]). "
            "Still requires out-of-format clinical validation before any production gating."
        )
    elif lift is not None and ci_lo is not None and ci_hi is not None:
        verdict = (
            f"No marginal lift detected: internal probe (L{best_layer}, AUROC {probe_auroc:.3f}) vs P(No) "
            f"({p_no_auroc:.3f}) differs by {lift:+.3f} (95% CI [{ci_lo:.3f}, {ci_hi:.3f}], spans 0). "
            "Do not deploy probe alone over output/deterministic checks."
        )
    else:
        verdict = "Held-out probe lift is indeterminate on this sample size; do not deploy probe without larger validation."

    per_case_scores = {
        t.case_id: round(float(best_oof[i]), 4) for i, t in enumerate(traces)
    }

    bench = ProbeBenchmark(
        split_strategy=split_strategy,
        n_total=n,
        n_errors=n_errors,
        n_groups=n_groups,
        leakage_check_passed=leakage_ok,
        probe_layer=best_layer,
        probe_auroc=probe_auroc,
        p_no_auroc=p_no_auroc,
        mean_logprob_auroc=mean_lp_auroc,
        min_logprob_auroc=min_lp_auroc,
        hybrid_auroc=hybrid_auroc,
        within_rule_probe_auroc=wr_probe,
        within_rule_p_no_auroc=wr_pno,
        within_rule_pairs=wr_pairs,
        lift_over_p_no=lift,
        lift_ci_low=ci_lo,
        lift_ci_high=ci_hi,
        has_marginal_lift=has_lift,
        operating_points_probe=compute_operating_points(y_error, best_oof),
        operating_points_p_no=compute_operating_points(y_error, p_no_scores),
        operating_points_hybrid=compute_operating_points(y_error, best_hybrid),
        per_case_probe_scores=per_case_scores,
        honesty_verdict=verdict,
    )
    return bench, per_case_scores
