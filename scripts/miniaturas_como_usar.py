"""Miniaturas reales para «Cómo está organizado este libro» (Parte 0).

Toma un PDF semanal ya compilado (por defecto salida/semana_03.pdf, la semana del ejemplo de oro,
Problema 55 · MEXT 2019 · Sección 1 · Pregunta 3) y deja en clase/comousar/:

  mx-comousar.pdf      las páginas que salen en miniatura, en un orden fijo (vectoriales): diez a doce,
                       según la Trampa comparta página con la Práctica y la Herramienta ocupe una o dos;
  mx-comousar-pos.tex  dónde está cada pieza en su página (mm desde la esquina superior izquierda),
                       los recortes que se muestran y la página de mx-comousar.pdf de cada uno.

`clase/mextcomousar.sty` lee ambos (están en TEXINPUTS, que build.py ya apunta a clase//), así que el
libro no depende de que haya otro PDF compilado: las miniaturas quedan congeladas hasta que se vuelva a
ejecutar este script.

Barrera: en las páginas que muestran una solución o una respuesta (Solución, Trampa y Lo que te llevas,
Respuestas) se sustituye por una línea gris todo el texto que no es un rótulo. Así
ninguna cuenta ni respuesta se lee en la miniatura, por mucho que se amplíe. Se comprueba al final.

Todas las posiciones salen de buscar el texto en el PDF: si la semana 3 se recompone y cambian los
folios o las alturas, basta con volver a ejecutar el script.

Uso (desde Git Bash, con PYTHONIOENCODING=utf-8):
    python scripts/miniaturas_como_usar.py                 # salida/semana_03.pdf
    python scripts/miniaturas_como_usar.py ruta/a/otro.pdf
"""
import re
import sys
from pathlib import Path

import pymupdf

import comun as C

C.consola_utf8()

MM = 72 / 25.4
ALTO = 254.0
DEST = C.LIBRO / "clase" / "comousar"
CITA_ORO = "MEXT 2019 · Sección 1 · Pregunta 3"

# Rótulos que se conservan en las páginas ciegas (además de los títulos de 9.5 pt o más en Source
# Sans, la cornisa, la pestaña y los iconos)
ROTULOS = re.compile(r"^(Estrategia|Solución\.?|Discusión|Respuesta\.?|Trampa|Razonamiento erróneo\.|"
                     r"Dónde está el error\.|Comprobación en 5 segundos\.|Lo que te llevas|Práctica|"
                     r"Pista \d\.|Nivel \d de 5|Si se obtuvo|.* · continuación|Respuestas · Semana .*)$")
GRIS_LINEA = (0.80, 0.79, 0.76)


def norm(t):
    return " ".join(t.split())


def falla(msg):
    raise SystemExit(f"[FALLA] miniaturas_como_usar: {msg}")


