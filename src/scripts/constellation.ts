// The rotating constellation: a light canvas projection of the build-time 3D layout.
// Drag to rotate, hover or tap a node for details and the reason behind each edge, click to open it.
// Keyboard: focus the figure, arrows left/right rotate, up/down step through nodes, Enter opens, Space pauses.
// Under prefers-reduced-motion the static 2D SVG stays in place (no rotation); the timeline works on both.

type Node = { id: string; kind: string; title: string; sub?: string; date: string; url: string; cluster: string; r: number; x: number; y: number; z: number; star?: boolean; reading?: boolean };
type Edge = { a: string; b: string; kind: string; why: string };
type Cluster = { id: string; label: string; x: number; y: number; z: number; works: number; books: number; terms: string[] };
type Graph = { nodes: Node[]; edges: Edge[]; clusters: Cluster[]; start: string; end: string };

const esc = (s: string) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]!));
const KIND: Record<string, string> = { essay: 'essay', article: 'article', paper: 'paper', talk: 'talk', book: 'book I read', canon: 'public-domain text' };
const months = (a: string, b: string) => (+b.slice(0, 4) - +a.slice(0, 4)) * 12 + (+b.slice(5, 7) - +a.slice(5, 7));
const addMonths = (a: string, m: number) => {
  const t = +a.slice(0, 4) * 12 + (+a.slice(5, 7) - 1) + m;
  return `${Math.floor(t / 12)}-${String((t % 12) + 1).padStart(2, '0')}`;
};
const MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const fmt = (d: string) => `${MONTH[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`;

