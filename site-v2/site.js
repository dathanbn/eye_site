/* Eye Site Sacramento — small, dependency-free behaviours */
(function () {
  var nav = document.querySelector('.nav');
  var toggle = document.querySelector('.nav-toggle');
  var sheet = document.querySelector('.nav-sheet');

  // Frost the nav once the page scrolls past the hero's top edge.
  function onScroll() {
    if (!nav) return;
    nav.classList.toggle('is-scrolled', window.scrollY > 24);
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Mobile sheet. While it is open the rest of the page is inert, so keyboard and
  // screen-reader users stay inside the menu; the phone numbers stay reachable.
  if (toggle && sheet) {
    var behind = document.querySelectorAll('main, footer');
    function setOpen(open) {
      sheet.classList.toggle('is-open', open);
      if (nav) nav.classList.toggle('is-menu-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      toggle.querySelector('.icon-menu').toggleAttribute('hidden', open);
      toggle.querySelector('.icon-close').toggleAttribute('hidden', !open);
      document.body.style.overflow = open ? 'hidden' : '';
      behind.forEach(function (el) { el.inert = open; });
    }
    toggle.addEventListener('click', function () { setOpen(!sheet.classList.contains('is-open')); });
    sheet.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { setOpen(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sheet.classList.contains('is-open')) { setOpen(false); toggle.focus(); }
    });
    // Leaving the phone layout closes the menu so the page is never left locked.
    if (window.matchMedia) {
      var wide = window.matchMedia('(min-width: 1024px)');
      var onWide = function () { if (wide.matches && sheet.classList.contains('is-open')) setOpen(false); };
      if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
    }
  }

  // Appointment request form: validate on blur and submit, then show a confirmation.
  // There is no backend yet; wire the fetch() below to the practice's form handler.
  var form = document.querySelector('form.form');
  if (form) {
    function setError(field, message) {
      var wrap = field.closest('.field');
      var help = wrap.querySelector('.help');
      wrap.classList.toggle('is-error', !!message);
      if (help) help.textContent = message || help.getAttribute('data-default') || '';
      field.setAttribute('aria-invalid', message ? 'true' : 'false');
    }
    function validate(field) {
      var v = field.value.trim();
      if (field.required && !v) return 'This field is required.';
      if (field.type === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return 'Enter a full email address, like maria@example.com.';
      if (field.name === 'phone' && v && v.replace(/\D/g, '').length < 10) return 'Enter a 10-digit phone number.';
      return '';
    }
    form.querySelectorAll('.control').forEach(function (f) {
      var help = f.closest('.field').querySelector('.help');
      if (help) help.setAttribute('data-default', help.textContent);
      if (help && f.id) { help.id = f.id + '-help'; f.setAttribute('aria-describedby', help.id); }
      f.addEventListener('blur', function () { setError(f, validate(f)); });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var firstBad = null;
      form.querySelectorAll('.control').forEach(function (f) {
        var msg = validate(f);
        setError(f, msg);
        if (msg && !firstBad) firstBad = f;
      });
      if (firstBad) { firstBad.focus(); return; }
      var data = Object.fromEntries(new FormData(form).entries());
      var office = data.office === 'folsom' ? 'Folsom' : 'Sacramento';
      var done = document.createElement('div');
      done.className = 'form-success';
      done.setAttribute('role', 'status');
      done.setAttribute('tabindex', '-1');
      done.innerHTML = '<strong>Request received.</strong> Our ' + office + ' office will call you at ' + data.phone + ' within one business day to confirm a time.';
      form.replaceWith(done);
      done.focus();
    });
  }
})();

/* ---------- V2: top bar slides away on scroll ---------- */
(function () {
  var root = document.documentElement, bar = document.querySelector('.utility');
  function onScroll() {
    var scrolled = window.scrollY > 24;
    // Never pull the bar out from under someone who is using it with the keyboard.
    if (scrolled && bar && bar.contains(document.activeElement)) return;
    root.classList.toggle('is-scrolled', scrolled);
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
  if (bar) bar.addEventListener('focusout', function () { setTimeout(onScroll, 0); });
})();

/* ---------- V2: technology panel. Hover or focus a row to see its blurb; a click keeps it open. ---------- */
(function () {
  var root = document.querySelector('[data-tech]');
  if (!root) return;
  var eye = root.querySelector('[data-tech-eye]'), svg = eye.querySelector('svg');
  var items = [].slice.call(root.querySelectorAll('.tech-item'));
  var canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var pinned = null, peek = null;
  function render() {
    var shown = peek || pinned;
    items.forEach(function (it) {
      var btn = it.querySelector('button'), k = btn.getAttribute('data-tech');
      it.classList.toggle('is-shown', k === shown);
      it.classList.toggle('is-open', k === pinned);
      btn.setAttribute('aria-expanded', k === pinned ? 'true' : 'false');
      if (k === shown) {
        eye.setAttribute('data-mode', k);
        if (svg) svg.setAttribute('aria-label', btn.getAttribute('data-label'));
      }
    });
    root.classList.toggle('has-pop', !!shown);
  }
  items.forEach(function (it) {
    var btn = it.querySelector('button'), k = btn.getAttribute('data-tech');
    btn.addEventListener('click', function () {
      if (pinned === k) { pinned = null; peek = null; } else { pinned = k; }
      render();
    });
    if (canHover) {
      it.addEventListener('mouseenter', function () { peek = k; render(); });
      it.addEventListener('mouseleave', function () { if (peek === k) { peek = null; render(); } });
    }
    btn.addEventListener('focus', function () { if (btn.matches(':focus-visible')) { peek = k; render(); } });
    btn.addEventListener('blur', function () { if (peek === k) { peek = null; render(); } });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && (pinned || peek)) { pinned = null; peek = null; render(); }
  });
})();

/* ---------- V2: Specialties page. A slider under each picture sets --v from 0 to 1; the styles do the rest. ---------- */
(function () {
  var draw = {
    // Light through the eye: the slider moves the point of focus from in front of the retina onto it.
    focus: function (stage, v) {
      var fx = 6.6 + 3.5 * v, k = 1 - 17.5 / (fx + 7.4);
      stage.querySelectorAll('.ray').forEach(function (r) {
        var y = +r.getAttribute('data-y'), yl = y * 0.7, xc = -4.74 - Math.sqrt(60.84 - y * y);
        r.setAttribute('d', 'M-30 ' + y + 'L' + xc.toFixed(2) + ' ' + y + 'L-7.4 ' + yl.toFixed(2) + 'L10.1 ' + (yl * k).toFixed(2));
      });
      ['.spot', '.halo'].forEach(function (sel) { var el = stage.querySelector(sel); if (el) el.setAttribute('cx', fx.toFixed(2)); });
      var blur = stage.querySelector('.blur');
      if (blur) blur.setAttribute('ry', (0.06 + 1.82 * Math.abs(k)).toFixed(2));
      var svg = stage.querySelector('svg');
      if (svg) svg.setAttribute('aria-label', 'A cross-section of an eye. Light comes to a focus ' + (v > 0.92 ? 'on the retina.' : 'in front of the retina, as in a nearsighted eye.'));
    },
    // An Amsler grid whose lines bend near the center as the slider moves.
    amsler: function (stage, v) {
      var box = stage.querySelector('.amsler');
      if (!box) return;
      var N = 12, S = 20, X0 = 80, Y0 = 30, CX = 200, CY = 150, i, t;
      if (!box.firstChild) {
        var h = '<svg viewBox="0 0 400 300" aria-hidden="true" focusable="false"><defs><radialGradient id="amsler-smudge"><stop offset="0" stop-color="#8794a8" stop-opacity="0.96"/><stop offset="0.5" stop-color="#8794a8" stop-opacity="0.6"/><stop offset="1" stop-color="#8794a8" stop-opacity="0"/></radialGradient></defs>';
        for (i = 0; i <= 2 * N + 1; i++) h += '<path fill="none" stroke="#b3cfea" stroke-opacity="' + (i % (N + 1) === 0 || i % (N + 1) === N ? '0.95' : '0.6') + '" stroke-width="1"/>';
        box.innerHTML = h + '<circle class="smudge" cx="' + CX + '" cy="' + CY + '" r="62" fill="url(#amsler-smudge)"/><circle cx="' + CX + '" cy="' + CY + '" r="3.2" fill="#fff"/></svg>';
      }
      function at(x, y) {
        var dx = x - CX, dy = y - CY, a = v * 9 * Math.exp(-(dx * dx + dy * dy) / 6050);
        return (x + a * Math.sin(dy / 13 + 1)).toFixed(1) + ' ' + (y + a * Math.cos(dx / 11)).toFixed(1);
      }
      var paths = box.querySelectorAll('path');
      for (i = 0; i <= N; i++) {
        var hz = '', vt = '';
        for (t = 0; t <= N * S; t += 5) {
          hz += (t ? 'L' : 'M') + at(X0 + t, Y0 + i * S);
          vt += (t ? 'L' : 'M') + at(X0 + i * S, Y0 + t);
        }
        paths[i].setAttribute('d', hz);
        paths[N + 1 + i].setAttribute('d', vt);
      }
      box.querySelector('.smudge').setAttribute('opacity', Math.max(0, (v - 0.25) / 0.75).toFixed(2));
    }
  };
  document.querySelectorAll('[data-stage]').forEach(function (stage) {
    var input = stage.querySelector('input[type="range"]');
    if (!input) return;
    var steps = (input.getAttribute('data-steps') || '').split('|'), fn = draw[stage.getAttribute('data-stage')];
    function set() {
      var v = input.value / 100;
      stage.style.setProperty('--v', v);
      if (steps.length > 1) input.setAttribute('aria-valuetext', steps[Math.min(steps.length - 1, Math.floor(v * steps.length))]);
      if (fn) fn(stage, v);
    }
    input.addEventListener('input', set);
    set();
  });
  // "Which is clearer, 1 or 2?"
  document.querySelectorAll('[data-lenses]').forEach(function (fig) {
    var chart = fig.querySelector('.chart'), btns = fig.querySelectorAll('button[data-lens]');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        chart.setAttribute('data-lens', b.getAttribute('data-lens'));
        btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      });
    });
  });
  // Basic or premium lens: swap the picture and the list.
  document.querySelectorAll('[data-chooser]').forEach(function (box) {
    var btns = box.querySelectorAll('button[data-choice]');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var c = b.getAttribute('data-choice');
        btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        box.querySelectorAll('[data-panel]').forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== c; });
      });
    });
  });
})();

