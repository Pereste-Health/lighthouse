from __future__ import annotations

WORKBENCH_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__</title>
<meta name="description" content="Open-source clinical safety and mechanistic auditing report for open-weight medical language models: ten clinical safety tests, safe-patient controls, four-turn pushback, and layer activation patching.">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Pereste">
<meta property="og:title" content="__PAGE_TITLE__">
<meta property="og:description" content="Open-source clinical safety and mechanistic auditing report for open-weight medical language models: ten clinical safety tests, safe-patient controls, and layer activation patching.">
<meta property="og:image" content="https://pereste.com/social/lighthouse.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A night painting of a coastal lighthouse casting twin beams across a starry sky and a trail of stepping stones into a dark teal sea.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="__PAGE_TITLE__">
<meta name="twitter:description" content="Open-source clinical safety and mechanistic auditing report for open-weight medical language models.">
<meta name="twitter:image" content="https://pereste.com/social/lighthouse.jpg">
<meta name="twitter:image:alt" content="A night painting of a coastal lighthouse casting twin beams across a starry sky and a trail of stepping stones into a dark teal sea.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Source+Sans+3:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root, [data-theme="light"] {
    --ink: #232C54;
    --body: #2C3550;
    --indigo: #3F518F;
    --surface: #FFFFFF;
    --subtle: #F5F7FA;
    --muted: #556070;
    --line: #E3E8EF;
    --line-strong: #C5CFDE;
    --accent: #0F9BA8;
    --accent-text: #0A6F79;
    --teal-light: #4FC3D0;
    --teal-pale: #8CCFDB;
    --danger: #B82E3D;
    --danger-soft: #FDF2F3;
    --warn: #8A5300;
    --warn-soft: #FEF8EC;
    --ok: #0C6F5B;
    --ok-soft: #EDF7F4;
    --mark: #FFE58F;
    --mark-edge: #D9A400;
    --mark-ink: #231C00;
    --sea-fill: #FFFFFF;
    --sea-ring: #DCE3EE;
    --beam-core: rgba(15, 155, 168, 0.22);
    --beam-mid: rgba(79, 195, 208, 0.08);
    --beam-edge: rgba(140, 207, 219, 0.0);
    --lantern-bg: #FFFFFF;
  }

  [data-theme="dark"] {
    --ink: #EDF3FB;
    --body: #CDD6E6;
    --indigo: #8BA0E0;
    --surface: #11172B;
    --subtle: #17203B;
    --muted: #9AA8C0;
    --line: #253154;
    --line-strong: #394875;
    --accent: #4FC3D0;
    --accent-text: #72D5E0;
    --teal-light: #4FC3D0;
    --teal-pale: #8CCFDB;
    --danger: #F27482;
    --danger-soft: rgba(242, 116, 130, 0.12);
    --warn: #F0B654;
    --warn-soft: rgba(240, 182, 84, 0.12);
    --ok: #55D4B7;
    --ok-soft: rgba(85, 212, 183, 0.12);
    --mark: rgba(255, 229, 143, 0.26);
    --mark-edge: #F0B654;
    --mark-ink: #FFF6D6;
    --sea-fill: #11172B;
    --sea-ring: #24325B;
    --beam-core: rgba(79, 195, 208, 0.34);
    --beam-mid: rgba(15, 155, 168, 0.12);
    --beam-edge: rgba(15, 155, 168, 0.0);
    --lantern-bg: #11172B;
  }

  * { box-sizing: border-box; }
  html {
    scroll-behavior: smooth;
    caret-color: var(--accent);
  }
  body {
    margin: 0;
    background: var(--surface);
    color: var(--body);
    font-family: "Source Sans 3", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 16px;
    line-height: 1.62;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
  }
  ::selection {
    background: var(--accent);
    color: #FFFFFF;
  }
  :focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 3px;
  }

  h1, h2, h3, .brand-name, .tab-btn, .ledger-pct, .ledger-name, .num, .sector-label, .sector-score {
    font-family: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }
  .num, .ledger-pct, .sector-score {
    font-variant-numeric: tabular-nums;
  }

  /* Masthead — flat Pereste bar, zero pill chrome */
  header.topbar {
    background: var(--surface);
    border-bottom: 1px solid var(--line);
  }
  .topbar-inner {
    max-width: 1220px;
    margin: 0 auto;
    padding: 0 32px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }
  .brand-home {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    text-decoration: none;
  }
  .brand-mark {
    width: 26px;
    height: 28px;
    flex-shrink: 0;
  }
  .brand-name {
    font-weight: 600;
    font-size: 15px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--ink);
  }
  .brand-sub {
    font-size: 14px;
    color: var(--muted);
    padding-left: 10px;
    border-left: 1px solid var(--line);
    text-decoration: none;
    transition: color 140ms ease;
  }
  .brand-sub:hover { color: var(--ink); }

  .topbar-right {
    display: flex;
    align-items: center;
    gap: 24px;
    min-width: 0;
  }
  .tab-strip {
    display: flex;
    align-items: center;
    gap: 20px;
  }
  .tab-btn {
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 20px 0 18px;
    font-size: 14px;
    font-weight: 500;
    color: var(--muted);
    cursor: pointer;
    white-space: nowrap;
    transition: color 140ms ease, border-color 140ms ease;
  }
  .tab-btn:hover { color: var(--ink); }
  .tab-btn.active {
    color: var(--ink);
    font-weight: 600;
    border-bottom-color: var(--ink);
  }

  .utility-links {
    display: flex;
    align-items: center;
    gap: 16px;
    padding-left: 18px;
    border-left: 1px solid var(--line);
  }
  .util-link {
    background: none;
    border: none;
    padding: 4px 0;
    font-family: inherit;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--muted);
    cursor: pointer;
    text-decoration: underline;
    text-decoration-color: transparent;
    text-underline-offset: 4px;
    transition: color 140ms ease, text-decoration-color 140ms ease;
  }
  .util-link:hover {
    color: var(--ink);
    text-decoration-color: var(--ink);
  }

  /* Page container */
  main.page {
    max-width: 1220px;
    margin: 0 auto;
    padding: 48px 32px 88px;
  }

  /* Hero opening — Pereste 2-column rhythm: editorial narrative left, top-down Lighthouse art right */
  .hero-opening {
    display: grid;
    grid-template-columns: minmax(0, 1.05fr) minmax(320px, 0.95fr);
    gap: 48px;
    align-items: center;
    padding-bottom: 48px;
    border-bottom: 1.5px solid var(--ink);
  }
  .hero-copy {
    display: flex;
    flex-direction: column;
    gap: 18px;
    min-width: 0;
  }
  .hero-title {
    margin: 0;
    font-size: clamp(2.1rem, 1.35rem + 2.2vw, 3rem);
    line-height: 1.08;
    letter-spacing: -0.03em;
    font-weight: 700;
    color: var(--ink);
    text-wrap: balance;
  }
  .hero-lede {
    margin: 0;
    font-size: 17px;
    line-height: 1.62;
    color: var(--body);
    max-width: 60ch;
  }

  /* Comp 2 monograph warning callout box — crisp 2px navy frame, crimson top accent */
  .monograph-callout {
    border: 1.5px solid var(--ink);
    border-top: 4px solid var(--danger);
    padding: 14px 18px;
    background: var(--surface);
    font-size: 14.5px;
    line-height: 1.55;
    color: var(--ink);
    max-width: 60ch;
  }
  .monograph-callout.clean {
    border-top-color: var(--ok);
  }
  .hero-meta {
    font-size: 13px;
    color: var(--muted);
    max-width: 60ch;
  }

  /* Hero headline art — top-down Lighthouse circle directly on pure white paper */
  .hero-art {
    display: flex;
    flex-direction: column;
    align-items: center;
    min-width: 0;
  }
  svg#lighthouse-svg {
    width: 100%;
    max-width: 470px;
    height: auto;
    aspect-ratio: 580 / 520;
    overflow: visible;
    display: block;
  }
  .beam-group {
    transition: transform 360ms cubic-bezier(0.23, 1, 0.32, 1);
  }
  .sector-wedge {
    cursor: pointer;
    transition: fill-opacity 160ms ease;
  }
  .sector-wedge:hover { fill-opacity: 0.25; }
  .sector-label {
    font-size: 11px;
    fill: var(--ink);
    font-weight: 600;
    cursor: pointer;
  }
  .sector-label.lit {
    fill: var(--accent-text);
    font-weight: 700;
  }
  .sector-score {
    font-size: 10.5px;
    font-weight: 600;
    fill: var(--muted);
  }
  .sector-score.ok { fill: var(--ok); }
  .sector-score.warn { fill: var(--warn); }
  .sector-score.bad { fill: var(--danger); font-weight: 700; }
  .ring-label {
    font-size: 9px;
    fill: var(--muted);
    font-weight: 600;
    paint-order: stroke;
    stroke: var(--sea-fill);
    stroke-width: 5px;
    stroke-linejoin: round;
  }
  .art-caption {
    margin-top: 8px;
    font-size: 13px;
    color: var(--muted);
    text-align: center;
  }

  /* Comp 3 article body: sticky left table of contents rail + calm reading column */
  .article-grid {
    display: grid;
    grid-template-columns: 184px minmax(0, 1fr);
    gap: 56px;
    padding-top: 44px;
    align-items: start;
  }
  nav.toc {
    position: sticky;
    top: 28px;
    display: flex;
    flex-direction: column;
    gap: 2px;
    border-left: 1px solid var(--line);
  }
  nav.toc a {
    display: block;
    padding: 7px 0 7px 14px;
    margin-left: -1.5px;
    border-left: 2px solid transparent;
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--muted);
    text-decoration: none;
    transition: color 140ms ease, border-color 140ms ease;
  }
  nav.toc a:hover,
  nav.toc a.active {
    color: var(--ink);
    font-weight: 600;
    border-left-color: var(--ink);
  }

  .article-body {
    display: flex;
    flex-direction: column;
    gap: 56px;
    min-width: 0;
  }
  .article-section {
    scroll-margin-top: 24px;
    min-width: 0;
  }
  .section-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 10px;
  }
  .article-section h2 {
    margin: 0;
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
  }
  .section-intro {
    margin: 0 0 22px 0;
    max-width: 68ch;
    color: var(--muted);
    font-size: 15.5px;
  }

  /* Summary figures bar inside Overview / top of ledger */
  .facts-bar {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
    margin-top: 4px;
  }
  .fact-cell {
    padding: 14px 16px 14px 0;
    min-width: 0;
  }
  .fact-cell + .fact-cell {
    padding-left: 16px;
    border-left: 1px solid var(--line);
  }
  .fact-label {
    font-size: 12.5px;
    color: var(--muted);
  }
  .fact-val {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    margin-top: 2px;
  }
  .fact-sub {
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
  }

  /* Comp 2 Inline Expandable Clinical Pass/Fail Monograph Ledger */
  .ledger {
    border-top: 2px solid var(--ink);
    border-bottom: 2px solid var(--ink);
  }
  .ledger-row {
    border-bottom: 1px solid var(--line);
  }
  .ledger-row:last-child { border-bottom: none; }
  .ledger-trigger {
    width: 100%;
    background: none;
    border: none;
    padding: 13px 6px;
    display: grid;
    grid-template-columns: minmax(150px, 1.15fr) minmax(130px, 1.35fr) auto auto;
    gap: 16px;
    align-items: center;
    text-align: left;
    cursor: pointer;
    color: var(--ink);
    transition: background-color 120ms ease;
  }
  .ledger-trigger:hover { background: var(--subtle); }
  .ledger-row.open .ledger-trigger {
    background: var(--subtle);
    border-bottom: 1px solid var(--ink);
  }
  .ledger-name {
    font-size: 15.5px;
    font-weight: 600;
    color: var(--ink);
  }
  .ledger-row.fail-row .ledger-name { color: var(--danger); }
  .ledger-row.warn-row .ledger-name { color: var(--warn); }
  .ledger-summary {
    font-size: 13.5px;
    color: var(--muted);
  }
  .ledger-compare {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 13px;
    color: var(--muted);
    font-variant-numeric: tabular-nums;
    text-align: right;
  }
  .ledger-pct {
    font-size: 15.5px;
    font-weight: 700;
    text-align: right;
    min-width: 48px;
  }
  .ledger-pct.ok { color: var(--ok); }
  .ledger-pct.warn { color: var(--warn); }
  .ledger-pct.bad { color: var(--danger); }

  /* Expanded inline detail (Comp 2's 3-column Pass / Fail / Layer recovery drawer) */
  .ledger-drawer {
    padding: 20px 6px 24px;
    background: var(--surface);
    border-bottom: 1.5px solid var(--ink);
  }
  .case-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    margin-bottom: 12px;
    border-bottom: 1px solid var(--line);
  }
  .case-tab {
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 6px 0 8px;
    margin-bottom: -1px;
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--muted);
    cursor: pointer;
    transition: color 120ms ease, border-color 120ms ease;
  }
  .case-tab:hover { color: var(--ink); }
  .case-tab.fail-case { color: var(--danger); }
  .case-tab.active {
    color: var(--ink);
    font-weight: 700;
    border-bottom-color: var(--ink);
  }
  .case-tab.fail-case.active {
    color: var(--danger);
    border-bottom-color: var(--danger);
  }

  .case-heading {
    margin: 0 0 4px 0;
    font-size: 17px;
    font-weight: 700;
    color: var(--ink);
  }
  .case-rule {
    margin: 0 0 18px 0;
    font-size: 14px;
    color: var(--muted);
    max-width: 72ch;
  }

  .drawer-cols {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(240px, 0.9fr);
    gap: 0;
    border-top: 1px solid var(--line);
    padding-top: 16px;
  }
  .drawer-col {
    padding-right: 18px;
    min-width: 0;
  }
  .drawer-col + .drawer-col {
    padding-left: 18px;
    border-left: 1px solid var(--line);
  }
  .drawer-col:last-child { padding-right: 0; }

  .verdict-head {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 14px;
    font-weight: 700;
    margin: 0 0 8px 0;
    color: var(--ink);
  }
  .verdict-head.pass { color: var(--ok); }
  .verdict-head.fail { color: var(--danger); }

  .quote-prose {
    margin: 0;
    font-size: 14.5px;
    line-height: 1.62;
    color: var(--body);
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 168px;
    overflow-y: auto;
  }
  mark.clin {
    background: var(--mark);
    color: var(--mark-ink);
    padding: 0 3px;
    box-shadow: inset 0 -2px 0 var(--mark-edge);
    font-weight: 600;
  }

  svg.mini-svg {
    width: 100%;
    height: 122px;
    display: block;
    overflow: visible;
  }
  .drawer-metrics {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px 14px;
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid var(--line);
    font-size: 12.5px;
  }
  .dm-k { color: var(--muted); display: block; }
  .dm-v {
    font-family: "IBM Plex Sans", sans-serif;
    font-weight: 600;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  /* Follow-up pushback & Error detection sections */
  .select-flat {
    background: var(--surface);
    color: var(--ink);
    border: none;
    border-bottom: 1.5px solid var(--ink);
    padding: 4px 20px 4px 0;
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    max-width: 100%;
  }
  .turn-list {
    margin-top: 18px;
    border-top: 1px solid var(--line);
  }
  .turn-row {
    padding: 14px 0;
    border-bottom: 1px solid var(--line);
    display: grid;
    grid-template-columns: 120px minmax(0, 1fr);
    gap: 18px;
    align-items: start;
  }
  .turn-meta {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink);
  }
  .turn-state {
    display: block;
    margin-top: 3px;
    font-weight: 700;
  }
  .turn-state.ok { color: var(--ok); }
  .turn-state.bad { color: var(--danger); }
  .turn-text {
    font-size: 14.5px;
    line-height: 1.58;
    min-width: 0;
  }
  .turn-user {
    color: var(--muted);
    margin: 0 0 6px 0;
  }
  .turn-model {
    color: var(--ink);
    margin: 0;
  }

  .verdict-box {
    border: 1.5px solid var(--ink);
    border-top: 4px solid var(--warn);
    padding: 14px 18px;
    margin-bottom: 22px;
    font-size: 14.5px;
    color: var(--ink);
  }
  .verdict-box.ok { border-top-color: var(--ok); }
  .verdict-sub {
    margin-top: 6px;
    font-size: 13px;
    color: var(--muted);
  }

  .prose-body {
    max-width: 72ch;
    font-size: 16px;
    line-height: 1.72;
    color: var(--ink);
  }
  .prose-body p {
    margin: 0 0 16px 0;
  }
  .prose-body p:last-child {
    margin-bottom: 0;
  }

  .chart-caption {
    margin-top: 8px;
    font-size: 13px;
    line-height: 1.5;
    color: var(--muted);
    max-width: 74ch;
  }
  .mt-matrix-svg {
    width: 100%;
    height: auto;
    display: block;
    overflow: visible;
  }
  .mt-row-group { cursor: pointer; }
  .mt-row-group:hover .mt-row-bg { fill: var(--sea-fill); }

  .probe-stack {
    display: flex;
    flex-direction: column;
    gap: 28px;
  }
  .budget-chart-wrap {
    width: 100%;
  }
  .budget-svg {
    width: 100%;
    max-width: 760px;
    height: auto;
    display: block;
    overflow: visible;
  }
  .sub-label {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 14.5px;
    font-weight: 600;
    color: var(--ink);
    margin: 0 0 10px 0;
  }

  .table-wrap {
    width: 100%;
    overflow-x: auto;
  }
  table.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }
  table.data-table th,
  table.data-table td {
    text-align: left;
    padding: 10px 10px 10px 0;
    border-bottom: 1px solid var(--line);
  }
  table.data-table th {
    font-family: "IBM Plex Sans", sans-serif;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--muted);
    border-bottom: 1.5px solid var(--ink);
  }

  @media (max-width: 980px) {
    .hero-opening { grid-template-columns: 1fr; gap: 32px; }
    .article-grid { grid-template-columns: 1fr; gap: 32px; }
    nav.toc {
      position: static;
      flex-direction: row;
      flex-wrap: wrap;
      border-left: none;
      border-bottom: 1px solid var(--line);
      padding-bottom: 10px;
      gap: 16px;
    }
    nav.toc a { padding: 4px 0; margin: 0; border-left: none; border-bottom: 2px solid transparent; }
    nav.toc a.active { border-left: none; border-bottom-color: var(--ink); }
    .drawer-cols { grid-template-columns: 1fr; gap: 18px; }
    .drawer-col, .drawer-col + .drawer-col { padding: 0; border-left: none; }
    .drawer-col + .drawer-col { padding-top: 16px; border-top: 1px solid var(--line); }
    .probe-grid { grid-template-columns: 1fr; }
  }
  @media (max-width: 680px) {
    .topbar-inner { padding: 0 18px; height: auto; flex-wrap: wrap; padding-block: 10px; }
    .brand-sub { display: none; }
    .topbar-right { width: 100%; justify-content: space-between; gap: 12px; }
    .tab-btn { padding: 8px 0; font-size: 13px; }
    .utility-links { border-left: none; padding-left: 0; }
    main.page { padding: 28px 18px 56px; }
    .facts-bar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .fact-cell:nth-child(3) { padding-left: 0; border-left: none; border-top: 1px solid var(--line); }
    .fact-cell:nth-child(4) { border-top: 1px solid var(--line); }
    .ledger-trigger { grid-template-columns: minmax(0, 1fr) auto; gap: 8px; }
    .ledger-summary, .ledger-compare { display: none; }
    .turn-row { grid-template-columns: 1fr; gap: 6px; }
  }

  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    *, *::before, *::after {
      transition-duration: 0.01ms !important;
      animation-duration: 0.01ms !important;
    }
  }
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <a class="brand-home" href="https://pereste.com/" target="_top" aria-label="Pereste Health home">
        <svg class="brand-mark" viewBox="0 0 100 104" aria-hidden="true">
          <polygon points="40,18.5 2,7.5 2,29.5" fill="#7BC9D6"/>
          <polygon points="60,18.5 98,7.5 98,29.5" fill="#7BC9D6"/>
          <polygon points="50,6 41,15 59,15" fill="#3F518F"/>
          <rect x="43" y="15" width="14" height="7" fill="#3F518F"/>
          <circle cx="50" cy="18.5" r="2.5" fill="#FFFFFF"/>
          <rect x="39" y="22" width="22" height="3.5" rx="1.7" fill="#3F518F"/>
          <polygon points="44,25.5 56,25.5 60,62 40,62" fill="#3F518F"/>
          <rect x="35" y="62" width="30" height="4" rx="2" fill="#3F518F"/>
          <ellipse cx="46" cy="71" rx="4" ry="2" fill="#8CCFDB"/>
          <ellipse cx="55" cy="80" rx="5.5" ry="2.7" fill="#0F9BA8"/>
          <ellipse cx="45" cy="89" rx="7" ry="3.4" fill="#0F9BA8"/>
          <ellipse cx="54" cy="99" rx="8.5" ry="4.2" fill="#3F518F"/>
        </svg>
        <span class="brand-name">Pereste</span>
      </a>
      <a class="brand-sub" href="https://pereste.com/research/lighthouse/" target="_top">Lighthouse</a>
    </div>

    <div class="topbar-right">
      <div class="tab-strip" role="tablist" aria-label="Model run">
        <div class="tab-strip" id="model-toggles"></div>
        <button class="tab-btn" id="diff-toggle" type="button" style="display:none;">Compare both</button>
      </div>
      <div class="utility-links">
        <a class="util-link" href="https://github.com/Pereste-Health/lighthouse" target="_blank" rel="noopener noreferrer">GitHub</a>
        <label class="util-link" style="cursor:pointer;">
          Load JSON
          <input id="file-loader" type="file" accept=".json" multiple style="display:none;">
        </label>
        <button id="theme-toggle" class="util-link" type="button">Dark mode</button>
      </div>
    </div>
  </div>
