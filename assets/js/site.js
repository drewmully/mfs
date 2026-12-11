(function () {
  document.documentElement.classList.add('js');

  // Header state + mobile menu
  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.menu-toggle');
  function onScroll() { if (header) header.classList.toggle('is-scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (toggle && header) {
    toggle.addEventListener('click', function () {
      var open = header.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('is-open')) {
        header.classList.remove('is-open'); toggle.setAttribute('aria-expanded', 'false'); toggle.focus();
      }
    });
  }

  // Reveal on scroll
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('is-in'); }); }

  // Lightweight event tracking: pushes to dataLayer (GTM/GA4 ready) when present
  function track(name, params) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, params || {}));
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[data-cta]');
    if (a) track('cta_click', { cta: a.getAttribute('data-cta'), page: location.pathname });
  });

  // Lead form
  var wrap = document.querySelector('[data-lead-form]');
  if (!wrap) return;
  var form = wrap.querySelector('form');
  var status = wrap.querySelector('.form__status');
  var params = new URLSearchParams(location.search);
  var interest = params.get('interest');
  if (interest) {
    var match = form.querySelector('input[name="service_interest"][value="' + interest + '"]');
    if (match) match.checked = true;
  }
  ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) {
    var v = params.get(k); var f = form.querySelector('input[name="' + k + '"]'); if (v && f) f.value = v;
  });
  var ref = form.querySelector('input[name="referrer_page"]');
  if (ref) ref.value = document.referrer || 'direct';

  var FREE = /@(gmail|yahoo|hotmail|outlook|aol|icloud)\./i;
  function setErr(field, on) { var f = field.closest('.field'); if (f) f.classList.toggle('has-error', on); }
  function validate() {
    var ok = true;
    form.querySelectorAll('[required]').forEach(function (el) {
      var bad = !el.value.trim();
      if (el.type === 'email' && !bad) bad = !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim());
      setErr(el, bad); if (bad) ok = false;
    });
    var picked = form.querySelector('input[name="service_interest"]:checked');
    var fs = form.querySelector('fieldset.field');
    if (fs) fs.classList.toggle('has-error', !picked);
    if (!picked) ok = false;
    return ok;
  }
  form.addEventListener('input', function (e) { if (e.target.closest('.field')) setErr(e.target, false); });
  form.addEventListener('change', function (e) {
    if (e.target.name === 'service_interest') { var fs = form.querySelector('fieldset.field'); if (fs) fs.classList.remove('has-error'); }
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    status.style.display = 'none';
    if (!validate()) {
      var first = form.querySelector('.has-error input, .has-error select, .has-error textarea');
      if (first) first.focus();
      return;
    }
    var btn = form.querySelector('button[type="submit"]');
    var label = btn.textContent;
    btn.disabled = true; btn.textContent = 'Sending...';
    var data = new FormData(form);
    var svc = data.get('service_interest');
    var email = String(data.get('email') || '');
    data.append('_subject', 'MFS inquiry: ' + svc + ' / ' + (data.get('company') || ''));
    data.append('business_email', FREE.test(email) ? 'personal domain' : 'business domain');
    fetch(form.action, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (r) { if (!r.ok) throw new Error('bad'); return r.json(); })
      .then(function () {
        track('lead_submit', { service_interest: svc, order_volume: data.get('monthly_orders') });
        wrap.classList.add('is-sent');
        var s = wrap.querySelector('.form-success'); if (s) { s.setAttribute('tabindex', '-1'); s.focus(); }
      })
      .catch(function () {
        status.style.display = 'block';
        btn.disabled = false; btn.textContent = label;
      });
  });
})();
