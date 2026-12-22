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

      // La página abierta queda a la vista dentro de la barra: centrada, si quedaba tapada abajo.
      // Se mide al terminar de cargar (con las fuentes puestas), no antes: si no, se corre.
      var centrarActual = function () {
        var actual = barra.querySelector('[aria-current="page"]');
        var lista = barra.querySelector(".br-nav");
        if (!actual || !lista) return;
        var caja = lista.getBoundingClientRect();
        var fila = actual.getBoundingClientRect();
        if (fila.bottom > caja.bottom || fila.top < caja.top) {
          lista.scrollTop += fila.top - caja.top - (lista.clientHeight - fila.height) / 2;
        }
      };
      if (document.readyState === "complete") centrarActual();
      else window.addEventListener("load", centrarActual);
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

    // -- Listados ---------------------------------------------------------------
    // En celular y tableta el panel de filtros sube encima de la tabla, plegado tras «Filtros».
    var botonFiltros = document.querySelector("[data-filtros-boton]");
    var panelFiltros = document.getElementById("changelist-filter");
    if (botonFiltros && panelFiltros) {
      var ANGOSTO = window.matchMedia("(max-width: 1024px)");
      var acomodarFiltros = function () {
        botonFiltros.hidden = !ANGOSTO.matches;
        var plegar = ANGOSTO.matches && botonFiltros.getAttribute("aria-expanded") !== "true";
        panelFiltros.classList.toggle("br-plegado", plegar);
      };
      botonFiltros.addEventListener("click", function () {
        var abrir = botonFiltros.getAttribute("aria-expanded") !== "true";
        botonFiltros.setAttribute("aria-expanded", abrir ? "true" : "false");
        acomodarFiltros();
      });
      if (ANGOSTO.addEventListener) ANGOSTO.addEventListener("change", acomodarFiltros);
      else ANGOSTO.addListener(acomodarFiltros);
      acomodarFiltros();
    }

    var buscador = document.getElementById("searchbar");
    if (buscador && !buscador.placeholder) buscador.placeholder = "Buscar…";

    // -- Formularios -----------------------------------------------------------
    // Formulario de un registro (añadir o modificar) y lista con campos editables.
    var formulario = document.querySelector("body.change-form #content-main form");
    var formLista = document.getElementById("changelist-form");

    [formulario, formLista].forEach(function (form) {
      if (!form) return;
      var sucio = false;

      // Cambios sin grabar. En la lista solo cuentan los campos editables de las filas,
      // no las casillas de selección ni el menú de acciones.
      var marcar = function (e) {
        if (form === formLista && !/^form-/.test(e.target.name || "")) return;
        sucio = true;
      };
      form.addEventListener("input", marcar);
      form.addEventListener("change", marcar);

      // Al grabar: un solo envío y el botón dice que está en eso.
      form.addEventListener("submit", function (e) {
        if (e.defaultPrevented) return;
        // La marca se pone ya: un doble clic dispara dos envíos seguidos, sin respiro entre ellos.
        if (form.getAttribute("data-enviando")) {
          e.preventDefault();
          return;
        }
        form.setAttribute("data-enviando", "1");
        var estabaSucio = sucio;
        sucio = false;
        var b = e.submitter;
        // Se mira en el turno siguiente: si otro script de Django canceló el envío (por ejemplo,
        // la confirmación de cambios sin grabar en la lista), el formulario sigue como estaba.
        setTimeout(function () {
          if (e.defaultPrevented) {
            sucio = estabaSucio;
            form.removeAttribute("data-enviando");
            return;
          }
          form.classList.add("br-enviando");
          // Los datos ya salieron con el texto original; Django mira solo el nombre del botón.
          if (b && b.tagName === "INPUT" && b.type === "submit") {
            b.setAttribute("data-texto", b.value);
            b.value = "Grabando…";
          }
        }, 0);
      });

      window.addEventListener("beforeunload", function (e) {
        if (!sucio) return;
        e.preventDefault();
        e.returnValue = "";
      });
    });

    // Volver con «Atrás» a una página guardada en memoria: el formulario queda usable.
    window.addEventListener("pageshow", function (e) {
      if (!e.persisted) return;
      document.querySelectorAll("form[data-enviando]").forEach(function (form) {
        form.removeAttribute("data-enviando");
        form.classList.remove("br-enviando");
        form.querySelectorAll("[data-texto]").forEach(function (b) {
          b.value = b.getAttribute("data-texto");
          b.removeAttribute("data-texto");
        });
      });
    });

    // Si al grabar hubo errores, el cursor va al primer campo que hay que corregir.
    if (document.querySelector(".errornote")) {
      var conError = document.querySelector(
        '#content-main [aria-invalid="true"], #content-main .errors input:not([type=hidden]), ' +
        "#content-main .errors select, #content-main .errors textarea"
      );
      if (conError) conError.focus();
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
