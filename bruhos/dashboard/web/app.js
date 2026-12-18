"use strict";
const $ = (id) => document.getElementById(id);
const node = (tag, text, className) => {
  const element = document.createElement(tag);
  element.textContent = text;
  if (className) element.className = className;
  return element;
};
let episodes = [];
let selected = "all";
let lastEpisodes = "";
let imported = false;
function renderEpisodes() {
  const filtered = episodes.filter(
    (ep) =>
      selected === "all" ||
      (selected === "completed" ? ep.success : !ep.success),
  );
  const list = $("episodes");
  list.replaceChildren();
  if (!filtered.length) {
    list.append(
      node(
        "div",
        episodes.length
          ? "No episodes match this filter."
          : "No robot activity yet. Completed skills will appear here.",
        "empty",
      ),
    );
    return;
  }
  for (const ep of filtered) {
    const detail = node("details", "", "episode");
    const summary = node("summary", "");
    const icon = node("span", ep.success ? "✳" : "↻", "episode-icon");
    icon.setAttribute("aria-hidden", "true");
    const title = node("div", "");
    title.append(
      node("div", ep.instruction, "episode-title"),
      node(
        "div",
        `${ep.body} · ${ep.n_steps} skill ${ep.n_steps === 1 ? "step" : "steps"}`,
        "episode-meta mono",
      ),
    );
    const result = node("div", "", "result");
    result.append(
      node(
        "span",
        ep.success ? "Completed" : "Stopped / failed",
        "result-status",
      ),
      node(
        "span",
        ep.verified ? "✓ Trace verified" : "Trace unverified",
        ep.verified ? "verified mono" : "unverified mono",
      ),
    );
    summary.append(icon, title, result);
    const body = node("div", "", "detail");
    const dl = node("dl", "");
    for (const [label, value] of [
      ["Episode", ep.episode_id],
      ["Brain", ep.brain],
      ["Result", ep.end_reason],
      ["Recoveries", String(ep.recoveries)],
      ["Trace root", ep.trace_root],
    ]) {
      dl.append(
        node("dt", label),
        node("dd", value, label === "Trace root" ? "hash" : ""),
      );
    }
    body.append(dl);
    detail.append(summary, body);
    list.append(detail);
  }
}
for (const button of document.querySelectorAll("[data-filter]")) {
  button.addEventListener("click", () => {
    selected = button.dataset.filter;
    for (const other of document.querySelectorAll("[data-filter]"))
      other.setAttribute("aria-pressed", String(other === button));
    renderEpisodes();
  });
}

const MAX_IMPORT_BYTES = 5 * 1024 * 1024;
function importedEpisodes(data) {
  const list = Array.isArray(data)
    ? data
    : Array.isArray(data?.episodes)
      ? data.episodes
      : data && typeof data === "object"
        ? [data]
        : [];
  return list
    .filter((ep) => ep && typeof ep === "object" && !Array.isArray(ep))
    .slice(0, 500)
    .map((ep) => ({
      instruction: String(ep.instruction ?? "Imported episode"),
      body: String(ep.body ?? "—"),
      brain: String(ep.brain ?? "—"),
      end_reason: String(ep.end_reason ?? "—"),
      episode_id: String(ep.episode_id ?? "—"),
      trace_root: String(ep.trace_root ?? "—"),
      n_steps: Number.isFinite(ep.n_steps) ? ep.n_steps : 0,
      recoveries: Number.isFinite(ep.recoveries) ? ep.recoveries : 0,
      success: ep.success === true,
      // An imported file cannot prove its own trace; never trust its flag.
      verified: false,
    }));
}
async function importFile(file) {
  const status = $("import-status");
  if (!file) return;
  if (file.size > MAX_IMPORT_BYTES) {
    status.textContent = "Import failed: file is larger than 5 MB.";
    return;
  }
  try {
    const parsed = importedEpisodes(JSON.parse(await file.text()));
    if (!parsed.length) throw new Error("No episodes in file");
    imported = true;
    episodes = parsed;
    lastEpisodes = JSON.stringify(parsed);
    $("total").textContent = parsed.length;
    $("episode-label").textContent =
      parsed.length === 1 ? "imported episode" : "imported episodes";
    $("verified").textContent = 0;
    $("verified-label").textContent = "traces verified";
    $("refresh").textContent = "IMPORTED FILE · LOCAL VIEW";
    status.textContent =
      `Imported ${parsed.length} episode${parsed.length === 1 ? "" : "s"} ` +
      `from ${file.name} locally. Reload to return to live local episodes.`;
    renderEpisodes();
  } catch {
    status.textContent =
      "Import failed: choose a JSON episode, episode list, or {episodes: [...]} file.";
  }
}
const dropZone = $("drop-zone");
for (const type of ["dragover", "drop"])
  window.addEventListener(type, (event) => event.preventDefault());
dropZone.addEventListener("dragover", (event) => {
  if (event.dataTransfer?.types.includes("Files"))
    dropZone.classList.add("drop-active");
});
dropZone.addEventListener("dragleave", (event) => {
  if (!dropZone.contains(event.relatedTarget))
    dropZone.classList.remove("drop-active");
});
dropZone.addEventListener("drop", (event) => {
  dropZone.classList.remove("drop-active");
  importFile(event.dataTransfer?.files?.[0]);
});
$("import-file").addEventListener("change", (event) => {
  importFile(event.target.files?.[0]);
  event.target.value = "";
});
async function update() {
  if (imported) return;
  try {
    const response = await fetch("/status", {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) throw new Error("Status unavailable");
    const data = await response.json();
    $("connection").classList.remove("offline");
    $("connection").lastElementChild.textContent = "Trace console connected";
    $("mode").textContent = "SAVED EPISODES · READ ONLY";
    $("version").textContent = `bruhOS ${data.version}`;
    $("total").textContent = data.episodes.length;
    $("episode-label").textContent =
      data.episodes.length === 1 ? "recent episode" : "recent episodes";
    const verifiedCount = data.episodes.filter((ep) => ep.verified).length;
    $("verified").textContent = verifiedCount;
    $("verified-label").textContent = verifiedCount === 1
      ? "trace verified" : "traces verified";
    $("refresh").textContent = data.skipped
      ? `UPDATED JUST NOW · ${data.skipped} UNREADABLE EPISODES SKIPPED`
      : "LOCAL DATA · UPDATED JUST NOW";
    const serialized = JSON.stringify(data.episodes);
    if (serialized !== lastEpisodes) {
      lastEpisodes = serialized;
      episodes = data.episodes;
      renderEpisodes();
    }
  } catch {
    $("connection").classList.add("offline");
    $("connection").lastElementChild.textContent = "Trace console disconnected";
    $("refresh").textContent = episodes.length
      ? "SHOWING LAST RECEIVED DATA"
      : "WAITING FOR TRACE CONSOLE";
    if (!lastEpisodes)
      $("episodes").replaceChildren(
        node(
          "div",
          "The trace console is unavailable. This page will reconnect automatically.",
          "empty",
        ),
      );
  }
}
async function poll() {
  await update();
  setTimeout(poll, 2000);
}
poll();