class Fuente:
    def __init__(self, ruta):
        self.ruta = ruta
        self.doc = pymupdf.open(ruta)
        self.txt = [norm(p.get_text()) for p in self.doc]

    def primera(self, *frases, desde=0, hasta=None):
        hasta = len(self.doc) if hasta is None else hasta
        for i in range(desde, hasta):
            if all(f in self.txt[i] for f in frases):
                return i
        falla(f"no hay página con {frases!r} en {self.ruta.name} (pp. {desde + 1}-{hasta})")

    def ultima(self, *frases, hasta):
        for i in range(hasta - 1, -1, -1):
            if all(f in self.txt[i] for f in frases):
                return i
        falla(f"no hay página con {frases!r} antes de la p. {hasta + 1} del PDF")

    def caja(self, i, texto, n=0):
        """Rectángulo (mm) de la n-ésima aparición de `texto` en la página i."""
        r = self.doc[i].search_for(texto)
        if not r:
            falla(f"no encontrado {texto!r} en la p. {self.doc[i].get_label()}")
        r = r[n] if n != "ultimo" else r[-1]
        return r.x0 / MM, r.y0 / MM, r.x1 / MM, r.y1 / MM

    def cy(self, i, texto, n=0):
        _, a, _, b = self.caja(i, texto, n)
        return (a + b) / 2

    def corte(self, i, y):
        """Sube y hasta que no corte ningún renglón (para que el recorte no parta una línea)."""
        lineas = [(l["bbox"][1] / MM, l["bbox"][3] / MM)
                  for b in self.doc[i].get_text("dict")["blocks"] for l in b.get("lines", [])
                  if abs(l["dir"][1]) <= .5]
        libre = lambda c: not any(a + .4 < c < b - .4 for a, b in lineas)   # las cajas se solapan un poco
        if libre(y):
            return y
        for c in sorted((b for _, b in lineas if b < y), reverse=True):
            if libre(c):
                # algo de aire bajo el renglón, sin tocar el siguiente
                return max(x for x in (c, c + .5, c + 1.0, c + 1.5) if x < y and libre(x))
        return y

    def rotulo(self, i, texto):
        """y central (mm) del rótulo `texto` (Source Sans seminegra al empezar un renglón) en la página i,
        o None si no está en ella: así no se confunde con la misma palabra dentro del texto."""
        for b in self.doc[i].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip() and not s["font"].startswith("FontAwesome")]
                if spans and spans[0]["font"].startswith("SourceSans") and "Semibold" in spans[0]["font"]                         and spans[0]["text"].strip().startswith(texto):
                    return (l["bbox"][1] + l["bbox"][3]) / 2 / MM
        return None

    def fondo_texto(self, i, y_max):
        """Borde inferior (mm) del último renglón de texto por encima de y_max (sin cornisa ni pie)."""
        fondo = 0
        for b in self.doc[i].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                if abs(l["dir"][1]) > .5:
                    continue
                y0, y1 = l["bbox"][1] / MM, l["bbox"][3] / MM
                if 10 < y0 and y1 < y_max and "".join(s["text"] for s in l["spans"]).strip():
                    fondo = max(fondo, y1)
        return fondo


def es_recto(pag):
    return int(pag.get_label()) % 2 == 1


def margen_der(pag):
    """x (mm) de las marcas: en el margen derecho, a 5 mm de la caja."""
    return (153.8 if es_recto(pag) else 157.8) + 5.0


def recorte_x(pag):
    """Recorte horizontal: la caja de texto con 9 mm de margen a cada lado."""
    return (11.0, 162.8) if es_recto(pag) else (15.0, 166.8)