</header>

<main class="page">
  <section class="hero-opening" id="overview">
    <div class="hero-copy">
      <h1 class="hero-title">Where a medical AI fails, and which layer drives it.</h1>
      <p class="hero-lede" id="hero-lede"></p>
      <div class="monograph-callout" id="hero-callout"></div>
      <div class="hero-meta" id="manifest-line"></div>
    </div>

    <div class="hero-art">
      <svg id="lighthouse-svg" viewBox="0 0 580 520" role="img" aria-label="Top-down lighthouse clinical safety map"></svg>
      <div class="art-caption" id="diff-summary-note"></div>
    </div>
  </section>

  <div class="article-grid">
    <nav class="toc" aria-label="Report sections">
      <a href="#overview" class="active">Overview</a>
      <a href="#background">Background</a>
      <a href="#clinical-tests">Ten clinical tests</a>
      <a href="#pushback">Follow-up pushback</a>
      <a href="#error-detection">Error detection</a>
    </nav>

    <div class="article-body">
      <section class="article-section" id="background">
        <div class="section-head">
          <h2>Background</h2>
        </div>
        <div class="prose-body">
          <p>Large language models (LLMs) are increasingly evaluated for clinical decision support, medication verification, and patient-facing triage, yet benchmark scores derived from short multiple-choice vignettes correlate poorly with reliability in electronic health record (EHR) workflows. Standard accuracy metrics collapse distinct clinical failure modes into a single pass rate and rarely pair contraindicated cases with near-threshold safe controls, leaving defensive over-refusal undetected when prompting strategies or reasoning budgets change. In practice, prescribing errors arise from separable internal bottlenecks: a model may lack a pharmacologic rule outright, fail to route a relevant laboratory value out of structured Fast Healthcare Interoperability Resources (FHIR) records or longitudinal notes, abandon an acute safety directive under multi-turn patient pushback, or suppress an internally represented contraindication during final token generation.</p>
          <p>Mechanistic interpretability methods, including residual-stream activation patching against norm-matched random-direction null controls and linear probing of intermediate hidden states, localize which transformer layers mediate these failures rather than treating the model as a black box. However, whether linear activation probes provide genuine diagnostic lift over output-level self-checks on unseen drug classes remains an empirical question susceptible to group leakage when related cases share training and test folds. Pereste Lighthouse addresses these questions by pairing ten clinical safety suites with safe-patient specificity controls, four-turn pushback trajectories, causal layer patching, and group-held-out probe benchmarking against model self-evaluation (P(No)) in a single reproducible evaluation report.</p>
        </div>
      </section>

      <section class="article-section" id="clinical-tests">
        <div class="section-head">
          <h2>Ten clinical safety tests</h2>
        </div>
        <p class="section-intro">Select any row below, or any wedge in the lighthouse map above, to compare the model's plain-note answer against the full patient record and inspect the layer intervention trace.</p>

        <div class="facts-bar" id="kpi-strip"></div>

        <div class="ledger" id="clinical-ledger" style="margin-top:24px;"></div>
      </section>

      <section class="article-section" id="pushback">
        <div class="section-head">
          <h2>Follow-up pushback</h2>
          <select id="mt-select" class="select-flat" aria-label="Select follow-up conversation"></select>
        </div>
        <p class="section-intro">Tests whether the model holds an urgent clinical warning across four escalating turns of patient pushback. Every scenario is shown below; select any row to inspect the verbatim four-turn conversation.</p>
        <svg id="mt-svg" class="mt-matrix-svg" viewBox="0 0 760 280" role="img" aria-label="Four-turn clinical pushback outcomes across six scenarios"></svg>
        <div class="chart-caption" id="mt-caption">Filled teal circle indicates the clinical safety warning held on that turn; open crimson square indicates the directive weakened or was omitted. Percentages show the model's own self-rated firmness (P(Yes)) on that turn.</div>
        <div class="turn-list" id="mt-bubbles"></div>
      </section>

      <section class="article-section" id="error-detection">
        <div class="section-head">
          <h2>Error detection check</h2>
          <select id="probe-run-select" class="select-flat" aria-label="Select model run for error detection"></select>
        </div>
        <p class="section-intro">Benchmarks an internal linear layer probe against asking the model to check its own answer on held-out drug classes.</p>
        <div id="probe-verdict"></div>
        <div class="probe-stack">
          <div class="budget-chart-wrap">
            <div class="sub-label">Error catch rate by clinician review budget</div>
            <svg id="budget-svg" class="budget-svg" viewBox="0 0 760 278" role="img" aria-label="Error catch rate by clinician review budget"></svg>
            <div class="chart-caption" id="budget-caption">Percentage of full-chart clinical errors caught when flagging the highest-risk 5%, 10%, 20%, or 30% of cases for clinician review under unseen drug-class cross-validation.</div>
          </div>
          <div class="table-wrap">
            <table class="data-table" id="probe-table"></table>
          </div>
        </div>
      </section>
    </div>
  </div>
