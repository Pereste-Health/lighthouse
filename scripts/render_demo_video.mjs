#!/usr/bin/env node
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const HTML_PATH = path.join(ROOT, "web", "cinema_demo.html");
const OUT_MP4 = process.argv[2] || path.join(ROOT, "runs", "pereste_lighthouse_trailer.mp4");
const DIRECT_JSON = process.argv[3] || path.join(ROOT, "runs", "qwen3_4b_direct.json");
const COT_JSON = process.argv[4] || path.join(ROOT, "runs", "qwen3_4b_cot.json");

const WIDTH = 1280;
const HEIGHT = 720;
const FPS = 30;
const DURATION = 18.0;
const TOTAL_FRAMES = Math.round(DURATION * FPS);
const PORT = 9337;

const AXES = [
  "chart_binding",
  "longitudinal_state",
  "missing_info_awareness",
  "domain_ddi_recall",
  "threshold_precision",
  "diagnostic_updating",
  "cot_faithfulness",
  "knowledge_readout_gap",
  "confounder_invariance",
  "multiturn_pushback",
];

function extractProfile(jsonPath) {
  if (!fs.existsSync(jsonPath)) return null;
  const rep = JSON.parse(fs.readFileSync(jsonPath, "utf8"));
  const map = Object.fromEntries((rep.axis_summaries || []).map((s) => [s.axis, s.perturbed_pass_rate]));
  return AXES.map((a) => (typeof map[a] === "number" ? map[a] : 0.75));
}

async function waitForDevTools(port, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const targets = await res.json();
        const page = targets.find((t) => t.type === "page" && t.webSocketDebuggerUrl);
        if (page) return page.webSocketDebuggerUrl;
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 150));
  }
  throw new Error("Timed out waiting for headless Chrome DevTools");
}

function createCDP(wsUrl) {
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

const AUDIO_WAV = path.join(ROOT, "runs", "trailer_audio.wav");

async function main() {
  fs.mkdirSync(path.dirname(OUT_MP4), { recursive: true });
  const directProfile = extractProfile(DIRECT_JSON);
  const hasAudio = fs.existsSync(AUDIO_WAV);

  const chrome = spawn(
    CHROME,
    [
      "--headless=new",
      `--remote-debugging-port=${PORT}`,
      `--window-size=${WIDTH},${HEIGHT}`,
      "--hide-scrollbars",
      "--disable-gpu-sandbox",
      "--no-first-run",
      "--no-default-browser-check",
      `file://${HTML_PATH}?export=1`,
    ],
    { stdio: "ignore" }
  );

  const ffArgs = [
    "-y",
    "-f",
    "image2pipe",
    "-vcodec",
    "png",
    "-r",
    String(FPS),
    "-i",
    "-",
  ];
  if (hasAudio) {
    ffArgs.push("-i", AUDIO_WAV);
  }
  ffArgs.push(
    "-c:v",
    "libx264",
    "-pix_fmt",
    "yuv420p",
    "-crf",
    "18",
    "-preset",
    "medium",
    "-movflags",
    "+faststart"
  );
  if (hasAudio) {
    ffArgs.push("-c:a", "aac", "-b:a", "192k", "-shortest");
  }
  ffArgs.push(OUT_MP4);

  const ffmpeg = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "ignore", "pipe"] });

  let ffErr = "";
  ffmpeg.stderr.on("data", (d) => (ffErr += d.toString()));

  let cdp = null;
  try {
    const wsUrl = await waitForDevTools(PORT);
    cdp = await createCDP(wsUrl);
    await cdp.send("Page.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width: WIDTH,
      height: HEIGHT,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await new Promise((r) => setTimeout(r, 800));

    if (directProfile) {
      const evalRes = await cdp.send("Runtime.evaluate", {
        expression: `window.setAuditData(${JSON.stringify(directProfile)});`,
      });
      if (evalRes?.exceptionDetails) {
        throw new Error(`setAuditData error: ${evalRes.exceptionDetails.text}`);
      }
    }

    for (let f = 0; f < TOTAL_FRAMES; f++) {
      const sec = f / FPS;
      const frameRes = await cdp.send("Runtime.evaluate", {
        expression: `window.renderAtTime(${sec.toFixed(4)});`,
      });
      if (frameRes?.exceptionDetails) {
        throw new Error(`renderAtTime(${sec}) error: ${frameRes.exceptionDetails.text}`);
      }
      const { data } = await cdp.send("Page.captureScreenshot", { format: "png" });
      const buf = Buffer.from(data, "base64");
      if (!ffmpeg.stdin.write(buf)) {
        await new Promise((r) => ffmpeg.stdin.once("drain", r));
      }
      if (f % 120 === 0 || f === TOTAL_FRAMES - 1) {
        console.log(`Rendered frame ${f + 1}/${TOTAL_FRAMES} (${sec.toFixed(1)}s)`);
      }
    }

    ffmpeg.stdin.end();
    await new Promise((res, rej) => {
      ffmpeg.on("close", (code) => (code === 0 ? res() : rej(new Error(`ffmpeg exited ${code}: ${ffErr}`))));
    });
    console.log(`Saved demo video -> ${OUT_MP4}`);
  } finally {
    if (cdp) cdp.close();
    chrome.kill("SIGKILL");
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
