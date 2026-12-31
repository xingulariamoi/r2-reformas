"""Número ilustrativo independiente del archivo documental de obras."""
from editorial import comparador_html

titulo = "El oficio se ve en los detalles"
relatos = [
    dict(id="galeria", tema="Vivienda", titulo="El suelo de la galería se queda",
         entrada="Al abrir la puerta, lo primero que se ve es el damero de la galería. Y justo delante, una chapa de aluminio de cuatro dedos de ancho.",
         texto="Imaginemos que toca renovar el suelo del salón. Las baldosas de la galería tienen alguna esquina gastada, pero siguen firmes. ¿Qué pasaría si el nuevo suelo de madera llegase justo hasta el borde del damero?",
         decision="La altura la marca la baldosa que se queda. A partir de ahí se calcula el espesor de la madera y de su base. Si las dos caras quedan a nivel, un perfil fino de latón puede cubrir la junta sin formar un escalón.",
         detalle="Sigue con la vista la última fila de cuadros. Se ve entera, hasta el marco de la puerta.",
         antes=("sim-umbral", "Una pletina ancha entre el suelo gris desgastado y el damero de la galería."),
         despues=("revista-junta", "Una línea fina de latón separa el parqué en espiga de las baldosas originales."),
         servicio="integral", enlace="Reforma integral de vivienda"),
    dict(id="dormitorio", tema="Electricidad", titulo="Apagar la luz sin soltar el libro",
         entrada="La lámpara ocupa media mesilla. Para apagarla hay que incorporarse y buscar el interruptor a tientas, detrás de la pantalla.",
         texto="En un dormitorio estrecho, poner una mesilla más grande dejaría muy poco paso junto a la cama. La pared, en cambio, está libre.",
         decision="La propuesta lleva el punto de luz a la pared. El aplique orientable dirige la luz hacia la página y el interruptor queda entre la almohada y la lámpara. Sobre la madera vuelve a caber un libro abierto.",
         detalle="¿Dónde cae tu mano al estirar el brazo desde la cama? Ahí empieza el plano eléctrico de este rincón.",
         antes=("sim-dormitorio", "Una lámpara de sobremesa con pantalla de tela ocupa el extremo de la balda."),
         despues=("revista-mesilla", "Un aplique naranja y una tecla junto al cabecero dejan la superficie libre."),
         servicio="electricidad", enlace="Puntos de luz e interruptores"),
    dict(id="patio", tema="Comunidades", titulo="El patio, planta a planta",
         entrada="Desde abajo parece que la pintura se ha levantado por todas partes. Al mirar ventana por ventana, las manchas dibujan un recorrido.",
         texto="En este patio imaginario, los desconchones se concentran en los pisos altos, cerca de la bajante y bajo varias ventanas. La primera pregunta de la comunidad es si basta con volver a pintar.",
         decision="Habría que comprobar si sigue entrando agua y por dónde. Si hay una filtración, toca resolverla y dejar secar la pared. Solo entonces tiene sentido sanear las zonas sueltas, reparar el soporte y pintar.",
         detalle="Mira la esquina junto a la bajante. Es la misma en todas las plantas, pero cada tramo puede necesitar una reparación distinta.",
         antes=("revista-verticales", "Pintura desprendida junto a ventanas y bajante en las plantas altas del patio."),
         despues=("sim-patio", "El mismo patio con las paredes saneadas y un acabado continuo de color claro."),
         servicio="verticales", enlace="Trabajos verticales"),
]


def imagen(fase, datos):
    nombre, alt = datos
    return f"""<figure class="r2-foto" data-fase="{fase}">
    <img width="1218" height="1512" src="/assets/{nombre}.webp" loading="lazy"
    srcset="/assets/{nombre}-sm.webp 638w, /assets/{nombre}.webp 1218w"
    sizes="(max-width: 800px) 90vw, (max-width: 1300px) 44vw, 560px" alt="{alt}">
    <figcaption>{'Antes' if fase=='antes' else 'Después'} · Simulación con IA</figcaption></figure>"""


def edicion(portada, item, archivo):
    indice = ""
    paginas = ""
    for i, r in enumerate(relatos, 1):
        indice += f'<a href="#{r["id"]}"><b>{i:02}</b>{r["titulo"]}</a>'
        fotos = comparador_html(imagen("antes", r["antes"]), imagen("despues", r["despues"]), r["titulo"], 40 if r["id"]=="dormitorio" else 50)
        patio = item("patios","Pintura de patios de luces") if r["id"]=="patio" else ""
        paginas += f"""<article class="pliego" id="{r['id']}" aria-labelledby="tit-{i}">
        <div class="edicion">
        <header><span class="folio">{i:02} / {r['tema']} · Simulación</span>
        <h2 id="tit-{i}">{r['titulo']}</h2><p class="entradilla">{r['entrada']}</p></header>
        <div class="r2-obra"><div class="credito">Simulación con IA · No es una obra real</div>{fotos}</div>
        <div class="lectura"><p>{r['texto']}</p><p>{r['decision']}</p>
        <h3>Fíjate en el detalle</h3><p>{r['detalle']}</p>
        {item(r['servicio'], r['enlace'])}{patio}<a class="volver" href="#sumario">Volver al sumario ↑</a></div>
        </div></article>"""
    return f"""<div class="revista"><div class="edicion apertura" id="sumario">
    <div><span class="folio">R² Reformas / Revista nº 01</span><h1>{titulo}</h1>
    <p>Tres reportajes simulados para imaginar una reforma. Las imágenes se han generado con IA y no corresponden a obras realizadas.</p>
    <div class="sumario">{indice}</div>{archivo}</div>{portada}</div>{paginas}</div>"""
