/* /razbor-clinic/ — счётчики, появление блоков, кардиограмма, анкета клиники.
   Lead: браузер (fbq, eventID) + сервер (CAPI с тем же event_id); бюджет до $500 — заявки нет. */
(function () {
  var cfg = window.RAZBOR || {};
  var PIXEL = cfg.pixelId || '';
  var PROD = /^(www\.)?loops\.uz$/.test(location.hostname);
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('js');

  /* ---------- Счётчики ---------- */
  if (PIXEL && PROD) {
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', PIXEL);
    fbq('track', 'PageView');
  }
  function goal(name, params) {
    try { if (typeof ym === 'function') ym(101239870, 'reachGoal', name, params || {}); } catch (e) {}
    try { if (typeof window.datafast === 'function') window.datafast(name, params || {}); } catch (e) {}
  }
  function cookie(n) { var m = document.cookie.match(new RegExp('(?:^|; )' + n + '=([^;]*)')); return m ? decodeURIComponent(m[1]) : ''; }
  function fbc() {
    var c = cookie('_fbc'); if (c) return c;
    var id = new URLSearchParams(location.search).get('fbclid');
    return id ? 'fb.1.' + Date.now() + '.' + id : '';
  }

  document.addEventListener('DOMContentLoaded', function () {
    var dock = document.getElementById('dock'), hero = document.querySelector('.hero .btn'), formSec = document.getElementById('form');
    var heroOut = false, formIn = false;
    function dockState() { if (dock) dock.classList.toggle('show', heroOut && !formIn && scrollY > 500); }
    document.addEventListener('click', function (e) { var a = e.target.closest('[data-cta]'); if (a) goal('razbor_cta', { place: a.getAttribute('data-cta'), form: 'clinic' }); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (e) { heroOut = !e[0].isIntersecting && e[0].boundingClientRect.top < 0; dockState(); }).observe(hero);
      new IntersectionObserver(function (e) { formIn = e[0].isIntersecting; dockState(); }, { rootMargin: '0px 0px -20% 0px' }).observe(formSec);
      var pulse = document.querySelector('.pulse');
      new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { pulse.classList.add('in'); o.disconnect(); } }, { threshold: .25 }).observe(pulse);
      var rv = document.querySelectorAll('.pulse .wrap > *, .stages li, .case, .exam-card, .doctor, .fit-col, .price, .form-intro, .faq details');
      if (!reduce) {
        var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
        rv.forEach(function (el, i) { el.classList.add('reveal'); el.style.transitionDelay = (i % 4) * 80 + 'ms'; io.observe(el); });
      }
    } else { var pl = document.querySelector('.pulse'); if (pl) pl.classList.add('in'); }
    form();
  });

  function form() {
    /* Клиники (Даниил 18.12.2026): сначала два вопроса, контакты — последним шагом, без автозаполнения.
       Бюджет до $500 — заявку не принимаем и Lead в Meta не шлём: реклама учится только на подходящих. */
    var q1 = document.getElementById('q1'), q2 = document.getElementById('q2'), f1 = document.getElementById('step1');
    var nf = document.getElementById('notfit'), f3 = document.getElementById('step3');
    if (!q1 || !f1) return;
    var box = document.getElementById('form-box');
    var msg = document.getElementById('f-msg'), btn = document.getElementById('f-submit');
    var answers = { sphere: '', budget: '' }, started = false;
    var all = [q1, q2, f1, nf, f3];
    function show(el) {
      all.forEach(function (x) { x.hidden = x !== el; });
      var key = el === nf ? 'q2' : (el === f3 ? 'step1' : el.id), hit = false;
      document.querySelectorAll('.progress li').forEach(function (li) { if (!hit) li.classList.add('on'); else li.classList.remove('on'); if (li.getAttribute('data-p') === key) hit = true; });
      if (box.getBoundingClientRect().top < 0) box.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    }
    function start() { if (!started) { started = true; goal('razbor_form_start', { form: 'clinic' }); if (window.fbq && PIXEL) fbq('trackCustom', 'RazborFormStart'); } }
    if ('IntersectionObserver' in window) {
      var seen = false;
      new IntersectionObserver(function (e) { if (!seen && e[0].isIntersecting) { seen = true; goal('razbor_form_view', { form: 'clinic' }); if (window.fbq && PIXEL) fbq('trackCustom', 'RazborFormView'); } }).observe(q1);
    }
    q1.addEventListener('change', function (e) {
      answers.sphere = e.target.value; start(); goal('clinic_q1', { sphere: answers.sphere });
      setTimeout(function () { show(q2); }, 180);
    });
    q2.addEventListener('change', function (e) {
      answers.budget = e.target.value; goal('clinic_q2', { budget: answers.budget });
      setTimeout(function () {
        if (answers.budget === 'До $500') {
          show(nf); goal('clinic_notfit', { sphere: answers.sphere });
          if (window.fbq && PIXEL) fbq('trackCustom', 'ClinicNotFit');
        } else {
          show(f1); if (window.fbq && PIXEL) fbq('trackCustom', 'ClinicFit', { budget: answers.budget });
        }
      }, 180);
    });
    document.querySelectorAll('[data-back]').forEach(function (b) {
      b.addEventListener('click', function () {
        var to = document.getElementById(b.getAttribute('data-back'));
        to.querySelectorAll('input[type=radio]').forEach(function (r) { r.checked = false; });
        show(to);
      });
    });

    function send(body) {
      return fetch('/api/razbor', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); });
    }

    /* --- контакт: телефон по стране или ник Telegram --- */
    var CC = {
      UZ: { code: '998', len: [9], mask: [2, 3, 2, 2], ph: '90 123 45 67' },
      KZ: { code: '7', len: [10], mask: [3, 3, 2, 2], ph: '701 234 56 78' },
      RU: { code: '7', len: [10], mask: [3, 3, 2, 2], ph: '912 345 67 89' },
      XX: { code: '', len: [7, 15], mask: null, ph: '+44 7700 900123' }
    };
    var mode = 'phone', cc = document.getElementById('f-cc'), ph = document.getElementById('f-phone'), tg = document.getElementById('f-tg');
    var pf = document.getElementById('phone-field'), tf = document.getElementById('tg-field');
    function fmt(d, m) { var out = [], i = 0; m.forEach(function (n) { if (i < d.length) { out.push(d.slice(i, i + n)); i += n; } }); if (i < d.length) out.push(d.slice(i)); return out.join(' '); }
    function country() { return CC[cc.value] || CC.UZ; }
    function phoneCheck() {
      var c = country(), d = ph.value.replace(/\D/g, '');
      if (c.code && d.indexOf(c.code) === 0 && d.length > c.len[0]) d = d.slice(c.code.length);
      if (!c.code) return { ok: d.length >= c.len[0] && d.length <= c.len[1], full: '+' + d, d: d };
      return { ok: d.length === c.len[0], full: '+' + c.code + ' ' + fmt(d, c.mask), d: d };
    }
    function tgCheck() { var v = tg.value.trim().replace(/^@/, '').replace(/^https?:\/\/t\.me\//i, ''); return { ok: /^[A-Za-z][A-Za-z0-9_]{4,31}$/.test(v), full: '@' + v }; }
    function setBad(field, hintId, text) { field.classList.toggle('bad', !!text); document.getElementById(hintId).textContent = text || ''; }
    cc.addEventListener('change', function () { var c = country(); ph.placeholder = c.ph; ph.value = ''; setBad(pf, 'phone-hint', ''); ph.focus(); });
    ph.addEventListener('input', function () {
      var c = country(); if (!c.mask) return;
      var d = ph.value.replace(/\D/g, ''); if (d.indexOf(c.code) === 0 && d.length > c.len[0]) d = d.slice(c.code.length);
      ph.value = fmt(d.slice(0, c.len[0]), c.mask); if (pf.classList.contains('bad') && phoneCheck().ok) setBad(pf, 'phone-hint', '');
    });
    tg.addEventListener('input', function () { if (tf.classList.contains('bad') && tgCheck().ok) setBad(tf, 'tg-hint', ''); });
    document.querySelectorAll('.seg-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.getAttribute('data-mode');
        document.querySelectorAll('.seg-btn').forEach(function (x) { x.setAttribute('aria-checked', x === b ? 'true' : 'false'); });
        pf.hidden = mode !== 'phone'; tf.hidden = mode !== 'tg'; (mode === 'phone' ? ph : tg).focus();
      });
    });

    var eventId = null;
    f1.addEventListener('submit', function (e) {
      e.preventDefault();
      var el = f1.elements, name = el.rz_person.value.trim();
      var okName = /[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ]/.test(name);
      el.rz_person.setAttribute('aria-invalid', okName ? 'false' : 'true');
      var chk = mode === 'phone' ? phoneCheck() : tgCheck();
      if (mode === 'phone') setBad(pf, 'phone-hint', chk.ok ? '' : (country().code ? 'Номер неполный: нужно ' + country().len[0] + ' цифр после +' + country().code : 'Введите номер с кодом страны'));
      else setBad(tf, 'tg-hint', chk.ok ? '' : 'Ник из латиницы, от 5 символов, например dani_gzv');
      if (!okName || !chk.ok) {
        msg.className = 'form-msg err';
        msg.textContent = !okName ? 'Напишите имя буквами.' : '';
        (!okName ? el.rz_person : (mode === 'phone' ? ph : tg)).focus();
        return;
      }
      var q = new URLSearchParams(location.search);
      eventId = eventId || 'rz-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
      var lead = {
        stage: 1, name: name, contact: chk.full, contact_type: mode, company: el.company.value,
        sphere: answers.sphere, budget: answers.budget, site: el.rz_site.value.trim(),
        event_id: eventId, page: location.href.split('#')[0], fbp: cookie('_fbp'), fbc: fbc(),
        utm: { source: q.get('utm_source') || '', medium: q.get('utm_medium') || '', campaign: q.get('utm_campaign') || '',
               content: q.get('utm_content') || '', term: q.get('utm_term') || '' }
      };
      btn.disabled = true; btn.textContent = 'Отправляю…'; msg.textContent = '';
      send(lead).then(function (r) {
        if (!r.ok && r.j && r.j.error === 'no_telegram') {
          btn.disabled = false; btn.textContent = 'Записаться на разбор';
          setBad(pf, 'phone-hint', 'Этот номер не найден в Telegram. Проверьте номер или укажите ник');
          goal('razbor_no_tg', { form: 'clinic' });
          eventId = null; return;
        }
        if (!r.ok) throw new Error('fail');
        if (window.fbq && PIXEL) fbq('track', 'Lead', { content_name: 'razbor_clinic', budget: answers.budget }, { eventID: lead.event_id });
        goal('razbor_lead', { contact_type: mode, form: 'clinic', budget: answers.budget });
        show(f3);
        var d = document.getElementById('dock'); if (d) d.remove();
      }).catch(function () {
        btn.disabled = false; btn.textContent = 'Записаться на разбор';
        msg.className = 'form-msg err';
        msg.innerHTML = 'Заявка не отправилась. Попробуйте ещё раз или напишите в Telegram: <a href="https://t.me/dani_gzv">t.me/dani_gzv</a>';
      });
    });
  }

})();
