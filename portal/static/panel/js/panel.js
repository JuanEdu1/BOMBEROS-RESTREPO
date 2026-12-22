/* Panel de gestión (spec 005; rediseño del 21-dic-2026): menús desplegables de la cabecera y de
   la navegación, pestaña actual a la vista en el celular y botón «Mostrar» de la clave. */
(function () {
  "use strict";

  var DESPLEGABLES = ".br-nav__grupo, .br-cuenta";

  function desplegables() {
    return Array.prototype.slice.call(document.querySelectorAll(DESPLEGABLES));
  }

  function cerrar(excepto) {
    desplegables().forEach(function (d) {
      if (d !== excepto) d.removeAttribute("open");
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    // Un menú abierto a la vez.
    desplegables().forEach(function (d) {
      d.addEventListener("toggle", function () {
        if (d.open) cerrar(d);
      });
    });

    // Clic fuera: se cierra el menú abierto.
    document.addEventListener("click", function (e) {
      if (!e.target.closest(DESPLEGABLES)) cerrar(null);
    });

    // Escape cierra el menú y devuelve el foco a su botón.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      var abierto = document.querySelector(".br-nav__grupo[open], .br-cuenta[open]");
      if (abierto) {
        abierto.removeAttribute("open");
        abierto.querySelector("summary").focus();
      }
    });

    // En el celular la barra de secciones se desliza de lado: la sección actual queda a la vista.
    var lista = document.querySelector(".br-nav__lista");
    var actual = document.querySelector(".br-nav__item.es-actual");
    if (lista && actual && lista.scrollWidth > lista.clientWidth) {
      lista.scrollLeft = actual.offsetLeft - 12;
    }

    // «Mostrar / Ocultar» la contraseña en la entrada. Sin JS el botón no aparece.
    document.querySelectorAll("[data-ver-clave]").forEach(function (boton) {
      var campo = document.getElementById(boton.getAttribute("data-ver-clave"));
      if (!campo) return;
      boton.hidden = false;
      boton.addEventListener("click", function () {
        var ver = campo.type === "password";
        campo.type = ver ? "text" : "password";
        boton.textContent = ver ? "Ocultar" : "Mostrar";
        boton.setAttribute("aria-pressed", ver ? "true" : "false");
        campo.focus();
      });
    });
  });
})();