def cegar(pag, y_desde=0.0, y_hasta=ALTO):
    barras = []
    for b in pag.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > .5:                       # pestaña (texto girado)
                continue
            for s in l["spans"]:
                t = s["text"].strip()
                if not t:
                    continue
                r = pymupdf.Rect(s["bbox"])
                yc = (r.y0 + r.y1) / 2 / MM
                if yc < 10 or not (y_desde <= yc <= y_hasta):  # cornisa, o fuera de la zona ciega
                    continue
                if s["font"].startswith("FontAwesome") or ROTULOS.match(t):
                    continue
                if s["font"].startswith("SourceSans") and s["size"] >= 9.5:
                    continue                               # títulos: «55 a», «1 · Generalización.»
                pag.add_redact_annot(r)
                h = r.height
                barras.append(pymupdf.Rect(r.x0, r.y0 + .38 * h, r.x1, r.y0 + .72 * h))
    pag.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                         graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                         text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    for r in barras:
        pag.draw_rect(r, color=None, fill=GRIS_LINEA, overlay=True)


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else C.SALIDA / "semana_03.pdf"
    if not ruta.exists():
        falla(f"no existe {ruta}; compílalo antes con python scripts/build.py --semana 3")
    F = Fuente(ruta)
    D = F.doc

    # ------------------------------------------------------------ 1. páginas
    i_prob = F.primera("Enunciado original", CITA_ORO)
    m = re.search(r"Problema (\d+) " + re.escape(CITA_ORO), F.txt[i_prob])
    if not m:
        falla("no se lee el número del problema del ejemplo de oro")
    N = m.group(1)
    paginas = {
        "semana": F.primera("Plan de la semana"),
        "dia": F.ultima("Plan del día", "Duración prevista", hasta=i_prob),
        # la Herramienta cabe en una página o sigue en la siguiente: su pie «Primera aplicación» va
        # al pie de la última (finherr:), que puede no ser la del Resultado
        "herramienta-fin": F.ultima(f"Primera aplicación: Problema {N}", hasta=i_prob),
        "problema": i_prob,
        "solucion": F.primera(f"{N} {CITA_ORO}", "Estrategia", desde=i_prob + 1, hasta=i_prob + 2),
        # Trampa y «Lo que te llevas» cierran la Solución; la Práctica fluye tras ellas si cabe entera y,
        # si no, abre la página siguiente: se buscan por separado (pueden estar en la misma página)
        "practica": F.primera(f"{N} a Práctica gemela", desde=i_prob + 1),
        "dia7": F.primera("Repaso de la semana", "Plan del día", "Lo esencial de la semana"),
        "pistas": F.primera("Pista 1.", "Leer una sola pista"),
        "respuestas": F.primera("Respuestas · Semana", "Respuesta."),
    }
    paginas["herramienta"] = F.ultima("Resultado.", "Demostración.", hasta=paginas["herramienta-fin"] + 1)
    if paginas["herramienta-fin"] - paginas["herramienta"] > 1:
        falla(f"la Herramienta previa al Problema {N} ocupa más de dos páginas")
    paginas["trampa"] = F.ultima("Trampa", "Lo que te llevas", hasta=paginas["practica"] + 1)
    if paginas["trampa"] <= paginas["solucion"] - 1:
        falla(f"la Trampa del Problema {N} no está entre su Solución y su Práctica")
    paginas["profundizar"] = F.primera("Para profundizar · Semana", desde=paginas["practica"] + 1,
                                       hasta=paginas["practica"] + 3)
    orden = ["semana", "dia", "herramienta", "herramienta-fin", "problema", "solucion", "trampa", "practica",
             "profundizar", "dia7", "pistas", "respuestas"]
    if paginas["herramienta-fin"] == paginas["herramienta"]:
        orden.remove("herramienta-fin")  # cabe en una página: el pie sale de la misma
    if paginas["trampa"] == paginas["practica"]:
        orden.remove("trampa")          # misma página: un solo recorte de origen, dos recortes
    P = {k: D[paginas[k]] for k in orden}
    P.setdefault("trampa", D[paginas["trampa"]])
    P.setdefault("herramienta-fin", D[paginas["herramienta-fin"]])

    # ------------------------------------------------------------ 2. recortes y puntos (mm)
    rec, pts, datos = {}, {}, {}

    def punto(nombre, k, y, x=None):
        pts[nombre] = (margen_der(P[k]) if x is None else x, y)

    # Semana: portadilla entera hasta el total del plan (la banda y la pestaña van a sangre)
    k, i = "semana", paginas["semana"]
    rec["semana"] = ("semana", 8.0, 0.0, 177.8, F.caja(i, "Total:")[3] + 4)
    xs = 165.5                       # entre la caja (y el «3» grande de la banda) y la pestaña
    pts["semana-banda"] = (xs, F.caja(i, "SEMANA")[3] + 6)
    x0p, y0p, x1p, y1p = 170.0, 75.0, 177.8, 86.0             # pestaña (por defecto, si no se halla)
    for dib in P[k].get_drawings():
        r = dib["rect"]
        if r.x1 / MM > 177 and r.x0 / MM > 165 and 3 < r.height / MM < 40 and dib.get("fill"):
            x0p, y0p, x1p, y1p = r.x0 / MM, r.y0 / MM, r.x1 / MM, r.y1 / MM
            break
    pts["semana-pestana"] = (x0p - 3.2, (y0p + y1p) / 2)
    # tira de temas: sus rótulos van en una línea de 8 pt; la de «Repaso» (último día) es la más alta
    pts["semana-tira"] = (xs, min((r.y0 + r.y1) / 2 / MM for r in P[k].search_for("Repaso")))
    pts["semana-plan"] = (xs, F.cy(i, "Plan de la semana"))

    # Día: cabecera y Plan del día hasta la línea de lo opcional
    k, i = "dia", paginas["dia"]
    x0, x1 = recorte_x(P[k])
    rec["dia"] = ("dia", x0, 15.0, x1, F.corte(i, F.caja(i, "Opcional:")[3] + 3.5))
    punto("dia-cabecera", k, F.cy(i, "Fecha"))
    punto("dia-plan", k, F.cy(i, "Plan del día"))
    punto("dia-cierre", k, F.cy(i, "Duración prevista", "ultimo"))
    punto("dia-opcional", k, F.cy(i, "Opcional:"))

    # Herramienta: el bloque (sin el blanco de la página) y, aparte, el pie «Primera aplicación», que va
    # en su última página (la misma o la siguiente)
    k, i = "herramienta", paginas["herramienta"]
    kf, i_f = "herramienta-fin", paginas["herramienta-fin"]
    x0, x1 = recorte_x(P[k])
    _, ypie0, _, ypie1 = F.caja(i_f, f"Primera aplicación: Problema {N}")
    # hasta el final del bloque o, si es largo, hasta el último renglón entero que cabe en la p. 19: a
    # 0.47, tiene sitio para 165.5 mm de Herramienta (de 15 a 180.5 mm); con 170 mm, el dibujo desborda
    # la página y la Parte 0 crece. Hoy el corte cae bajo el primer renglón de «Cuándo no sirve.»
    y_herr = F.fondo_texto(i, (ypie0 if i == i_f else ALTO - 12) - 1) + 3.5
    en_pag = lambda rot: rot in F.txt[i]
    if y_herr > 180.5:
        y_herr = F.corte(i, 180.5)
    rec["herramienta"] = ("herramienta", x0, 15.0, x1, y_herr)
    xf0, xf1 = recorte_x(P[kf])
    rec["herramienta-pie"] = (kf if i_f != i else k, xf0, ypie0 - 3.5, xf1, ypie1 + 3.5)
    punto("herr-resultado", k, F.cy(i, "Resultado."))
    punto("herr-demostracion", k, F.cy(i, "Demostración."))
    # si «Cuándo sirve» o «Cuándo no sirve» pasan a la página siguiente, su marca va al pie del recorte
    # («sigue»), como la de la Discusión en la Solución
    y_rot = lambda rot: min(F.cy(i, rot), y_herr - 3.0) if en_pag(rot) else y_herr - 3.0
    punto("herr-cuando", k, y_rot("Cuándo sirve en el examen."))
    punto("herr-cuandono", k, y_rot("Cuándo no sirve."))
    pts["herr-pie"] = (margen_der(P[kf]), (ypie0 + ypie1) / 2)

    # Problema: cabecera → instrucción; aparte, el registro del pie
    k, i = "problema", paginas["problema"]
    x0, x1 = recorte_x(P[k])
    _, yinst0, _, yinst1 = F.caja(i, "Anotar la respuesta")
    rec["problema"] = ("problema", x0, 15.0, x1, yinst1 + 3.5)
    _, yres0, _, _ = F.caja(i, "Respuesta", "ultimo")     # la del registro (search_for no
                                                            # distingue mayúsculas)
    _, _, _, ydorso1 = F.caja(i, "Solución al dorso")
    rec["problema-pie"] = ("problema", x0, yres0 - 3.5, x1, ydorso1 + 3.5)
    punto("prob-cabecera", k, F.cy(i, f"Problema {N}"))
    punto("prob-ficha", k, F.cy(i, "Tiempo objetivo"))
    punto("prob-enunciado", k, F.cy(i, "Enunciado original"))
    punto("prob-traduccion", k, F.cy(i, "Traducción"))
    punto("prob-vocabulario", k, F.cy(i, "Vocabulario"))
    punto("prob-instruccion", k, F.cy(i, "Resolver en el tiempo"))
    punto("prob-registro", k, F.cy(i, "Respuesta", "ultimo"))
    xd0, yd0, xd1, yd1 = F.caja(i, "Solución al dorso")
    punto("prob-dorso", k, (yd0 + yd1) / 2)

    # Solución (ciega): la página entera
    k, i = "solucion", paginas["solucion"]
    x0, x1 = recorte_x(P[k])
    # la página entera o, si la Discusión empieza en la página siguiente, hasta el final del texto (la
    # marca de la Discusión va entonces al pie del recorte: «sigue»)
    y_disc = F.rotulo(i, "Discusión")
    y_sol1 = 240.0 if y_disc is not None else min(240.0, F.fondo_texto(i, 245) + 3.5)
    rec["solucion"] = ("solucion", x0, 15.0, x1, y_sol1)
    y_estr = F.rotulo(i, "Estrategia")
    if y_estr is None or F.rotulo(i, "Solución") is None:
        falla(f"la p. {D[i].get_label()} no tiene los rótulos Estrategia y Solución")
    punto("sol-enunciado", k, y_estr - 10.5)
    punto("sol-estrategia", k, y_estr)
    punto("sol-solucion", k, F.rotulo(i, "Solución"))
    punto("sol-respuesta", k, F.cy(i, "Respuesta.", "ultimo"))
    # si la Discusión pasa a la página siguiente, su marca va justo debajo del recorte, junto al
    # rótulo «La Discusión sigue en la p. N» (\CUSigue), y no sobre la Respuesta
    punto("sol-discusion", k, y_disc if y_disc is not None else y_sol1 + 5.5)
    if y_disc is None:
        datos["discusion-sigue"] = D[i + 1].get_label()

    # Trampa y Lo que te llevas (ciegas) y, aparte, la Práctica: dos recortes, de la misma página o de
    # dos páginas seguidas
    k, i = "trampa", paginas["trampa"]
    x0, x1 = recorte_x(P[k])
    y_tra, y_llevas = F.rotulo(i, "Trampa"), F.rotulo(i, "Lo que te llevas")
    if y_tra is None or y_llevas is None:
        falla(f"la p. {D[i].get_label()} no tiene los rótulos Trampa y Lo que te llevas")
    y_tra0 = max(F.fondo_texto(i, y_tra - 3.0) + 1.0, y_tra - 7.0)   # el marco discontinuo, sin el
                                                                    # texto que lo precede
    if paginas["trampa"] == paginas["practica"]:
        # el chip «Práctica» es la última aparición de la palabra por encima de «Práctica gemela»
        y_gem = F.caja(i, "Práctica gemela")[1]
        y_prac = max(r.y0 / MM for r in P[k].search_for("Práctica") if r.y0 / MM < y_gem - 1)
        y_tra1 = F.corte(i, y_prac - 2.0)
    else:
        y_prac = ALTO
        y_tra1 = F.fondo_texto(i, ALTO - 12) + 3.5
    rec["trampa"] = ("practica" if paginas["trampa"] == paginas["practica"] else "trampa",
                     x0, y_tra0, x1, y_tra1)
    punto("prac-trampa", k, y_tra)
    punto("prac-llevas", k, y_llevas)
    k, i = "practica", paginas["practica"]
    x0, x1 = recorte_x(P[k])
    y_gem = F.caja(i, "Práctica gemela")[1]
    y_chip = max(r.y0 / MM for r in P[k].search_for("Práctica") if r.y0 / MM < y_gem - 1)
    _, ypie_p0, _, _ = F.caja(i, "Pistas: p.")
    y_fin = F.fondo_texto(i, ypie_p0 - 1) + 3.5
    # Con prácticas adicionales (d, e, f), el recorte termina antes de la «d»: las marcas solo
    # señalan a, b y c, y un recorte más alto desborda la página de la Solución en la Parte 0.
    y_d = [r.y0 / MM for r in P[k].search_for(f"{N} d ") if r.y0 / MM > y_gem]
    if y_d:
        y_fin = min(y_fin, F.corte(i, min(y_d) - 2.0))
    rec["practica"] = ("practica", x0, F.corte(i, y_chip - 3.0), x1, y_fin)
    punto("prac-gemela", k, F.cy(i, "Práctica gemela"))
    punto("prac-variacion", k, F.cy(i, "Práctica con variación"))
    punto("prac-transferencia", k, F.cy(i, "Práctica de transferencia"))

    # Para profundizar: el tercio superior, con el marco lavanda a sangre
    k, i = "profundizar", paginas["profundizar"]
    _, yfor0, _, _ = F.caja(i, "Para profundizar", 1)          # el chip (el 0 es la cornisa)
    _, ydem, _, _ = F.caja(i, "Demostración")
    rec["profundizar"] = ("profundizar", 0.0, 0.0, 177.8, ydem - .5)
    pts["prof-chip"] = (margen_der(P[k]) + 4.0, F.cy(i, "Para profundizar", 1))

    # Día 7: cabecera, plan y comienzo de «Lo esencial»
    k, i = "dia7", paginas["dia7"]
    x0, x1 = recorte_x(P[k])
    rec["dia7"] = ("dia7", x0, 15.0, x1, F.corte(i, F.caja(i, "la repaso", 1)[3] + 1.5))
    punto("dia7-plan", k, F.cy(i, "Mixto cronometrado"))
    punto("dia7-esencial", k, F.cy(i, "Lo esencial de la semana", 1))

    # Pistas (recto) y Respuestas (ciega, al dorso)
    # (las pistas desde la banda del primer problema: la entrada remite a la página de las respuestas
    # del PDF semanal, que en el libro están al final, con otro folio)
    k, i = "pistas", paginas["pistas"]
    x0, x1 = recorte_x(P[k])
    y_b = F.caja(i, "Práctica con variación")[1] - 2.5
    y_banda = min(r.y0 / MM for r in P[k].search_for("Problema"))
    rec["pistas"] = ("pistas", x0, F.corte(i, y_banda - 3.0), x1, y_b)
    punto("pistas-pista", k, F.cy(i, "Pista 1."))
    k, i = "respuestas", paginas["respuestas"]
    x0, x1 = recorte_x(P[k])
    y_b = F.caja(i, "Práctica con variación")[1] - 2.5
    rec["respuestas"] = ("respuestas", x0, 15.0, x1, y_b)
    punto("resp-respuesta", k, F.cy(i, "Respuesta."))
    punto("resp-solucion", k, F.cy(i, "Solución."))

    # ------------------------------------------------------------ 3. páginas ciegas
    ciego = pymupdf.open(ruta)
    cegar(ciego[paginas["solucion"]])
    cegar(ciego[paginas["trampa"]], y_hasta=y_prac - 1)
    cegar(ciego[paginas["respuestas"]])
    prohibido = re.compile(r"2\s*𝑥\s*[−-]\s*1|\(1,\s*1\)")
    for k in ("solucion", "trampa", "respuestas"):
        t = ciego[paginas[k]].get_text()
        if k == "trampa":
            t = ciego[paginas[k]].get_textbox(pymupdf.Rect(0, 0, 177.8 * MM, (y_prac - 1) * MM))
        if prohibido.search(t):
            falla(f"barrera rota: la miniatura ciega de la p. {D[paginas[k]].get_label()} deja leer la respuesta")

    # ------------------------------------------------------------ 4. salida
    DEST.mkdir(parents=True, exist_ok=True)
    out = pymupdf.open()
    num = {}
    for n, k in enumerate(orden, 1):
        out.insert_pdf(ciego, from_page=paginas[k], to_page=paginas[k], annots=False, links=False)
        num[k] = n
    pdf_dest = DEST / "mx-comousar.pdf"
    try:
        out.save(pdf_dest, garbage=4, deflate=True, clean=True)
    except Exception as e:  # abierto en un visor
        falla(f"no se pudo escribir {pdf_dest}: {e}")

    L = ["% Generado por scripts/miniaturas_como_usar.py: no editar a mano.",
         f"% Fuente: {ruta.relative_to(C.LIBRO).as_posix() if ruta.is_relative_to(C.LIBRO) else ruta.name}"
         f" · pp. " + ", ".join(f"{k} {D[paginas[k]].get_label()}" for k in orden),
         "% Medidas en mm desde la esquina superior izquierda de la página de origen (254 mm de alto).",
         rf"\CUdefDato{{numero}}{{{N}}}"]
    for nombre, valor in datos.items():
        L.append(rf"\CUdefDato{{{nombre}}}{{{valor}}}")
    for k in orden:
        L.append(rf"\CUdefPagina{{{k}}}{{{num[k]}}}{{{D[paginas[k]].get_label()}}}")
    for nombre, (k, a, b, c, d) in rec.items():
        L.append(rf"\CUdefRecorte{{{nombre}}}{{{k}}}{{{a:.2f}}}{{{b:.2f}}}{{{c:.2f}}}{{{d:.2f}}}")
    for nombre, (x, y) in pts.items():
        L.append(rf"\CUdefPunto{{{nombre}}}{{{x:.2f}}}{{{y:.2f}}}")
    (DEST / "mx-comousar-pos.tex").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(f"[ok] {pdf_dest.relative_to(C.LIBRO)} ({len(orden)} páginas) y mx-comousar-pos.tex desde "
          f"{ruta.name}: " + ", ".join(f"{k} p. {D[paginas[k]].get_label()}" for k in orden))


if __name__ == "__main__":
    main()
