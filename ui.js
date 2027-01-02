/* Loops UI: «Обсудить задачу» → форма, нижняя полоса на телефоне, оглавление, широкие таблицы.
   Один файл на все шаблоны. Событий аналитики не шлёт: их считает site-events-v2.js по адресу ссылки. */
(function () {
  'use strict';
  if (window.__loopsUi) return;
  window.__loopsUi = true;
  var still = matchMedia('(prefers-reduced-motion: reduce)');

  /* Ссылка на форму этой страницы: плавная прокрутка и фокус в первое поле. */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href="#contact"]');
    var box = document.getElementById('contact');
    if (!a || !box || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    function go() {
      var host = box.querySelector('[data-lead-form]') || box;
      var field = host.querySelector('input[name=name]');
      if (field) field.focus({preventScroll: true});
      (field ? host : box).scrollIntoView({behavior: still.matches ? 'instant' : 'smooth', block: 'start'});
      history.replaceState(history.state, '', '#contact');
    }
    if (a.closest('dialog')) setTimeout(go, 80); else go();
  });

  /* Нижняя полоса: появляется, когда первая кнопка ушла из вида; прячется у формы и при вводе. */
  var bar = document.createElement('nav');
  bar.className = 'sticky-cta is-hidden';
  bar.setAttribute('aria-label', 'Связаться');
  var ready = document.querySelector('main a[href^="https://t.me/dani_gzv?text="]');
  bar.innerHTML = '<a href="' + (document.getElementById('contact') ? '#contact' : '/#contact') + '">Обсудить задачу</a>' +
    '<a href="https://t.me/dani_gzv">Telegram <svg class="arr" viewBox="0 0 256 256" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M200,64V168a8,8,0,0,1-16,0V83.31L69.66,197.66a8,8,0,0,1-11.32-11.32L172.69,72H88a8,8,0,0,1,0-16H192A8,8,0,0,1,200,64Z"/></svg></a>';
  if (ready) bar.lastChild.href = ready.getAttribute('href');
  document.body.appendChild(bar);
  var typing = false, queued = false;
  function inView(el) { var r = el.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; }
  function update() {
    queued = false;
    var first = document.querySelector('[data-primary]');
    var past = first ? first.getBoundingClientRect().bottom < 0 : scrollY > 480;
    var form = document.querySelector('[data-lead-form]');
    var hide = !past || typing || (form && inView(form));
    bar.classList.toggle('is-hidden', !!hide);
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  addEventListener('scroll', queue, {passive: true});
  addEventListener('resize', function () { queue(); tables(); });
  addEventListener('load', function () { queue(); tables(); });
  document.addEventListener('focusin', function (e) { typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName); queue(); });
  document.addEventListener('focusout', function () { typing = false; queue(); });

  /* Оглавление: на компьютере открыто всегда. */
  var wide = matchMedia('(min-width:761px)');
  function folds() { document.querySelectorAll('.toc-fold').forEach(function (d) { d.open = wide.matches; }); }
  wide.addEventListener('change', folds);

  /* Широкие таблицы: подсказка, что есть прокрутка. */
  function tables() {
    document.querySelectorAll('.table-wrap,.service-table-wrap').forEach(function (w) {
      var over = w.scrollWidth - w.clientWidth > 2;
      w.classList.toggle('is-wide', over);
      w.classList.toggle('has-more', over && w.scrollLeft + w.clientWidth < w.scrollWidth - 2);
      if (!w.__ui) { w.__ui = true; w.addEventListener('scroll', tables, {passive: true}); }
    });
  }
  tables();
  queue();
})();
