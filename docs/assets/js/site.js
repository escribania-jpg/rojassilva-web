(function () {
  document.documentElement.classList.remove('no-js');
  var WA = document.documentElement.dataset.wa; // número de WhatsApp de la oficina

  // Menú móvil
  var btn = document.querySelector('.menu-btn'), nav = document.querySelector('nav.main');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open);
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { nav.classList.remove('open'); btn.setAttribute('aria-expanded', false); }
    });
  }

  // Aparición suave al hacer scroll
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  function waLink(text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); }

  // Formulario de consulta → arma el mensaje y abre WhatsApp (o mail)
  var form = document.querySelector('form.consulta');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var d = new FormData(form);
      var txt = 'Hola, soy ' + d.get('nombre') + '. ' +
        (d.get('tramite') ? 'Consulta sobre: ' + d.get('tramite') + '. ' : '') +
        d.get('mensaje') + (d.get('telefono') ? '\nMi teléfono: ' + d.get('telefono') : '');
      var via = e.submitter && e.submitter.value === 'mail' ? 'mail' : 'wa';
      if (via === 'mail') {
        location.href = 'mailto:' + form.dataset.mail + '?subject=' + encodeURIComponent('Consulta web — ' + (d.get('tramite') || 'General')) + '&body=' + encodeURIComponent(txt);
      } else {
        window.open(waLink(txt), '_blank', 'noopener');
      }
    });
  }

  // Checklist "¿Qué necesito?"
  document.querySelectorAll('.checklist[data-list]').forEach(function (box) {
    var data = JSON.parse(document.getElementById(box.dataset.list).textContent);
    var ul = box.querySelector('ul.items');
    function render() {
      var sel = Array.from(box.querySelectorAll('fieldset input:checked')).map(function (i) { return i.value; });
      var items = data.base.slice();
      sel.forEach(function (k) { if (data.extra[k]) items = items.concat(data.extra[k]); });
      ul.innerHTML = '';
      items.forEach(function (t, i) {
        var li = document.createElement('li');
        var id = box.id + '-i' + i;
        li.innerHTML = '<input type="checkbox" id="' + id + '"><label for="' + id + '"><span></span></label>';
        li.querySelector('span').textContent = t;
        li.querySelector('input').addEventListener('change', function (ev) { li.classList.toggle('done', ev.target.checked); });
        ul.appendChild(li);
      });
    }
    box.querySelectorAll('fieldset input').forEach(function (i) { i.addEventListener('change', render); });
    render();
    var send = box.querySelector('[data-send]');
    if (send) send.addEventListener('click', function () {
      var lines = Array.from(ul.querySelectorAll('span')).map(function (s) { return '• ' + s.textContent; });
      window.open(waLink('Hola, quiero iniciar un trámite de ' + data.tramite + '. Esta es la documentación que tengo que reunir:\n' + lines.join('\n')), '_blank', 'noopener');
    });
    var pr = box.querySelector('[data-print]');
    if (pr) pr.addEventListener('click', function () { window.print(); });
  });

  // Cabecera: transparente sobre la portada, sólida al bajar
  var head = document.querySelector('.home header.site');
  if (head) {
    var onScroll = function () { head.classList.toggle('solid', window.scrollY > 40 || (nav && nav.classList.contains('open'))); };
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
    if (btn) btn.addEventListener('click', onScroll);
  }

  // Slider de portada: fundido cada 6 s, pausable, respeta "reducir movimiento"
  var hero = document.querySelector('.hero .slides');
  if (hero) {
    var slides = hero.querySelectorAll('.slide'), dots = document.querySelectorAll('.hero .dots button'),
        pauseBtn = document.querySelector('.hero .pause'), cur = 0, timer = null,
        reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var show = function (n) {
      slides[cur].classList.remove('on'); slides[cur].setAttribute('aria-hidden', 'true'); dots[cur].setAttribute('aria-selected', 'false');
      cur = (n + slides.length) % slides.length;
      var im = slides[cur].querySelector('img'); if (im && im.loading === 'lazy') im.loading = 'eager';
      slides[cur].classList.add('on'); slides[cur].setAttribute('aria-hidden', 'false'); dots[cur].setAttribute('aria-selected', 'true');
    };
    var play = function () { stop(); timer = setInterval(function () { show(cur + 1); }, 6000); pauseBtn.setAttribute('aria-pressed', 'false'); pauseBtn.setAttribute('aria-label', 'Pausar presentación'); };
    var stop = function () { clearInterval(timer); timer = null; };
    dots.forEach(function (d, i) { d.addEventListener('click', function () { show(i); if (timer) play(); }); });
    pauseBtn.addEventListener('click', function () {
      if (timer) { stop(); pauseBtn.setAttribute('aria-pressed', 'true'); pauseBtn.setAttribute('aria-label', 'Reanudar presentación'); } else { play(); }
    });
    document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else if (pauseBtn.getAttribute('aria-pressed') === 'false') play(); });
    if (reduce) { pauseBtn.setAttribute('aria-pressed', 'true'); pauseBtn.setAttribute('aria-label', 'Reanudar presentación'); } else { play(); }
  }

  var y = document.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
})();
