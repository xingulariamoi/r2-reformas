"""Fragmento de reportaje público de R². Sin E/S ni efectos al importar."""

import re
from html import escape
from urllib.parse import quote


_TEXTOS = ("titulo", "pregunta", "punto_de_partida", "decision", "detalle",
           "resultado", "servicio", "consulta_whatsapp")
_CLAVES = set(_TEXTOS) | {
    "real", "aprobada", "permiso_publicacion", "municipio", "publicar_municipio",
    "comparables", "fotos", "ruta_servicio", "whatsapp",
}
_FASES = {"antes": "Antes", "durante": "Durante", "despues": "Después",
          "detalle": "Detalle"}
_FOTO = {"fase", "src", "ancho", "alto", "pie", "alt", "autoria",
         "real", "permiso", "privacidad_revisada"}
_IMAGEN = re.compile(r"/(?:[A-Za-z0-9_-]+/)+[A-Za-z0-9_-]+\.(?:avif|webp|jpe?g|png)")
_SERVICIO = re.compile(r"/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:/|\.html)?(?:#[A-Za-z0-9_-]+)?")


def _texto(valor):
    return isinstance(valor, str) and bool(valor.strip()) and "\x00" not in valor


def _foto_valida(f):
    return (
        isinstance(f, dict) and set(f) == _FOTO
        and all(f[k] is True for k in ("real", "permiso", "privacidad_revisada"))
        and all(_texto(f[k]) for k in ("fase", "src", "pie", "alt", "autoria"))
        and f["fase"] in _FASES and _IMAGEN.fullmatch(f["src"])
        and all(type(f[k]) is int and 0 < f[k] <= 65535 for k in ("ancho", "alto"))
    )


def _publicable(o):
    if not isinstance(o, dict) or set(o) - _CLAVES:
        return False
    if not all(o.get(k) is True for k in ("real", "aprobada", "permiso_publicacion")):
        return False
    if not all(_texto(o.get(k)) for k in _TEXTOS):
        return False
    if o.get("publicar_municipio") is True and not _texto(o.get("municipio")):
        return False
    ruta = o.get("ruta_servicio", "")
    if ruta != "" and not (isinstance(ruta, str) and _SERVICIO.fullmatch(ruta)):
        return False
    fotos = o.get("fotos")
    if not isinstance(fotos, list) or not all(_foto_valida(f) for f in fotos):
        return False
    fases = [f["fase"] for f in fotos]
    return (fases.count("antes") == fases.count("despues") == 1
            and len({f["src"] for f in fotos}) == len(fotos))


def _figura(f):
    nombre = _FASES[f["fase"]]
    return (
        f'<figure class="r2-foto" data-fase="{f["fase"]}">'
        f'<img src="{escape(f["src"])}" alt="{escape(f["alt"])}" '
        f'width="{f["ancho"]}" height="{f["alto"]}" loading="lazy" decoding="async">'
        f'<figcaption><strong>{nombre}</strong> {escape(f["pie"])} '
        f'<small>Foto de {escape(f["autoria"])}</small></figcaption></figure>'
    )


def _comparador(antes, despues):
    return comparador_html(_figura(antes), _figura(despues))


def comparador_html(inicial, final, nombre="Comparar fotografías", corte=50):

    return (
        f'<div data-r2-comparador role="group" aria-label="{escape(nombre)}">'
        '<div class="r2-par">' + inicial + final + '</div>'
        '<div class="r2-mandos" hidden>'
        f'<label>{escape(nombre)} · Porcentaje de la imagen de antes'
        f'<input type="range" min="0" max="100" step="1" value="{corte}" '
        f'aria-valuetext="{corte} % antes, {100-corte} % después"></label>'
        '<div class="r2-opciones">'
        '<button type="button" data-valor="100">Antes</button>'
        '<button type="button" data-valor="50">Mitad y mitad</button>'
        '<button type="button" data-valor="0">Después</button>'
        '</div></div></div>'
    )


def _cierre(o):
    servicio = escape(o["servicio"])
    if o.get("ruta_servicio"):
        servicio = f'<a href="{escape(o["ruta_servicio"])}">{servicio}</a>'
    cierre = f'<footer><p>Servicio relacionado · {servicio}</p>'
    numero = o.get("whatsapp")
    if isinstance(numero, str) and re.fullmatch(r"[1-9][0-9]{7,14}", numero):
        mensaje = quote(o["consulta_whatsapp"], safe="")
        cierre += f'<a href="https://wa.me/{numero}?text={mensaje}">Consultar por WhatsApp</a>'
    return cierre + '</footer>'


def render(obra: dict) -> str:
    """Devuelve un artículo o la cadena vacía. Nunca devuelve un borrador parcial."""
    if not _publicable(obra):
        return ""
    fotos = obra["fotos"]
    a = next(f for f in fotos if f["fase"] == "antes")
    d = next(f for f in fotos if f["fase"] == "despues")
    comparar = (obra.get("comparables") is True
                and a["ancho"] * d["alto"] == d["ancho"] * a["alto"])
    partes = ['<article class="r2-obra">', '<header>',
              f'<p>{escape(obra["pregunta"])}</p>', f'<h2>{escape(obra["titulo"])}</h2>']
    if obra.get("publicar_municipio") is True:
        partes.append(f'<p>{escape(obra["municipio"])}</p>')
    partes.extend(['</header>', '<h3>El punto de partida</h3>',
                   f'<p>{escape(obra["punto_de_partida"])}</p>'])
    if not comparar:
        partes.append(_figura(a))
    partes.extend(['<h3>La decisión</h3>', f'<p>{escape(obra["decision"])}</p>'])
    partes.extend(_figura(f) for f in fotos if f["fase"] == "durante")
    partes.extend(['<h3>El detalle de oficio</h3>', f'<p>{escape(obra["detalle"])}</p>'])
    partes.extend(_figura(f) for f in fotos if f["fase"] == "detalle")
    partes.extend(['<h3>El resultado</h3>', f'<p>{escape(obra["resultado"])}</p>',
                   _comparador(a, d) if comparar else _figura(d), _cierre(obra), '</article>'])
    return "\n".join(partes)
