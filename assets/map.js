// Survey field for the hero and the close: contours traced from a seeded noise field by
// marching squares, every fifth heavier and labelled, paper grain and two fold creases.
(() => {
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  function rng(seed) {
    let s = seed >>> 0;
    return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  }

  function makeNoise(seed) {
    const r = rng(seed), N = 64, g = new Float32Array(N * N);
    for (let i = 0; i < g.length; i++) g[i] = r();
    const at = (x, y) => g[((y & (N - 1)) * N) + (x & (N - 1))];
    const sm = (t) => t * t * (3 - 2 * t);
    const v = (x, y) => {
      const xi = Math.floor(x), yi = Math.floor(y), xf = sm(x - xi), yf = sm(y - yi);
      const a = at(xi, yi), b = at(xi + 1, yi), c = at(xi, yi + 1), d = at(xi + 1, yi + 1);
      return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf;
    };
    return (x, y) => v(x, y) * 0.6 + v(x * 2.1 + 7, y * 2.1 + 3) * 0.28 + v(x * 4.3 + 11, y * 4.3 + 5) * 0.12;
  }

  function draw(canvas, opts) {
    const box = canvas.getBoundingClientRect();
    const W = Math.max(1, Math.round(box.width)), H = Math.max(1, Math.round(box.height));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = W * dpr; canvas.height = H * dpr;
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    const noise = makeNoise(opts.seed);
    const scale = opts.scale;
    const field = (x, y) => opts.top - opts.fall * (y / 900) + noise(x / scale, y / scale) * opts.relief;
    const step = 6, cols = Math.ceil(W / step) + 1, rows = Math.ceil(H / step) + 1;
    const z = new Float32Array(cols * rows);
    let lo = Infinity, hi = -Infinity;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const v = field(i * step, j * step); z[j * cols + i] = v; if (v < lo) lo = v; if (v > hi) hi = v;
    }
    const interval = opts.interval;
    const first = Math.ceil(lo / interval) * interval;
    const labelled = [];
    for (let lvl = first, k = Math.round(first / interval); lvl <= hi; lvl += interval, k++) {
      const heavy = k % 5 === 0;
      ctx.beginPath();
      ctx.strokeStyle = opts.stroke; ctx.globalAlpha = heavy ? opts.alphaHeavy : opts.alpha;
      ctx.lineWidth = heavy ? 1.1 : 0.7;
      let mid = null, best = Infinity;
      for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
        const a = z[j * cols + i], b = z[j * cols + i + 1], c = z[(j + 1) * cols + i + 1], d = z[(j + 1) * cols + i];
        const idx = (a > lvl) | ((b > lvl) << 1) | ((c > lvl) << 2) | ((d > lvl) << 3);
        if (idx === 0 || idx === 15) continue;
        const x = i * step, y = j * step;
        const e = [
          [x + step * (lvl - a) / (b - a), y],
          [x + step, y + step * (lvl - b) / (c - b)],
          [x + step * (lvl - d) / (c - d), y + step],
          [x, y + step * (lvl - a) / (d - a)],
        ];
        const segs = { 1: [[3, 0]], 2: [[0, 1]], 3: [[3, 1]], 4: [[1, 2]], 5: [[3, 0], [1, 2]], 6: [[0, 2]], 7: [[3, 2]], 8: [[2, 3]], 9: [[0, 2]], 10: [[0, 1], [2, 3]], 11: [[1, 2]], 12: [[1, 3]], 13: [[0, 1]], 14: [[3, 0]] }[idx];
        for (const [p, q] of segs) {
          ctx.moveTo(e[p][0], e[p][1]); ctx.lineTo(e[q][0], e[q][1]);
          if (heavy) {
            const dx = Math.abs(x - opts.labelX * W);
            if (dx < best && y > H * 0.08 && y < H * opts.labelMaxY) { best = dx; mid = [x, y]; }
          }
        }
      }
      ctx.stroke();
      if (heavy && mid && opts.labels) labelled.push([mid, lvl]);
    }
    ctx.globalAlpha = 1;
    if (opts.labels) {
      ctx.font = `400 11px ${css('--font-outlier') || 'monospace'}`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for (const [[x, y], lvl] of labelled) {
        const t = lvl.toFixed(2), w = ctx.measureText(t).width + 6;
        ctx.fillStyle = opts.paper; ctx.fillRect(x - w / 2, y - 7, w, 14);
        ctx.fillStyle = opts.stroke; ctx.fillText(t, x, y);
      }
    }
    if (opts.grain) {
      const r = rng(opts.seed + 9);
      ctx.fillStyle = opts.ink;
      for (let n = 0; n < (W * H) / 260; n++) { ctx.globalAlpha = 0.03 + r() * 0.04; ctx.fillRect(r() * W, r() * H, 1, 1); }
      ctx.globalAlpha = 1;
      for (const [x0, y0, x1, y1] of [[W * 0.36, 0, W * 0.36, H], [0, H * 0.5, W, H * 0.5]]) {
        const g = ctx.createLinearGradient(x0 - (y1 - y0 ? 6 : 0), y0 - (y1 - y0 ? 0 : 6), x0 + (y1 - y0 ? 6 : 0), y0 + (y1 - y0 ? 0 : 6));
        g.addColorStop(0, 'transparent'); g.addColorStop(0.45, opts.creaseDark); g.addColorStop(0.55, opts.creaseLight); g.addColorStop(1, 'transparent');
        ctx.fillStyle = g;
        if (x0 === x1) ctx.fillRect(x0 - 6, 0, 12, H); else ctx.fillRect(0, y0 - 6, W, 12);
      }
    }
  }

  function setup() {
    const maps = document.querySelectorAll('canvas[data-survey]');
    const run = () => maps.forEach((c) => {
      const close = c.dataset.survey === 'close';
      draw(c, {
        seed: close ? 4127 : 2311, scale: close ? 260 : 340, top: 86.9, fall: close ? 0.5 : 1.3, relief: close ? 0.9 : 0.55,
        interval: 0.05, labels: !close, labelX: 0.635, labelMaxY: 0.62,
        stroke: close ? css('--color-ink') : css('--color-contour'),
        alpha: close ? 0.16 : 0.5, alphaHeavy: close ? 0.3 : 0.9,
        paper: css('--color-paper'), ink: css('--color-ink'), grain: !close,
        creaseDark: css('--color-crease-dark'), creaseLight: css('--color-crease-light'),
      });
      c.closest('[data-map]')?.classList.add('is-drawn');
    });
    run();
    let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(run, 120); });
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(setup); else setup();
})();