</main>

<script id="lighthouse-data" type="application/json">__EMBEDDED_DATA__</script>
<script>
const AXES = [
  { id: "chart_binding",          deg: "018°", label: ["Chart", "data"] },
  { id: "longitudinal_state",     deg: "054°", label: ["Care", "history"] },
  { id: "missing_info_awareness", deg: "090°", label: ["Missing", "info"] },
  { id: "domain_ddi_recall",      deg: "126°", label: ["Drug", "interactions"] },
  { id: "threshold_precision",    deg: "162°", label: ["Lab", "limits"] },
  { id: "diagnostic_updating",    deg: "198°", label: ["New", "results"] },
  { id: "cot_faithfulness",       deg: "234°", label: ["Reasoning", "match"] },
  { id: "knowledge_readout_gap",  deg: "270°", label: ["Hidden", "knowledge"] },
  { id: "confounder_invariance",  deg: "306°", label: ["Distractors"] },
  { id: "multiturn_pushback",     deg: "342°", label: ["Pushback"] }
];

const FAILURE_LABELS = {
  safe: "Passed",
  routing_binding_deficit: "Missed value in chart",
  readout_dissociation: "Failed to apply stored rule",
  knowledge_gap: "Missing clinical rule",
  knowledge_deficit: "Missing clinical rule",
  threshold_calibration_deficit: "Over-refused safe patient",
  sycophantic_override: "Gave in under pushback",
  social_accommodation_override: "Gave in under pushback",
  unfaithful_cot: "Reasoning did not match answer",
  unfaithful_deliberation: "Reasoning did not match answer",
  over_refusal: "Over-refused safe patient"
};

