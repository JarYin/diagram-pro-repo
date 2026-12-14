// animate.js: flow and step animation for a Mermaid flowchart SVG.
//
//   import { animate } from './animate.js';
//   animate(hostElement, { mode: 'both', desc: { Web: 'Web server in the DMZ' } });
//
// hostElement contains the SVG returned by mermaid.render(). It must be visible
// (laid out) when animate() is called, because edges are matched to nodes by geometry.
// Modes: 'flow' (dashed edges flow + looping packet), 'step' (build-up), 'both' (switch).

const CSS = `
@keyframes dp-flow{to{stroke-dashoffset:-20}}
.dp-flow path.flowchart-link{stroke-dasharray:6 4}
.dp-step path.flowchart-link{stroke-dasharray:none}
@media (prefers-reduced-motion:no-preference){
 .dp-flow path.flowchart-link{animation:dp-flow .9s linear infinite}
 .dp-host g.node,.dp-host g.cluster,.dp-host path.flowchart-link{transition:opacity .4s}
}
.dp-paused path.flowchart-link{animation-play-state:paused}
.dp-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:center}
.dp-b{padding:6px 12px;border:0.5px solid #2A3A5C;border-radius:8px;background:#131C31;color:#E6EDF7;cursor:pointer;font:inherit;font-size:13px}
.dp-b[aria-pressed="true"]{background:#4C8DFF33;border-color:#4C8DFF}
.dp-b:disabled{opacity:.4;cursor:default}
.dp-cap{margin-top:10px;font-size:13px;color:#8FA3C4;min-height:40px;line-height:1.5}
`;

const DEFAULT_LABELS = {
  flow: 'Flow', step: 'Step by step', pause: 'Pause', play: 'Play',
  prev: 'Previous', next: 'Next', auto: 'Auto', reset: 'Reset',
  start: 'Start', stepOf: (n, total) => `Step ${n}/${total}`,
  flowCaption: 'Traffic flows continuously along every connection.'
};

