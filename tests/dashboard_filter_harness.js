// Repro: filter click before first /status response / after failed first load.
const fs = require("fs");
const path = require("path");
function el(tag = "div") {
  return {
    tag, children: [], textContent: "", className: "", dataset: {}, listeners: {},
    classList: { _s: new Set(), add(c) { this._s.add(c); }, remove(c) { this._s.delete(c); } },
    lastElementChild: { textContent: "" },
    append(...c) { this.children.push(...c); },
    replaceChildren(...c) { this.children = [...c]; },
    setAttribute() {},
    addEventListener(ev, fn) { this.listeners[ev] = fn; },
    click() { this.listeners.click(); },
  };
}
const els = {};
for (const id of ["connection", "mode", "version", "total", "episode-label",
                  "verified", "verified-label", "refresh", "episodes"]) els[id] = el();
els.episodes.children = [Object.assign(el(), { textContent: "Connecting to the trace console…" })];
const buttons = ["all", "completed", "other"].map((f) => {
  const b = el("button"); b.dataset.filter = f; return b;
});
global.document = {
  getElementById: (id) => els[id],
  createElement: (t) => el(t),
  querySelectorAll: () => buttons,
};
let call = 0, timer = null, rejectFetch = null;
global.fetch = () => {
  call++;
  if (call === 1) return new Promise((_, rej) => { rejectFetch = rej; });
  return Promise.resolve({ ok: true, json: async () => ({ version: "0", episodes: [], skipped: 0 }) });
};
global.setTimeout = (fn) => { timer = fn; };
eval(fs.readFileSync(path.join(__dirname, "..", "bruhos", "dashboard", "web", "app.js"), "utf8"));
const listText = () => els.episodes.children.map((c) => c.textContent).join(" ");
const flush = async () => { await new Promise((r) => setImmediate(r)); await new Promise((r) => setImmediate(r)); };
(async () => {
  // 1. Still connecting (first fetch pending): click Completed.
  buttons[1].click();
  console.log("while connecting, after filter click:", JSON.stringify(listText()));
  if (listText().includes("No robot activity yet"))
    throw new Error("BUG: claims no activity before first /status response");
  // 2. First fetch fails: console unavailable; click All.
  rejectFetch(new Error("down"));
  await flush();
  console.log("after failed first load:", JSON.stringify(listText()));
  buttons[0].click();
  console.log("after filter click while disconnected:", JSON.stringify(listText()));
  if (listText().includes("No robot activity yet"))
    throw new Error("BUG: claims no activity while disconnected with no data");
  if (!listText().includes("unavailable"))
    throw new Error("expected unavailable message, got: " + listText());
  // 3. Reconnect with genuinely empty console: no-activity claim is correct.
  await timer();
  await flush();
  console.log("after empty success:", JSON.stringify(listText()));
  if (!listText().includes("No robot activity yet"))
    throw new Error("empty state missing after empty success: " + listText());
  console.log("ok");
})().catch((e) => { console.error(e.message); process.exit(1); });
