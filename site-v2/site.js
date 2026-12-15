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

/* ---------- V2: vision comparison ---------- */
(function () {
  document.querySelectorAll('.compare-range').forEach(function (range) {
    var stage = range.closest('.compare-stage');
    function set() {
      stage.style.setProperty('--pos', range.value + '%');
      range.setAttribute('aria-valuetext', range.value + ' ' + (range.getAttribute('data-valuetext') || 'percent'));
    }
    range.addEventListener('input', set);
    set();
  });
})();

/* ---------- V2: technology panel, choose what the eye shows ---------- */
(function () {
  document.querySelectorAll('[data-tech-eye]').forEach(function (eye) {
    var svg = eye.querySelector('svg');
    var buttons = document.querySelectorAll('[data-tech-for="' + eye.id + '"]');
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        eye.setAttribute('data-mode', btn.getAttribute('data-tech'));
        if (svg) svg.setAttribute('aria-label', btn.getAttribute('data-label'));
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
      });
    });
  });
})();

/* ---------- V2: video library pop-up player ----------
   Each poster is a plain link to its MP4, so it works without this script. With it, a click opens a
   dialog; the video file is only requested then, and is released again when the dialog closes. */
(function () {
  var cards = document.querySelectorAll('a.vcard[data-video]');
  if (!cards.length || !window.HTMLDialogElement) return;
  var dlg = null, openedFrom = null, video, titleEl, groupEl, blurbEl, transcript, transcriptBody, loadedFor = '';

  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'vmodal';
    dlg.setAttribute('aria-labelledby', 'vmodal-title');
    dlg.innerHTML =
      '<div class="vmodal-box">' +
        '<button class="vmodal-close" type="button" aria-label="Close video"><svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
        '<div class="vmodal-player"><video controls playsinline preload="metadata"></video></div>' +
        '<div class="vmodal-side">' +
          '<span class="eyebrow"></span>' +
          '<h2 class="h3" id="vmodal-title" tabindex="-1"></h2>' +
          '<p class="blurb"></p>' +
          '<details class="vmodal-transcript"><summary>Read the transcript</summary><div></div></details>' +
          '<p class="caption">For general education. It is not medical advice and does not replace an exam.</p>' +
          '<a class="btn btn-primary" href="locations.html#appointment">Schedule Appointment</a>' +
        '</div>' +
      '</div>';
    document.body.appendChild(dlg);
    video = dlg.querySelector('video');
    groupEl = dlg.querySelector('.eyebrow');
    titleEl = dlg.querySelector('#vmodal-title');
    blurbEl = dlg.querySelector('.blurb');
    transcript = dlg.querySelector('.vmodal-transcript');
    transcriptBody = transcript.querySelector('div');
    dlg.querySelector('.vmodal-close').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', function () {
      video.pause();
      video.removeAttribute('src');
      while (video.firstChild) video.removeChild(video.firstChild);
      video.load();
      document.documentElement.classList.remove('is-modal-open');
      // Safari does not focus a link on click, so hand focus back to the poster ourselves.
      if (openedFrom && openedFrom.focus) openedFrom.focus();
    });
    transcript.addEventListener('toggle', function () {
      var url = transcript.getAttribute('data-src');
      if (!transcript.open || !url || loadedFor === url) return;
      loadedFor = url;
      transcriptBody.textContent = 'Loading…';
      fetch(url).then(function (r) { if (!r.ok) throw new Error(); return r.text(); }).then(function (text) {
        transcriptBody.textContent = '';
        text.split(/\n\s*\n/).forEach(function (para) {
          if (!para.trim()) return;
          var p = document.createElement('p'); p.textContent = para.trim().replace(/\s+/g, ' '); transcriptBody.appendChild(p);
        });
      }).catch(function () { loadedFor = ''; transcriptBody.textContent = 'The transcript could not be loaded.'; });
    });
  }

  function open(card) {
    if (!dlg) build();
    openedFrom = card;
    groupEl.textContent = card.getAttribute('data-group') || 'Eye education';
    titleEl.textContent = card.getAttribute('data-title') || '';
    blurbEl.textContent = card.getAttribute('data-blurb') || '';
    transcript.open = false; loadedFor = ''; transcriptBody.textContent = '';
    var t = card.getAttribute('data-transcript');
    transcript.hidden = !t;
    if (t) transcript.setAttribute('data-src', t);
    var poster = card.querySelector('img');
    if (poster) video.poster = poster.currentSrc || poster.src;
    // The videos carry their own on-screen captions, so this track is offered in the player's menu, not switched on.
    var cap = card.getAttribute('data-captions');
    if (cap) {
      var track = document.createElement('track');
      track.kind = 'captions'; track.srclang = 'en'; track.label = 'English'; track.src = cap;
      video.appendChild(track);
    }
    video.src = card.getAttribute('href');
    document.documentElement.classList.add('is-modal-open');
    dlg.showModal();
    titleEl.focus();
    var playing = video.play();
    if (playing && playing.catch) playing.catch(function () {});
  }

  cards.forEach(function (card) {
    card.addEventListener('click', function (e) {
      // Leave new-tab and download gestures alone.
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      open(card);
    });
  });
})();
