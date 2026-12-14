// Theme for diagram-pro. Dark palette, one colour per role.
// Do not change fontFamily or fontSize: Mermaid uses them to measure text.

export const tokens = {
  bg: '#0B1220', group: '#131C31', border: '#2A3A5C',
  text: '#E6EDF7', muted: '#8FA3C4',
  client: '#4C8DFF', service: '#A78BFA', data: '#2DD4BF',
  warn: '#FBBF24', danger: '#F87171', neutral: '#5B6F93'
};

export const mermaidConfig = {
  startOnLoad: false,
  theme: 'base',
  fontFamily: '"anthropic-sans", sans-serif',
  themeVariables: {
    darkMode: true,
    fontSize: '13px',
    fontFamily: '"anthropic-sans", sans-serif',
    lineColor: tokens.muted,
    textColor: tokens.text,
    primaryTextColor: tokens.text,
    clusterBkg: tokens.bg,
    clusterBorder: tokens.neutral,
    titleColor: tokens.text,
    // Non-flowchart types (seq, class, er, state, sankey) take their colours from these.
    primaryColor: '#17294A', primaryBorderColor: tokens.client, secondaryColor: '#2A2650', tertiaryColor: tokens.group,
    mainBkg: '#17294A', nodeBorder: tokens.client, edgeLabelBackground: tokens.bg,
    actorBkg: '#17294A', actorBorder: tokens.client, actorTextColor: tokens.text, actorLineColor: tokens.neutral,
    signalColor: tokens.muted, signalTextColor: tokens.text,
    labelBoxBkgColor: tokens.group, labelBoxBorderColor: tokens.border, labelTextColor: tokens.text, loopTextColor: tokens.text,
    noteBkgColor: '#3A2F12', noteBorderColor: tokens.warn, noteTextColor: tokens.text,
    activationBkgColor: '#2A2650', sequenceNumberColor: tokens.bg
  },
  // 'linear' is the fallback when ELK is not loaded. Do not use 'step': d3 curveStep always ends with a horizontal
  // segment, so arrowheads point sideways into the top of a node and every edge gets a double kink.
  flowchart: { curve: 'linear', padding: 14, nodeSpacing: 28, rankSpacing: 44 },
  sankey: { linkColor: 'source', showValues: true }
};

// Append to a flowchart source. Classes: cl client, sv service, db data, dm DMZ/queue, fw security, gw neutral.
export const classDefs = [
  'classDef cl fill:#17294A,stroke:#4C8DFF,stroke-width:1.5px,color:#E6EDF7',
  'classDef sv fill:#2A2650,stroke:#A78BFA,stroke-width:1.5px,color:#E6EDF7',
  'classDef db fill:#12403D,stroke:#2DD4BF,stroke-width:1.5px,color:#E6EDF7',
  'classDef dm fill:#3A2F12,stroke:#FBBF24,stroke-width:1.5px,color:#E6EDF7',
  'classDef fw fill:#3F1D1D,stroke:#F87171,stroke-width:1.5px,color:#E6EDF7',
  'classDef gw fill:#1B2540,stroke:#5B6F93,stroke-width:1.5px,color:#E6EDF7'
].join('\n  ');

// Dashed border for a subgraph (zone, VPC, lane).
export const groupStyle = (id, color = tokens.neutral) =>
  `style ${id} stroke:${color},stroke-width:1.5px,stroke-dasharray:6 4`;

// Add the theme classes to a flowchart body.
export const withTheme = body => `${body}\n  ${classDefs}`;

// Sankey links use mix-blend-mode multiply, which turns them black on a dark background.
// Inject this CSS next to the rendered SVG (the gallery page does it with a <style> tag).
export const sankeyCss = '.link{mix-blend-mode:normal !important} .link path{stroke-opacity:.45}';

// Orthogonal routing. The default Mermaid layout (dagre) cannot route edges at right angles, so load ELK.
// Covers flowchart, state, class and ER. Returns true when ELK is registered; then initialize with elkConfig.
export const elkConfig = { ...mermaidConfig, layout: 'elk' };
export const ELK_URL = 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk@0/dist/mermaid-layout-elk.esm.min.mjs';
export async function enableElk(mermaid, url = ELK_URL) {
  try {
    mermaid.registerLayoutLoaders((await import(url)).default);
    return true;
  } catch (e) {
    return false; // fall back to dagre with mermaidConfig
  }
}

