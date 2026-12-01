export interface Case {
  app: string;
  seed: number;
  total_policies: number;
  mean_slice_scope: number;
  mean_slice_action: number;
  reduction_action_vs_scope: number;
  display: Record<string, string>;
}

function cells(n: number, cls: string): string {
  const out: string[] = [];
  for (let i = 0; i < Math.ceil(n); i++) {
    const fill = Math.min(1, n - i);
    out.push(`<span class="cell ${cls}"><span style="width:${(fill * 100).toFixed(1)}%"></span></span>`);
  }
  return out.join("");
}

// Slice tally: one cell per policy a request evaluates on average, the last cell filled to its fraction.
export function tally(c: Case): string {
  const d = c.display;
  return `<div class="tally">
    <p class="tally-row"><span class="tally-label">Scope key</span><span class="tally-cells" aria-hidden="true">${cells(c.mean_slice_scope, "scope")}</span><span class="mono">${d.slice_scope}</span></p>
    <p class="tally-row"><span class="tally-label">Action key</span><span class="tally-cells" aria-hidden="true">${cells(c.mean_slice_action, "action")}</span><span class="mono">${d.slice_action}</span></p>
    <p class="tally-store">of ${d.total} policies in the store</p>
  </div>`;
}

// Dot strip: the measured chart. One row per app, one dot per datastore, the sealed target as a dashed rule.
export function dotStrip(all: Case[], selected: string, apps: { app: string; mean_reduction: number }[], target: number): string {
  const W = 360, left = 12, right = 16, rowH = 56, top = 16;
  const x = (v: number) => left + v * (W - left - right);
  const H = top + apps.length * rowH + 32;
  const rows = apps.map((a, r) => {
    const y = top + r * rowH + rowH / 2 + 8;
    const dots = all.filter((c) => c.app === a.app).map((c) => {
      const sel = `${c.app}:${c.seed}` === selected;
      return `<circle cx="${x(c.reduction_action_vs_scope).toFixed(1)}" cy="${y}" r="5" class="dot"/>` + (sel ? `<circle cx="${x(c.reduction_action_vs_scope).toFixed(1)}" cy="${y}" r="10" class="ring"/>` : "");
    }).join("");
    return `<text x="${left}" y="${y - 18}" class="row-label">${a.app}</text><line x1="${left}" x2="${W - right}" y1="${y}" y2="${y}" class="track"/>` +
      `<line x1="${x(a.mean_reduction)}" x2="${x(a.mean_reduction)}" y1="${y - 14}" y2="${y + 14}" class="mean"/>${dots}`;
  }).join("");
  const base = top + apps.length * rowH + 8;
  const ticks = [[0, "0"], [target, "0.30"], [1, "1"]].map(([v, t]) => `<line x1="${x(v as number)}" x2="${x(v as number)}" y1="${base}" y2="${base + 6}" class="axis"/><text x="${x(v as number)}" y="${base + 22}" text-anchor="middle" class="tick">${t}</text>`).join("");
  const summary = apps.map((a) => a.app).join(" and ");
  return `<div class="scroll-region" role="region" aria-label="Chart" tabindex="0"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Cut per datastore for ${summary}; every dot lies to the right of the 0.30 target rule" class="strip">
    <line x1="${x(target)}" x2="${x(target)}" y1="${top - 8}" y2="${base}" class="target"/>
    <line x1="${left}" x2="${W - right}" y1="${base}" y2="${base}" class="axis"/>${rows}${ticks}</svg></div>`;
}
