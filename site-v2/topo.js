/* Eye Site Sacramento — illustrative corneal topography map.
   Draws the kind of map a corneal topographer produces: curvature in diopters, warm colors steeper,
   cool colors flatter. Two made-up examples: a round cornea (even rings of color) and regular
   astigmatism (a vertical bow-tie). Not patient data; the caption beside the canvas says so.
   Markup:  <canvas data-topo="astig" id="x"></canvas>
            <button data-topo-for="x" data-topo-mode="round" aria-pressed="false">Round cornea</button>
            <p data-topo-desc="x"></p>
   Add data-topo-static to draw the finished map at once (used in cards). No dependencies. */
(function () {
  var canvases = document.querySelectorAll('canvas[data-topo]');
  if (!canvases.length) return;

  var STOPS = [
    [38.0, [22, 48, 122]], [39.5, [28, 96, 178]], [41.0, [46, 156, 196]], [42.0, [58, 176, 132]],
    [43.0, [128, 196, 84]], [44.0, [226, 212, 72]], [45.0, [240, 163, 43]], [46.0, [226, 104, 48]], [47.5, [198, 50, 50]]
  ];
  function colorFor(k) {
    if (k <= STOPS[0][0]) return STOPS[0][1];
    for (var i = 1; i < STOPS.length; i++) {
      if (k <= STOPS[i][0]) {
        var a = STOPS[i - 1], b = STOPS[i], t = (k - a[0]) / (b[0] - a[0]);
        return [a[1][0] + (b[1][0] - a[1][0]) * t, a[1][1] + (b[1][1] - a[1][1]) * t, a[1][2] + (b[1][2] - a[1][2]) * t];
      }
    }
    return STOPS[STOPS.length - 1][1];
  }
  // Curvature at a point (nx, ny in -1..1). Every cornea flattens toward its edge; astigmatism adds a
  // steep vertical meridian and a flat horizontal one, which reads as a warm bow-tie.
  function power(nx, ny, astig) {
    var r = Math.sqrt(nx * nx + ny * ny), k = 43.2 - 3.0 * r * r;
    if (astig) {
      var lobe = Math.cos(2 * (Math.atan2(-ny, nx) - Math.PI / 2));
      var reach = Math.exp(-Math.pow(r / 0.62, 2.2));
      var rise = (1 - Math.exp(-Math.pow(r / 0.18, 2))) * (0.6 + 1.2 * r);
      k += 3.0 * lobe * reach * rise + (ny > 0 ? 0.3 * ny * reach : 0);
    }
    return k;
  }
  function build(size, astig) {
    var off = document.createElement('canvas'); off.width = off.height = size;
    var c = off.getContext('2d'), img = c.createImageData(size, size), d = img.data, R = size / 2;
    for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) {
      var nx = (x - R) / R, ny = (y - R) / R, rr = nx * nx + ny * ny, i = (y * size + x) * 4;
      if (rr > 1) { d[i + 3] = 0; continue; }
      var col = colorFor(power(nx, ny, astig)), edge = Math.min(1, (1 - Math.sqrt(rr)) * R / 1.5);
      d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2]; d[i + 3] = 255 * edge;
    }
    c.putImageData(img, 0, 0);
    return off;
  }

  var TEXT = {
    round: { label: 'Illustrative corneal map of a round cornea: even rings of color, green at the center and cooler toward the edge.',
             desc: 'Even rings of color: this cornea curves the same amount in every direction.' },
    astig: { label: 'Illustrative corneal map showing astigmatism: a warm, steeper bow-tie running top to bottom across a cooler, flatter cornea.',
             desc: 'A warm bow-tie: this cornea is steeper top to bottom than side to side. That is astigmatism, and it changes which lens or laser treatment fits.' }
  };

  function setup(cv) {
    var ctx = cv.getContext('2d'), maps = {}, raf = 0;
    var mode = cv.getAttribute('data-topo') === 'round' ? 'round' : 'astig';
    var isStatic = cv.hasAttribute('data-topo-static');
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    // The map is drawn complete and at rest: no scroll-triggered reveal. Only the toggle fades (240ms).
    var started = true, blend = mode === 'astig' ? 1 : 0;       // blend: 0 round .. 1 astigmatism

    function draw(p) {                      // p: 0 (rings only) to 1 (full map)
      var w = cv.width, h = cv.height, s = Math.min(w, h), cx = w / 2, cy = h / 2;
      var pad = s * (isStatic ? 0.06 : 0.105), R = s / 2 - pad, u = s / 520;
      ctx.clearRect(0, 0, w, h);
      var reveal = Math.max(0, Math.min(1, (p - 0.25) / 0.75));
      if (reveal > 0 && maps.round) {
        ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R * (0.02 + 0.98 * reveal), 0, Math.PI * 2); ctx.clip();
        var base = 0.25 + 0.75 * reveal;
        if (blend < 1) { ctx.globalAlpha = base; ctx.drawImage(maps.round, cx - R, cy - R, R * 2, R * 2); }
        if (blend > 0) { ctx.globalAlpha = base * blend; ctx.drawImage(maps.astig, cx - R, cy - R, R * 2, R * 2); }
        ctx.restore();
      }
      // Placido rings: the pattern the instrument projects onto the cornea.
      var rings = 14, shown = Math.min(1, p / 0.45);
      ctx.lineWidth = Math.max(1, 1 * u);
      for (var i = 1; i <= rings; i++) {
        var f = i / rings; if (f > shown) break;
        ctx.strokeStyle = 'rgba(255,255,255,' + (reveal > 0 ? 0.16 : 0.34) + ')';
        ctx.beginPath(); ctx.arc(cx, cy, R * f, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.strokeStyle = 'rgba(179,207,234,0.7)'; ctx.lineWidth = Math.max(1, 1.25 * u);
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = Math.max(1, 1 * u);
      ctx.beginPath(); ctx.moveTo(cx - R, cy); ctx.lineTo(cx + R, cy); ctx.moveTo(cx, cy - R); ctx.lineTo(cx, cy + R); ctx.stroke();
      if (!isStatic) {
        ctx.fillStyle = 'rgba(179,207,234,0.92)'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var dpr = cv.width / (cv.getBoundingClientRect().width || cv.width), fpx = Math.max(12 * dpr, Math.round(11 * u));
        ctx.font = '500 ' + fpx + 'px Inter, "Segoe UI", system-ui, sans-serif';
        for (var a = 0; a < 360; a += 15) {
          var rad = a * Math.PI / 180, major = a % 90 === 0, mid = a % 30 === 0;
          var len = (major ? 9 : mid ? 6 : 3.5) * u, x1 = cx + Math.cos(rad) * R, y1 = cy - Math.sin(rad) * R;
          ctx.strokeStyle = 'rgba(179,207,234,' + (mid ? 0.8 : 0.45) + ')';
          ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(cx + Math.cos(rad) * (R + len), cy - Math.sin(rad) * (R + len)); ctx.stroke();
          if (major) ctx.fillText(a + '°', cx + Math.cos(rad) * (R + Math.max(26 * u, fpx * 1.7)), cy - Math.sin(rad) * (R + Math.max(24 * u, fpx * 1.45)));
        }
      }
      if (reveal > 0.85) {                  // pupil outline, and the steep meridian when there is one
        var k = (reveal - 0.85) / 0.15;
        ctx.setLineDash([5 * u, 5 * u]); ctx.strokeStyle = 'rgba(255,255,255,' + 0.75 * k + ')'; ctx.lineWidth = Math.max(1, 1.25 * u);
        ctx.beginPath(); ctx.arc(cx, cy, R * 0.3, 0, Math.PI * 2); ctx.stroke();
        if (blend > 0) {
          ctx.strokeStyle = 'rgba(16,32,64,' + 0.75 * k * blend + ')';
          ctx.beginPath(); ctx.moveTo(cx, cy - R * 0.92); ctx.lineTo(cx, cy + R * 0.92); ctx.stroke();
        }
        ctx.setLineDash([]);
      }
    }
    function size() {
      var box = cv.getBoundingClientRect(); if (!box.width) return;
      var dpr = Math.min(window.devicePixelRatio || 1, 2), px = Math.round(box.width * dpr);
      if (cv.width !== px || !maps.round) {
        cv.width = px; cv.height = px;
        var m = Math.max(64, Math.round(px * (isStatic ? 0.88 : 0.79)));
        maps.round = build(m, false); maps.astig = build(m, true);
      }
      draw(started ? 1 : 0.0001);
    }
    function animate(dur, fn) {
      cancelAnimationFrame(raf);
      if (reduce) { fn(1); return; }
      var t0 = performance.now();
      (function step(now) {
        var t = Math.min(1, Math.max(0, (now - t0) / dur)), e = 1 - Math.pow(1 - t, 3);
        fn(e); if (t < 1) raf = requestAnimationFrame(step);
      })(t0);
    }
    function setMode(next) {
      if (next === mode) return;
      mode = next;
      var from = blend, to = mode === 'astig' ? 1 : 0;
      animate(240, function (e) { blend = from + (to - from) * e; draw(1); });
      describe();
    }
    function describe() {
      cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', TEXT[mode].label);
      if (!cv.id) return;
      document.querySelectorAll('[data-topo-for="' + cv.id + '"]').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-topo-mode') === mode));
      });
      var d = document.querySelector('[data-topo-desc="' + cv.id + '"]');
      if (d) d.textContent = TEXT[mode].desc;
    }
    if (cv.id) document.querySelectorAll('[data-topo-for="' + cv.id + '"]').forEach(function (b) {
      b.addEventListener('click', function () { setMode(b.getAttribute('data-topo-mode') === 'round' ? 'round' : 'astig'); });
    });
    describe(); size();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { cancelAnimationFrame(raf); size(); }, 120); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { draw(started ? 1 : 0.0001); });
  }
  canvases.forEach(setup);
})();
