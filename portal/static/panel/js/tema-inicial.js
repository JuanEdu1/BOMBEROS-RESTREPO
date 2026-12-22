/* Tema con que se abre el panel (rediseño del 21-dic-2026) y estado de la barra lateral.
   Carga ANTES de admin/js/theme.js de Django, que lee localStorage.theme y, si no hay nada,
   guarda «auto». La primera vez que alguien abre el panel con este diseño se fija el tema claro
   cálido que eligió la entidad; desde ahí, el botón de tema de la cabecera manda. */
(function () {
  "use strict";
  var MARCA = "br-tema-v2";
  try {
    if (!localStorage.getItem(MARCA)) {
      localStorage.setItem("theme", "light");
      localStorage.setItem(MARCA, "1");
    }
  } catch (e) {
    /* Sin localStorage (modo privado estricto): Django usa «auto». */
  }

  /* Barra lateral oculta en escritorio: se aplica aquí, antes de pintar, para que no
     aparezca y desaparezca al cargar cada página. La maneja panel.js. */
  try {
    if (localStorage.getItem("br-barra") === "cerrada") {
      document.documentElement.classList.add("br-barra-cerrada");
    }
  } catch (e) {
    /* Sin localStorage la barra se ve siempre. */
  }
})();
