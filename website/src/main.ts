import "@fontsource/instrument-sans/400.css";
import "@fontsource/instrument-sans/500.css";
import "@fontsource/jetbrains-mono/400.css";
import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { tally, dotStrip, type Case } from "./draw";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREF_KEY = "study-016-bench";
const APP_CLAIM: Record<string, string> = { "gdrive-templates": "C11", "github-templates": "C12" };

interface Bench { app: string; seed: number; compare: string }
let state: Bench = { app: "gdrive-templates", seed: 1000, compare: "" };
let data: StudyData;
let cases: Case[] = [];
let walk: Playback | undefined;

const key = (c: Case) => `${c.app}:${c.seed}`;
const find = (k: string) => cases.find((c) => key(c) === k);
const current = () => cases.find((c) => c.app === state.app && c.seed === state.seed) ?? cases[0];
const ofApp = (a: string) => cases.filter((c) => c.app === a);

function factRows(c: Case): [string, string][] {
  const d = c.display;
  return [
    ["Policies in the store", d.total],
    ["Mean slice, scope key", d.slice_scope],
    ["Mean slice, action key", d.slice_action],
    ["Cut, action key against scope key", d.reduction],
    ["Kept share of linked policies, action key", d.retention],
    ["Decisions matching unsliced, scope key", `${d.agree_scope} of ${d.requests}`],
    ["Decisions matching unsliced, action key", `${d.agree_action} of ${d.requests}`],
  ];
}

function renderCases(): void {
  document.querySelectorAll<HTMLButtonElement>("[data-app]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.app === state.app)));
  const list = document.querySelector<HTMLElement>("#cases")!;
  list.replaceChildren(...ofApp(state.app).map((c) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(c.seed);
    b.setAttribute("aria-pressed", String(c.seed === state.seed));
    b.innerHTML = `<span class="mono">Seed ${c.display.seed}</span><span class="cut">cut ${c.display.reduction}</span>`;
    b.addEventListener("click", () => { walk?.pause(); select(c.app, c.seed); });
    li.append(b);
    return li;
  }));
}

function renderSheet(): void {
  const c = current();
  document.querySelector("#case-title")!.textContent = `${c.app}, seed ${c.display.seed}`;
  document.querySelector("#case-tally")!.innerHTML = tally(c);
  const dl = document.querySelector<HTMLElement>("#case-facts")!;
  dl.replaceChildren(...factRows(c).flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v; dd.className = "mono";
    return [dt, dd];
  }));
  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  const others = cases.filter((o) => key(o) !== key(c));
  if (!find(state.compare) || state.compare === key(c)) state.compare = key(others.find((o) => o.app !== c.app && o.seed === c.seed) ?? others[0]);
  sel.replaceChildren(...others.map((o) => new Option(`${o.app}, seed ${o.display.seed}`, key(o), false, key(o) === state.compare)));
  const other = find(state.compare)!;
  const table = document.querySelector<HTMLTableElement>("#compare-table")!;
  const head = `<caption>Saved numbers side by side</caption><thead><tr><th scope="col">Measure</th><th scope="col">${c.app}, seed ${c.display.seed}</th><th scope="col">${other.app}, seed ${other.display.seed}</th></tr></thead>`;
  const a = factRows(c), b = factRows(other);
  table.innerHTML = head + "<tbody>" + a.map(([k, v], i) => `<tr><th scope="row">${k}</th><td class="mono">${v}</td><td class="mono">${b[i][1]}</td></tr>`).join("") + "</tbody>";
  document.querySelector("#chart")!.innerHTML = dotStrip(cases, key(c), data.apps as { app: string; mean_reduction: number }[], data.target_lower_bound as number);
}

function select(appName: string, seed: number): void {
  state = { ...state, app: appName, seed };
  writePrefs(PREF_KEY, state);
  renderCases();
  renderSheet();
}

function render(d: StudyData): void {
  data = d;
  cases = d.cases as Case[];
  const saved = readPrefs<Bench>(PREF_KEY, state);
  if (cases.some((c) => c.app === saved.app && c.seed === saved.seed)) state = { ...saved, compare: typeof saved.compare === "string" ? saved.compare : "" };
  document.querySelector("#lead-tally")!.innerHTML = tally(cases.find((c) => c.app === "gdrive-templates" && c.seed === 1000)!);
  document.querySelector<HTMLElement>("#claim-list")!.replaceChildren(...d.claims.map((c) => {
    const li = document.createElement("li");
    li.innerHTML = `<span class="mono">${c.id}</span> `;
    li.append(c.text);
    return li;
  }));
  renderCases();
  renderSheet();
}

function wire(): void {
  document.querySelectorAll<HTMLButtonElement>("[data-app]").forEach((b) => b.addEventListener("click", () => {
    walk?.pause();
    const first = ofApp(b.dataset.app!)[0];
    select(first.app, first.seed);
  }));
  document.querySelector<HTMLSelectElement>("#compare")!.addEventListener("change", (e) => {
    state.compare = (e.target as HTMLSelectElement).value;
    writePrefs(PREF_KEY, state);
    renderSheet();
  });
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const hideWalk = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; };
  hideWalk();
  reducedMotion.addEventListener("change", hideWalk);
  walk = new Playback(10, 900, (i) => { const c = ofApp(state.app)[i]; select(c.app, c.seed); }, (s) => {
    playstate.textContent = s;
    pause.disabled = s !== "playing";
  });
  play.addEventListener("click", () => { walk!.reset(); walk!.play(); });
  pause.addEventListener("click", () => walk!.pause());
  document.querySelector("#export")!.addEventListener("click", () => {
    const c = current(), o = find(state.compare)!;
    const strip = (x: Case) => ({ ...x.display, app: x.app, seed: x.seed });
    downloadJson(`case-note-${c.app}-${c.seed}.json`, { kind: "case-note", run: data.run, case: strip(c), compare: strip(o) }, data, [APP_CLAIM[c.app], APP_CLAIM[o.app], "C4"].filter((v, i, a) => a.indexOf(v) === i));
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

wire();
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
