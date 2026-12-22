/* Panel de gestión (spec 005): menús de la navegación y botón «Mostrar» de la clave. */
(function () {
  "use strict";

  function grupos() {
    return Array.prototype.slice.call(document.querySelectorAll(".br-nav__grupo"));
  }

  function cerrar(excepto) {
    grupos().forEach(function (g) {
      if (g !== excepto) g.removeAttribute("open");
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    // Un menú abierto a la vez.
    grupos().forEach(function (g) {
      g.addEventListener("toggle", function () {
        if (g.open) cerrar(g);
      });
    });

    // Clic fuera de la navegación: se cierra el menú abierto.
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".br-nav__grupo")) cerrar(null);
    });

    // Escape cierra el menú y devuelve el foco a su título.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      var abierto = document.querySelector(".br-nav__grupo[open]");
      if (abierto) {
        abierto.removeAttribute("open");
        abierto.querySelector("summary").focus();
      }
    });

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
