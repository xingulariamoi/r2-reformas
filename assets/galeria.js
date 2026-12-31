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

    const vista = raiz.querySelector("[data-r2-revela]");
    const barra = vista.querySelector("input");
    const numero = vista.querySelector("b");
    const arco = vista.querySelector(".carga");
    let toque;
    function revelar(posicion = barra.valueAsNumber) {
      const valor = barra.valueAsNumber;
      const descripcion = valor + " % después, " + (100 - valor) + " % antes";
      barra.setAttribute("aria-valuetext", descripcion + (valor===100 ? ". R² Reformas a otra potencia" : ""));
      raiz.style.setProperty("--division", (100-posicion)+"%");
      arco.style.strokeDasharray = posicion+" 100";
      numero.textContent = valor+"%";
      vista.toggleAttribute("data-potencia",valor >= 90);
      vista.querySelector(".inicial").hidden = valor > 72;
      vista.querySelector(".final").hidden = valor < 28;

    }
    barra.addEventListener("input", () => {
      raiz.setAttribute("data-ampliado","");
      revelar();
    });
    barra.addEventListener("pointerdown", e => {
      if(e.isPrimary && e.pointerType==="touch") toque={valor:barra.value,ampliado:raiz.hasAttribute("data-ampliado")};
    },{passive:true});
    barra.addEventListener("pointercancel", () => {
      if(toque!=null) { barra.value=toque.valor; raiz.toggleAttribute("data-ampliado",toque.ampliado); revelar(); toque=null; }
    });
    barra.addEventListener("pointerup", () => { toque=null; });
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
      const sala = paneles[actual].dataset.sala;
      barra.setAttribute("aria-label", "Comparar la reforma · " + sala);
      raiz.removeAttribute("data-ampliado");
      barra.value="50";
      revelar();
      const texto = sala + " · Imagen " + (actual + 1) + " de " + total;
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
    const nombres = paneles.map(panel => "#" + panel.dataset.ancla);
    const desdeURL = () => nombres.indexOf(location.hash.toLowerCase());
    mostrar(enfocado < 0 ? Math.max(0, desdeURL()) : enfocado);
    window.addEventListener("hashchange", () => {
      if (desdeURL() < 0) return;
      mostrar(desdeURL());
      window.scrollTo(0, 0);
    });
    raiz.setAttribute("data-r2-lista", "");
    vista.hidden=false;
    for (const nodo of [...mandos, ...todos("[data-r2-controles]")]) nodo.hidden = false;

    // Una sola pista al entrar, cuando ya se ven ambas fotografías.
    const reducido = matchMedia("(prefers-reduced-motion: reduce)");
    if (reducido.matches || document.hidden || raiz.contains(document.activeElement)) return;
    const eventos = new AbortController();
    const opciones = { capture: true, passive: true, signal: eventos.signal };
    let cuadro, inicio;
    function detener() {
      eventos.abort();
      cancelAnimationFrame(cuadro);
    }
    for (const evento of ["pointerdown","focusin","keydown","input"]) {
      raiz.addEventListener(evento, detener, opciones);
    }
    window.addEventListener("hashchange", detener, opciones);
    window.addEventListener("pagehide", detener, opciones);
    document.addEventListener("visibilitychange", detener, opciones);
    reducido.addEventListener("change", detener, opciones);
    function animar(t) {
      inicio ??= t;
      const paso = Math.max(0, (t - inicio - 380) / 550);
      if (paso >= 3) {
        barra.value = "50";
        revelar();
        detener();
        return;
      }
      const puntos = [50, 60, 46, 50];
      const i = Math.floor(paso);
      const suave = (1 - Math.cos((paso - i) * Math.PI)) / 2;
      const valor = puntos[i] + (puntos[i+1] - puntos[i]) * suave;
      barra.valueAsNumber = Math.round(valor);
      revelar(valor);
      cuadro = requestAnimationFrame(animar);
    }
    Promise.all([...paneles[actual].querySelectorAll("img")].map(foto => foto.decode()))
      .then(() => {
        if (!eventos.signal.aborted) cuadro = requestAnimationFrame(animar);
      }).catch(detener);
  }

  document.querySelectorAll("[data-r2-galeria]").forEach(activar);
})();
