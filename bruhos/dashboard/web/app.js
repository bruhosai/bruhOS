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
const compareIds = new Set();

function renderCompare() {
  const panel = $("compare");
  const chosen = episodes.filter((ep) => compareIds.has(ep.episode_id));
  panel.replaceChildren();
  panel.hidden = !chosen.length;
  if (!chosen.length) return;
  if (chosen.length === 1) {
    panel.append(node("p", "Select one more episode to compare.", "compare-hint mono"));
    return;
  }
  const table = node("table", "", "compare-table");
  const head = node("tr", "");
  head.append(node("th", "Field"));
  for (const ep of chosen) head.append(node("th", ep.episode_id));
  table.append(head);
  for (const [label, value] of [
    ["Instruction", (ep) => ep.instruction],
    ["Body", (ep) => ep.body],
    ["Brain", (ep) => ep.brain],
    ["Result", (ep) => ep.end_reason],
    ["Steps", (ep) => String(ep.n_steps)],
    ["Recoveries", (ep) => String(ep.recoveries)],
    ["Verified", (ep) => (ep.verified ? "Yes" : "No")],
  ]) {
    const row = node("tr", "");
    row.append(node("th", label));
    for (const ep of chosen) row.append(node("td", value(ep)));
    table.append(row);
  }
  const clear = node("button", "Clear comparison", "compare-clear");
  clear.type = "button";
  clear.addEventListener("click", () => {
    compareIds.clear();
    for (const box of document.querySelectorAll(".compare-toggle input"))
      box.checked = false, box.disabled = false;
    renderCompare();
  });
  panel.append(node("h3", "Episode comparison"), table, clear);
}
function renderEpisodes() {
  const filtered = episodes.filter(
    (ep) =>
      selected === "all" ||
      (selected === "completed" ? ep.success : !ep.success),
  );
  for (const id of compareIds)
    if (!episodes.some((ep) => ep.episode_id === id)) compareIds.delete(id);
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
    const toggle = node("label", "", "compare-toggle mono");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = compareIds.has(ep.episode_id);
    box.disabled = !box.checked && compareIds.size >= 2;
    box.addEventListener("change", () => {
      if (box.checked) compareIds.add(ep.episode_id);
      else compareIds.delete(ep.episode_id);
      for (const other of document.querySelectorAll(".compare-toggle input"))
        other.disabled = !other.checked && compareIds.size >= 2;
      renderCompare();
    });
    toggle.append(box, document.createTextNode(" Compare (pick up to 2)"));
    body.append(toggle);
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
async function update() {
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
      renderCompare();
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
