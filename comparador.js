(() => {
  "use strict";

  function activar(grupo) {
    if (grupo.hasAttribute("data-activo") ||
        getComputedStyle(grupo).getPropertyValue("--r2-listo").trim() !== "1") return;

    const mandos = grupo.querySelector(".r2-mandos");
    const barra = mandos.querySelector('input[type="range"]');
    const botones = mandos.querySelectorAll("button[data-valor]");

    function mostrar() {
      const antes = barra.valueAsNumber;
      const despues = 100 - antes;
      grupo.style.setProperty("--r2-corte", antes + "%");
      grupo.toggleAttribute("data-dividido", antes > 0 && despues > 0);
      barra.setAttribute("aria-valuetext", antes + " % antes, " + despues + " % después");
      for (const boton of botones) {
        boton.setAttribute("aria-pressed", String(boton.dataset.valor === barra.value));
      }
    }

    // El control nativo cambia en cuanto se toca la pista. Si el navegador
    // toma el gesto para desplazar o ampliar, deshacer solo ese toque.
    let toque = null;
    barra.addEventListener("pointerdown", (evento) => {
      if (evento.pointerType === "touch" && evento.isPrimary) {
        toque = { id: evento.pointerId, valor: barra.value };
      }
    }, { passive: true });

    function finalizar(evento) {
      if (!toque || toque.id !== evento.pointerId) return;
      if (evento.type === "pointercancel") {
        barra.value = toque.valor;
        mostrar();
      }
      toque = null;
    }

    barra.addEventListener("pointercancel", finalizar, { passive: true });
    barra.addEventListener("pointerup", finalizar, { passive: true });
    barra.addEventListener("input", mostrar);
    for (const boton of botones) {
      boton.addEventListener("click", () => {
        barra.value = boton.dataset.valor;
        mostrar();
      });
    }
    mostrar();
    grupo.setAttribute("data-activo", "");
    mandos.hidden = false;
  }

  for (const grupo of document.querySelectorAll("[data-r2-comparador]")) activar(grupo);
})();