const root = document.querySelector<HTMLElement>('[data-cg-root]');
if (root) {
  const G: Graph = JSON.parse(root.querySelector('[data-cg-data]')!.textContent!);
  const by = new Map(G.nodes.map((n) => [n.id, n]));
  const cl = new Map(G.clusters.map((c) => [c.id, c]));
  const adj = new Map<string, Edge[]>();
  G.edges.forEach((e) => { (adj.get(e.a) ?? adj.set(e.a, []).get(e.a)!).push(e); (adj.get(e.b) ?? adj.set(e.b, []).get(e.b)!).push(e); });
  const panel = root.querySelector<HTMLElement>('[data-cg-panel]')!;
  const stage = root.querySelector<HTMLElement>('[data-cg-stage]')!;
  const svg = root.querySelector<SVGSVGElement>('.cg-svg')!;
  const range = root.querySelector<HTMLInputElement>('[data-cg-range]')!;
  const when = root.querySelector<HTMLElement>('[data-cg-when]')!;
  const play = root.querySelector<HTMLButtonElement>('[data-cg-play]')!;
  const spin = root.querySelector<HTMLButtonElement>('[data-cg-spin]')!;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  // ---------- timeline (works on canvas and on the SVG fallback) ----------
  const total = months(G.start, G.end);
  range.max = String(total);
  range.value = String(total);
  let cutoff = G.end;
  let dirty = true;
  const visible = (n: Node) => !n.date || n.date <= cutoff;
  const applyCut = () => {
    cutoff = addMonths(G.start, +range.value);
    const shown = G.nodes.filter(visible);
    when.textContent = `${fmt(cutoff)} · ${shown.filter((n) => n.kind !== 'book' && n.kind !== 'canon').length} works`;
    range.setAttribute('aria-valuetext', when.textContent);
    svg.querySelectorAll<SVGElement>('[data-id]').forEach((el) => el.classList.toggle('off', !visible(by.get(el.dataset.id!)!)));
    svg.querySelectorAll<SVGPathElement>('path[data-a]').forEach((p) => p.classList.toggle('off', !(visible(by.get(p.dataset.a!)!) && visible(by.get(p.dataset.b!)!))));
    dirty = true;
  };
  range.addEventListener('input', applyCut);
  let playing = 0;
  play.addEventListener('click', () => {
    if (playing) { cancelAnimationFrame(playing); playing = 0; play.textContent = 'grow it'; return; }
    if (reduce.matches) { range.value = range.max; applyCut(); return; }
    range.value = '0'; applyCut();
    play.textContent = 'stop';
    const t0 = performance.now(), dur = 14000;
    const step = (t: number) => {
      const k = Math.min(1, (t - t0) / dur);
      range.value = String(Math.round(k * total)); applyCut();
      if (k < 1) playing = requestAnimationFrame(step); else { playing = 0; play.textContent = 'grow it'; }
    };
    playing = requestAnimationFrame(step);
  });

  // ---------- details panel ----------
  const describe = (n: Node) => {
    const c = cl.get(n.cluster)!;
    const es = (adj.get(n.id) ?? []).filter((e) => visible(by.get(e.a)!) && visible(by.get(e.b)!));
    return `<span class="k">${KIND[n.kind]}${n.date ? ` · ${fmt(n.date)}` : ''} · <span class="k-${n.cluster} sw">${esc(c.label)}</span></span>
      <h3><a href="${n.url}">${esc(n.title)}</a></h3>${n.sub ? `<p class="sub">${esc(n.sub)}</p>` : ''}
      ${es.length ? `<p class="k">why it connects</p><ul>${es.map((e) => { const o = by.get(e.a === n.id ? e.b : e.a)!; return `<li><a href="${o.url}">${esc(o.title)}</a> <i>${esc(e.why)}</i></li>`; }).join('')}</ul>` : '<p>No edges at this point in time.</p>'}`;
  };
  // pull-downs: a cluster to single out, or one node to pin
  let onlyCluster = '', pinned: Node | null = null;
  const describeCluster = (c: Cluster) => `<span class="k">cluster · ${c.works} works, ${c.books} books</span><h3 class="k-${c.id} sw">${esc(c.label)}</h3><p>Weighted terms: <i>${c.terms.map(esc).join(', ')}</i></p>`;

  if (!reduce.matches) {
    // ---------- canvas ----------
    const canvas = document.createElement('canvas');
    canvas.className = 'cg-canvas';
    canvas.tabIndex = 0;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', 'Rotating three-dimensional network of works and books. Arrow keys rotate and step through nodes; Enter opens the selected one. The tables below carry the same data.');
    stage.appendChild(canvas);
    stage.classList.add('live');
    const ctx = canvas.getContext('2d')!;
    let W = 0, H = 0, dpr = 1;
    const size = () => {
      dpr = Math.min(2, devicePixelRatio || 1);
      W = stage.clientWidth; H = Math.round(Math.min(900, Math.max(440, innerHeight * 0.8, W < 700 ? W * 0.9 : 0)));
      canvas.width = W * dpr; canvas.height = H * dpr; canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
      dirty = true;
    };
    let yaw = 0.35, pitch = -0.22, auto = true, hover: Node | null = null, sel = -1, lastInput = 0, inView = true;
    const colours = () => {
      const m = new Map<string, string>();
      G.clusters.forEach((c) => { const el = document.createElement('i'); el.className = `k-${c.id}`; root.appendChild(el); m.set(c.id, getComputedStyle(el).getPropertyValue('--kc').trim()); el.remove(); });
      const cs = getComputedStyle(document.body);
      return { m, ink: cs.getPropertyValue('--ink').trim(), paper: cs.getPropertyValue('--paper').trim(), rule: cs.getPropertyValue('--rule').trim(), mono: cs.getPropertyValue('--mono').trim(), text: cs.getPropertyValue('--text').trim() };
    };
    let C = colours();
    new MutationObserver(() => { C = colours(); dirty = true; }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
    type P = { x: number; y: number; z: number; s: number };
    const proj = new Map<string, P>();
    const project = (x: number, y: number, z: number): P => {
      const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
      const y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
      const s = 2.6 / (2.6 + z2);
      const R = Math.min(W * 0.46, H * 0.54);
      return { x: W / 2 + x1 * s * R, y: H / 2 + y1 * s * R * 0.92, z: z2, s };
    };
    const hash = (s: string) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7);
    const draw = () => {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      G.nodes.forEach((n) => proj.set(n.id, project(n.x, n.y, n.z)));
      const focus = hover ?? (sel >= 0 ? order()[sel] : null) ?? (pinned && visible(pinned) ? pinned : null);
      const out = (id: string) => !focus && !!onlyCluster && by.get(id)!.cluster !== onlyCluster;
      const near = new Set<string>(focus ? (adj.get(focus.id) ?? []).flatMap((e) => [e.a, e.b]) : []);
      // edges, back to front
      const es = G.edges.filter((e) => visible(by.get(e.a)!) && visible(by.get(e.b)!))
        .map((e) => ({ e, z: (proj.get(e.a)!.z + proj.get(e.b)!.z) / 2 })).sort((a, b) => b.z - a.z);
      for (const { e, z } of es) {
        const a = proj.get(e.a)!, b = proj.get(e.b)!;
        const on = focus && (e.a === focus.id || e.b === focus.id);
        const k = ((hash(e.a + e.b) % 2) ? 1 : -1) * 0.2;
        const mx = (a.x + b.x) / 2 - (b.y - a.y) * k, my = (a.y + b.y) / 2 + (b.x - a.x) * k;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.quadraticCurveTo(mx, my, b.x, b.y);
        ctx.strokeStyle = on ? C.ink : C.m.get(by.get(e.a)!.cluster)!;
        ctx.globalAlpha = on ? 0.9 : focus || (out(e.a) && out(e.b)) ? 0.06 : out(e.a) || out(e.b) ? 0.16 : Math.max(0.1, 0.42 - z * 0.25);
        ctx.lineWidth = on ? 1.6 : 1;
        ctx.setLineDash(e.kind === 'vocab' || e.kind === 'same work' ? [] : [3, 4]);
        ctx.stroke();
      }
      ctx.setLineDash([]);
      // nodes, back to front
      const ns = G.nodes.filter(visible).sort((a, b) => proj.get(b.id)!.z - proj.get(a.id)!.z);
      for (const n of ns) {
        const p = proj.get(n.id)!;
        const r = n.r * p.s * (W < 600 ? 0.7 : 1);
        const dim = (focus && n !== focus && !near.has(n.id)) || out(n.id);
        ctx.globalAlpha = dim ? 0.18 : Math.min(1, Math.max(0.35, 1 - p.z * 0.45));  // canvas ignores alpha above 1
        ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
        const col = C.m.get(n.cluster)!;
        if (n.kind === 'book' || n.kind === 'canon') { ctx.fillStyle = C.paper; ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = n.star ? 2 : 1.3; ctx.stroke(); }
        else { ctx.fillStyle = col; ctx.fill(); }
        if (n === focus) { ctx.globalAlpha = 1; ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(p.x, p.y, r + 4, 0, Math.PI * 2); ctx.stroke(); }
      }
      // cluster labels
      ctx.globalAlpha = 1;
      ctx.textAlign = 'center';
      for (const c of G.clusters) {
        if (!G.nodes.some((n) => n.cluster === c.id && visible(n)) || (onlyCluster && !focus && c.id !== onlyCluster)) continue;
        const p = project(c.x * 1.3, c.y * 1.3, c.z * 1.3);
        ctx.font = `400 ${W < 600 ? 11 : 13}px ${C.mono}`;
        const label = c.label.toUpperCase(), half = ctx.measureText(label).width / 2 + 6;
        const x = Math.max(half, Math.min(W - half, p.x)), y = Math.max(16, Math.min(H - 6, p.y - 16));
        ctx.lineWidth = 4; ctx.strokeStyle = C.paper; ctx.strokeText(label, x, y);
        ctx.fillStyle = C.m.get(c.id)!; ctx.fillText(label, x, y);
      }
      if (focus) {
        const p = proj.get(focus.id)!;
        const t = focus.title.length > 60 ? focus.title.slice(0, 58) + '…' : focus.title;
        ctx.font = `400 14px ${C.text}`; ctx.textAlign = p.x > W * 0.6 ? 'right' : 'left';
        const x = p.x + (p.x > W * 0.6 ? -12 : 12);
        ctx.lineWidth = 5; ctx.strokeStyle = C.paper; ctx.strokeText(t, x, p.y - 10);
        ctx.fillStyle = C.ink; ctx.fillText(t, x, p.y - 10);
      }
      ctx.globalAlpha = 1;
    };
    const order = () => G.nodes.filter(visible).sort((a, b) => a.cluster.localeCompare(b.cluster) || (a.date || '').localeCompare(b.date || ''));
    const pick = (mx: number, my: number) => {
      let best: Node | null = null, bd = 18 * 18;
      for (const n of G.nodes) {
        if (!visible(n)) continue;
        const p = proj.get(n.id); if (!p) continue;
        const d = (p.x - mx) ** 2 + (p.y - my) ** 2;
        if (d < Math.max(bd, 0) && d < Math.max(14, n.r * p.s + 6) ** 2) { bd = d; best = n; }
      }
      return best;
    };
    const show = (n: Node | null) => { panel.innerHTML = n ? describe(n) : panel.dataset.hint || ''; };
    panel.dataset.hint = panel.innerHTML;
    let drag: { x: number; y: number; yaw: number; pitch: number; moved: boolean } | null = null;
    canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, yaw, pitch, moved: false }; canvas.setPointerCapture(e.pointerId); lastInput = performance.now(); });
    canvas.addEventListener('pointermove', (e) => {
      const r = canvas.getBoundingClientRect();
      if (drag) {
        const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true;
        yaw = drag.yaw + dx * 0.008; pitch = Math.max(-1.2, Math.min(1.2, drag.pitch + dy * 0.006));
        lastInput = performance.now(); dirty = true; return;
      }
      const n = pick(e.clientX - r.left, e.clientY - r.top);
      if (n !== hover) { hover = n; canvas.style.cursor = n ? 'pointer' : 'grab'; if (n) show(n); dirty = true; }
    });
    canvas.addEventListener('pointerup', (e) => {
      const r = canvas.getBoundingClientRect();
      const wasDrag = drag?.moved; drag = null;
      if (wasDrag) return;
      const n = pick(e.clientX - r.left, e.clientY - r.top);
      if (n && e.pointerType === 'mouse') location.href = n.url;
      else if (n) { hover = n; show(n); dirty = true; }   // touch: first tap shows, the panel link opens
    });
    canvas.addEventListener('pointerleave', () => { if (!drag) { hover = null; dirty = true; } });
    canvas.addEventListener('keydown', (e) => {
      const list = order();
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { yaw += e.key === 'ArrowLeft' ? -0.12 : 0.12; lastInput = performance.now(); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + list.length) % list.length; hover = null; show(list[sel]); }
      else if (e.key === 'Enter' && sel >= 0) { location.href = list[sel].url; }
      else if (e.key === ' ') { auto = !auto; spin.setAttribute('aria-pressed', String(auto)); }
      else if (e.key === 'Escape') { sel = -1; show(null); }
      else return;
      e.preventDefault(); dirty = true;
    });
    spin.hidden = false;
    spin.setAttribute('aria-pressed', 'true');
    spin.addEventListener('click', () => { auto = !auto; spin.setAttribute('aria-pressed', String(auto)); spin.textContent = auto ? 'pause rotation' : 'rotate'; });
    new IntersectionObserver(([en]) => { inView = en.isIntersecting; }).observe(canvas);
    new ResizeObserver(size).observe(stage);
    size();
    let last = performance.now();
    const tick = (t: number) => {
      const dt = Math.min(64, t - last); last = t;
      if (inView && !document.hidden) {
        if (auto && !drag && !hover && t - lastInput > 2500) { yaw += dt * 0.00009; dirty = true; }
        if (dirty) { draw(); dirty = false; }
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  } else {
    // reduced motion: the static SVG is the figure; hovering or focusing a node fills the panel
    svg.querySelectorAll<SVGAElement>('a[data-id]').forEach((a) => {
      const n = by.get(a.dataset.id!)!;
      const on = () => { panel.innerHTML = describe(n); };
      a.addEventListener('mouseenter', on); a.addEventListener('focus', on);
    });
  }
const pickC = root.querySelector<HTMLSelectElement>('[data-cg-pick="cluster"]')!, pickN = root.querySelector<HTMLSelectElement>('[data-cg-pick="node"]')!;
  const hint = panel.innerHTML;
  const sync = () => {
    svg.querySelectorAll<SVGElement>('[data-id]').forEach((el) => { const n = by.get(el.dataset.id!)!; el.style.opacity = (onlyCluster && n.cluster !== onlyCluster) || (pinned && n !== pinned && !(adj.get(pinned.id) ?? []).some((e) => e.a === n.id || e.b === n.id)) ? '.15' : ''; });
    dirty = true;
  };
  pickC.addEventListener('change', () => { onlyCluster = pickC.value; pinned = null; pickN.value = ''; panel.innerHTML = onlyCluster ? describeCluster(cl.get(onlyCluster)!) : hint; sync(); });
  pickN.addEventListener('change', () => {
    pinned = by.get(pickN.value) ?? null; onlyCluster = ''; pickC.value = '';
    if (pinned && !visible(pinned)) { range.value = range.max; applyCut(); }
    panel.innerHTML = pinned ? describe(pinned) : hint; sync();
  });
  applyCut();
}
