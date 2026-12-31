// R² Reformas · Galería manual. Cargar con defer.
(() => {
  "use strict";

  function activar(raiz) {
    if (raiz.hasAttribute("data-r2-lista")) return;

    const todos = selector => Array.from(raiz.querySelectorAll(selector));
    const paneles = todos("[data-r2-slide]");
    const total = paneles.length;
    if (total < 2) return;

    const anteriores = todos("[data-r2-prev]");
    const siguientes = todos("[data-r2-next]");
    const selectores = todos("[data-r2-ir]");
    const estados = todos("[data-r2-estado]");
    const mandos = [...anteriores, ...siguientes, ...selectores];

    // Conservar la secuencia completa si los mandos no permiten recorrerla.
    if (anteriores.length !== 1 || siguientes.length !== 1 || estados.length !== 1 ||
        selectores.length !== total || new Set(mandos).size !== mandos.length ||
        selectores.some((boton, i) => boton.dataset.r2Ir !== String(i)) ||
        mandos.some(boton => !boton.matches("button:enabled")) ||
        [...mandos, estados[0]].some(nodo => nodo.closest("[data-r2-slide]"))) return;

    const [anterior] = anteriores;
    const [siguiente] = siguientes;
    const [estado] = estados;
    let actual = -1;

    function mostrar(indice, origen) {
      const nuevo = (indice + total) % total;
      if (nuevo === actual) return;

      // Algunos navegadores no enfocan el botón al pulsarlo con el puntero.
      // Evitar ocultar un enlace que aún conserve el foco dentro del panel.
      if (origen && paneles[actual].contains(document.activeElement)) {
        origen.focus({ preventScroll: true });
      }
      actual = nuevo;
      paneles.forEach((panel, i) => {
        panel.hidden = i !== actual;
        if (i === actual) selectores[i].setAttribute("aria-current", "true");
        else selectores[i].removeAttribute("aria-current");
      });
      const texto = "Imagen " + (actual + 1) + " de " + total;
      if (estado.textContent !== texto) estado.textContent = texto;
    }

    function navegar(evento) {
      if (evento.defaultPrevented || evento.isComposing || evento.altKey ||
          evento.ctrlKey || evento.metaKey || evento.shiftKey) return;
      let destino;
      switch (evento.key) {
        case "ArrowLeft": destino = actual - 1; break;
        case "ArrowRight": destino = actual + 1; break;
        case "Home": destino = 0; break;
        case "End": destino = total - 1; break;
        default: return;
      }
      evento.preventDefault();
      mostrar(destino, evento.currentTarget);
    }

    anterior.addEventListener("click", () => mostrar(actual - 1, anterior));
    siguiente.addEventListener("click", () => mostrar(actual + 1, siguiente));
    selectores.forEach((boton, i) => {
      boton.addEventListener("click", () => mostrar(i, boton));
    });
    for (const boton of mandos) {
      boton.type = "button";
      boton.addEventListener("keydown", navegar);
    }

    // Si la carga se retrasa, respetar el foco que ya exista en la secuencia.
    const enfocado = paneles.findIndex(panel => panel.contains(document.activeElement));
    mostrar(enfocado < 0 ? 0 : enfocado);
    raiz.setAttribute("data-r2-lista", "");
    for (const nodo of [...mandos, ...todos("[data-r2-controles]")]) nodo.hidden = false;
  }

  document.querySelectorAll("[data-r2-galeria]").forEach(activar);
})();