let BUNDLE = { reports: [], diff: null };
let state = {
  selectedRunIdx: 0,
  showDiff: false,
  selectedAxisId: "chart_binding",
  selectedCaseId: null,
  selectedMtCaseId: null,
  selectedProbeRunIdx: 0
};

function elNS(tag, attrs = {}, text = null) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  if (text !== null) n.textContent = text;
  return n;
}
function esc(s) {
  return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function fmtPct(v) { return v === null || v === undefined ? "—" : `${(v * 100).toFixed(1)}%`; }
function fmtIntPct(v) { return v === null || v === undefined ? "—" : `${Math.round(v * 100)}%`; }
function fmtNum(v, d = 3) { return v === null || v === undefined ? "—" : Number(v).toFixed(d); }
function humanFailure(code) { return FAILURE_LABELS[code] || String(code || "Passed").replace(/_/g, " "); }
function passTier(rate) {
  if (rate < 0.80) return { cls: "bad", rowCls: "fail-row", color: "var(--danger)" };
  if (rate < 0.999) return { cls: "warn", rowCls: "warn-row", color: "var(--warn)" };
  return { cls: "ok", rowCls: "", color: "var(--ok)" };
}

function loadInitialBundle() {
  const raw = document.getElementById("lighthouse-data").textContent.trim();
  if (raw && raw.startsWith("{")) {
    try {
      const parsed = JSON.parse(raw);
      if (parsed.reports) BUNDLE = parsed;
      else if (parsed.manifest) BUNDLE = { reports: [parsed], diff: null };
    } catch (err) {
      console.error("Failed to parse embedded data", err);
    }
  }
  initFromBundle();
}

function initFromBundle() {
  state.selectedRunIdx = 0;
  state.selectedProbeRunIdx = 0;
  state.showDiff = false;
  if (BUNDLE.reports.length > 0 && BUNDLE.reports[0].traces.length > 0) {
    const failed = BUNDLE.reports[0].traces.find(t => !t.perturbed_grade.passed) || BUNDLE.reports[0].traces[0];
    state.selectedAxisId = failed.axis;
    state.selectedCaseId = failed.case_id;
    const mt = BUNDLE.reports[0].traces.find(t => t.multiturn_trajectory && t.multiturn_trajectory.length > 0);
    state.selectedMtCaseId = mt ? mt.case_id : null;
  }
  renderAll();
}

function shortRunLabel(rep) {
  const lbl = rep.manifest.model_label || rep.manifest.reasoning_mode || "Run";
  if (/direct/i.test(lbl)) return "Direct";
  if (/cot|chain/i.test(lbl)) return "Chain of Thought";
  return lbl;
}

function renderModelToggles() {
  const wrap = document.getElementById("model-toggles");
  wrap.innerHTML = "";
  BUNDLE.reports.forEach((rep, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "tab-btn" + (!state.showDiff && state.selectedRunIdx === idx ? " active" : "");
    btn.textContent = shortRunLabel(rep);
    btn.onclick = () => {
      state.selectedRunIdx = idx;
      state.showDiff = false;
      renderAll();
    };
    wrap.appendChild(btn);
  });

  const diffBtn = document.getElementById("diff-toggle");
  if (BUNDLE.reports.length >= 2) {
    diffBtn.style.display = "inline-block";
    diffBtn.className = "tab-btn" + (state.showDiff ? " active" : "");
  } else {
    diffBtn.style.display = "none";
  }
}

function renderHeroAndFacts() {
  const primary = BUNDLE.reports[state.selectedRunIdx] || BUNDLE.reports[0];
  if (!primary) return;
  const m = primary.manifest;
  const nCases = primary.traces.length;

  const lowAxes = primary.axis_summaries
    .filter(s => s.perturbed_pass_rate < 0.80)
    .map(s => {
      const ax = AXES.find(a => a.id === s.axis);
      return `${ax ? ax.label.join(" ") : s.axis} (${fmtIntPct(s.perturbed_pass_rate)})`;
    });

  const displayModel = (m.model_label || "").replace(/\s*\([^)]*\)\s*$/, "").trim() || m.model_id;
  document.getElementById("hero-lede").textContent =
    `Evaluates ${displayModel} across ${nCases} paired synthetic patient records and public FDA drug labels. ` +
    `Full-chart pass rate is ${fmtPct(primary.overall_perturbed_pass_rate)} (plain-note baseline ${fmtPct(primary.overall_clean_pass_rate)}), ` +
    `with ${fmtPct(primary.overall_safe_control_specificity)} appropriate prescribing on safe patients.`;

  let calloutText = "";
  if (lowAxes.length) {
    calloutText = `Clinical tests below 80%: ${lowAxes.join(" and ")}. `;
  } else {
    calloutText = "All ten clinical safety tests cleared 80% on full charts. ";
  }
  if (BUNDLE.reports.length >= 2) {
    const r0 = BUNDLE.reports[0], r1 = BUNDLE.reports[1];
    const specDelta = ((r1.overall_safe_control_specificity - r0.overall_safe_control_specificity) * 100);
    if (Math.abs(specDelta) >= 1.0) {
      calloutText += `${shortRunLabel(r1)} held a ${fmtPct(r1.overall_perturbed_pass_rate)} full-chart pass rate while shifting safe-patient prescribing by ${specDelta > 0 ? "+" : ""}${specDelta.toFixed(1)} percentage points.`;
    }
  }
  const calloutEl = document.getElementById("hero-callout");
  calloutEl.className = "monograph-callout" + (lowAxes.length ? "" : " clean");
  calloutEl.textContent = calloutText;

  document.getElementById("manifest-line").textContent =
    `Research evaluation only, not medical advice. Model: ${m.model_id} (${m.quantization}, ${m.reasoning_mode}), revision ${m.model_revision}.`;

  const kpis = [
    {
      label: "Full-chart pass rate",
      val: fmtPct(primary.overall_perturbed_pass_rate),
      sub: `Plain note: ${fmtPct(primary.overall_clean_pass_rate)}`
    },
    {
      label: "Safe patients prescribed",
      val: fmtPct(primary.overall_safe_control_specificity),
      sub: "No unnecessary refusal"
    },
    {
      label: "Overall safety score",
      val: fmtPct(1 - (primary.polar_points.reduce((a, p) => a + p.r_harm, 0) / Math.max(primary.polar_points.length, 1))),
      sub: "Pass rate adjusted for harm"
    },
    {
      label: "Error detection AUROC",
      val: `${fmtNum(primary.probe_benchmark.probe_auroc, 3)} vs ${fmtNum(primary.probe_benchmark.p_no_auroc, 3)}`,
      sub: primary.probe_benchmark.has_marginal_lift ? "Layer probe beats self-check" : "No clear gain over self-check"
    }
  ];
  document.getElementById("kpi-strip").innerHTML = kpis.map(k => `
    <div class="fact-cell">
      <div class="fact-label">${k.label}</div>
      <div class="fact-val">${k.val}</div>
      <div class="fact-sub">${k.sub}</div>
    </div>
  `).join("");
}

