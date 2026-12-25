// Sample grading model: a 72 x 44 m lot with a 52 x 28 m pad. Volumes compare the existing and
// design surfaces on a 1 m grid; batters run 1 in 4 from the pad edge until they meet the ground.
(() => {
  const root = document.getElementById('earthworks');
  if (!root) return;
  const $ = (s) => root.querySelector(s);
  const view = $('[data-ew="view"]'), sect = $('[data-ew="section"]');
  const level = $('#ew-level'), fall = $('#ew-fall'), key = $('[data-ew="balance"]');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const LX = 72, LY = 44, PAD = { x0: 10, x1: 62, y0: 8, y1: 36 }, CX = 36, BATTER = 4;

  const ground = (x, y) => 53.06 - 0.0215 * x - 0.007 * y + 0.2 * Math.sin(x / 9.5 + 0.6) * Math.cos(y / 12) + 0.13 * Math.sin(x / 21 + y / 8);
  const design = (x, y, L, N) => {
    const px = Math.min(PAD.x1, Math.max(PAD.x0, x)), py = Math.min(PAD.y1, Math.max(PAD.y0, y));
    const plane = L - (px - CX) / N, d = Math.hypot(x - px, y - py);
    return d === 0 ? plane : Math.min(plane + d / BATTER, Math.max(plane - d / BATTER, ground(x, y)));
  };
  const volumes = (L, N) => {
    let cut = 0, fill = 0;
    for (let x = 0.5; x < LX; x++) for (let y = 0.5; y < LY; y++) {
      const d = design(x, y, L, N) - ground(x, y);
      if (d < 0) cut -= d; else fill += d;
    }
    return { cut, fill };
  };
  const levelFor = (N) => {
    let a = +level.min, b = +level.max;
    for (let i = 0; i < 24; i++) { const m = (a + b) / 2, v = volumes(m, N); if (v.cut > v.fill) a = m; else b = m; }
    return Math.round((a + b) / 2 / 0.005) * 0.005;
  };
  const best = () => {
    let win = null;
    for (let N = +fall.min; N <= +fall.max; N += +fall.step) {
      const L = levelFor(N), v = volumes(L, N), t = v.cut + v.fill;
      if (!win || t < win.t) win = { L, N, t };
    }
    return win;
  };

  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const C = { ink: css('--color-ink'), sheet: css('--color-sheet'), soil: css('--color-paper-3'), soil2: `color-mix(in oklab, ${css('--color-paper-3')} 84%, ${css('--color-ink')})`, cut: css('--color-accent'), fill: css('--color-water'), mono: css('--font-outlier') };
  const STEPS = 12, ramp = (c) => Array.from({ length: STEPS + 1 }, (_, i) => `color-mix(in oklab, ${c} ${Math.round(i / STEPS * 100)}%, ${C.sheet})`);
  const CUT = ramp(C.cut), FILL = ramp(C.fill);
  const tint = (d) => (d < 0 ? CUT : FILL)[Math.min(STEPS, Math.round(Math.abs(d) / 0.3 * STEPS))];

  const fit = (canvas) => {
    const b = canvas.getBoundingClientRect(), r = Math.min(devicePixelRatio || 1, 2);
    const W = Math.max(1, Math.round(b.width)), H = Math.max(1, Math.round(b.height));
    if (canvas.width !== W * r || canvas.height !== H * r) { canvas.width = W * r; canvas.height = H * r; }
    const c = canvas.getContext('2d'); c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, W, H);
    return [c, W, H];
  };

  let yaw = -0.5;
  const VX = 6, PITCH = 0.62, BASE = 50.2, MIDZ = 51.9;
  function drawView(L, N) {
    const [c, W, H] = fit(view);
    const cs = Math.cos(yaw), sn = Math.sin(yaw), sp = Math.sin(PITCH), cp = Math.cos(PITCH);
    const s = Math.min(W / 88, H / 68);
    const P = (x, y, z) => { const a = x - LX / 2, b = LY / 2 - y; return [W / 2 + (a * cs - b * sn) * s, H * 0.49 - ((a * sn + b * cs) * sp + (z - MIDZ) * VX * cp) * s]; };
    const deep = (x, y) => (x - LX / 2) * sn + (LY / 2 - y) * cs;
    const path = (pts, close) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); if (close) c.closePath(); };
    const z = (x, y) => design(x, y, L, N);
    const q = 2, cells = [];
    for (let x = 0; x < LX; x += q) for (let y = 0; y < LY; y += q) cells.push([x, y, deep(x + 1, y + 1)]);
    cells.sort((a, b) => b[2] - a[2]);
    c.lineJoin = 'round';
    for (const [x, y] of cells) {
      path([P(x, y, z(x, y)), P(x + q, y, z(x + q, y)), P(x + q, y + q, z(x + q, y + q)), P(x, y + q, z(x, y + q))], true);
      c.fillStyle = tint(z(x + 1, y + 1) - ground(x + 1, y + 1)); c.fill();
      c.globalAlpha = 0.2; c.strokeStyle = C.ink; c.lineWidth = 0.6; c.stroke(); c.globalAlpha = 1;
    }
    const wall = (a, b, n, shade) => {
      const pts = []; for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; pts.push([x, y]); }
      path([...pts.map(([x, y]) => P(x, y, z(x, y))), P(b[0], b[1], BASE), P(a[0], a[1], BASE)], true);
      c.fillStyle = shade; c.fill(); c.strokeStyle = C.ink; c.lineWidth = 1; c.stroke();
    };
    for (const [a, b, n] of [[[0, 0], [LX, 0], 36], sn < 0 ? [[0, 0], [0, LY], 22] : [[LX, 0], [LX, LY], 22]]) {
      path(Array.from({ length: n + 1 }, (_, i) => { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; return P(x, y, z(x, y)); }), false);
      c.strokeStyle = C.ink; c.lineWidth = 1; c.stroke();
    }
    wall([0, LY], [LX, LY], 36, C.soil);
    if (sn < 0) wall([LX, 0], [LX, LY], 22, C.soil2); else wall([0, 0], [0, LY], 22, C.soil2);
    const e = [];
    for (let x = PAD.x0; x <= PAD.x1; x += 2) e.push([x, PAD.y0]);
    for (let y = PAD.y0; y <= PAD.y1; y += 2) e.push([PAD.x1, y]);
    for (let x = PAD.x1; x >= PAD.x0; x -= 2) e.push([x, PAD.y1]);
    for (let y = PAD.y1; y >= PAD.y0; y -= 2) e.push([PAD.x0, y]);
    path(e.map(([x, y]) => P(x, y, z(x, y))), true); c.strokeStyle = C.ink; c.lineWidth = 2; c.stroke();
    const a = P(PAD.x0 + 5, 22, z(PAD.x0 + 5, 22)), b = P(PAD.x1 - 5, 22, z(PAD.x1 - 5, 22)), t = Math.atan2(b[1] - a[1], b[0] - a[0]);
    c.beginPath(); c.moveTo(...a); c.lineTo(...b);
    c.moveTo(b[0] - 11 * Math.cos(t - 0.4), b[1] - 11 * Math.sin(t - 0.4)); c.lineTo(...b); c.lineTo(b[0] - 11 * Math.cos(t + 0.4), b[1] - 11 * Math.sin(t + 0.4)); c.stroke();
    if (W < 480) return;
    c.font = `500 13px ${C.mono}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    const m = P(CX, 14, z(CX, 14)), tx = m[0], ty = m[1], label = `1 in ${N}`, w = c.measureText(label).width + 12;
    c.fillStyle = C.sheet; c.fillRect(tx - w / 2, ty - 11, w, 22); c.fillStyle = C.ink; c.fillText(label, tx, ty);
  }

  function drawSection(L, N) {
    const [c, W, H] = fit(sect), y0 = 22, lo = 50.86, hi = 53.36;
    const X = (x) => x / LX * W, Y = (z) => H - (z - lo) / (hi - lo) * H;
    const step = 0.5;
    for (let x = 0; x < LX; x += step) {
      const g1 = ground(x, y0), g2 = ground(x + step, y0), d1 = design(x, y0, L, N), d2 = design(x + step, y0, L, N);
      c.beginPath(); c.moveTo(X(x), Y(g1)); c.lineTo(X(x + step) + 0.5, Y(g2)); c.lineTo(X(x + step) + 0.5, Y(d2)); c.lineTo(X(x), Y(d1)); c.closePath();
      c.fillStyle = d1 + d2 < g1 + g2 ? C.cut : C.fill; c.fill();
    }
    const line = (f) => { c.beginPath(); for (let x = 0; x <= LX; x += step) c.lineTo(X(x), Y(f(x))); c.stroke(); };
    c.strokeStyle = C.ink; c.lineWidth = 2; line((x) => design(x, y0, L, N));
    c.lineWidth = 1.4; c.setLineDash([6, 5]); line((x) => ground(x, y0)); c.setLineDash([]);
  }

  const n0 = (v) => Math.round(v).toLocaleString('en-AU');
  function show() {
    const L = +level.value, N = +fall.value, v = volumes(L, N), net = Math.round(v.cut) - Math.round(v.fill);
    $('[data-ew="level"]').textContent = L.toFixed(3);
    $('[data-ew="fall"]').textContent = `1 in ${N}`;
    level.setAttribute('aria-valuetext', `${L.toFixed(3)} metres`); fall.setAttribute('aria-valuetext', `1 in ${N}`);
    $('[data-ew="cut"]').textContent = n0(v.cut); $('[data-ew="fill"]').textContent = n0(v.fill);
    $('[data-ew="net"]').textContent = n0(Math.abs(net));
    $('[data-ew="netlabel"]').textContent = Math.abs(net) < 10 ? 'Left over' : net > 0 ? 'To cart away' : 'To bring in';
    drawView(L, N); drawSection(L, N);
  }

  let raf = 0;
  const stop = () => cancelAnimationFrame(raf);
  function balance() {
    stop();
    const w = best(), L0 = +level.value, N0 = +fall.value, t0 = performance.now();
    if (reduce.matches) { level.value = w.L; fall.value = w.N; show(); return; }
    const tick = (now) => {
      const t = Math.min(1, (now - t0) / 700), k = 1 - (1 - t) ** 3;
      level.value = L0 + (w.L - L0) * k; fall.value = N0 + (w.N - N0) * k; show();
      if (t < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
  }
  for (const r of [level, fall]) r.addEventListener('input', () => { stop(); show(); });
  key.addEventListener('click', balance);

  let grab = null;
  view.addEventListener('pointerdown', (e) => { grab = [e.clientX, yaw]; view.setPointerCapture(e.pointerId); });
  view.addEventListener('pointermove', (e) => { if (grab) { yaw = Math.max(-1.1, Math.min(1.1, grab[1] + (e.clientX - grab[0]) / 260)); show(); } });
  for (const n of ['pointerup', 'pointercancel']) view.addEventListener(n, () => { grab = null; });
  let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(show, 120); });
  show();
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(show);
})();
