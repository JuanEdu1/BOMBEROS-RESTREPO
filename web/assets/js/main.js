/* ============================================================
   Bomberos Restrepo — interacción (vanilla, sin dependencias)
   Navbar scroll · menú móvil accesible · contadores · reveal · video · formularios
   Cada bloque va en su propio try/catch: un fallo aislado no puede dejar
   el contenido .reveal invisible ni romper el resto de la página.
   ============================================================ */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* Menú hamburguesa en todos los anchos (2026-12-07): el panel siempre es overlay.
     Si vuelve el menú horizontal en PC, poner aquí la misma media query que en styles.css. */
  var MOBILE_NAV = 'all';

  function run(name, fn) {
    try { fn(); } catch (err) {
      if (window.console && console.error) console.error('[main.js] ' + name, err);
    }
  }

  /* ---------- Año y años de servicio ---------- */
  run('fechas', function () {
    var now = new Date();
    var yearEl = document.getElementById('year');
    if (yearEl) yearEl.textContent = String(now.getFullYear());

    // Cifras que envejecen solas: el HTML trae el valor de respaldo.
    var since = document.querySelectorAll('[data-years-since]');
    Array.prototype.forEach.call(since, function (el) {
      var from = parseInt(el.getAttribute('data-years-since'), 10);
      if (isNaN(from)) return;
      var years = String(now.getFullYear() - from);
      // En un contador, el valor vive en data-count; el texto lo pinta la animación.
      if (el.hasAttribute('data-count')) el.setAttribute('data-count', years);
      el.textContent = years + (el.getAttribute('data-suffix') || '');
    });
  });

  /* ---------- Medir la barra fija (emergencia + navbar) para offset de anclas ---------- */
  run('topbar', function () {
    var topbar = document.getElementById('topbar');
    if (!topbar) return;
    function measure() {
      document.documentElement.style.setProperty('--topbar-h', topbar.offsetHeight + 'px');
    }
    measure();
    window.addEventListener('load', measure);
    window.addEventListener('resize', measure, { passive: true });
    // El swap de fuentes cambia la altura sin disparar resize
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure).catch(function () {});
  });

  /* ---------- Navbar: sombra al hacer scroll (passive + rAF) ---------- */
  run('navbar-scroll', function () {
    var header = document.getElementById('site-header');
    if (!header) return;
    var ticking = false;
    var onScroll = function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        header.classList.toggle('is-scrolled', window.scrollY > 24);
        ticking = false;
      });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  });

  /* ---------- Menú móvil accesible ---------- */
  run('menu', function () {
    var nav = document.querySelector('.nav');
    var toggle = document.getElementById('navToggle');
    var menu = document.getElementById('navMenu');
    var closeBtn = document.getElementById('navClose');
    var scrim = document.getElementById('navScrim');
    var lastFocused = null;
    var scrimTimer = null;
    if (!nav || !toggle || !menu) return;

    var isOverlay = function () { return window.matchMedia(MOBILE_NAV).matches; };
    var isOpen = function () { return nav.getAttribute('data-open') === 'true'; };

    function setMenu(open) {
      var overlay = isOverlay();
      nav.setAttribute('data-open', open ? 'true' : 'false');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Cerrar menú de navegación' : 'Abrir menú de navegación');

      if (scrim) {
        window.clearTimeout(scrimTimer);
        if (open) {
          scrim.hidden = false;
          requestAnimationFrame(function () { scrim.classList.add('is-visible'); });
        } else {
          scrim.classList.remove('is-visible');
          scrimTimer = window.setTimeout(function () { scrim.hidden = true; }, 220);
        }
      }

      document.body.style.overflow = (open && overlay) ? 'hidden' : '';

      if (open) {
        lastFocused = document.activeElement;
        var first = menu.querySelector('a, button');
        if (first && overlay) first.focus();
      } else if (overlay && lastFocused && lastFocused.focus) {
        lastFocused.focus();
        lastFocused = null;
      }
    }

    toggle.addEventListener('click', function () { setMenu(!isOpen()); });
    if (closeBtn) closeBtn.addEventListener('click', function () { setMenu(false); });
    if (scrim) scrim.addEventListener('click', function () { setMenu(false); });

    // Cerrar al activar un enlace del panel (solo cuando es overlay)
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a') && isOverlay()) setMenu(false);
    });

    // Esc cierra; foco atrapado dentro del panel abierto en móvil
    document.addEventListener('keydown', function (e) {
      if (!isOpen()) return;
      if (e.key === 'Escape') { setMenu(false); return; }
      if (e.key === 'Tab' && isOverlay()) {
        var focusables = menu.querySelectorAll('a[href], button:not([disabled])');
        if (!focusables.length) return;
        var firstEl = focusables[0];
        var lastEl = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === firstEl) { e.preventDefault(); lastEl.focus(); }
        else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); firstEl.focus(); }
      }
    });

    // Reset al pasar a desktop
    var mq = window.matchMedia(MOBILE_NAV);
    var onChange = function (e) { if (!e.matches && isOpen()) setMenu(false); };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  });

  /* ---------- Reveal on scroll ---------- */
  run('reveal', function () {
    var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
    if (!reveals.length) return;
    if (reduceMotion || !('IntersectionObserver' in window)) {
      reveals.forEach(function (el) { el.classList.add('is-visible'); });
      return;
    }
    var revObserver = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        var delay = parseInt(el.getAttribute('data-reveal-delay') || '0', 10);
        setTimeout(function () { el.classList.add('is-visible'); }, delay);
        obs.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { revObserver.observe(el); });
  });

  /* ---------- Contadores ---------- */
  run('contadores', function () {
    var counters = Array.prototype.slice.call(document.querySelectorAll('.stat__num[data-count]'));
    if (!counters.length) return;

    function animateCount(el) {
      var target = parseInt(el.getAttribute('data-count'), 10);
      var suffix = el.getAttribute('data-suffix') || '';
      var plain = el.getAttribute('data-plain') === 'true';
      if (isNaN(target)) return;                       // deja el valor real del HTML
      if (reduceMotion || plain) { el.textContent = target + suffix; return; }

      // El 0 se escribe al arrancar la animación, nunca antes: si el observer
      // no llegara a disparar, el visitante sigue viendo la cifra real.
      el.textContent = '0' + suffix;
      var start = null;
      var dur = 1100;
      function step(ts) {
        if (start === null) start = ts;
        var p = Math.min((ts - start) / dur, 1);
        var eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
        el.textContent = Math.round(eased * target) + suffix;
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = target + suffix;
      }
      requestAnimationFrame(step);
    }

    if (!('IntersectionObserver' in window)) {
      counters.forEach(function (el) {
        el.textContent = el.getAttribute('data-count') + (el.getAttribute('data-suffix') || '');
      });
      return;
    }
    var countObserver = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { animateCount(entry.target); obs.unobserve(entry.target); }
      });
    }, { threshold: 0.6 });
    counters.forEach(function (el) { countObserver.observe(el); });
  });

  /* ---------- Video click-to-play ---------- */
  run('video', function () {
    var videoWrap = document.getElementById('video');
    if (!videoWrap) return;
    var videoEl = videoWrap.querySelector('.video__el');
    var playBtn = document.getElementById('videoPlay');
    if (!videoEl) return;

    var showPlay = function (show) {
      if (playBtn) playBtn.classList.toggle('is-hidden', !show);
    };

    if (playBtn) {
      playBtn.addEventListener('click', function () {
        // El botón se oculta en el evento 'play', no antes: si la reproducción
        // se bloquea, el control sigue visible.
        var p = videoEl.play();
        if (p && typeof p.catch === 'function') p.catch(function () { showPlay(true); });
      });
    }
    videoEl.addEventListener('play', function () { showPlay(false); });
    videoEl.addEventListener('pause', function () { showPlay(true); });
    videoEl.addEventListener('ended', function () { showPlay(true); });
  });

  /* ---------- Tiles: ventana de detalle ---------- */
  run('tiles', function () {
    var tiles = Array.prototype.slice.call(document.querySelectorAll('.tile'));
    if (!tiles.length) return;

    // Sin <dialog> nativo la descripción se muestra en línea (la oculta el CSS
    // solo mientras no exista .no-dialog): nunca queda contenido inalcanzable.
    var canDialog = typeof HTMLDialogElement === 'function' &&
      typeof HTMLDialogElement.prototype.showModal === 'function';
    if (!canDialog) { document.documentElement.classList.add('no-dialog'); return; }

    var dialog = document.createElement('dialog');
    dialog.className = 'modal';
    dialog.setAttribute('aria-labelledby', 'tileModalTitle');
    dialog.innerHTML =
      '<button class="modal__close" type="button" aria-label="Cerrar">' +
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>' +
      '</button>' +
      '<div class="modal__head">' +
        '<span class="modal__icon" aria-hidden="true"></span>' +
        '<h2 class="modal__title" id="tileModalTitle"></h2>' +
      '</div>' +
      '<div class="modal__body"></div>';
    document.body.appendChild(dialog);

    var iconBox = dialog.querySelector('.modal__icon');
    var titleEl = dialog.querySelector('.modal__title');
    var bodyEl = dialog.querySelector('.modal__body');

    function openTile(tile) {
      var item = tile.closest ? tile.closest('.tile-item') : null;
      var detail = item ? item.querySelector('.tile__detail') : null;
      var icon = tile.querySelector('.tile__icon');
      var label = tile.querySelector('.tile__label');

      iconBox.innerHTML = icon ? icon.innerHTML : '';
      iconBox.className = 'modal__icon' +
        (icon && icon.classList.contains('tile__icon--accent') ? ' modal__icon--accent' : '');
      titleEl.textContent = (label || tile).textContent.trim();

      bodyEl.innerHTML = '';
      if (detail) {
        // Se clona: el original sigue en el documento para buscadores y para el
        // caso sin <dialog>. Mover los nodos lo dejaría vacío tras el primer clic.
        var clone = detail.cloneNode(true);
        while (clone.firstChild) bodyEl.appendChild(clone.firstChild);
      }
      bodyEl.scrollTop = 0;
      dialog.showModal();
      document.body.style.overflow = 'hidden';
    }

    tiles.forEach(function (tile) {
      tile.addEventListener('click', function () { openTile(tile); });
    });

    dialog.querySelector('.modal__close').addEventListener('click', function () { dialog.close(); });
    // El clic en el fondo tiene como target el propio <dialog>, no su contenido
    dialog.addEventListener('click', function (e) { if (e.target === dialog) dialog.close(); });
    // 'close' cubre también el cierre con Esc, que gestiona el navegador
    dialog.addEventListener('close', function () { document.body.style.overflow = ''; });
  });

  /* ---------- Formularios → WhatsApp (sin backend en Fase 1) ---------- */
  run('formularios', function () {
    var waForms = Array.prototype.slice.call(document.querySelectorAll('form[data-whatsapp]'));
    var MAX_LEN = 1500; // margen seguro para la URL de wa.me

    waForms.forEach(function (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var phone = form.getAttribute('data-whatsapp');
        var asunto = form.getAttribute('data-asunto') || 'Mensaje desde la web';
        var lines = [asunto, ''];

        var fields = form.querySelectorAll('input, select, textarea');
        Array.prototype.forEach.call(fields, function (f) {
          if (f.type === 'hidden' || !f.name) return;
          if (f.type === 'radio' && !f.checked) return;

          var labelEl = null;
          if (f.id) {
            var sel = window.CSS && CSS.escape ? CSS.escape(f.id) : f.id;
            labelEl = form.querySelector('label[for="' + sel + '"]');
          }
          // El texto del label trae los saltos de línea y la sangría del HTML
          var label = labelEl
            ? labelEl.textContent.replace(/\*/g, '').replace(/\s+/g, ' ').trim()
            : (f.name || 'Campo');

          if (f.type === 'checkbox') {
            // El consentimiento debe quedar registrado en el mensaje (Ley 1581/2012)
            if (f.checked) lines.push(label.replace(/\.$/, '') + ': Sí');
            return;
          }
          if (!f.value) return;
          lines.push(label + ': ' + f.value);
        });

        var texto = lines.join('\n');
        if (texto.length > MAX_LEN) texto = texto.slice(0, MAX_LEN) + '…';
        var url = 'https://wa.me/' + phone + '?text=' + encodeURIComponent(texto);

        // Sin el token 'noopener' en las features: con él, window.open devuelve null
        // SIEMPRE por especificación, aunque la ventana se abra, y entonces esto
        // creería que el pop-up está bloqueado y se llevaría al visitante fuera del
        // sitio. El opener se anula a mano, que da la misma protección.
        var win = window.open(url, '_blank');
        if (!win) {
          // Pop-up realmente bloqueado: navegar en la misma pestaña en vez de fingir el envío
          window.location.href = url;
          return;
        }
        try { win.opener = null; } catch (e) {}

        var success = document.getElementById(form.getAttribute('data-success') || '');
        if (success) {
          form.classList.add('is-sent');
          success.classList.add('is-visible');
          success.setAttribute('tabindex', '-1');
          success.focus();
        }
      });
    });
  });
})();
