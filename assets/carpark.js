// A carpark from a real design set in 3D: the design surface, its contours, the swale, pits and pipes,
// with rain that runs down the designed falls. Levels in the data are relative to the low pit.
(() => {
  const view = document.querySelector('[data-cp="view"]'), key = document.querySelector('[data-cp="key"]'), D = window.CARPARK;
  if (!view || !key || !D) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const mix = (a, p, b) => `color-mix(in oklab, ${a} ${p}%, ${b})`;
  const C = { ink: css('--color-ink'), sheet: css('--color-sheet'), soil: css('--color-paper-3'), accent: css('--color-accent'), rain: css('--color-rain') || css('--color-water'), hedge: css('--color-hedge'), mono: css('--font-outlier') };
  C.drop = mix(C.rain, 45, C.ink); C.grass = mix(C.hedge, 26, C.sheet); C.garden = mix(C.hedge, 50, C.sheet); C.swale = mix(C.hedge, 78, C.ink);
  C.yard = mix(css('--color-contour'), 26, C.sheet); C.road = mix(C.ink, 34, C.sheet); C.pave = mix(C.ink, 9, C.sheet); C.pave2 = mix(C.ink, 14, C.sheet);

  const [U0, V0, G, NU, NV] = D.g, U1 = U0 + G * (NU - 1), V1 = V0 + G * (NV - 1);
  const VX = 8, PITCH = 0.66, BASE = -1.1, CU = -6, CV = 2;
  const ground = (u, v) => {
    const x = Math.min(NU - 1.001, Math.max(0, (u - U0) / G)), y = Math.min(NV - 1.001, Math.max(0, (v - V0) / G)), i = x | 0, j = y | 0, a = x - i, b = y - j;
    return (D.grid[j][i] * (1 - a) + D.grid[j][i + 1] * a) * (1 - b) + (D.grid[j + 1][i] * (1 - a) + D.grid[j + 1][i + 1] * a) * b;
  };
  const drape = (pts, close) => {
    const out = [], n = pts.length;
    for (let i = 0; i < (close ? n : n - 1); i++) {
      const a = pts[i], b = pts[(i + 1) % n], k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / G));
      for (let q = 0; q < k; q++) { const u = a[0] + (b[0] - a[0]) * q / k, v = a[1] + (b[1] - a[1]) * q / k; out.push([u, v, ground(u, v)]); }
    }
    if (!close) { const e = pts[n - 1]; out.push([e[0], e[1], ground(e[0], e[1])]); }
    return out;
  };
  const LOT = drape([[U0, V0], [U1, V0], [U1, V1], [U0, V1]], true), ROAD = drape(D.road, true), YARD = drape(D.yard, true);

  // the swale starts at nothing at its high end
  D.swale.forEach((s, i) => { const f = Math.min(1, (i + 0.2) / 4); for (let k = 1; k < 5; k++) s[k] = s[k].map((q, n) => s[0][n] + (q - s[0][n]) * f); });
  D.boxes.forEach((b) => { b.lo = [Math.min(...b.p.map((q) => q[0])), Math.min(...b.p.map((q) => q[1]))]; b.hi = [Math.max(...b.p.map((q) => q[0])), Math.max(...b.p.map((q) => q[1]))]; });
  const roofAt = (u, v) => D.boxes.find((b) => u > b.lo[0] && u < b.hi[0] && v > b.lo[1] && v < b.hi[1]);

  let yaw = -0.32, W = 0, H = 0, r = 1, P = null, c = null, still = null;
  const main = view.getContext('2d'), back = document.createElement('canvas'), bctx = back.getContext('2d');
  const line = (pts, close) => { c.beginPath(); for (let i = 0; i < pts.length; i++) { const p = P(pts[i][0], pts[i][1], pts[i][2]); i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); } if (close) c.closePath(); };
  const stroke = (col, w, a = 1) => { c.strokeStyle = col; c.lineWidth = w; c.globalAlpha = a; c.stroke(); c.globalAlpha = 1; };
  const fill = (col, a = 1) => { c.fillStyle = col; c.globalAlpha = a; c.fill(); c.globalAlpha = 1; };

  function setup() {
    const b = view.getBoundingClientRect(); r = Math.min(devicePixelRatio || 1, 2);
    W = Math.max(1, Math.round(b.width)); H = Math.max(1, Math.round(b.height));
    for (const k of [view, back]) if (k.width !== Math.round(W * r) || k.height !== Math.round(H * r)) { k.width = Math.round(W * r); k.height = Math.round(H * r); }
    const cs = Math.cos(yaw), sn = Math.sin(yaw), sp = Math.sin(PITCH), cp = Math.cos(PITCH);
    // fit the whole block
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    const reach = (u, v, z, h = 0) => { const a = u - CU, d = v - CV, x = a * cs - d * sn, y = -((a * sn + d * cs) * sp + ((z - 0.35) * VX + h) * cp); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); };
    for (const [u, v] of [[U0, V0], [U1, V0], [U1, V1], [U0, V1]]) { reach(u, v, BASE); reach(u, v, ground(u, v), 4); }
    const s = Math.min((W - 8) / (x1 - x0), (H - 20) / (y1 - y0)), ox = W / 2 - s * (x0 + x1) / 2, oy = H / 2 - s * (y0 + y1) / 2;
    // tall = metres of true height (buildings, rain); ground levels are exaggerated
    P = (u, v, z, tall = 0) => { const a = u - CU, d = v - CV; return [ox + (a * cs - d * sn) * s, oy - ((a * sn + d * cs) * sp + ((z - 0.35) * VX + tall) * cp) * s]; };
    P.s = s; P.sn = sn; P.cs = cs;
  }

  function box(b) {
    const n = b.p.length, cen = b.p.reduce((m, q) => [m[0] + q[0] / n, m[1] + q[1] / n], [0, 0]);
    const tone = { new: [C.sheet, 92, 78], ver: [mix(C.hedge, 18, C.sheet), 90, 78], old: [mix(C.ink, 26, C.sheet), 88, 74], car: [C.sheet, 84, 66], bus: [C.accent, 84, 70] }[b.k];
    for (let i = 0; i < n; i++) {
      const a = b.p[i], d = b.p[(i + 1) % n], mx = (a[0] + d[0]) / 2 - cen[0], my = (a[1] + d[1]) / 2 - cen[1];
      if (mx * P.sn + my * P.cs > 0.01) continue;
      const q = [P(a[0], a[1], b.z), P(d[0], d[1], b.z), P(d[0], d[1], b.z, b.h), P(a[0], a[1], b.z, b.h)];
      c.beginPath(); q.forEach((p, k) => (k ? c.lineTo(...p) : c.moveTo(...p))); c.closePath();
      fill(mix(tone[0], Math.abs(mx) > Math.abs(my) ? tone[2] : tone[1], C.ink)); stroke(C.ink, 0.8, 0.8);
    }
    c.beginPath(); b.p.forEach((a, k) => { const p = P(a[0], a[1], b.z, b.h); k ? c.lineTo(...p) : c.moveTo(...p); }); c.closePath(); fill(tone[0]); stroke(C.ink, 1);
    if (b.k === 'new') for (let u = b.p[0][0] + 3; u < b.p[1][0]; u += 3) { c.beginPath(); c.moveTo(...P(u, b.p[0][1], b.z, b.h)); c.lineTo(...P(u, b.p[2][1], b.z, b.h)); stroke(C.ink, 0.6, 0.35); }
  }

  // everything that stands still is drawn once per angle
  function drawStill() {
    setup(); c = bctx; c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, W, H); c.lineJoin = c.lineCap = 'round';
    line(LOT, true); fill(C.grass);
    line(YARD, true); fill(C.yard); line(ROAD, true); fill(C.road);
    c.beginPath();
    for (let u = U0; u <= U1; u += 7.5) for (let v = V0; v <= V1; v += G) { const p = P(u, v, ground(u, v)); v === V0 ? c.moveTo(...p) : c.lineTo(...p); }
    for (let v = V0; v <= V1; v += 7.5) for (let u = U0; u <= U1; u += G) { const p = P(u, v, ground(u, v)); u === U0 ? c.moveTo(...p) : c.lineTo(...p); }
    stroke(C.ink, 0.6, 0.13);
    line(LOT, true); stroke(C.ink, 1);
    const wall = (a, b, shade) => { const t = drape([a, b], false); line([...t, [b[0], b[1], BASE], [a[0], a[1], BASE]], true); fill(shade); stroke(C.ink, 1); };
    wall([U0, V0], [U1, V0], C.soil);
    if (yaw < 0) wall([U1, V0], [U1, V1], mix(C.soil, 84, C.ink)); else wall([U0, V0], [U0, V1], mix(C.soil, 84, C.ink));
    D.quads.forEach((q, i) => { line(q, true); fill(C.pave); c.strokeStyle = C.pave; c.lineWidth = 0.8; c.stroke(); });
    D.quads.forEach((q) => { line(q, true); stroke(C.ink, 0.5, 0.14); });
    line(D.island, true); fill(C.garden);
    for (let i = 0; i < D.swale.length - 1; i++) for (let k = 0; k < 4; k++) {
      const a = D.swale[i], b = D.swale[i + 1]; line([a[k], a[k + 1], b[k + 1], b[k]], true); fill(k === 0 || k === 3 ? mix(C.garden, 70, C.swale) : C.swale);
    }
    line(D.island, true); stroke(C.ink, 1.3);
    for (const k of D.con) { if (W < 520 && !k[0]) continue; const pts = []; for (let i = 2; i < k.length; i += 2) pts.push([k[i], k[i + 1], k[1]]); line(pts); stroke(C.accent, k[0] ? 1.5 : 0.8, k[0] ? 0.95 : 0.6); }
    for (const m of D.marks) { line(m); stroke(C.sheet, 2); }
    // pipes and pits show through the pavement at their design depth
    line(D.roof); c.setLineDash([3, 4]); stroke(C.ink, 1.1, 0.7);
    for (const p of D.pipes) { line(p.p); c.setLineDash([]); stroke(C.sheet, p.d / 45, 0.75); c.setLineDash([7, 5]); stroke(C.ink, 2); }
    c.setLineDash([]);
    still = true;
  }

  function pitsAndNames(level) {
    for (const [n, p] of Object.entries(D.pits)) {
      const [u, v, z] = p.p, h = Math.max(p.s, W < 520 ? 1.5 : 1.1), top = [[-h, -h], [h, -h], [h, h], [-h, h]].map(([a, b]) => P(u + a * 0.7, v + b * 0.7, z)), dz = P(u, v, p.il)[1] - P(u, v, z)[1];
      const quad = (q) => { c.beginPath(); q.forEach((a, i) => (i ? c.lineTo(...a) : c.moveTo(...a))); c.closePath(); };
      quad([top[0], top[1], [top[1][0], top[1][1] + dz], [top[0][0], top[0][1] + dz]]); fill(C.sheet, 0.72); 
      const w = level(n) * dz * 0.55;
      if (w > 0.5) { quad([[top[0][0], top[0][1] + dz - w], [top[1][0], top[1][1] + dz - w], [top[1][0], top[1][1] + dz], [top[0][0], top[0][1] + dz]]); fill(C.rain, 0.85); }
      quad([top[0], top[1], [top[1][0], top[1][1] + dz], [top[0][0], top[0][1] + dz]]); stroke(C.ink, 1.2);
      quad(top); fill(n === 'A' ? C.sheet : C.ink); stroke(C.ink, 1.2);
    }
    const wide = W >= 700, S = P.s / 10; c.font = `500 ${W < 520 ? 11 : 13}px ${C.mono}`; c.textBaseline = 'middle'; c.textAlign = 'center';
    const tag = (s, u, v, z, dx, dy, tall = 0, lead = 0) => { const p = P(u, v, z, tall); if (lead) { c.beginPath(); c.moveTo(p[0], p[1] + lead); c.lineTo(p[0] + dx, p[1] + dy); stroke(C.ink, 1); } const w = c.measureText(s).width + 10, x = Math.min(W - w / 2 - 2, Math.max(w / 2 + 2, p[0] + dx)), y = p[1] + dy; c.fillStyle = C.sheet; c.globalAlpha = 0.92; c.fillRect(x - w / 2, y - 10, w, 20); c.globalAlpha = 1; c.fillStyle = C.ink; c.fillText(s, x, y); };
    const at = (n) => D.pits[n].p;
    for (const [n, dx, dy] of wide ? [['1', -44 * S, 52 * S], ['2', 0, 66 * S], ['3', 0, 60 * S], ['4', -52 * S, -34 * S]] : [['1', -12, 28], ['2', 0, 32], ['3', 0, 30], ['4', -14, -16]]) tag(wide ? `Pit ${n}` : n, ...at(n), dx, dy, 0, dy > 0 ? (at(n)[2] - D.pits[n].il) * VX * 0.79 * P.s : 1);
    tag(wide ? 'Existing pit' : 'Out', ...at('A'), 0, wide ? -34 * S : -18, 0, 1);
    if (wide) { tag('Swale', 4, 2.25, 0.3, 0, 34 * S, 0, 1); tag('Bus bay', -8.6, 12.3, 0.45, 0, -20, 3.2);
      for (const [u, v, z] of [[16, 9.4, 0.6], [-14, -9.6, 0.35]]) {
        const a = P(u, v, z), b = P(u, v - 4.6, z - 0.09), q = Math.atan2(b[1] - a[1], b[0] - a[0]); c.beginPath(); c.moveTo(...a); c.lineTo(...b);
        c.moveTo(b[0] - 9 * Math.cos(q - 0.45), b[1] - 9 * Math.sin(q - 0.45)); c.lineTo(...b); c.lineTo(b[0] - 9 * Math.cos(q + 0.45), b[1] - 9 * Math.sin(q + 0.45)); stroke(C.ink, 2.2);
        tag('1 in 50', u, v - 2.3, z, 46, 0);
      } }
  }

  // one storm, in seconds
  const T = 20, STOP = 12, ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const len = (p) => { const d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); return d; };
  const cut = (p, d, a, b) => {
    const out = []; const at = (s) => { let i = 1; while (i < d.length - 1 && d[i] < s) i++; const k = (s - d[i - 1]) / (d[i] - d[i - 1] || 1); return p[i - 1].map((q, n) => q + (p[i][n] - q) * k); };
    a = Math.max(0, a); b = Math.min(d[d.length - 1], b); if (b <= a) return out;
    out.push(at(a)); for (let i = 0; i < d.length; i++) if (d[i] > a && d[i] < b) out.push(p[i]); out.push(at(b)); return out;
  };
  const runs = D.paths.map((q, i) => { const p = q.slice(1), d = len(p); return { p, d, L: d[d.length - 1], o: (i * 0.618) % 1 }; });
  const roofs = () => [...D.boxes].sort((a, b) => (b.lo[0] * P.sn + b.lo[1] * P.cs) - (a.lo[0] * P.sn + a.lo[1] * P.cs)).forEach(box);
  const P1 = D.pipes.map((p) => ({ ...p, len: len(p.p) })), on = { 3: [2.6, 14.6], 2: [4.2, 15.6], 4: [5, 16.6], 1: [5.2, 17.8] };
  const GUT = [[D.gut.b3, 1.4, 13.6], [D.gut.b2, 1.6, 14.2], [D.gut.wn, 1.6, 14.2], [D.gut.ws, 1.6, 14]].map(([p, a, b]) => ({ p, d: len(p), a, b }));
  const roofD = len(D.roof);
  const drops = Array.from({ length: 150 }, () => ({ u: 0, v: 0, a: -Math.random() }));

  function water(pts, w, t, dash = true) { if (pts.length < 2) return; line(pts); c.setLineDash([]); stroke(C.rain, w, 0.95); if (dash) { c.setLineDash([5, 9]); c.lineDashOffset = -t * 40; stroke(C.sheet, Math.max(1, w * 0.36)); c.setLineDash([]); } }

  function frame(t, dt) {
    if (!still) drawStill();
    c = main; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, view.width, view.height); c.drawImage(back, 0, 0); c.setTransform(r, 0, 0, r, 0, 0); c.lineJoin = c.lineCap = 'round';
    const small = W < 520 ? 0.6 : 1, rain = ramp(t, 0, 0.8) * (1 - ramp(t, STOP - 0.8, STOP));
    // sheet flow down the designed falls
    const sheet = ramp(t, 0.5, 2) * (1 - ramp(t, STOP, STOP + 1.6));
    if (sheet > 0) for (let n = 0; n < runs.length; n += W < 520 ? 2 : 1) {
      const q = runs[n];
      const span = q.L + 5, s = ((t * 5.5 / span + q.o) % 1) * span;
      for (const [back, w, a] of [[3.6, 1.2, 0.45], [1.5, 2.8, 0.95]]) { const pts = cut(q.p, q.d, s - back, s); if (pts.length > 1) { line(pts); stroke(C.rain, w * small, a * sheet); } }
    }
    for (const g of GUT) { const w = ramp(t, g.a, g.a + 2) * (1 - ramp(t, g.b - 1.6, g.b)); if (w > 0) { line(g.p); stroke(C.rain, 3.4 * small * w, 0.85); } }
    // the swale fills from its low end
    const sw = ramp(t, 1.8, 7) * (1 - ramp(t, STOP + 1, STOP + 5));
    if (sw > 0) {
      const lo = D.swale.map((s, i) => { const k = sw * (0.35 + 0.65 * i / (D.swale.length - 1)); return [s[2].map((q, n) => q + (s[0][n] - q) * k * 0.8), s[2].map((q, n) => q + (s[4][n] - q) * k * 0.8)]; });
      line([...lo.map((q) => q[0]), ...lo.map((q) => q[1]).reverse()], true); fill(C.rain, 0.88);
      line(lo.map((q) => q[0].map((x, n) => (x + q[1][n]) / 2))); c.setLineDash([6, 12]); c.lineDashOffset = -t * 34; stroke(C.sheet, 1.6 * small, 0.9 * sw); c.setLineDash([]);
    }
    const rf = ramp(t, 1, 4), rb = ramp(t, STOP + 0.6, STOP + 3), RL = roofD[roofD.length - 1]; water(cut(D.roof, roofD, rb * RL, rf * RL), 2.4 * small, t);
    for (const p of P1) { const [a, b] = on[p.f], L = p.len[1], q = L / 14; water(cut(p.p, p.len, ramp(t, b, b + q) * L, ramp(t, a, a + q) * L), p.d / 52 * small, t); }
    roofs();
    pitsAndNames((n) => (n === 'A' ? ramp(t, 6, 7.4) * (1 - ramp(t, 18.4, 19.4)) : ramp(t, on[n][0] - 0.8, on[n][0] + 1.6) * (1 - ramp(t, on[n][1] - 1, on[n][1] + 0.6))));
    // rain: heights are in true metres
    for (const d of drops) {
      d.a += dt;
      if (d.a > 0.72) { d.a = -Math.random() * 0.3; d.u = 0; }
      if (d.a >= 0 && !d.u && rain > Math.random()) { d.u = U0 + 2 + Math.random() * (U1 - U0 - 4); d.v = V0 + 2 + Math.random() * (V1 - V0 - 4); }
      if (d.a < 0 || !d.u) continue;
      const on = roofAt(d.u, d.v), z = on ? on.z : ground(d.u, d.v), h = on ? on.h : 0, k = d.a / 0.34;
      if (k < 1) { const a = P(d.u, d.v, z, h + 20 * (1 - k)), b = P(d.u, d.v, z, h + 20 * (1 - k) + 3); c.beginPath(); c.moveTo(...a); c.lineTo(...b); stroke(C.drop, 1, 0.55); }
      else { const p = P(d.u, d.v, z, h), q = (d.a - 0.34) / 0.38, R = (0.3 + 1.1 * q) * P.s; c.beginPath(); c.ellipse(p[0], p[1], R, R * Math.sin(PITCH), 0, 0, 7); stroke(C.rain, 1, 0.7 * (1 - q)); }
    }
  }

  let t = reduce.matches ? 9 : 0, last = 0, raf = 0, seen = false, playing = !reduce.matches;
  const paint = () => frame(t, 0);
  const tick = (now) => { const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now; t = (t + dt) % T; frame(t, dt); raf = requestAnimationFrame(tick); };
  const sync = () => {
    cancelAnimationFrame(raf); raf = 0;
    if (playing && seen) { last = performance.now(); raf = requestAnimationFrame(tick); }
    key.classList.toggle('is-playing', playing); key.querySelector('.rainkey__txt').textContent = playing ? 'Pause' : 'Play';
  };
  key.hidden = false;
  key.addEventListener('click', () => { playing = !playing; sync(); });
  reduce.addEventListener('change', () => { if (reduce.matches) { playing = false; sync(); } });
  let grab = null;
  view.addEventListener('pointerdown', (e) => { grab = [e.clientX, yaw]; view.setPointerCapture(e.pointerId); });
  view.addEventListener('pointermove', (e) => { if (grab) { yaw = Math.max(-0.75, Math.min(0.12, grab[1] + (e.clientX - grab[0]) / 420)); still = null; if (!raf) paint(); } });
  for (const n of ['pointerup', 'pointercancel']) view.addEventListener(n, () => { grab = null; });
  let wait; addEventListener('resize', () => { clearTimeout(wait); wait = setTimeout(() => { still = null; if (!raf) paint(); }, 120); });
  new IntersectionObserver((es) => { seen = es[es.length - 1].isIntersecting; sync(); }).observe(view);
  paint(); sync();
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { still = null; if (!raf) paint(); });
})();