// ELK rounds every bend. Turn the rounded corners into sharp right angles. Call on the host element after render.
export function squareCorners(root) {
  const num = '(-?[\\d.]+(?:e-?\\d+)?)';
  const re = new RegExp('Q\\s*' + num + '[ ,]\\s*' + num + '[ ,]\\s*' + num + '[ ,]\\s*' + num, 'g');
  root.querySelectorAll('path.flowchart-link, path.relationshipLine, path.transition, path.relation').forEach(p => {
    const d = p.getAttribute('d');
    if (d && d.includes('Q')) p.setAttribute('d', d.replace(re, 'L$1,$2'));
  });
}

// Hand-drawn look (look: handDrawn) draws every edge as a wobbly curve. Replace each such edge with a clean
// polyline of right angles: sample the curve, simplify it, then snap every segment to horizontal or vertical.
// Start and end points stay where they are. Call on the host element after render, after squareCorners.
export function straightenEdges(root, eps = 2.5, step = 2) {
  const simplify = pts => {
    if (pts.length < 3) return pts;
    const [a, b] = [pts[0], pts[pts.length - 1]];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    let worst = 0, at = 0;
    for (let i = 1; i < pts.length - 1; i++) {
      const dist = Math.abs((b[0] - a[0]) * (a[1] - pts[i][1]) - (a[0] - pts[i][0]) * (b[1] - a[1])) / len;
      if (dist > worst) { worst = dist; at = i; }
    }
    if (worst <= eps) return [a, b];
    return simplify(pts.slice(0, at + 1)).slice(0, -1).concat(simplify(pts.slice(at)));
  };
  root.querySelectorAll('path.flowchart-link').forEach(p => {
    const d = p.getAttribute('d');
    if (!d || !d.includes('C')) return;
    const total = p.getTotalLength(), pts = [];
    for (let l = 0; l < total; l += step) { const q = p.getPointAtLength(l); pts.push([q.x, q.y]); }
    const e = p.getPointAtLength(total); pts.push([e.x, e.y]);
    let v = simplify(pts);
    // drop vertices that only add a tiny jog (shorter than 6 px)
    v = v.filter((q, i, all) => i === 0 || i === all.length - 1 || Math.hypot(q[0] - all[i - 1][0], q[1] - all[i - 1][1]) >= 6);
    if (v.length > 2) {
      let dir = v.slice(1).map((q, i) => Math.abs(q[0] - v[i][0]) >= Math.abs(q[1] - v[i][1]) ? 'h' : 'v');
      const keep = [v[0]], kd = [dir[0]];
      for (let i = 1; i < dir.length; i++) if (dir[i] !== dir[i - 1]) { keep.push(v[i]); kd.push(dir[i]); }
      keep.push(v[v.length - 1]); v = keep; dir = kd;
      if (v.length > 2) {
        // fixed coordinate of each segment: y for horizontal, x for vertical (ends keep their own value)
        const fix = dir.map((t, i) => {
          const a = v[i], b = v[i + 1], k = t === 'h' ? 1 : 0;
          return i === 0 ? a[k] : i === dir.length - 1 ? b[k] : (a[k] + b[k]) / 2;
        });
        const out = [v[0]];
        for (let i = 1; i < v.length - 1; i++) out.push(dir[i - 1] === 'h' ? [fix[i], fix[i - 1]] : [fix[i - 1], fix[i]]);
        out.push(v[v.length - 1]);
        v = out;
      }
    }
    if (v.length === 2) { // a nearly straight edge: make it exactly horizontal or vertical
      const [a, b] = v, k = Math.abs(b[0] - a[0]) >= Math.abs(b[1] - a[1]) ? 1 : 0;
      if (Math.abs(b[k] - a[k]) < 8) { const m = (a[k] + b[k]) / 2; v = [a.slice(), b.slice()]; v[0][k] = m; v[1][k] = m; }
    }
    p.setAttribute('d', 'M' + v.map(q => q[0].toFixed(2) + ',' + q[1].toFixed(2)).join('L'));
  });
}
