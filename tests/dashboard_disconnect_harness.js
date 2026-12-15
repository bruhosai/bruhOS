// Exercises app.js poll cycle: empty success -> disconnect -> reconnect.
const fs = require("fs");
const path = require("path");
function el(tag = "div") {
  return {
    tag, children: [], textContent: "", className: "",
    classList: { _s: new Set(), add(c) { this._s.add(c); }, remove(c) { this._s.delete(c); } },
    lastElementChild: { textContent: "" },
    append(...c) { this.children.push(...c); },
    replaceChildren(...c) { this.children = [...c]; },
    setAttribute() {}, addEventListener() {},
  };
}
const els = {};
for (const id of ["connection", "mode", "version", "total", "episode-label",
                  "verified", "verified-label", "refresh", "episodes"]) els[id] = el();
global.document = {
  getElementById: (id) => els[id],
  createElement: (t) => el(t),
  querySelectorAll: () => [],
};
let call = 0, timer = null;
global.fetch = async () => {
  call++;
  if (call === 2) throw new Error("down");
  return { ok: true, json: async () => ({ version: "0", episodes: [], skipped: 0 }) };
};
global.setTimeout = (fn) => { timer = fn; };
eval(fs.readFileSync(path.join(__dirname, "..", "bruhos", "dashboard", "web", "app.js"), "utf8"));
const listText = () => els.episodes.children.map((c) => c.textContent).join(" ");
(async () => {
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  if (!listText().includes("No robot activity yet")) throw new Error("empty state missing: " + listText());
  await timer(); // disconnect
  if (els.refresh.textContent !== "WAITING FOR TRACE CONSOLE") throw new Error("refresh: " + els.refresh.textContent);
  if (!listText().includes("unavailable"))
    throw new Error("disconnected console still claims no activity: " + listText());
  await timer(); // reconnect, still empty
  if (!listText().includes("No robot activity yet"))
    throw new Error("empty state not restored after reconnect: " + listText());
  console.log("ok");
})().catch((e) => { console.error(e.message); process.exit(1); });