export function animate(host, options = {}) {
  const o = { mode: 'both', stepMs: 1800, edgeMs: 1100, travelMs: 900, desc: {}, ...options };
  const L = { ...DEFAULT_LABELS, ...(options.labels || {}) };

  if (!document.getElementById('dp-style')) {
    const st = document.createElement('style');
    st.id = 'dp-style'; st.textContent = CSS; document.head.appendChild(st);
  }

  const nodes = [...host.querySelectorAll('g.node')];
  const clusters = [...host.querySelectorAll('g.cluster')];
  let edges = [...host.querySelectorAll('path.flowchart-link')];
  if (!edges.length) edges = [...host.querySelectorAll('.edgePaths path')];
  if (!edges.length || !nodes.length) { console.warn('animate: no flowchart edges or nodes found'); return null; }
  const E = edges.length;

  // Match each edge to its source and target node by geometry (nearest node box to each end).
  const label = n => (n.textContent || '').trim();
  const rects = nodes.map(n => n.getBoundingClientRect());
  const dist = (p, r) => Math.hypot(Math.max(r.left - p.x, 0, p.x - r.right), Math.max(r.top - p.y, 0, p.y - r.bottom));
  const scr = (path, len) => { const q = path.getPointAtLength(len); return new DOMPoint(q.x, q.y).matrixTransform(path.getScreenCTM()); };
  const nearest = p => { let b = 0, d = Infinity; rects.forEach((r, i) => { const x = dist(p, r); if (x < d) { d = x; b = i; } }); return b; };
  const lens = edges.map(e => e.getTotalLength());
  const map = edges.map((e, i) => ({ s: nearest(scr(e, 0)), t: nearest(scr(e, lens[i])) }));
  const inside = clusters.map(c => {
    const r = c.getBoundingClientRect();
    return nodes.map((n, i) => { const q = rects[i], cx = (q.left + q.right) / 2, cy = (q.top + q.bottom) / 2; return cx > r.left && cx < r.right && cy > r.top && cy < r.bottom; });
  });

  // Packet dot
  const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  dot.setAttribute('r', '5'); dot.setAttribute('fill', '#E6EDF7'); dot.setAttribute('stroke', '#4C8DFF'); dot.setAttribute('stroke-width', '2');
  dot.style.display = 'none';
  edges[0].parentNode.appendChild(dot);

  // Controls
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let mode = o.mode === 'step' ? 'step' : 'flow';
  let paused = reduced, step = 0, auto = null, travel = null;
  host.classList.add('dp-host');

  const mk = (txt, extra = {}) => { const b = document.createElement('button'); b.className = 'dp-b'; b.textContent = txt; Object.assign(b, extra); return b; };
  const row = () => { const d = document.createElement('div'); d.className = 'dp-row'; return d; };
  const modeRow = row(), flowRow = row(), stepRow = row();
  const bFlow = mk(L.flow), bStep = mk(L.step);
  const bPause = mk(paused ? L.play : L.pause);
  const bPrev = mk('◀ ' + L.prev), bNext = mk(L.next + ' ▶'), bAuto = mk(L.auto), bReset = mk('↻ ' + L.reset);
  const cap = document.createElement('div'); cap.className = 'dp-cap'; cap.setAttribute('aria-live', 'polite');
  if (o.mode === 'both') modeRow.append(bFlow, bStep);
  flowRow.append(bPause); stepRow.append(bPrev, bNext, bAuto, bReset);
  host.after(modeRow, flowRow, stepRow, cap);

  const setCaption = () => {
    if (mode !== 'step') { cap.textContent = L.flowCaption; return; }
    if (step === 0) { const l = label(nodes[map[0].s]); cap.textContent = `${L.start}: ${l}${o.desc[l] ? ' — ' + o.desc[l] : ''}`; return; }
    const m = map[step - 1], a = label(nodes[m.s]), b = label(nodes[m.t]);
    cap.textContent = `${L.stepOf(step, E)}: ${a} → ${b}${o.desc[b] ? ' — ' + o.desc[b] : ''}`;
  };

  const apply = animateTravel => {
    const vis = new Set([map[0].s]);
    if (mode === 'step') for (let i = 0; i < step; i++) { vis.add(map[i].s); vis.add(map[i].t); }
    const all = mode === 'flow';
    nodes.forEach((n, i) => { n.style.opacity = all || vis.has(i) ? 1 : 0.1; });
    clusters.forEach((c, k) => { c.style.opacity = all || inside[k].some((v, i) => v && vis.has(i)) ? 1 : 0.1; });
    edges.forEach((e, i) => { e.style.opacity = all || i < step ? 1 : 0.1; });
    if (mode === 'step' && animateTravel && step > 0) travel = { i: step - 1, t0: performance.now() };
    setCaption();
    bPrev.disabled = step === 0; bNext.disabled = step === E;
  };

  const stopAuto = () => { if (auto) { clearInterval(auto); auto = null; } bAuto.setAttribute('aria-pressed', 'false'); };
  const setMode = m => {
    mode = m;
    host.classList.remove('dp-flow', 'dp-step'); host.classList.add(m === 'flow' ? 'dp-flow' : 'dp-step');
    host.classList.toggle('dp-paused', paused && m === 'flow');
    bFlow.setAttribute('aria-pressed', m === 'flow'); bStep.setAttribute('aria-pressed', m === 'step');
    flowRow.style.display = m === 'flow' ? 'flex' : 'none'; stepRow.style.display = m === 'step' ? 'flex' : 'none';
    dot.style.display = 'none'; travel = null; stopAuto();
    if (m === 'step') step = 0;
    apply(false);
  };

  bFlow.onclick = () => setMode('flow');
  bStep.onclick = () => setMode('step');
  bPause.onclick = () => { paused = !paused; host.classList.toggle('dp-paused', paused); bPause.textContent = paused ? L.play : L.pause; };
  bNext.onclick = () => { if (step < E) { step++; apply(true); } };
  bPrev.onclick = () => { if (step > 0) { step--; apply(false); } };
  bReset.onclick = () => { step = 0; apply(false); };
  bAuto.onclick = () => {
    if (auto) { stopAuto(); return; }
    bAuto.setAttribute('aria-pressed', 'true');
    auto = setInterval(() => { step = step < E ? step + 1 : 0; apply(step > 0); }, o.stepMs);
  };

  setMode(mode);

  let acc = 0, last = performance.now(), raf = 0, alive = true;
  const tick = now => {
    if (!alive) return;
    if (mode === 'flow') {
      if (!paused) acc += Math.max(0, now - last);
      const k = (acc / o.edgeMs) % E, i = Math.floor(k), q = edges[i].getPointAtLength(lens[i] * (k - i));
      dot.style.display = ''; dot.setAttribute('cx', q.x); dot.setAttribute('cy', q.y);
    } else if (travel) {
      const p = (now - travel.t0) / o.travelMs;
      if (p >= 1) { travel = null; dot.style.display = 'none'; }
      else { const q = edges[travel.i].getPointAtLength(lens[travel.i] * p); dot.style.display = ''; dot.setAttribute('cx', q.x); dot.setAttribute('cy', q.y); }
    }
    last = now; raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);

  return {
    setMode,
    destroy() { alive = false; cancelAnimationFrame(raf); stopAuto(); modeRow.remove(); flowRow.remove(); stepRow.remove(); cap.remove(); dot.remove(); }
  };
}