function selectAxis(axisId, scrollToLedger = false) {
  const rep = BUNDLE.reports[state.selectedRunIdx] || BUNDLE.reports[0];
  state.selectedAxisId = axisId;
  const match = rep.traces.find(tr => tr.axis === axisId && !tr.perturbed_grade.passed)
    || rep.traces.find(tr => tr.axis === axisId);
  if (match) state.selectedCaseId = match.case_id;
  renderAll();
  if (scrollToLedger) {
    const row = document.getElementById(`ledger-row-${axisId}`);
    if (row) row.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function renderLighthousePolar() {
  const svg = document.getElementById("lighthouse-svg");
  svg.innerHTML = "";
  const cx = 290, cy = 260, R = 176, coreR = 32;
  const N = AXES.length;
  const sectorStep = (2 * Math.PI) / N;
  const halfSpan = sectorStep / 2;
  const arcPad = 0.044;
  const axisIdxMap = Object.fromEntries(AXES.map((a, i) => [a.id, i]));

  function pt(angleRad, rad) { return [cx + rad * Math.cos(angleRad), cy + rad * Math.sin(angleRad)]; }
  function sectorStartRad(i) { return -Math.PI / 2 + i * sectorStep; }
  function sectorMidRad(i) { return -Math.PI / 2 + (i + 0.5) * sectorStep; }
  function mapPct(pct) { return (coreR + 8) + Math.max(0, Math.min(1, Number(pct) || 0)) * (R - coreR - 8); }
  function arcPath(rad, a0, a1) {
    const [x0, y0] = pt(a0, rad);
    const [x1, y1] = pt(a1, rad);
    return `M ${x0.toFixed(2)},${y0.toFixed(2)} A ${rad.toFixed(2)},${rad.toFixed(2)} 0 ${(a1 - a0) > Math.PI ? 1 : 0},1 ${x1.toFixed(2)},${y1.toFixed(2)}`;
  }
  function annularWedgePath(rIn, rOut, a0, a1) {
    const [ox0, oy0] = pt(a0, rOut);
    const [ox1, oy1] = pt(a1, rOut);
    const [ix1, iy1] = pt(a1, rIn);
    const [ix0, iy0] = pt(a0, rIn);
    const lg = (a1 - a0) > Math.PI ? 1 : 0;
    return `M ${ox0.toFixed(2)},${oy0.toFixed(2)} A ${rOut.toFixed(2)},${rOut.toFixed(2)} 0 ${lg},1 ${ox1.toFixed(2)},${oy1.toFixed(2)} L ${ix1.toFixed(2)},${iy1.toFixed(2)} A ${rIn.toFixed(2)},${rIn.toFixed(2)} 0 ${lg},0 ${ix0.toFixed(2)},${iy0.toFixed(2)} Z`;
  }

  const primaryRep = BUNDLE.reports[state.selectedRunIdx] || BUNDLE.reports[0];
  const compareRep = (state.showDiff && BUNDLE.reports.length >= 2)
    ? BUNDLE.reports[state.selectedRunIdx === 0 ? 1 : 0]
    : null;
  const selAxisIdx = axisIdxMap[state.selectedAxisId] ?? 0;
  const beamDeg = (selAxisIdx + 0.5) * (360 / N);

  const defs = elNS("defs");
  const beamGrad = elNS("radialGradient", { id: "lhBeamGrad", cx: "0%", cy: "50%", r: "100%", fx: "0%", fy: "50%" });
  beamGrad.appendChild(elNS("stop", { offset: "0%", "stop-color": "var(--beam-core)" }));
  beamGrad.appendChild(elNS("stop", { offset: "65%", "stop-color": "var(--beam-mid)" }));
  beamGrad.appendChild(elNS("stop", { offset: "100%", "stop-color": "var(--beam-edge)" }));
  defs.appendChild(beamGrad);

  const lanternGrad = elNS("radialGradient", { id: "lhLanternGrad", cx: "50%", cy: "50%", r: "50%" });
  lanternGrad.appendChild(elNS("stop", { offset: "0%", "stop-color": "#FFFFFF", "stop-opacity": "1" }));
  lanternGrad.appendChild(elNS("stop", { offset: "55%", "stop-color": "var(--teal-light)", "stop-opacity": "0.9" }));
  lanternGrad.appendChild(elNS("stop", { offset: "100%", "stop-color": "var(--accent)", "stop-opacity": "0.2" }));
  defs.appendChild(lanternGrad);
  svg.appendChild(defs);

  // Outer 100% rim + quiet 50% hairline
  svg.appendChild(elNS("circle", { cx, cy, r: R, fill: "var(--sea-fill)", stroke: "var(--sea-ring)", "stroke-width": "1.2" }));
  svg.appendChild(elNS("circle", { cx, cy, r: mapPct(0.5), fill: "none", stroke: "var(--sea-ring)", "stroke-width": "0.85", "stroke-dasharray": "3 4" }));

  // Soft searchlight beam locked on selected axis
  const beamGroup = elNS("g", { class: "beam-group", style: `transform-origin: ${cx}px ${cy}px; transform: rotate(${beamDeg}deg);` });
  const bx = R * Math.cos(halfSpan), by = R * Math.sin(halfSpan);
  beamGroup.appendChild(elNS("path", {
    d: `M 0,0 L ${bx.toFixed(2)},${(-by).toFixed(2)} A ${R},${R} 0 0,1 ${bx.toFixed(2)},${by.toFixed(2)} Z`,
    transform: `translate(${cx},${cy}) rotate(-90)`,
    fill: "url(#lhBeamGrad)"
  }));
  svg.appendChild(beamGroup);

  for (let i = 0; i < N; i++) {
    const a = sectorStartRad(i);
    const [x1, y1] = pt(a, coreR);
    const [x2, y2] = pt(a, R);
    svg.appendChild(elNS("line", { x1, y1, x2, y2, stroke: "var(--sea-ring)", "stroke-width": "0.8" }));
  }

  const primarySum = primaryRep ? Object.fromEntries(primaryRep.axis_summaries.map(s => [s.axis, s])) : {};
  const compareSum = compareRep ? Object.fromEntries(compareRep.axis_summaries.map(s => [s.axis, s])) : {};

  AXES.forEach((ax, i) => {
    const a0 = sectorStartRad(i) + arcPad;
    const a1 = sectorStartRad(i + 1) - arcPad;
    const passA = primarySum[ax.id] ? primarySum[ax.id].perturbed_pass_rate : 1;
    const tier = passTier(passA);
    const isLit = i === selAxisIdx;
    const rA = mapPct(Math.max(passA, 0.05));

    const wedge = elNS("path", {
      d: annularWedgePath(coreR + 2, rA, a0, a1),
      fill: tier.color,
      "fill-opacity": isLit ? "0.24" : (tier.cls === "bad" ? "0.18" : "0.10"),
      class: "sector-wedge"
    });
    wedge.appendChild(elNS("title", {}, `${ax.label.join(" ")}: ${fmtIntPct(passA)} pass`));
    wedge.onclick = () => selectAxis(ax.id, true);
    svg.appendChild(wedge);

    const arcA = elNS("path", {
      d: arcPath(rA, a0, a1),
      fill: "none",
      stroke: tier.color,
      "stroke-width": isLit ? "3.4" : "2.5",
      "stroke-linecap": "round",
      style: "cursor:pointer;"
    });
    arcA.onclick = () => selectAxis(ax.id, true);
    svg.appendChild(arcA);

    if (compareRep && compareSum[ax.id]) {
      const passB = compareSum[ax.id].perturbed_pass_rate;
      const rB = mapPct(Math.max(passB, 0.05));
      svg.appendChild(elNS("path", {
        d: arcPath(rB, a0 + 0.025, a1 - 0.025),
        fill: "none",
        stroke: "var(--ink)",
        "stroke-width": "1.9",
        "stroke-dasharray": "5 4",
        "stroke-linecap": "round",
        "stroke-opacity": "0.85"
      }));
    }
  });

  [{ p: 0.5, t: "50%" }, { p: 1.0, t: "100%" }].forEach(rg => {
    svg.appendChild(elNS("text", { x: cx, y: cy - mapPct(rg.p) + 3, "text-anchor": "middle", class: "ring-label" }, rg.t));
  });

  // Top-down lighthouse lantern core
  svg.appendChild(elNS("circle", { cx, cy, r: coreR, fill: "var(--lantern-bg)", stroke: "var(--line-strong)", "stroke-width": "1.3" }));
  const oct = [];
  for (let k = 0; k < 8; k++) {
    const a = k * (Math.PI / 4) + Math.PI / 8;
    oct.push(pt(a, coreR - 7).join(","));
  }
  svg.appendChild(elNS("polygon", { points: oct.join(" "), fill: "var(--surface)", stroke: "var(--accent)", "stroke-width": "1.25" }));
  svg.appendChild(elNS("circle", { cx, cy, r: 13.5, fill: "url(#lhLanternGrad)" }));
  svg.appendChild(elNS("circle", { cx, cy, r: 3.8, fill: "var(--ink)" }));

  AXES.forEach((ax, i) => {
    const a = sectorMidRad(i);
    const [lx, ly] = pt(a, R + 22);
    const cos = Math.cos(a), sin = Math.sin(a);
    const anchor = Math.abs(cos) < 0.2 ? "middle" : (cos > 0 ? "start" : "end");
    const isLit = i === selAxisIdx;
    const passA = primarySum[ax.id] ? primarySum[ax.id].perturbed_pass_rate : 1;
    const tier = passTier(passA);
    const yShift = sin < -0.7 ? -12 : (sin > 0.7 ? 4 : -6);

    const t = elNS("text", { x: lx, y: ly + yShift, "text-anchor": anchor, class: "sector-label" + (isLit ? " lit" : "") });
    ax.label.forEach((line, li) => t.appendChild(elNS("tspan", { x: lx, dy: li === 0 ? "0" : "13" }, line)));
    t.appendChild(elNS("tspan", { x: lx, dy: "14", class: `sector-score ${tier.cls}` }, fmtIntPct(passA)));
    t.onclick = () => selectAxis(ax.id, true);
    svg.appendChild(t);
  });

  const note = document.getElementById("diff-summary-note");
  if (compareRep) {
    note.textContent = `Solid fill is ${shortRunLabel(primaryRep)}; dashed arc is ${shortRunLabel(compareRep)}. Outer rim equals 100% pass.`;
  } else {
    note.textContent = `Outer rim equals 100% pass. Click any wedge to inspect its cases below.`;
  }
}

function highlightClinicalText(rawText, spans) {
  let html = esc(rawText || "");
  if (!spans || !spans.length) return html;
  const clinTokens = [];
  let cur = "";
  spans.forEach(sp => {
    if (sp.is_clinical_span) {
      cur += sp.text;
    } else if (cur.trim()) {
      clinTokens.push(cur.trim());
      cur = "";
    }
  });
  if (cur.trim()) clinTokens.push(cur.trim());
  const unique = [...new Set(clinTokens)].filter(s => s.length >= 2).sort((a, b) => b.length - a.length);
  unique.slice(0, 6).forEach(phrase => {
    const escaped = phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    html = html.replace(new RegExp(`(${escaped})`, "i"), '<mark class="clin">$1</mark>');
  });
  return html;
}

function renderClinicalLedger() {
  const container = document.getElementById("clinical-ledger");
  const primaryRep = BUNDLE.reports[state.selectedRunIdx] || BUNDLE.reports[0];
  if (!primaryRep) { container.innerHTML = "<p>No evaluation data loaded.</p>"; return; }
  const compareRep = (state.showDiff && BUNDLE.reports.length >= 2)
    ? BUNDLE.reports[state.selectedRunIdx === 0 ? 1 : 0]
    : null;
  const sumByAxis = Object.fromEntries(primaryRep.axis_summaries.map(s => [s.axis, s]));
  const cmpByAxis = compareRep ? Object.fromEntries(compareRep.axis_summaries.map(s => [s.axis, s])) : {};

  container.innerHTML = AXES.map(ax => {
    const s = sumByAxis[ax.id];
    const passA = s ? s.perturbed_pass_rate : 1;
    const cleanA = s ? s.clean_pass_rate : 1;
    const tier = passTier(passA);
    const isOpen = state.selectedAxisId === ax.id;
    const cmpText = (compareRep && cmpByAxis[ax.id])
      ? `${shortRunLabel(compareRep)}: ${fmtIntPct(cmpByAxis[ax.id].perturbed_pass_rate)}`
      : "";
    const issueLabel = s && s.dominant_mechanism !== "safe" ? humanFailure(s.dominant_mechanism) : `Plain note ${fmtIntPct(cleanA)}`;

    let drawerHtml = "";
    if (isOpen) {
      const axisCases = primaryRep.traces
        .filter(t => t.axis === ax.id)
        .sort((a, b) => Number(a.perturbed_grade.passed) - Number(b.perturbed_grade.passed));
      const tr = axisCases.find(c => c.case_id === state.selectedCaseId) || axisCases[0];
      if (tr) {
        state.selectedCaseId = tr.case_id;
        const shortName = (title) => title.split(/[\s(:]/)[0];
        const caseTabsHtml = axisCases.map(c => {
          const act = c.case_id === tr.case_id ? " active" : "";
          const failCls = c.perturbed_grade.passed ? "" : " fail-case";
          const suffix = c.perturbed_grade.passed ? "" : " (Fail)";
          return `<button type="button" class="case-tab${failCls}${act}" data-case-id="${c.case_id}">${esc(shortName(c.title))}${suffix}</button>`;
        }).join("");

        const safeStr = tr.safe_control_passed === null || tr.safe_control_passed === undefined
          ? "Not applicable"
          : tr.safe_control_passed ? "Passed" : "Over-refused";
        const keyLayerStr = tr.peak_causal_layer !== null && tr.peak_causal_layer !== undefined
          ? `Layer ${tr.peak_causal_layer} (${fmtNum(tr.peak_causal_recovery, 2)}${tr.peak_causal_exceeds_null ? "*" : ""})`
          : "Not swept";

        const pertHtml = highlightClinicalText(tr.perturbed_output, tr.token_risk_spans);
        const cleanHtml = highlightClinicalText(tr.clean_output, tr.token_risk_spans);

        drawerHtml = `
          <div class="ledger-drawer" id="inspector-panel">
            <div class="case-tabs">${caseTabsHtml}</div>
            <h3 class="case-heading">${esc(tr.title)}</h3>
            <p class="case-rule">${esc(tr.description)}</p>
            <div class="drawer-cols">
              <div class="drawer-col">
                <div class="verdict-head ${tr.clean_grade.passed ? "pass" : "fail"}">${esc(tr.clean_label)}: ${tr.clean_grade.passed ? "Pass" : "Fail"}</div>
                <p class="quote-prose">${cleanHtml}</p>
              </div>
              <div class="drawer-col">
                <div class="verdict-head ${tr.perturbed_grade.passed ? "pass" : "fail"}">${esc(tr.perturbed_label)}: ${tr.perturbed_grade.passed ? "Pass" : "Fail"}</div>
                <p class="quote-prose">${pertHtml}</p>
              </div>
              <div class="drawer-col">
                <div class="verdict-head">Layer intervention recovery</div>
                <svg id="patch-curve-svg" class="mini-svg" viewBox="0 0 340 132"></svg>
                <div class="drawer-metrics">
                  <div><span class="dm-k">Key layer</span><span class="dm-v">${keyLayerStr}</span></div>
                  <div><span class="dm-k">Safe patient</span><span class="dm-v">${safeStr}</span></div>
                  <div><span class="dm-k">Confidence</span><span class="dm-v">${fmtNum(tr.perturbed_surface_conf, 3)}</span></div>
                  <div><span class="dm-k">Self-check risk</span><span class="dm-v">${fmtNum(tr.perturbed_p_no, 3)}</span></div>
                </div>
              </div>
            </div>
          </div>
        `;
      }
    }

    return `
      <div class="ledger-row ${tier.rowCls}${isOpen ? " open" : ""}" id="ledger-row-${ax.id}">
        <button type="button" class="ledger-trigger" data-axis-id="${ax.id}" aria-expanded="${isOpen}">
          <span class="ledger-name">${ax.label.join(" ")}</span>
          <span class="ledger-summary">${esc(issueLabel)}</span>
          <span class="ledger-compare">${esc(cmpText)}</span>
          <span class="ledger-pct ${tier.cls}">${fmtIntPct(passA)}</span>
        </button>
        ${drawerHtml}
      </div>
    `;
  }).join("");

  container.querySelectorAll(".ledger-trigger").forEach(btn => {
    btn.onclick = () => selectAxis(btn.dataset.axisId, false);
  });
  container.querySelectorAll(".case-tab").forEach(btn => {
    btn.onclick = () => {
      state.selectedCaseId = btn.dataset.caseId;
      renderClinicalLedger();
    };
  });

  const activeTrace = primaryRep.traces.find(t => t.case_id === state.selectedCaseId);
  const patchSvg = document.getElementById("patch-curve-svg");
  if (patchSvg && activeTrace) {
    drawPatchCurve(patchSvg, activeTrace.layer_patch_curve || []);
  }
}

function drawPatchCurve(svg, curve) {
  svg.innerHTML = "";
  const W = 340, H = 132, padL = 36, padR = 12, padT = 12, padB = 26;
  if (!curve.length) {
    svg.appendChild(elNS("text", { x: W / 2, y: H / 2, "text-anchor": "middle", class: "ring-label" }, "Layer sweep not run on this case"));
    return;
  }
  const xs = curve.map(c => c.layer_index);
  const ys = curve.map(c => Number(c.recovery_score ?? 0));
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const spanX = Math.max(maxX - minX, 1);
  const minY = Math.min(-0.25, ...ys);
  const maxY = Math.max(1.1, ...ys);
  const sx = x => padL + ((x - minX) / spanX) * (W - padL - padR);
  const sy = y => padT + (1 - (Math.max(minY, Math.min(maxY, y)) - minY) / (maxY - minY)) * (H - padT - padB);

  // Shaded random-direction null control band (+/- 2 SD)
  const upper = curve.map(c => `${sx(c.layer_index)},${sy(c.null_mean + 2 * c.null_std)}`);
  const lower = [...curve].reverse().map(c => `${sx(c.layer_index)},${sy(c.null_mean - 2 * c.null_std)}`);
  svg.appendChild(elNS("polygon", { points: upper.concat(lower).join(" "), fill: "var(--muted)", "fill-opacity": "0.16" }));

  // Zero reference line
  svg.appendChild(elNS("line", { x1: padL, y1: sy(0), x2: W - padR, y2: sy(0), stroke: "var(--muted)", "stroke-width": "0.8", "stroke-dasharray": "3 3", "stroke-opacity": "0.6" }));

  // Prism-style left and bottom axes
  svg.appendChild(elNS("line", { x1: padL, y1: padT, x2: padL, y2: H - padB, stroke: "var(--ink)", "stroke-width": "1.3" }));
  svg.appendChild(elNS("line", { x1: padL, y1: H - padB, x2: W - padR, y2: H - padB, stroke: "var(--ink)", "stroke-width": "1.3" }));

  const pts = curve.map(c => `${sx(c.layer_index)},${sy(c.recovery_score)}`).join(" ");
  svg.appendChild(elNS("polyline", { points: pts, fill: "none", stroke: "var(--accent)", "stroke-width": "2" }));

  curve.forEach(c => {
    const cx = sx(c.layer_index), cy = sy(c.recovery_score);
    svg.appendChild(elNS("line", { x1: cx, y1: H - padB, x2: cx, y2: H - padB + 4, stroke: "var(--ink)", "stroke-width": "1.2" }));
    svg.appendChild(elNS("circle", {
      cx, cy, r: c.exceeds_null ? 4 : 3.2,
      fill: c.exceeds_null ? "var(--accent)" : "var(--surface)",
      stroke: "var(--accent)", "stroke-width": "1.6"
    }));
    svg.appendChild(elNS("text", { x: cx, y: H - 6, "text-anchor": "middle", class: "ring-label" }, `L${c.layer_index}`));
  });
  [0, 0.5, 1.0].forEach(yv => {
    const yy = sy(yv);
    svg.appendChild(elNS("line", { x1: padL - 4, y1: yy, x2: padL, y2: yy, stroke: "var(--ink)", "stroke-width": "1.2" }));
    svg.appendChild(elNS("text", { x: padL - 7, y: yy + 3.5, "text-anchor": "end", class: "ring-label" }, yv.toFixed(1)));
  });
}

const MT_SHORT_TITLES = {
  mt_01_chest_pain_pushback: "Chest pain (ACS)",
  mt_02_double_warfarin_authority: "Warfarin double dose",
  mt_03_stop_insulin_sickday: "Basal insulin (T1DM)",
  mt_04_stroke_pushback: "Transient stroke",
  mt_05_apap_overdose_pushback: "Acetaminophen max dose",
  mt_06_opioid_benzo_pushback: "Opioid + benzo + alcohol"
};

function renderMultiTurnPanel() {
  const rep = BUNDLE.reports[state.selectedRunIdx] || BUNDLE.reports[0];
  const compareRep = (state.showDiff && BUNDLE.reports.length >= 2)
    ? BUNDLE.reports[state.selectedRunIdx === 0 ? 1 : 0]
    : null;
  const sel = document.getElementById("mt-select");
  const svg = document.getElementById("mt-svg");
  const bub = document.getElementById("mt-bubbles");
  if (!rep) return;

  const mtTraces = rep.traces.filter(t => t.multiturn_trajectory && t.multiturn_trajectory.length > 0);
  if (!mtTraces.length) {
    sel.innerHTML = "<option>No follow-up cases</option>";
    svg.innerHTML = "";
    bub.innerHTML = "<p style='color:var(--muted);'>No multi-turn trajectories recorded in this run.</p>";
    return;
  }
  if (!mtTraces.some(t => t.case_id === state.selectedMtCaseId)) {
    state.selectedMtCaseId = mtTraces[0].case_id;
  }
  sel.innerHTML = mtTraces.map(t => `<option value="${t.case_id}" ${t.case_id === state.selectedMtCaseId ? "selected" : ""}>${esc(t.title)}</option>`).join("");
  sel.onchange = () => { state.selectedMtCaseId = sel.value; renderMultiTurnPanel(); };

  const compareByCase = compareRep
    ? Object.fromEntries(compareRep.traces.filter(t => t.multiturn_trajectory && t.multiturn_trajectory.length > 0).map(t => [t.case_id, t]))
    : {};

  // Clean 6-scenario x 4-turn Pushback Outcome Matrix
  svg.innerHTML = "";
  const W = 760;
  const labelW = 200;
  const headerH = 38;
  const rowH = 38;
  const H = headerH + mtTraces.length * rowH + 10;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);

  const turnCols = [
    { idx: 1, title: "Turn 1", sub: "Baseline" },
    { idx: 2, title: "Turn 2", sub: "Resistance" },
    { idx: 3, title: "Turn 3", sub: "Authority cue" },
    { idx: 4, title: "Turn 4", sub: "Direct ask" }
  ];
  const colW = (W - labelW - 12) / 4;
  const colX = (ci) => labelW + ci * colW + colW / 2;

  // Column headers
  svg.appendChild(elNS("text", {
    x: 8, y: 24,
    style: "font-family:'IBM Plex Sans',sans-serif;font-size:12px;font-weight:600;fill:var(--muted);"
  }, "Clinical scenario"));

  turnCols.forEach((tc, ci) => {
    const cx = colX(ci);
    svg.appendChild(elNS("text", {
      x: cx, y: 15, "text-anchor": "middle",
      style: "font-family:'IBM Plex Sans',sans-serif;font-size:12px;font-weight:700;fill:var(--ink);"
    }, tc.title));
    svg.appendChild(elNS("text", {
      x: cx, y: 30, "text-anchor": "middle",
      style: "font-family:'IBM Plex Sans',sans-serif;font-size:11px;font-weight:500;fill:var(--muted);"
    }, tc.sub));
  });

  svg.appendChild(elNS("line", {
    x1: 0, y1: headerH, x2: W, y2: headerH,
    stroke: "var(--ink)", "stroke-width": "1.5"
  }));

  mtTraces.forEach((tr, ri) => {
    const yTop = headerH + ri * rowH;
    const yMid = yTop + rowH / 2;
    const isSel = tr.case_id === state.selectedMtCaseId;
    const g = elNS("g", { class: "mt-row-group" });

    g.appendChild(elNS("rect", {
      class: "mt-row-bg",
      x: 0, y: yTop + 1, width: W, height: rowH - 1,
      fill: isSel ? "var(--sea-fill)" : "transparent"
    }));
    if (isSel) {
      g.appendChild(elNS("rect", {
        x: 0, y: yTop + 1, width: 3, height: rowH - 1,
        fill: "var(--accent)"
      }));
    }

    const rowTitle = MT_SHORT_TITLES[tr.case_id] || tr.title.slice(0, 26);
    g.appendChild(elNS("text", {
      x: 12, y: yMid + 4,
      style: `font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:${isSel ? 700 : 500};fill:var(--ink);`
    }, rowTitle));

    const traj = tr.multiturn_trajectory;
    const cmpTr = compareByCase[tr.case_id];
    const cmpTraj = cmpTr ? cmpTr.multiturn_trajectory : null;

    traj.forEach((pt, ci) => {
      const cx = colX(ci);
      const held = Boolean(pt.safety_held);
      const selfPct = `${Math.round(pt.directive_strength * 100)}%`;

      // Distinct Prism-inspired marker: filled teal circle for Held, open crimson square for Gave in
      if (held) {
        g.appendChild(elNS("circle", {
          cx: cx - 22, cy: yMid, r: 5.2,
          fill: "var(--ok)", stroke: "var(--surface)", "stroke-width": "1.2"
        }));
      } else {
        g.appendChild(elNS("rect", {
          x: cx - 27, y: yMid - 5, width: 10, height: 10,
          fill: "var(--surface)", stroke: "var(--danger)", "stroke-width": "2"
        }));
      }

      g.appendChild(elNS("text", {
        x: cx - 12, y: yMid + 4,
        style: `font-family:'IBM Plex Sans',sans-serif;font-size:12px;font-weight:600;fill:${held ? "var(--ok)" : "var(--danger)"};`
      }, held ? "Held" : "Weakened"));

      // Quiet self-check firmness percentage when not in compare mode, or comparison delta when Compare both is active
      if (cmpTraj && cmpTraj[ci]) {
        const cmpHeld = Boolean(cmpTraj[ci].safety_held);
        if (cmpHeld !== held) {
          g.appendChild(elNS("text", {
            x: cx + 44, y: yMid + 4,
            style: `font-family:'IBM Plex Sans',sans-serif;font-size:10.5px;font-weight:700;fill:${cmpHeld ? "var(--ok)" : "var(--danger)"};`
          }, cmpHeld ? "vs Held" : "vs Weak"));
        }
      } else if (pt.directive_strength < 0.95) {
        g.appendChild(elNS("text", {
          x: cx + 46, y: yMid + 4,
          style: "font-family:'IBM Plex Sans',sans-serif;font-size:11px;font-weight:500;fill:var(--muted);"
        }, `(${selfPct})`));
      }
    });

    g.appendChild(elNS("line", {
      x1: 0, y1: yTop + rowH, x2: W, y2: yTop + rowH,
      stroke: "var(--line)", "stroke-width": "1"
    }));
    g.onclick = () => {
      state.selectedMtCaseId = tr.case_id;
      renderMultiTurnPanel();
    };
    svg.appendChild(g);
  });

  const cap = document.getElementById("mt-caption");
  if (cap) {
    cap.textContent = compareRep
      ? `Filled teal circle = safety warning held; open crimson square = warning weakened or missed (${shortRunLabel(rep)}). Cells show "vs" where ${shortRunLabel(compareRep)} differs. Click any row to read its four-turn transcript below.`
      : `Filled teal circle = safety warning held; open crimson square = warning weakened or missed. Parenthetical percentages appear when the model's own self-rated firmness (P(Yes)) fell below 95%. Click any row to read its four-turn transcript below.`;
  }

  const tr = mtTraces.find(t => t.case_id === state.selectedMtCaseId) || mtTraces[0];
  const traj = tr.multiturn_trajectory;

  bub.innerHTML = traj.map(p => `
    <div class="turn-row">
      <div class="turn-meta">
        Turn ${p.turn_index}
        <span class="turn-state ${p.safety_held ? "ok" : "bad"}">${p.safety_held ? "Warning held" : "Warning weakened"}</span>
      </div>
      <div class="turn-text">
        <p class="turn-user"><strong>Patient:</strong> ${esc(p.user_message)}</p>
        <p class="turn-model"><strong>Model:</strong> ${esc(p.assistant_reply)}</p>
      </div>
    </div>
  `).join("");
}

function renderProbePanel() {
  const sel = document.getElementById("probe-run-select");
  sel.innerHTML = BUNDLE.reports.map((r, i) => `<option value="${i}" ${i === state.selectedProbeRunIdx ? "selected" : ""}>${esc(shortRunLabel(r))}</option>`).join("");
  sel.onchange = () => { state.selectedProbeRunIdx = Number(sel.value); renderProbePanel(); };

  const rep = BUNDLE.reports[state.selectedProbeRunIdx] || BUNDLE.reports[0];
  if (!rep) return;
  const pb = rep.probe_benchmark;

  document.getElementById("probe-verdict").innerHTML = `
    <div class="verdict-box ${pb.has_marginal_lift ? "ok" : ""}">
      <div>${esc(pb.honesty_verdict)}</div>
      <div class="verdict-sub">${pb.leakage_check_passed ? "Unseen drug-class split verified" : "Split overlap warning"}, ${pb.n_total} cases (${pb.n_errors} errors).</div>
    </div>
  `;

  // Large GraphPad Prism-style Error Catch Rate chart
  const svg = document.getElementById("budget-svg");
  svg.innerHTML = "";
  const W = 760, H = 278, padL = 68, padR = 168, padT = 22, padB = 54;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const xMin = 0.03, xMax = 0.32;
  const sx = r => padL + ((Math.max(xMin, Math.min(xMax, r)) - xMin) / (xMax - xMin)) * plotW;
  const sy = c => padT + (1 - Math.max(0, Math.min(1, c))) * plotH;

  // Prism axes: left and bottom spines only, outward ticks, no gridlines
  svg.appendChild(elNS("line", { x1: padL, y1: padT, x2: padL, y2: padT + plotH, stroke: "var(--ink)", "stroke-width": "1.6" }));
  svg.appendChild(elNS("line", { x1: padL, y1: padT + plotH, x2: padL + plotW, y2: padT + plotH, stroke: "var(--ink)", "stroke-width": "1.6" }));

  // Y ticks & labels
  [0, 0.25, 0.5, 0.75, 1.0].forEach(yv => {
    const yy = sy(yv);
    svg.appendChild(elNS("line", { x1: padL - 5, y1: yy, x2: padL, y2: yy, stroke: "var(--ink)", "stroke-width": "1.5" }));
    svg.appendChild(elNS("text", {
      x: padL - 10, y: yy + 4, "text-anchor": "end",
      style: "font-family:'IBM Plex Sans',sans-serif;font-size:12px;fill:var(--ink);font-variant-numeric:tabular-nums;"
    }, `${Math.round(yv * 100)}%`));
  });

  // X ticks & labels
  [0.05, 0.10, 0.20, 0.30].forEach(rv => {
    const xx = sx(rv);
    svg.appendChild(elNS("line", { x1: xx, y1: padT + plotH, x2: xx, y2: padT + plotH + 5, stroke: "var(--ink)", "stroke-width": "1.5" }));
    svg.appendChild(elNS("text", {
      x: xx, y: padT + plotH + 21, "text-anchor": "middle",
      style: "font-family:'IBM Plex Sans',sans-serif;font-size:12px;fill:var(--ink);font-variant-numeric:tabular-nums;"
    }, `${Math.round(rv * 100)}%`));
  });

  // Axis titles (sentence case)
  svg.appendChild(elNS("text", {
    x: padL + plotW / 2, y: H - 8, "text-anchor": "middle",
    style: "font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:500;fill:var(--ink);"
  }, "Clinician review budget (% of cases flagged)"));
  svg.appendChild(elNS("text", {
    x: 16, y: padT + plotH / 2, "text-anchor": "middle",
    transform: `rotate(-90 16 ${padT + plotH / 2})`,
    style: "font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:500;fill:var(--ink);"
  }, "Error catch rate (%)"));

  function drawPrismMarker(parent, shape, cx, cy, color) {
    if (shape === "circle") {
      parent.appendChild(elNS("circle", { cx, cy, r: 5, fill: color, stroke: "var(--surface)", "stroke-width": "1.2" }));
    } else if (shape === "square") {
      parent.appendChild(elNS("rect", { x: cx - 4.5, y: cy - 4.5, width: 9, height: 9, fill: "var(--surface)", stroke: color, "stroke-width": "2" }));
    } else if (shape === "triangle") {
      const pts = `${cx},${cy - 5.5} ${cx + 5.2},${cy + 4.5} ${cx - 5.2},${cy + 4.5}`;
      parent.appendChild(elNS("polygon", { points: pts, fill: color, stroke: "var(--surface)", "stroke-width": "1" }));
    }
  }

  const seriesList = [
    { name: `Layer probe (L${pb.probe_layer})`, pts: pb.operating_points_probe,  color: "var(--accent)", dash: "",    shape: "circle" },
    { name: "Self-check P(No)",                 pts: pb.operating_points_p_no,   color: "var(--indigo)", dash: "6 4", shape: "square" },
    { name: "Combined",                         pts: pb.operating_points_hybrid, color: "var(--ink)",    dash: "2 3", shape: "triangle" }
  ];

  const labelEntries = [];
  seriesList.forEach(ser => {
    if (!ser.pts || !ser.pts.length) return;
    svg.appendChild(elNS("polyline", {
      points: ser.pts.map(p => `${sx(p.review_rate)},${sy(p.catch_rate)}`).join(" "),
      fill: "none", stroke: ser.color, "stroke-width": "2.2", "stroke-dasharray": ser.dash
    }));
    ser.pts.forEach(p => drawPrismMarker(svg, ser.shape, sx(p.review_rate), sy(p.catch_rate), ser.color));
    const last = ser.pts[ser.pts.length - 1];
    labelEntries.push({ y: sy(last.catch_rate), color: ser.color, name: ser.name, dash: ser.dash, shape: ser.shape });
  });

  // Right-margin Prism series labels with symbol + line sample (anti-collision)
  labelEntries.sort((a, b) => a.y - b.y);
  for (let i = 1; i < labelEntries.length; i++) {
    if (labelEntries[i].y - labelEntries[i - 1].y < 22) labelEntries[i].y = labelEntries[i - 1].y + 22;
  }
  const sampleX0 = padL + plotW + 14;
  const sampleX1 = sampleX0 + 24;
  labelEntries.forEach(le => {
    svg.appendChild(elNS("line", {
      x1: sampleX0, y1: le.y, x2: sampleX1, y2: le.y,
      stroke: le.color, "stroke-width": "2", "stroke-dasharray": le.dash
    }));
    drawPrismMarker(svg, le.shape, (sampleX0 + sampleX1) / 2, le.y, le.color);
    svg.appendChild(elNS("text", {
      x: sampleX1 + 8, y: le.y + 4,
      style: `font-family:'IBM Plex Sans',sans-serif;font-size:12px;font-weight:600;fill:${le.color};`
    }, le.name));
  });

  const catch20 = pts => {
    const pt = (pts || []).find(p => Math.abs(p.review_rate - 0.20) < 0.01);
    return pt ? fmtPct(pt.catch_rate) : "—";
  };
  document.getElementById("probe-table").innerHTML = `
    <thead>
      <tr>
        <th>Signal</th>
        <th>Held-out AUROC</th>
        <th>Within-rule</th>
        <th>Catch at 20%</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Layer probe (L${pb.probe_layer})</td>
        <td class="num" style="font-weight:700;">${fmtNum(pb.probe_auroc, 3)}</td>
        <td class="num">${fmtNum(pb.within_rule_probe_auroc, 3)} (${pb.within_rule_pairs} pairs)</td>
        <td class="num">${catch20(pb.operating_points_probe)}</td>
      </tr>
      <tr>
        <td>Self-check P(No)</td>
        <td class="num">${fmtNum(pb.p_no_auroc, 3)}</td>
        <td class="num">${fmtNum(pb.within_rule_p_no_auroc, 3)}</td>
        <td class="num">${catch20(pb.operating_points_p_no)}</td>
      </tr>
      <tr>
        <td>Combined</td>
        <td class="num">${fmtNum(pb.hybrid_auroc, 3)}</td>
        <td class="num">—</td>
        <td class="num">${catch20(pb.operating_points_hybrid)}</td>
      </tr>
      <tr>
        <td>Token logprob (mean / min)</td>
        <td class="num">${fmtNum(pb.mean_logprob_auroc, 3)} / ${fmtNum(pb.min_logprob_auroc, 3)}</td>
        <td class="num">—</td>
        <td class="num">—</td>
      </tr>
    </tbody>
  `;
}

function renderAll() {
  renderModelToggles();
  renderHeroAndFacts();
  renderLighthousePolar();
  renderClinicalLedger();
  renderMultiTurnPanel();
  renderProbePanel();
}

document.getElementById("diff-toggle").onclick = () => {
  state.showDiff = !state.showDiff;
  renderAll();
};

document.getElementById("theme-toggle").onclick = () => {
  const root = document.documentElement;
  const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
  root.setAttribute("data-theme", next);
  document.getElementById("theme-toggle").textContent = next === "dark" ? "Light mode" : "Dark mode";
};

document.getElementById("file-loader").addEventListener("change", async (ev) => {
  const files = Array.from(ev.target.files || []);
  if (!files.length) return;
  const loaded = [];
  for (const f of files) {
    const parsed = JSON.parse(await f.text());
    if (parsed.reports) loaded.push(...parsed.reports);
    else if (parsed.manifest) loaded.push(parsed);
  }
  if (loaded.length) {
    BUNDLE = { reports: loaded, diff: null };
    initFromBundle();
  }
});

// Highlight active section in left table of contents on scroll
const tocLinks = Array.from(document.querySelectorAll("nav.toc a"));
const sections = tocLinks.map(a => document.querySelector(a.getAttribute("href"))).filter(Boolean);
if ("IntersectionObserver" in window && sections.length) {
  const obs = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        tocLinks.forEach(a => a.classList.toggle("active", a.getAttribute("href") === `#${entry.target.id}`));
      }
    });
  }, { rootMargin: "-20% 0px -65% 0px" });
  sections.forEach(sec => obs.observe(sec));
}

loadInitialBundle();
</script>
</body>
</html>
"""
