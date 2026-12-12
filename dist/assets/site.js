(function () {
  var html = document.documentElement, body = document.body;
  var calm = function () { return html.classList.contains('calm') || matchMedia('(prefers-reduced-motion: reduce)').matches; };
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }

  /* ---------- Accessibility settings ---------- */
  var panel = $('#a11y'), a11yBtn = $('.a11y-toggle');
  function applyPrefs() {
    var t = get('inv-text') || '0', c = get('inv-contrast') || '0', m = get('inv-motion') || '0';
    html.classList.toggle('t-1', t === '1'); html.classList.toggle('t-2', t === '2');
    html.classList.toggle('hc', c === '1'); html.classList.toggle('calm', m === '1');
    $$('[data-pref]', panel || document).forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.val === (get('inv-' + b.dataset.pref) || '0')));
    });
  }
  applyPrefs();
  function closeA11y() { if (panel && panel.classList.contains('open')) { panel.classList.remove('open'); a11yBtn.setAttribute('aria-expanded', 'false'); } }
  if (panel && a11yBtn) {
    a11yBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = panel.classList.toggle('open');
      a11yBtn.setAttribute('aria-expanded', String(open));
      if (open) panel.querySelector('button').focus();
    });
    panel.addEventListener('click', function (e) {
      e.stopPropagation();
      var b = e.target.closest('[data-pref]');
      if (b) { set('inv-' + b.dataset.pref, b.dataset.val); applyPrefs(); if (b.dataset.pref === 'motion') location.reload(); }
      if (e.target.closest('.close')) closeA11y();
    });
  }

  /* ---------- Header ---------- */
  var hdr = $('.site-header');
  var heroed = !!$('.hero, .phero, .chero');
  if (heroed) body.classList.add('on-hero');
  var lastY = 0;
  function onScroll() {
    var y = window.scrollY;
    if (hdr) {
      hdr.classList.toggle('solid', !heroed || y > 40);
      hdr.classList.toggle('hide', y > 500 && y > lastY && !body.classList.contains('menu-open') && !$('.has-drop.open'));
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  $$('.has-drop').forEach(function (d) {
    var b = d.querySelector('button.top'), t;
    function open(v) { d.classList.toggle('open', v); b.setAttribute('aria-expanded', String(v)); }
    b.addEventListener('click', function (e) { e.stopPropagation(); open(!d.classList.contains('open')); });
    if (matchMedia('(hover: hover)').matches) {
      d.addEventListener('mouseenter', function () { clearTimeout(t); open(true); });
      d.addEventListener('mouseleave', function () { t = setTimeout(function () { open(false); }, 180); });
    }
  });
  var lw = $('.lang-wrap');
  if (lw) lw.querySelector('button').addEventListener('click', function (e) { e.stopPropagation(); var o = lw.classList.toggle('open'); this.setAttribute('aria-expanded', String(o)); });
  document.addEventListener('click', function () {
    $$('.has-drop.open').forEach(function (d) { d.classList.remove('open'); });
    if (lw) lw.classList.remove('open');
    closeA11y();
  });

  var mb = $('.menu-btn'), nav = $('#mainnav');
  function toggleMenu(v) {
    body.classList.toggle('menu-open', v); nav.classList.toggle('open', v);
    mb.setAttribute('aria-expanded', String(v)); mb.setAttribute('aria-label', v ? mb.dataset.close : mb.dataset.open);
    mb.innerHTML = v ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6l12 12M18 6L6 18"/></svg>' : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 8h16M4 16h16"/></svg>';
    body.style.overflow = v ? 'hidden' : '';
  }
  if (mb && nav) {
    mb.addEventListener('click', function () { toggleMenu(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) toggleMenu(false); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    $$('.has-drop.open').forEach(function (d) { d.classList.remove('open'); });
    if (lw) lw.classList.remove('open');
    closeA11y();
    if (body.classList.contains('menu-open')) toggleMenu(false);
  });

  /* ---------- Hero stage ---------- */
  var stage = $('.stage');
  if (stage) {
    var slides = $$('.slide', stage), bars = $$('.bars button', stage), caps = $$('.capset > a', stage);
    var i = 0, timer = null, DUR = 6000, paused = false;
    stage.style.setProperty('--dur', DUR + 'ms');
    var show = function (n, auto) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('on', k === i); });
      caps.forEach(function (c, k) { c.classList.toggle('on', k === i); });
      bars.forEach(function (b, k) { b.classList.remove('run'); b.classList.toggle('done', k < i); b.setAttribute('aria-current', String(k === i)); });
      clearTimeout(timer);
      if (auto !== false && !calm()) { void bars[i].offsetWidth; bars[i].classList.add('run'); timer = setTimeout(next, DUR); }
      else bars[i].classList.add('done');
    };
    var next = function () { if (!paused) show(i + 1); else timer = setTimeout(next, 400); };
    bars.forEach(function (b, k) { b.addEventListener('click', function () { show(k); }); });
    stage.addEventListener('mouseenter', function () { paused = true; stage.classList.add('paused'); });
    stage.addEventListener('mouseleave', function () { paused = false; stage.classList.remove('paused'); });
    document.addEventListener('visibilitychange', function () { paused = document.hidden; });
    show(0, !calm());
  }

  /* ---------- Services preview ---------- */
  var pick = $('.svc-pick');
  if (pick) {
    var items = $$('.svc-list li', pick), imgs = $$('.svc-preview img', pick), note = $('.svc-preview .note strong', pick);
    var on = function (k) {
      items.forEach(function (li, j) { li.classList.toggle('on', j === k); });
      imgs.forEach(function (im, j) { im.classList.toggle('on', j === k); });
      if (note) note.textContent = items[k].dataset.gets;
    };
    items.forEach(function (li, k) {
      li.addEventListener('mouseenter', function () { on(k); });
      li.querySelector('a').addEventListener('focus', function () { on(k); });
    });
    on(0);
  }

  /* ---------- Carousels ---------- */
  $$('.carousel').forEach(function (c) {
    var tr = $('.car-track', c), prev = $('[data-prev]', c), nxt = $('[data-next]', c);
    function step() { var card = tr.querySelector('.pcard'); return card ? card.getBoundingClientRect().width + 24 : 400; }
    function state() {
      if (prev) prev.disabled = tr.scrollLeft < 8;
      if (nxt) nxt.disabled = tr.scrollLeft + tr.clientWidth >= tr.scrollWidth - 8;
    }
    if (prev) prev.addEventListener('click', function () { tr.scrollBy({ left: -step(), behavior: 'smooth' }); });
    if (nxt) nxt.addEventListener('click', function () { tr.scrollBy({ left: step(), behavior: 'smooth' }); });
    tr.addEventListener('scroll', state, { passive: true }); state();
    var down = false, sx = 0, sl = 0, moved = false;
    tr.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = tr.scrollLeft; });
    window.addEventListener('pointermove', function (e) {
      if (!down) return; var dx = e.clientX - sx;
      if (Math.abs(dx) > 6) { moved = true; tr.classList.add('drag'); }
      tr.scrollLeft = sl - dx;
    });
    window.addEventListener('pointerup', function () { if (!down) return; down = false; setTimeout(function () { tr.classList.remove('drag'); }, 30); });
    tr.addEventListener('click', function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);
  });

  /* ---------- Project filters ---------- */
  var fl = $('.filters');
  if (fl) {
    var cards = $$('.pgrid .pcard');
    fl.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      $$('button', fl).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      var f = b.dataset.f;
      var run = function () {
        var first = true;
        cards.forEach(function (c) {
          var show = f === 'all' || (' ' + c.dataset.tags + ' ').indexOf(' ' + f + ' ') > -1;
          c.classList.toggle('hidden', !show);
          c.classList.toggle('wide', show && first); if (show) first = false;
        });
      };
      if (document.startViewTransition && !calm()) document.startViewTransition(run); else run();
    });
  }

  /* ---------- Lightbox ---------- */
  var lb = $('dialog.lb');
  if (lb) {
    var shots = $$('.gallery button'), cur = 0, lbImg = $('img', lb), lbCap = $('p', lb);
    var open = function (k) {
      cur = (k + shots.length) % shots.length;
      lbImg.src = shots[cur].dataset.full; lbImg.alt = shots[cur].dataset.cap || '';
      lbCap.textContent = shots[cur].dataset.cap || '';
      if (!lb.open) lb.showModal();
    };
    shots.forEach(function (s, k) { s.addEventListener('click', function () { open(k); }); });
    $('.x', lb).addEventListener('click', function () { lb.close(); });
    $('.pv', lb).addEventListener('click', function () { open(cur - 1); });
    $('.nx', lb).addEventListener('click', function () { open(cur + 1); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') open(cur - 1); if (e.key === 'ArrowRight') open(cur + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.classList.contains('in')) lb.close(); });
  }

  /* ---------- Reveal on scroll ---------- */
  var rv = $$('.rv');
  if ('IntersectionObserver' in window && !calm()) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* ---------- Services chip nav ---------- */
  var chips = $$('.chipnav a');
  if (chips.length && 'IntersectionObserver' in window) {
    var map = {}; chips.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        chips.forEach(function (a) { a.classList.remove('on'); });
        var a = map[e.target.id];
        if (a) { a.classList.add('on'); var w = a.parentNode; w.scrollTo({ left: a.offsetLeft - w.clientWidth / 2 + a.clientWidth / 2, behavior: 'smooth' }); }
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    $$('.svc-row').forEach(function (s) { io2.observe(s); });
  }

  /* ---------- Preselect organisation type ---------- */
  try {
    var t = new URLSearchParams(location.search).get('type');
    var m = { gov: 'davlat', uni: 'otm', biz: 'kompaniya' }[t];
    if (m) { var r = document.querySelector('input[name=tashkilot_turi][value=' + m + ']'); if (r) r.checked = true; }
  } catch (e) {}

  /* ---------- Request form ---------- */
  var form = $('#request');
  if (form) {
    var status = $('.form-status', form);
    form.addEventListener('submit', function (e) {
      var bad = null;
      $$('[required]', form).forEach(function (f) {
        var ok = f.type === 'checkbox' ? f.checked : f.value.trim() !== '';
        if (ok && f.type === 'email' && f.value) ok = /.+@.+\..+/.test(f.value);
        f.setAttribute('aria-invalid', String(!ok));
        if (!ok && !bad) bad = f;
      });
      if (bad) { e.preventDefault(); bad.focus(); return; }
      if (!window.fetch) return;
      e.preventDefault();
      var btn = $('button[type=submit]', form); btn.disabled = true;
      fetch(form.action || location.pathname, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); status.className = 'form-status ok'; status.textContent = status.dataset.ok; form.reset(); })
        .catch(function () { status.className = 'form-status bad'; status.textContent = status.dataset.bad; })
        .finally(function () { btn.disabled = false; status.focus(); });
    });
  }
})();
