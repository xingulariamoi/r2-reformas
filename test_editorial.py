"""Pruebas con marcadores en memoria. Nunca generan páginas ni datos publicables."""
import json
import runpy
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

BASE = Path(__file__).resolve().parent
render = runpy.run_path(str(BASE / "editorial.py"))["render"]


def plantilla():
    return json.loads((BASE / "plantilla.json").read_text(encoding="utf-8"))


def muestra():
    o = plantilla()
    for k in ("titulo", "pregunta", "punto_de_partida", "decision", "detalle",
              "resultado", "servicio", "consulta_whatsapp"):
        o[k] = "PRUEBA " + k
    o.update(real=True, aprobada=True, permiso_publicacion=True, comparables=True)
    for f in o["fotos"]:
        f.update(real=True, permiso=True, privacidad_revisada=True, ancho=800,
                 alto=600, alt="ALT " + f["fase"], pie="PIE " + f["fase"],
                 autoria="PRUEBA", src="/prueba/" + f["fase"] + ".webp")
    return o


class Editorial(unittest.TestCase):
    def test_cero_uno_varios(self):
        for n in (0, 1, 3):
            entradas = [plantilla()] + [muestra() for _ in range(n)]
            html = "".join(map(render, entradas))
            self.assertEqual(html.count("<article"), n)
            self.assertEqual(html.count("data-r2-comparador"), n)
            self.assertNotIn(" id=", html)
            if not n:
                self.assertEqual(html, "")

    def test_cierre_estricto(self):
        for entrada in (None, [], True, 1, {}, "texto", plantilla()):
            self.assertEqual(render(entrada), "")
        for k in ("real", "aprobada", "permiso_publicacion"):
            for valor in (False, None, "true", 1, [], {}):
                self.assertEqual(render(dict(muestra(), **{k: valor})), "", k)
            o = muestra()
            del o[k]
            self.assertEqual(render(o), "")
        for k in ("demo", "ficticia", "borrador", "direccion"):
            self.assertEqual(render(dict(muestra(), **{k: True})), "")

    def test_fotos_incluidas_tambien_las_opcionales(self):
        for i in range(4):
            for k in ("permiso", "real", "privacidad_revisada"):
                for valor in (False, 1, "true", None):
                    o = muestra()
                    o["fotos"][i][k] = valor
                    self.assertEqual(render(o), "", (i, k, valor))
            for k in ("alt", "pie", "autoria", "permiso", "real", "privacidad_revisada"):
                o = muestra()
                del o["fotos"][i][k]
                self.assertEqual(render(o), "", (i, k))

    def test_faltan_datos(self):
        for k in ("titulo", "pregunta", "punto_de_partida", "decision", "detalle",
                  "resultado", "consulta_whatsapp", "servicio"):
            self.assertEqual(render(dict(muestra(), **{k: " \n"})), "")
        for fotos in ([], [None], [1], "foto", {}, muestra()["fotos"][:2]):
            self.assertEqual(render(dict(muestra(), fotos=fotos)), "")
        for k, valor in (("ancho", True), ("alto", -1), ("alto", 0), ("fase", []),
                         ("fase", "extra"), ("fase", "despues"), ("alt", "  "),
                         ("ia", True), ("src", "/prueba/despues.webp")):
            o = muestra()
            o["fotos"][0][k] = valor
            self.assertEqual(render(o), "", k)

    def test_angulo_o_formato_distinto(self):
        for comparable in (False, None, 1, "true", True):
            o = muestra()
            o["comparables"] = comparable
            if comparable is True:
                o["fotos"][0]["alto"] = 601
            o["fotos"].reverse()
            html = render(o)
            self.assertNotIn("data-r2-comparador", html)
            self.assertNotIn("<input", html)
            self.assertEqual(html.count("<figcaption>"), 4)
            self.assertLess(html.index("PIE antes"), html.index("PIE durante"))
            self.assertLess(html.index("PIE durante"), html.index("PIE despues"))

    def test_solo_fases_documentadas(self):
        o = muestra()
        o["fotos"] = o["fotos"][::2]
        o["fotos"][0].update(ancho=400, alto=300)
        html = render(o)
        self.assertIn("data-r2-comparador", html)
        self.assertEqual(html.count("<img "), 2)
        self.assertNotIn("PIE durante", html)
        self.assertNotIn("PIE detalle", html)
        self.assertLess(html.index("PRUEBA pregunta"), html.index("<h2>"))

    def test_comparador_progresivo(self):
        html = render(muestra())
        self.assertIn('type="range"', html)
        self.assertIn('<div class="r2-mandos" hidden>', html)
        self.assertEqual(html.count('type="button"'), 3)
        self.assertEqual(html.count('loading="lazy"'), 4)
        for t in ("Antes", "Después", "Mitad y mitad"):
            self.assertIn(">" + t + "</button>", html)
        self.assertNotIn("<script", html)
        self.assertNotIn("<style", html)

    def test_sin_enlaces_inyectados(self):
        for valor in ("//host/a.webp", "https://host/a.webp", "/a/../a.webp",
                      "/a/%2e/a.webp", "javascript:alert(1)", "/a/b.svg",
                      '/a/x" onerror="x.webp', "/a/b.webp?x"):
            o = muestra()
            o["fotos"][0]["src"] = valor
            self.assertEqual(render(o), "", valor)
        for ruta in ("//host", "javascript:alert(1)", "/s/../x", "/x?dato=1"):
            self.assertEqual(render(dict(muestra(), ruta_servicio=ruta)), "")

    def test_textos_y_privacidad(self):
        o = muestra()
        o.update(municipio="RESERVADO", titulo="<script>&", ruta_servicio="/s/uno/#dos")
        o["fotos"][0]["alt"] = '"<etiqueta>'
        html = render(o)
        self.assertNotIn("RESERVADO", html)
        self.assertIn("&lt;script&gt;&amp;", html)
        self.assertIn("&quot;&lt;etiqueta&gt;", html)
        self.assertIn('href="/s/uno/#dos"', html)
        self.assertIn("RESERVADO", render(dict(o, publicar_municipio=True)))

    def test_contacto_solo_configurado(self):
        o = muestra()
        o["consulta_whatsapp"] = "Prueba de codificación & + ? #"
        for valor in (None, "", 1, "1234", "+", "12345678?x", "0123456789"):
            self.assertNotIn("wa.me", render(dict(o, whatsapp=valor)))
        html = render(dict(o, whatsapp="1" * 10))
        url = html.split('href="')[1].split('"')[0]
        self.assertEqual(urlsplit(url).netloc, "wa.me")
        self.assertEqual(parse_qs(urlsplit(url).query), {"text": [o["consulta_whatsapp"]]})


if __name__ == "__main__":
    unittest.main()