/* ---------- V2: video pop-up player ----------
   Each video link is a plain link to its MP4, so it works without this script. With it, a click opens a
   dialog that holds only the video and its controls: a seek bar, back and forward ten seconds, sound
   and the transcript. The file is requested when the dialog opens and released when it closes. */
(function () {
  var cards = document.querySelectorAll('a[data-video]');
  if (!cards.length || !window.HTMLDialogElement) return;
  var dlg = null, openedFrom = null, video, stage, seek, nowEl, totalEl, playBtn, muteBtn, trBtn, trPanel, trBody;
  var loadedFor = '', trUrl = '', raf = 0, scrubbing = false;
  var S = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">';
  var TEN = '<text x="12" y="15.4" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="7.5" font-weight="600" fill="currentColor" stroke="none">10</text></svg>';
  var I = {
    play: '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>',
    pause: '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4.5" width="4.2" height="15" rx="1"/><rect x="13.8" y="4.5" width="4.2" height="15" rx="1"/></svg>',
    back: S + '<path d="M1 4v6h6"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>' + TEN,
    fwd: S + '<path d="M23 4v6h-6"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>' + TEN,
    sound: S + '<path d="M11 5L6 9H2v6h4l5 4V5z"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>',
    muted: S + '<path d="M11 5L6 9H2v6h4l5 4V5z"/><path d="M23 9l-6 6M17 9l6 6"/></svg>',
    text: S + '<path d="M4 6h16M4 12h16M4 18h10"/></svg>',
    close: S + '<path d="M6 6l12 12M18 6L6 18"/></svg>'
  };

  function clock(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2); }
  function length() { return isFinite(video.duration) && video.duration ? video.duration : parseFloat(seek.max) || 0; }
  function paint() {
    var d = length(), t = scrubbing ? parseFloat(seek.value) : video.currentTime;
    if (!scrubbing) seek.value = t;
    seek.style.setProperty('--p', (d ? Math.min(100, (t / d) * 100) : 0) + '%');
    nowEl.textContent = clock(t);
    seek.setAttribute('aria-valuetext', clock(t) + ' of ' + clock(d));
  }
  function loop() { paint(); raf = video.paused ? 0 : requestAnimationFrame(loop); }
  function state() {
    var p = video.paused;
    playBtn.innerHTML = p ? I.play : I.pause;
    playBtn.setAttribute('aria-label', p ? 'Play' : 'Pause');
    stage.classList.toggle('is-paused', p);
    if (!p && !raf) raf = requestAnimationFrame(loop);
    paint();
  }
  function toggle() {
    if (video.paused) { var r = video.play(); if (r && r.catch) r.catch(function () {}); }
    else video.pause();
  }
  function skip(s) {
    var d = length();
    video.currentTime = Math.min(Math.max(0, video.currentTime + s), d ? Math.max(0, d - 0.1) : 0);
    paint();
  }
  function setMuted(m) {
    video.muted = m;
    muteBtn.innerHTML = m ? I.muted : I.sound;
    muteBtn.setAttribute('aria-label', m ? 'Turn sound on' : 'Turn sound off');
  }
  function setTranscript(on) {
    trPanel.hidden = !on;
    trBtn.setAttribute('aria-expanded', on ? 'true' : 'false');
    stage.classList.toggle('has-text', on);
    if (!on) return;
    trPanel.focus();
    if (!trUrl || loadedFor === trUrl) return;
    loadedFor = trUrl;
    trBody.textContent = 'Loading…';
    fetch(trUrl).then(function (r) { if (!r.ok) throw new Error(); return r.text(); }).then(function (text) {
      trBody.textContent = '';
      text.split(/\n\s*\n/).forEach(function (para) {
        if (!para.trim()) return;
        var p = document.createElement('p'); p.textContent = para.trim().replace(/\s+/g, ' '); trBody.appendChild(p);
      });
    }).catch(function () { loadedFor = ''; trBody.textContent = 'The transcript could not be loaded.'; });
  }

  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'vmodal';
    dlg.innerHTML =
      '<div class="vmodal-box">' +
        '<button class="vmodal-close" type="button" aria-label="Close video">' + I.close + '</button>' +
        '<div class="vp-stage is-paused">' +
          '<video playsinline preload="metadata"></video>' +
          '<span class="vp-big" aria-hidden="true">' + I.play + '</span>' +
          '<div class="vp-text" id="vp-text" role="region" aria-label="Transcript" tabindex="0" hidden><div></div></div>' +
        '</div>' +
        '<div class="vp-bar">' +
          '<div class="vp-seekrow"><span class="vp-time" data-now>0:00</span>' +
            '<input class="vp-seek" type="range" min="0" max="100" step="any" value="0" aria-label="Seek">' +
            '<span class="vp-time" data-total>0:00</span></div>' +
          '<div class="vp-buttons">' +
            '<button class="vp-btn" type="button" data-act="text" aria-label="Transcript" title="Transcript" aria-expanded="false" aria-controls="vp-text">' + I.text + '</button>' +
            '<span class="vp-main">' +
              '<button class="vp-btn" type="button" data-act="back" aria-label="Back 10 seconds" title="Back 10 seconds">' + I.back + '</button>' +
              '<button class="vp-btn vp-play" type="button" data-act="play" aria-label="Play">' + I.play + '</button>' +
              '<button class="vp-btn" type="button" data-act="fwd" aria-label="Forward 10 seconds" title="Forward 10 seconds">' + I.fwd + '</button>' +
            '</span>' +
            '<button class="vp-btn" type="button" data-act="mute" aria-label="Turn sound off">' + I.sound + '</button>' +
          '</div>' +
        '</div>' +
      '</div>';
    document.body.appendChild(dlg);
    video = dlg.querySelector('video');
    stage = dlg.querySelector('.vp-stage');
    seek = dlg.querySelector('.vp-seek');
    nowEl = dlg.querySelector('[data-now]');
    totalEl = dlg.querySelector('[data-total]');
    playBtn = dlg.querySelector('[data-act="play"]');
    muteBtn = dlg.querySelector('[data-act="mute"]');
    trBtn = dlg.querySelector('[data-act="text"]');
    trPanel = dlg.querySelector('.vp-text');
    trBody = trPanel.querySelector('div');

    dlg.querySelector('.vmodal-close').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    playBtn.addEventListener('click', toggle);
    dlg.querySelector('[data-act="back"]').addEventListener('click', function () { skip(-10); });
    dlg.querySelector('[data-act="fwd"]').addEventListener('click', function () { skip(10); });
    muteBtn.addEventListener('click', function () { setMuted(!video.muted); });
    trBtn.addEventListener('click', function () { setTranscript(trPanel.hidden); });
    stage.addEventListener('click', function (e) { if (!trPanel.contains(e.target)) toggle(); });

    seek.addEventListener('input', function () { scrubbing = true; video.currentTime = parseFloat(seek.value) || 0; paint(); });
    seek.addEventListener('change', function () { scrubbing = false; paint(); });
    ['play', 'pause', 'ended'].forEach(function (n) { video.addEventListener(n, state); });
    ['timeupdate', 'seeked'].forEach(function (n) { video.addEventListener(n, paint); });
    ['loadedmetadata', 'durationchange'].forEach(function (n) {
      video.addEventListener(n, function () {
        if (!isFinite(video.duration) || !video.duration) return;
        seek.max = video.duration; totalEl.textContent = clock(video.duration); paint();
      });
    });
    dlg.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var k = e.key, inText = trPanel.contains(e.target), onButton = e.target.closest && e.target.closest('button');
      if (k === 'ArrowLeft' || k === 'ArrowRight') { e.preventDefault(); skip(k === 'ArrowLeft' ? -10 : 10); }
      else if ((k === ' ' || k === 'k') && !onButton && !inText) { e.preventDefault(); toggle(); }
      else if (k === 'm') setMuted(!video.muted);
    });
    dlg.addEventListener('close', function () {
      video.pause();
      if (raf) { cancelAnimationFrame(raf); raf = 0; }
      video.removeAttribute('src');
      video.load();
      document.documentElement.classList.remove('is-modal-open');
      // Safari does not focus a link on click, so hand focus back to the link ourselves.
      if (openedFrom && openedFrom.focus) openedFrom.focus();
    });
  }

  function open(card) {
    if (!dlg) build();
    openedFrom = card;
    dlg.setAttribute('aria-label', 'Video: ' + (card.getAttribute('data-title') || ''));
    trUrl = card.getAttribute('data-transcript') || ''; loadedFor = ''; trBody.textContent = '';
    trBtn.hidden = !trUrl;
    trPanel.hidden = true; trBtn.setAttribute('aria-expanded', 'false'); stage.classList.remove('has-text');
    video.poster = card.getAttribute('data-poster') || '';
    var d = parseFloat(card.getAttribute('data-duration')) || 0;
    scrubbing = false;
    seek.max = d || 100; seek.value = 0; totalEl.textContent = clock(d);
    video.src = card.getAttribute('href');
    setMuted(video.muted);
    document.documentElement.classList.add('is-modal-open');
    dlg.showModal();
    playBtn.focus();
    state();
    toggle();
  }

  cards.forEach(function (card) {
    card.addEventListener('click', function (e) {
      // Leave new-tab and download gestures alone.
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      open(card);
    });
  });

  // A row of videos that slides sideways, with arrow buttons.
  document.querySelectorAll('[data-shelf]').forEach(function (shelf) {
    var track = shelf.querySelector('.shelf-track'), btns = shelf.querySelectorAll('button[data-dir]');
    if (!track) return;
    function sync() {
      var max = track.scrollWidth - track.clientWidth - 6;
      btns.forEach(function (b) { b.setAttribute('aria-disabled', (b.getAttribute('data-dir') === '-1' ? track.scrollLeft <= 6 : track.scrollLeft >= max) ? 'true' : 'false'); });
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        track.scrollBy({ left: parseInt(b.getAttribute('data-dir'), 10) * track.clientWidth * 0.8, behavior: smooth ? 'smooth' : 'auto' });
      });
    });
    track.addEventListener('scroll', sync, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  });
})();
