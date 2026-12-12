(function () {
  var html = document.documentElement;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  /* ---------- Accessibility settings ---------- */
  var panel = document.getElementById('a11y');
  var toggle = document.querySelector('.a11y-toggle');
  function applyPrefs() {
    var t = get('inv-text') || '0', c = get('inv-contrast') || '0', m = get('inv-motion') || '0';
    html.classList.toggle('t-1', t === '1'); html.classList.toggle('t-2', t === '2');
    html.classList.toggle('hc', c === '1'); html.classList.toggle('calm', m === '1');
    if (!panel) return;
    [].forEach.call(panel.querySelectorAll('[data-pref]'), function (b) {
      var cur = get('inv-' + b.dataset.pref) || '0';
      b.setAttribute('aria-pressed', String(b.dataset.val === cur));
    });
  }
  applyPrefs();
  if (panel && toggle) {
    toggle.addEventListener('click', function () {
      var open = panel.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
      if (open) panel.querySelector('button').focus();
    });
    panel.addEventListener('click', function (e) {
      var b = e.target.closest('[data-pref]');
      if (b) { set('inv-' + b.dataset.pref, b.dataset.val); applyPrefs(); }
      if (e.target.closest('.close')) { panel.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); toggle.focus(); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel.classList.contains('open')) { panel.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); toggle.focus(); }
    });
  }

  /* ---------- Mobile menu ---------- */
  var mb = document.querySelector('.menu-btn'), nav = document.getElementById('mainnav');
  if (mb && nav) {
    mb.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      mb.setAttribute('aria-expanded', String(open));
      mb.textContent = open ? mb.dataset.close : mb.dataset.open;
      document.body.style.overflow = open ? 'hidden' : '';
    });
  }

  /* ---------- Header rule on scroll ---------- */
  var hdr = document.querySelector('.site-header');
  function onScroll() { if (hdr) hdr.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- Services: current section in the side index ---------- */
  var idx = document.querySelectorAll('.svc-index a');
  if (idx.length && 'IntersectionObserver' in window) {
    var map = {};
    [].forEach.call(idx, function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) {
          [].forEach.call(idx, function (a) { a.classList.remove('on'); });
          if (map[e.target.id]) map[e.target.id].classList.add('on');
        }
      });
    }, { rootMargin: '-30% 0px -60% 0px' });
    [].forEach.call(document.querySelectorAll('.svc'), function (s) { io.observe(s); });
  }

  /* ---------- Preselect organisation type from ?type= ---------- */
  try {
    var t = new URLSearchParams(location.search).get('type');
    var m = { gov: 'davlat', uni: 'otm', biz: 'kompaniya' }[t];
    if (m) { var r = document.querySelector('input[name=tashkilot_turi][value=' + m + ']'); if (r) r.checked = true; }
  } catch (e) {}

  /* ---------- Request form ---------- */
  var form = document.getElementById('request');
  if (form) {
    var status = form.querySelector('.form-status');
    form.addEventListener('submit', function (e) {
      var bad = null;
      [].forEach.call(form.querySelectorAll('[required]'), function (f) {
        var ok = f.type === 'checkbox' ? f.checked : f.value.trim() !== '';
        if (ok && f.type === 'email' && f.value) ok = /.+@.+\..+/.test(f.value);
        f.setAttribute('aria-invalid', String(!ok));
        if (!ok && !bad) bad = f;
      });
      if (bad) { e.preventDefault(); bad.focus(); return; }
      if (!window.fetch) return; // normal POST
      e.preventDefault();
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      fetch(form.action || location.pathname, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          status.className = 'form-status ok'; status.textContent = status.dataset.ok;
          form.reset();
        })
        .catch(function () {
          status.className = 'form-status bad'; status.textContent = status.dataset.bad;
        })
        .finally(function () { btn.disabled = false; status.focus(); });
    });
  }
})();
