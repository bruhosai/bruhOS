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
const commandPalette = $("command-palette");
const commandSearch = $("command-search");
const commandList = $("command-list");
const setEpisodeDetailsOpen = (open) => {
  for (const detail of document.querySelectorAll(".episode")) detail.open = open;
};
const commands = [
  { label: "Refresh episodes now", hint: "Fetch the latest local traces", run: () => update() },
  { label: "Show all episodes", hint: "Clear the status filter", run: () => document.querySelector('[data-filter="all"]').click() },
  { label: "Show completed episodes", hint: "Filter to completed skills", run: () => document.querySelector('[data-filter="completed"]').click() },
  { label: "Show stopped / failed episodes", hint: "Filter to stopped or failed skills", run: () => document.querySelector('[data-filter="other"]').click() },
  { label: "Expand all episode details", hint: "Open every visible trace", run: () => setEpisodeDetailsOpen(true) },
  { label: "Collapse all episode details", hint: "Close every visible trace", run: () => setEpisodeDetailsOpen(false) },
  { label: "Jump to robot activity", hint: "Scroll to the episode list", run: () => $("activity").scrollIntoView() },
  { label: "Jump to top", hint: "Scroll to the top of the console", run: () => window.scrollTo({ top: 0 }) },
];
let visibleCommands = commands;
let activeCommand = 0;
function renderCommands() {
  const query = commandSearch.value.trim().toLowerCase();
  visibleCommands = commands.filter((command) =>
    `${command.label} ${command.hint}`.toLowerCase().includes(query),
  );
  activeCommand = Math.min(activeCommand, Math.max(visibleCommands.length - 1, 0));
  commandList.replaceChildren();
  if (!visibleCommands.length) {
    commandList.append(node("div", "No commands match.", "command-empty"));
    return;
  }
  visibleCommands.forEach((command, index) => {
    const option = node("button", "", "command-option");
    option.type = "button";
    option.setAttribute("role", "option");
    option.setAttribute("aria-selected", String(index === activeCommand));
    option.append(node("span", command.label), node("small", command.hint));
    option.addEventListener("mouseenter", () => {
      activeCommand = index;
      renderCommands();
    });
    option.addEventListener("click", () => runCommand(index));
    commandList.append(option);
  });
}
function runCommand(index = activeCommand) {
  const command = visibleCommands[index];
  if (!command) return;
  commandPalette.close();
  command.run();
}
function openCommandPalette() {
  commandSearch.value = "";
  activeCommand = 0;
  renderCommands();
  if (!commandPalette.open) commandPalette.showModal();
  commandSearch.focus();
}
$("command-open").addEventListener("click", openCommandPalette);
commandSearch.addEventListener("input", () => {
  activeCommand = 0;
  renderCommands();
});
commandPalette.addEventListener("keydown", (event) => {
  if (event.key === "ArrowDown" || event.key === "ArrowUp") {
    event.preventDefault();
    if (!visibleCommands.length) return;
    const step = event.key === "ArrowDown" ? 1 : -1;
    activeCommand =
      (activeCommand + step + visibleCommands.length) % visibleCommands.length;
    renderCommands();
  } else if (event.key === "Enter") {
    event.preventDefault();
    runCommand();
  }
});
commandPalette.addEventListener("click", (event) => {
  if (event.target === commandPalette) commandPalette.close();
});
document.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    if (commandPalette.open) commandPalette.close();
    else openCommandPalette();
  }
});
poll();
