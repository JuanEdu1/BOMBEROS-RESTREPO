/* Panel de gestión (spec 005; rediseño del 21-dic-2026; barra lateral del 22-dic):
   barra lateral derecha con todas las secciones, su buscador, el menú de la cuenta y el
   botón «Mostrar» de la clave. */
(function () {
  "use strict";

  var html = document.documentElement;
  // En escritorio la barra queda fija al lado del contenido; debajo de este ancho se abre encima.
  var ESCRITORIO = window.matchMedia("(min-width: 1100px)");

  function guardar(clave, valor) {
    try {
      if (valor === null) localStorage.removeItem(clave);
      else localStorage.setItem(clave, valor);
    } catch (e) {
      /* Sin localStorage la preferencia dura solo esta página. */
    }
  }

  // Sin tildes ni mayúsculas: «clave» encuentra «Claves de descarga», «pagina» encuentra «Páginas».
  function normalizar(texto) {
    return (texto || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  }

  function escribiendo(el) {
    return el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  }

  document.addEventListener("DOMContentLoaded", function () {
    var barra = document.getElementById("br-barra");
    var boton = document.querySelector("[data-barra-boton]");
    var filtro = document.querySelector("[data-barra-filtro]");
    var cuenta = document.querySelector(".br-cuenta");

    // -- Barra lateral --------------------------------------------------------
    function barraVisible() {
      return ESCRITORIO.matches ? !html.classList.contains("br-barra-cerrada") : html.classList.contains("br-barra-abierta");
    }

    function sincronizar() {
      if (boton) boton.setAttribute("aria-expanded", barraVisible() ? "true" : "false");
    }

    function abrirEncima() {
      html.classList.add("br-barra-abierta");
      sincronizar();
      // El foco entra a la barra cuando termina de deslizarse.
      setTimeout(function () { if (filtro) filtro.focus(); }, 180);
    }

    function cerrarEncima(devolverFoco) {
      if (!html.classList.contains("br-barra-abierta")) return;
      html.classList.remove("br-barra-abierta");
      sincronizar();
      if (devolverFoco && boton) boton.focus();
    }

    function alternar() {
      if (ESCRITORIO.matches) {
        var cerrada = html.classList.toggle("br-barra-cerrada");
        guardar("br-barra", cerrada ? "cerrada" : null);
        sincronizar();
      } else if (html.classList.contains("br-barra-abierta")) {
        cerrarEncima(true);
      } else {
        abrirEncima();
      }
    }

    if (barra && boton) {
      boton.addEventListener("click", alternar);
      document.querySelectorAll("[data-barra-cerrar]").forEach(function (el) {
        el.addEventListener("click", function () { cerrarEncima(true); });
      });
      // Al pasar de celular a escritorio (girar la tableta) no queda el fondo oscuro puesto.
      var alCambiar = function () { html.classList.remove("br-barra-abierta"); sincronizar(); };
      if (ESCRITORIO.addEventListener) ESCRITORIO.addEventListener("change", alCambiar);
      else ESCRITORIO.addListener(alCambiar);
      sincronizar();

      // La página abierta queda a la vista dentro de la barra, solo si quedaba tapada abajo.
      var actual = barra.querySelector('[aria-current="page"]');
      var lista = barra.querySelector(".br-nav");
      if (actual && lista) {
        var caja = lista.getBoundingClientRect();
        var fila = actual.getBoundingClientRect();
        if (fila.bottom > caja.bottom) {
          lista.scrollTop += fila.top - caja.top - lista.clientHeight / 3;
        }
      }
    }

    // -- Buscador del menú ----------------------------------------------------
    if (barra && filtro) {
      var vacio = barra.querySelector("[data-barra-vacio]");
      var sueltos = barra.querySelectorAll(".br-nav__item--suelto");
      var grupos = barra.querySelectorAll(".br-nav__item--grupo");

      filtro.addEventListener("input", function () {
        var q = normalizar(filtro.value);
        var hay = false;

        sueltos.forEach(function (li) {
          var ve = !q || normalizar(li.getAttribute("data-filtro-texto")).indexOf(q) !== -1;
          li.hidden = !ve;
          hay = hay || ve;
        });

        grupos.forEach(function (li) {
          // Si el nombre de la sección coincide, se ven todas sus páginas.
          var todo = !q || normalizar(li.getAttribute("data-filtro-grupo")).indexOf(q) !== -1;
          var alguna = false;
          li.querySelectorAll(".br-nav__fila").forEach(function (fila) {
            var ve = todo || normalizar(fila.getAttribute("data-filtro-texto")).indexOf(q) !== -1;
            fila.hidden = !ve;
            alguna = alguna || ve;
          });
          li.hidden = !alguna;
          if (q && alguna) li.querySelector("details").open = true;
          hay = hay || alguna;
        });

        if (vacio) vacio.hidden = hay;
      });

      // Enter abre el primer resultado.
      filtro.addEventListener("keydown", function (e) {
        if (e.key !== "Enter") return;
        var primero = Array.prototype.find.call(
          barra.querySelectorAll(".br-nav a.br-nav__enlace, .br-nav a.br-nav__modelo"),
          function (a) { return a.offsetParent !== null; }
        );
        if (primero && filtro.value.trim()) {
          e.preventDefault();
          window.location.href = primero.href;
        }
      });
    }

    // -- Teclado --------------------------------------------------------------
    document.addEventListener("keydown", function (e) {
      // «/» lleva al buscador del menú, salvo si se está escribiendo en un campo.
      if (e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey && filtro && !escribiendo(document.activeElement)) {
        e.preventDefault();
        if (!barraVisible()) {
          if (ESCRITORIO.matches) alternar();
          else { abrirEncima(); return; }
        }
        filtro.focus();
        return;
      }

      if (e.key !== "Escape") return;
      if (cuenta && cuenta.open) {
        cuenta.removeAttribute("open");
        cuenta.querySelector("summary").focus();
      } else if (html.classList.contains("br-barra-abierta")) {
        cerrarEncima(true);
      } else if (document.activeElement === filtro && filtro.value) {
        filtro.value = "";
        filtro.dispatchEvent(new Event("input"));
      }
    });

    // -- Menú de la cuenta: se cierra con un clic fuera ------------------------
    if (cuenta) {
      document.addEventListener("click", function (e) {
        if (cuenta.open && !e.target.closest(".br-cuenta")) cuenta.removeAttribute("open");
      });
    }

    // -- «Mostrar / Ocultar» la contraseña en la entrada. Sin JS el botón no aparece.
    document.querySelectorAll("[data-ver-clave]").forEach(function (botonClave) {
      var campo = document.getElementById(botonClave.getAttribute("data-ver-clave"));
      if (!campo) return;
      botonClave.hidden = false;
      botonClave.addEventListener("click", function () {
        var ver = campo.type === "password";
        campo.type = ver ? "text" : "password";
        botonClave.textContent = ver ? "Ocultar" : "Mostrar";
        botonClave.setAttribute("aria-pressed", ver ? "true" : "false");
        campo.focus();
      });
    });
  });
})();
