// Rain on the sample lot: roof runoff fills each rainwater tank, then the full tank overflows
// to its pit and the water runs through the pits and the OSD to the council pit.
(() => {
  const svg = document.querySelector('.plate__svg'), key = document.querySelector('.rainkey');
  if (!svg || !key) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const NS = 'http://www.w3.org/2000/svg';
  const layer = svg.querySelector('.rain__flow'), sky = svg.querySelector('.rain__sky');
  const add = (parent, tag, cls) => { const n = document.createElementNS(NS, tag); n.setAttribute('class', cls); parent.append(n); return n; };
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const ramp = (t, a, b) => clamp((t - a) / (b - a));

  // one cycle, in seconds
  const T = 17, RAIN_END = 10, DRY = 0.3, SPEED = 15;
  const ROOFS = [
    { x: 20, y: 9, w: 30, h: 18, rows: [11.4, 14, 22.6, 25.2], gutter: [[50, 26], [50, 12], [51.6, 12]], tank: 0, full: 5.2 },
    { x: 20, y: 35, w: 30, h: 17, rows: [37.2, 39.8, 47.4, 50], gutter: [[50, 51], [50, 38], [51.6, 38]], tank: 1, full: 5.8 },
  ];
  // the second line joins the first at Pit 1
  const LINES = [
    { from: 0, pts: [[54, 14.6], [54, 18], [52, 21], [64, 21], [64, 53], [79, 52.5], [80, 65]] },
    { from: 1, pts: [[54, 40.6], [54, 53], [64, 53]] },
  ];

  const length = (pts) => pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
  // the part of a polyline between two distances along it
  function part(pts, a, b) {
    if (b <= a) return '';
    const out = []; let d = 0;
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], l = Math.hypot(x1 - x0, y1 - y0);
      const s = Math.max(a, d), e = Math.min(b, d + l);
      if (e > s) for (const q of out.length ? [e] : [s, e]) out.push(`${(x0 + (x1 - x0) * (q - d) / l).toFixed(2)},${(y0 + (y1 - y0) * (q - d) / l).toFixed(2)}`);
      d += l;
    }
    return out.join(' ');
  }
  const stream = (pts, cls) => {
    const wet = add(layer, 'polyline', 'wet ' + cls), run = add(layer, 'polyline', 'wet__run ' + cls), len = length(pts);
    return (a, b, t) => {
      const p = part(pts, a * len, b * len);
      wet.setAttribute('points', p); run.setAttribute('points', p);
      run.setAttribute('stroke-dashoffset', (-t * 42).toFixed(1));
    };
  };

  const tanks = [...svg.querySelectorAll('.tank__water')].map((n) => ({ n, x: +n.dataset.x, y: +n.dataset.y, r: 2.6 }));
  const names = svg.querySelectorAll('.tank__name');
  const roofs = ROOFS.map((r) => ({
    ...r, flow: stream(r.gutter, 'wet--gutter'),
    sheet: r.rows.map((y) => { const l = add(sky, 'line', 'sheetflow'); l.setAttribute('x1', r.x + 1); l.setAttribute('x2', r.x + r.w - 0.3); l.setAttribute('y1', y); l.setAttribute('y2', y); return l; }),
  }));
  const lines = LINES.map((l) => ({ ...l, len: length(l.pts), flow: stream(l.pts, 'wet--pipe') }));
  const drops = Array.from({ length: 36 }, (_, i) => ({ roof: ROOFS[i % 2], fall: add(sky, 'line', 'drop'), ring: add(sky, 'circle', 'ripple'), age: -Math.random() * 0.9, x: 0, y: 0 }));

  function water(k, level, t) {
    const { n, x, y, r } = tanks[k], top = y + r - 2 * r * level, w = level > 0.97 ? 0 : 0.22 * Math.sin(t * 5 + k);
    n.setAttribute('d', `M${x - r} ${top.toFixed(2)}Q${x - r / 2} ${(top - w).toFixed(2)} ${x} ${top.toFixed(2)}T${x + r} ${top.toFixed(2)}V${y + r}H${x - r}Z`);
  }
  const say = (k, s) => { if (names[k].textContent !== s) names[k].textContent = s; };

  function frame(t, dt) {
    const rain = ramp(t, 0, 0.6) * (1 - ramp(t, RAIN_END - 0.6, RAIN_END));
    for (const d of drops) {
      d.age += dt;
      if (d.age >= 0.75) { d.age = -Math.random() * 0.35; d.x = 0; }
      if (d.age >= 0 && !d.x && rain > Math.random()) { do { d.x = d.roof.x + 1.5 + Math.random() * (d.roof.w - 3); d.y = d.roof.y + 2.5 + Math.random() * (d.roof.h - 4); } while (d.x < 34 && Math.abs(d.y - d.roof.y - 11) < 5); }
      const f = d.age / 0.28, on = d.x && d.age >= 0;
      d.fall.style.opacity = on && f < 1 ? 0.95 : 0;
      d.ring.style.opacity = on && f >= 1 ? 0.8 * (1 - (d.age - 0.28) / 0.47) : 0;
      if (on && f < 1) {
        const y = d.y - Math.min(5, d.y - d.roof.y - 1.9) * (1 - f), x = d.x + 1.2 * (1 - f);
        d.fall.setAttribute('x1', x + 0.4); d.fall.setAttribute('y1', y - 1.7); d.fall.setAttribute('x2', x); d.fall.setAttribute('y2', y);
      } else if (on) { d.ring.setAttribute('cx', d.x); d.ring.setAttribute('cy', d.y); d.ring.setAttribute('r', (0.2 + 2.6 * (d.age - 0.28)).toFixed(2)); }
    }
    const sheet = ramp(t, 0.4, 1.2) * (1 - ramp(t, RAIN_END, RAIN_END + 0.6));
    roofs.forEach((r, k) => {
      r.sheet.forEach((l, i) => { l.style.opacity = 0.75 * sheet; l.setAttribute('stroke-dashoffset', (-t * 34 - i * 9).toFixed(1)); });
      r.flow(ramp(t, RAIN_END + 0.4, RAIN_END + 1), ramp(t, 0.9, 1.6), t);
      const up = DRY + (1 - DRY) * ramp(t, 1.6, r.full), use = ramp(t, RAIN_END + 1.8, T - 1.2);
      water(k, up - (1 - DRY) * use, t);
      say(k, t < 1.6 || use > 0 ? 'RWT' : t < r.full ? 'RWT filling' : 'RWT full');
    });
    lines.forEach((l) => {
      const start = ROOFS[l.from].full, stop = RAIN_END + 1;
      l.flow(clamp((t - stop) * SPEED / l.len), clamp((t - start) * SPEED / l.len), t);
    });
  }

  let t = 0, last = 0, raf = 0, seen = false, playing = !reduce.matches;
  const tick = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
    t = (t + dt) % T; frame(t, dt); raf = requestAnimationFrame(tick);
  };
  const sync = () => {
    cancelAnimationFrame(raf); raf = 0;
    if (playing && seen) { last = performance.now(); raf = requestAnimationFrame(tick); }
    key.classList.toggle('is-playing', playing);
    key.querySelector('.rainkey__txt').textContent = playing ? 'Pause rain' : 'Play rain';
  };
  key.hidden = false;
  key.addEventListener('click', () => { playing = !playing; sync(); });
  reduce.addEventListener('change', () => { if (reduce.matches) { playing = false; sync(); } });
  new IntersectionObserver((es) => { seen = es[es.length - 1].isIntersecting; sync(); }).observe(svg);
  sync();
})();
