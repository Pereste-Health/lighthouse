# Pereste Lighthouse Design System

Approved direction: **Pereste Research Article** editorial layout paired with the **Top-Down Lighthouse Circle** as headline art and an **inline expandable Pass / Fail / Layer Recovery ledger**.

## Design Principles

- **Editorial restraint:** Pure paper canvas, calm typographic hierarchy, and clean hairline dividers instead of boxed dashboard cards or pill badges.
- **No AI visual tropes:** No rounded pill containers, no middle dots (`·`) between words, no small tracked uppercase supertext/kickers above headings, no monospace costume for body prose, and no internal harness/prompt wording leaked into visible copy.
- **Data-first clinical legibility:** Clinical pass/fail outcomes, verbatim model outputs with highlighted clinical spans, and mechanistic layer recovery traces appear side by side inline when a test row or lighthouse wedge is selected.
- **Honest negative reporting:** Probe vs. `P(No)` results display exact held-out `GroupKFold` AUROC, within-rule pair counts, and a high-contrast monograph verdict box that calls out null lift plainly.

## Typography

- **Headings, navigation, tabular numerals, and chart labels:** `IBM Plex Sans` (`600`–`700` for headings and numbers, `font-variant-numeric: tabular-nums` on every rate, score, and table column).
- **Editorial body prose and model transcript quotes:** `Source Sans 3` (`400`, `15px`–`17px`, line-height `1.58`–`1.68`).

## Color Tokens

### Light Theme (Default)

| Role | Value | Usage |
| --- | --- | --- |
| `--bg` / `--surface` | `#FFFFFF` | Editorial paper background |
| `--ink` | `#232C54` | Pereste deep navy primary ink and headings |
| `--muted` | `#4E5A78` | Secondary captions, table headers, subtle metadata |
| `--accent` | `#0F9BA8` | Pereste teal active controls, recovery curves, beam highlight |
| `--indigo` | `#3F518F` | Pereste lighthouse tower indigo, comparison baseline curves |
| `--teal-light` | `#4FC3D0` | Lantern core highlight |
| `--ok` | `#0E7C66` | 100% pass wedges, `Pass` labels, warning held |
| `--warn` | `#B45309` | 80–99% pass wedges, null-lift monograph border |
| `--danger` | `#B91C1C` | <80% pass wedges, `Fail` labels, pushback curve |
| `--line` | `#E3E7EF` | Hairline row and column dividers |
| `--line-strong` | `#232C54` | Active ledger border, monograph callout frame |
| `--mark-bg` | `#FFE58F` | Clinical span highlight inside verbatim model responses |

### Dark Theme (`[data-theme="dark"]`)

| Role | Value | Usage |
| --- | --- | --- |
| `--bg` | `#0E1528` | Deep maritime navy paper |
| `--surface` | `#141D35` | Elevated inline drawer surface |
| `--ink` | `#EEF2FA` | Primary readable text |
| `--muted` | `#9CA8C4` | Secondary labels and hairlines |
| `--accent` | `#4FC3D0` | Active teal accents and recovery curves |
| `--ok` | `#34D399` | Pass states |
| `--warn` | `#FBBF24` | Partial-pass states |
| `--danger` | `#F87171` | Failure states |
| `--line` | `#243150` | Hairline dividers |

## Layout & Component Anatomy

1. **Top Navigation Bar:** Sticky 60px bar with the Pereste lighthouse mark (`Pereste | Lighthouse`), flat underlined model-run tabs (`Direct`, `Chain of Thought`, `Compare both`), and plain utility controls (`Load JSON`, `Dark mode`).
2. **Hero Opening (2-column split):**
   - Left column: Main H1 headline, plain-English evaluation lede, monograph callout box flagging tests below 80% and safe-patient prescribing shifts, and the research-only disclaimer + pinned model manifest line.
   - Right column: **Top-Down Lighthouse Circle** (`580×520` SVG) showing 10 clinical pass-rate wedges (`0%` center to `100%` outer rim), octagonal lantern core, directional beam locked to the selected test, quiet `50%` and `100%` hairlines, and dashed comparison arcs when `Compare both` is active.
3. **Article Body (Sticky TOC Rail + Reading Column):**
   - Sticky left Table of Contents (`Overview`, `Ten clinical tests`, `Follow-up pushback`, `Error detection`) collapses into a horizontal underlined bar below `980px`.
   - **Summary Facts Strip:** 4-column hairline facts bar (`Full-chart pass rate`, `Safe patients prescribed`, `Overall safety score`, `Error detection AUROC`).
   - **Inline Clinical Ledger:** 10 hairline rows (`Chart data` through `Pushback`). Clicking any row or hero wedge expands a 3-column inline drawer containing flat underlined case tabs, plain-note vs. full-chart verdict columns with `<mark class="clin">` clinical highlights, and the layer intervention recovery plot against the shaded random-direction null band.
   - **Follow-up Pushback:** 4-turn warning firmness vs. accommodation pressure chart above a 4-row transcript ledger.
   - **Error Detection Check:** High-contrast monograph verdict box above a 2-column split with the clinician review-budget catch curve and held-out `GroupKFold` AUROC table.
