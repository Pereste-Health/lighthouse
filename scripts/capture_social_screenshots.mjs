#!/usr/bin/env node
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPORT_HTML = path.join(ROOT, "runs", "lighthouse_report.html");
const OUT_DIR = path.join(ROOT, "runs", "social");
const PORT = 9345;

async function waitForPage(port, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const list = await res.json();
        const page = list.find((t) => t.type === "page" && t.webSocketDebuggerUrl);
        if (page) return page.webSocketDebuggerUrl;
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 150));
  }
  throw new Error("Timed out waiting for headless Chrome DevTools");
}

function connectCDP(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let nextId = 1;
    const pending = new Map();
    ws.addEventListener("open", () => {
      resolve({
        send(method, params = {}) {
          const id = nextId++;
          return new Promise((res, rej) => {
            pending.set(id, { res, rej });
            ws.send(JSON.stringify({ id, method, params }));
          });
        },
        close() {
          ws.close();
        },
      });
    });
    ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) {
        const { res, rej } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) rej(new Error(msg.error.message));
        else res(msg.result);
      }
    });
    ws.addEventListener("error", reject);
  });
}

async function captureClip(cdp, outPath, selector, pad = 14) {
  const boxRes = await cdp.send("Runtime.evaluate", {
    returnByValue: true,
    expression: `(() => {
      const el = document.querySelector(${JSON.stringify(selector)});
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.left + window.scrollX, y: r.top + window.scrollY, width: r.width, height: r.height };
    })()`,
  });
  const b = boxRes.result.value;
  if (!b) throw new Error(`Missing element ${selector}`);
  const clip = {
    x: Math.max(0, b.x - pad),
    y: Math.max(0, b.y - pad),
    width: b.width + pad * 2,
    height: b.height + pad * 2,
    scale: 1,
  };
  const { data } = await cdp.send("Page.captureScreenshot", {
    format: "png",
    clip,
    captureBeyondViewport: true,
  });
  fs.writeFileSync(outPath, Buffer.from(data, "base64"));
  console.log(`Saved ${outPath} (${Math.round(clip.width)}x${Math.round(clip.height)} @2x)`);
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const chrome = spawn(
    CHROME,
    [
      "--headless=new",
      `--remote-debugging-port=${PORT}`,
      "--window-size=1320,900",
      "--hide-scrollbars",
      "--no-first-run",
      "--no-default-browser-check",
      `file://${REPORT_HTML}`,
    ],
    { stdio: "ignore" }
  );

  let cdp;
  try {
    const wsUrl = await waitForPage(PORT);
    cdp = await connectCDP(wsUrl);
    await cdp.send("Page.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width: 1320,
      height: 1400,
      deviceScaleFactor: 2,
      mobile: false,
    });
    await new Promise((r) => setTimeout(r, 900));

    // 1. Light Pereste Research Article Hero + Top-Down Lighthouse + Expanded Comp-2 Pass/Fail Ledger
    await cdp.send("Runtime.evaluate", {
      expression: `(() => {
        document.documentElement.setAttribute("data-theme", "light");
        window.scrollTo(0, 0);
      })()`,
    });
    await new Promise((r) => setTimeout(r, 400));
    const heroClip = await cdp.send("Runtime.evaluate", {
      returnByValue: true,
      expression: `(() => {
        const ledger = document.getElementById("clinical-ledger").getBoundingClientRect();
        return { x: 0, y: 0, width: 1320, height: Math.min(1760, Math.ceil(ledger.bottom + 24)) };
      })()`,
    });
    const h1 = heroClip.result.value;
    const shot1 = await cdp.send("Page.captureScreenshot", {
      format: "png",
      clip: { ...h1, scale: 1 },
      captureBeyondViewport: true,
    });
    fs.writeFileSync(path.join(OUT_DIR, "01_polar_map_light.png"), Buffer.from(shot1.data, "base64"));
    console.log(`Saved 01_polar_map_light.png (${h1.width}x${h1.height} @2x)`);

    // 2. Dark Mode + Compare Both: Hidden knowledge (50%) expanded inline
    await cdp.send("Runtime.evaluate", {
      expression: `(() => {
        document.getElementById("theme-toggle").click();
        document.getElementById("diff-toggle").click();
        const rowBtn = document.querySelector("#ledger-row-knowledge_readout_gap .ledger-trigger");
        if (rowBtn) rowBtn.click();
        window.scrollTo(0, 0);
      })()`,
    });
    await new Promise((r) => setTimeout(r, 450));
    const darkClip = await cdp.send("Runtime.evaluate", {
      returnByValue: true,
      expression: `(() => {
        const row = document.getElementById("ledger-row-knowledge_readout_gap").getBoundingClientRect();
        return { x: 0, y: 0, width: 1320, height: Math.min(1820, Math.ceil(row.bottom + 28)) };
      })()`,
    });
    const h2 = darkClip.result.value;
    const shot2 = await cdp.send("Page.captureScreenshot", {
      format: "png",
      clip: { ...h2, scale: 1 },
      captureBeyondViewport: true,
    });
    fs.writeFileSync(path.join(OUT_DIR, "02_dark_nautical_readout_gap.png"), Buffer.from(shot2.data, "base64"));
    console.log(`Saved 02_dark_nautical_readout_gap.png (${h2.width}x${h2.height} @2x)`);

    // 3. Light Pereste: Follow-up pushback section
    await cdp.send("Runtime.evaluate", {
      expression: `(() => {
        document.getElementById("theme-toggle").click();
        document.getElementById("diff-toggle").click();
      })()`,
    });
    await new Promise((r) => setTimeout(r, 350));
    await captureClip(cdp, path.join(OUT_DIR, "03_multiturn_and_honest_monitor.png"), "#pushback", 18);

    // 4. Light Pereste: Error detection section
    await captureClip(cdp, path.join(OUT_DIR, "04_ten_axis_mechanistic_table.png"), "#error-detection", 18);
  } finally {
    if (cdp) cdp.close();
    chrome.kill("SIGKILL");
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
