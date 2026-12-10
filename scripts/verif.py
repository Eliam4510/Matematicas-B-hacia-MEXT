"""Biblioteca de verificación de un ítem del libro (problema oficial o herramienta).

Cada contenido/oficiales/<id>/verificar.py y contenido/herramientas/<código>/verificar.py la usa así:

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from verif import Item, sp

    V = Item(__file__)
    x, a = V.simbolos("x a")
    V.igual(sp.diff(x**2, x), 2*x, "f'(x) = 2x", en=("solucion", "f'(x) = 2x"))
    V.clave([2, -1, 1, 1])
    V.fin()

Qué hace V.fin():
  1. Recorre solucion.tex, respuestas.tex, profundizar.tex (oficiales), herramienta.tex
     (herramientas) o dia7.tex y respuestas_dia7.tex (contenido/semanas/semana_NN) y comprueba AUTOMÁTICAMENTE cada relación (=, <, >, ≤, ≥, ≠, ≈, ⇔) de cada
     renglón \\F{…}{…} y de cada fórmula suelta, con los valores declarados en comentarios
     «% verif: …» (ver ESTANDAR.md §7). Una igualdad numérica falsa es [FALLA].
  2. Exige que cada renglón con cifras o relaciones quede cubierto: o todas sus relaciones se
     verificaron solas, o una comprobación explícita lo cita con en=(archivo, fragmento), o se
     declara exento con un motivo. En respuestas.tex (y respuestas_dia7.tex) el archivo puede
     acotarse a una entrada: en=("respuestas:combinada", fragmento) busca el fragmento solo dentro de
     \begin{SolucionPractica}{combinada} (o de \begin{SolucionIntercalado}{2} con "respuestas_dia7:2").
  3. En los oficiales: exige V.clave(...) contra la clave de datos/problemas.csv, compara la
     respuesta impresa (\\Valor{n}{…} dentro de \\Respuesta) con esa clave, compara el enunciado
     original con el CSV (cifras y palabras) y, si existe, la resolución ciega.
  4. Exige que cada valor declarado como resultado («% verif: a = 1») se confirme con
     V.confirmar(...) calculado de forma independiente; los datos del enunciado se declaran
     con «% verif dato: …» y no necesitan confirmación.
  5. En las reconstrucciones (contenido/reconstrucciones/<id>, fila de reconstrucciones.csv): exige V.clave(...)
     contra la columna «clave» (los grupos «orden_libre» se comparan sin orden), la respuesta impresa, el enunciado
     original igual a la columna «enunciado» palabra por palabra y fórmula por fórmula (tokens_enunciado: palabras,
     cifras, letras, nombres de comando y signos, sin la forma), dos resoluciones ciegas con «resolutor» distintos
     y las dos iguales a la clave, \\NotaReconstruccion en enunciado.tex si y solo si «supuestos» = sí, y
     V.clave_ajena([...]) con los mismos valores que los \\Valor de la respuesta de la gemela en respuestas.tex.
  6. Sale con código 1 si algo falla o queda sin verificar.
"""
import difflib
import itertools
import json
import re
import sys
from collections import Counter
from pathlib import Path

import sympy as sp

import comun as C
import latexsym as L

C.consola_utf8()

__all__ = ["Item", "sp"]


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def _grupo(texto, i):
    """texto[i] es '{' (tras espacios). Devuelve (contenido, índice tras la llave de cierre)."""
    while i < len(texto) and texto[i] in " \t\n":
        i += 1
    if i >= len(texto) or texto[i] != "{":
        raise ValueError(f"se esperaba «{{» en la posición {i}")
    prof, j = 0, i
    while j < len(texto):
        c = texto[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return texto[i + 1:j], j + 1
        j += 1
    raise ValueError("llave sin cerrar")


def _opcional(texto, i):
    """Argumento opcional [ … ] si lo hay (con corchetes anidados)."""
    j = i
    while j < len(texto) and texto[j] in " \t":
        j += 1
    if j < len(texto) and texto[j] == "[":
        prof, k = 0, j
        while k < len(texto):
            if texto[k] == "[":
                prof += 1
            elif texto[k] == "]":
                prof -= 1
                if prof == 0:
                    return texto[j + 1:k], k + 1
            k += 1
    return None, i


def _sin_comentarios(texto):
    return re.sub(r"(?<!\\)%.*", "", texto)


# ---------------------------------------------------------------------------------------------
# Cotejo del enunciado de una reconstrucción con la columna «enunciado» de reconstrucciones.csv
# ---------------------------------------------------------------------------------------------
# Comandos de presentación: no cambian lo que dice el enunciado y no cuentan.
_PRESENTACION = {
    "left", "right", "middle", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr",
    "Biggl", "Biggr", "bigm", "Bigm", "biggm", "Biggm", "displaystyle", "textstyle", "scriptstyle",
    "scriptscriptstyle", "quad", "qquad", "enspace", "thinspace", "medspace", "thickspace", "negthinspace",
    "negmedspace", "negthickspace", "limits", "nolimits", "allowbreak", "nobreak", "nonumber", "notag", "noindent",
    "par", "smallskip", "medskip", "bigskip", "newline", "linebreak", "hfill", "relax", "strut", "mathstrut"}
# Comandos de presentación con un argumento: se quitan y su argumento cuenta sin las llaves (dentro de \text y
# similares, como texto).
_ENVOLTORIO_MATE = {"mathrm", "mathit", "mathsf", "mathnormal", "mathup", "operatorname"}
_ENVOLTORIO_TEXTO = {"text", "textrm", "textup", "textnormal", "textit", "textbf", "emph", "mbox"}
# Comandos que se quitan con su argumento (sin token).
_SIN_ARGUMENTO = {"phantom", "hphantom", "vphantom", "label"}
# Casillas: un mismo token, sea cual sea su número o su contenido.
_CASILLA = {"casilla", "boxed"}
CASILLA = "□"
# Nombres equivalentes de un mismo comando o signo.
_EQUIVALENTE = {
    "dfrac": r"\frac", "tfrac": r"\frac", "le": "≤", "leq": "≤", "leqslant": "≤", "ge": "≥", "geq": "≥",
    "geqslant": "≥", "ne": "≠", "neq": "≠", "pm": "±", "lt": "<", "gt": ">", "vert": "|", "lvert": "|",
    "rvert": "|", "lbrace": r"\{", "rbrace": r"\}", "ldots": r"\dots", "dotsc": r"\dots", "dotsb": r"\dots",
    "rightarrow": r"\to"}
_UNICODE = {"−": "-", "–": "-", "≤": "≤", "≥": "≥", "≠": "≠", "±": "±", "⩽": "≤", "⩾": "≥"}
# Signos que cuentan: en el texto, los de esta lista; en una fórmula, además el apóstrofo (f') y el factorial.
SIGNOS_TEXTO = set("+-=<>()[]|/,")
SIGNOS_FORMULA = SIGNOS_TEXTO | set("^_'!")
_CMD = re.compile(r"\\([A-Za-z]+)\*?|\\(.)", re.S)
_DIM = re.compile(r"\s*\[\s*-?[\d.]+\s*(?:pt|em|ex|mm|cm)\s*\]")


def tokens_enunciado(s):
    """Secuencia [(token, en_fórmula)] de un enunciado en inglés para cotejarlo, sin depender de la forma:
    no cuentan los delimitadores de fórmula ($…$, \\(…\\), \\[…\\]), los comandos de presentación (\\left, \\right,
    \\bigl, \\, \\; \\quad, \\displaystyle, \\mathrm, \\text…), los espacios ni las llaves que encierran un solo
    token (x^{2} = x^2); \\dfrac y \\tfrac cuentan como \\frac, y \\casilla{n} y \\boxed{…} como un mismo token □.
    Cuentan, en orden: las palabras y las cifras del texto, en las fórmulas cada letra, cada cifra y cada nombre de
    comando (\\sin, \\log, \\ln, \\pi, \\frac, \\sqrt…), y los signos + − = < > ≤ ≥ ≠ ± ^ _ ( ) [ ] | / , (en las
    fórmulas, también ' y !)."""
    toks = []
    mate = False
    pila = []                    # una entrada por llave abierta: (se emitió «{», modo que se restaura o None)
    i, n = 0, len(s)

    def abrir_envoltorio(j, modo_mate):
        """Si tras j viene «{», la abre sin token y cambia el modo hasta su cierre. Devuelve el índice siguiente."""
        nonlocal mate
        k = j
        while k < n and s[k] in " \t\n":
            k += 1
        if k < n and s[k] == "{":
            pila.append((False, mate))
            mate = modo_mate
            return k + 1
        return j

    while i < n:
        c = s[i]
        if c == "%" and (i == 0 or s[i - 1] != "\\"):
            j = s.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if c == "$":
            i += 2 if s.startswith("$$", i) else 1
            mate = not mate
            continue
        if c == "\\":
            m = _CMD.match(s, i)
            if not m:
                i += 1
                continue
            nombre, simbolo = m.group(1), m.group(2)
            j = m.end()
            if simbolo is not None:
                if simbolo in "([":
                    mate = True
                elif simbolo in ")]":
                    mate = False
                elif simbolo == "\\":
                    d = _DIM.match(s, j)
                    j = d.end() if d else j
                elif simbolo in "{}|" and mate:
                    toks.append(("\\" + simbolo, True))
                i = j
                continue
            if nombre in _CASILLA or nombre in _SIN_ARGUMENTO:
                try:
                    _, j = _grupo(s, j)
                except ValueError:
                    pass
                if nombre in _CASILLA:
                    toks.append((CASILLA, mate))
                i = j
                continue
            if nombre in ("begin", "end"):
                try:
                    entorno, j = _grupo(s, j)
                except ValueError:
                    entorno = ""
                if mate:
                    toks.append((f"\\{nombre}{{{entorno.strip()}}}", True))
                i = j
                continue
            if nombre in _ENVOLTORIO_TEXTO:
                i = abrir_envoltorio(j, False)
                continue
            if nombre in _ENVOLTORIO_MATE:
                i = abrir_envoltorio(j, mate)
                continue
            if mate and nombre not in _PRESENTACION:
                toks.append((_EQUIVALENTE.get(nombre, "\\" + nombre), True))
            i = j
            continue
        if c == "{":
            pila.append((mate, None))
            if mate:
                toks.append(("{", True))
            i += 1
            continue
        if c == "}":
            if pila:
                emitida, previo = pila.pop()
                if emitida:
                    toks.append(("}", True))
                if previo is not None:
                    mate = previo
            i += 1
            continue
        if c.isascii() and c.isdigit():
            m = re.compile(r"\d+(?:\.\d+)?").match(s, i)
            toks.append((m.group(), mate))
            i = m.end()
            continue
        if c.isascii() and c.isalpha():
            if mate:
                toks.append((c, True))
                i += 1
            else:
                m = re.compile(r"[A-Za-z]+").match(s, i)
                toks.append((m.group(), False))
                i = m.end()
            continue
        if c in _UNICODE:
            toks.append((_UNICODE[c], mate))
        elif c in (SIGNOS_FORMULA if mate else SIGNOS_TEXTO):
            toks.append((c, mate))
        i += 1
    # Las llaves que encierran un solo token (o ninguno) no cuentan: x^{2} = x^2, \sqrt{3} = \sqrt3.
    cambio = True
    while cambio:
        cambio, res, k = False, [], 0
        while k < len(toks):
            if toks[k][0] == "{" and k + 1 < len(toks) and toks[k + 1][0] == "}":
                k += 2
                cambio = True
            elif (toks[k][0] == "{" and k + 2 < len(toks) and toks[k + 2][0] == "}"
                  and toks[k + 1][0] not in "{}"):
                res.append(toks[k + 1])
                k += 3
                cambio = True
            else:
                res.append(toks[k])
                k += 1
        toks = res
    return toks


def cotejo_enunciado_reconstruccion(cuerpo, enunciado_csv):
    """Compara el cuerpo de EnunciadoOriginal (o el texto que se copiará en él) con la columna «enunciado» de
    reconstrucciones.csv. No cuentan los rótulos de sección e inciso, las figuras, el «<br>» del CSV ni la forma
    (ver tokens_enunciado). Devuelve (iguales, n_texto, n_formula, diferencias), con cada diferencia descrita como
    «en una fórmula|en el texto, tras «…»: enunciado.tex «…» / CSV «…»»."""
    tex = cuerpo
    for nombre, nargs, opc in (("NumExamen", 2, False), ("Inciso", 1, False), ("cnum", 1, False),
                               ("FiguraLateral", 1, True), ("Figura", 1, True), ("label", 1, False)):
        tex = Item._quitar_macro(tex, nombre, nargs, opc)
    segmentos = re.split(r"<br\s*/?>", enunciado_csv)
    csv = " ".join(re.sub(r"^\s*\((?:\d{1,2}|[ivx]{1,4}|[a-h])\)\s*", " ", s) for s in segmentos)
    ta, tb = tokens_enunciado(tex), tokens_enunciado(csv)
    a, b = [t for t, _ in ta], [t for t, _ in tb]
    n_texto = sum(1 for _, f in ta if not f)
    if a == b:
        return True, n_texto, len(a) - n_texto, []
    difs = []
    corto = lambda p: " ".join(p) if len(p) <= 8 else " ".join(p[:8]) + " …"  # noqa: E731
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        formula = any(f for _, f in ta[i1:i2]) or any(f for _, f in tb[j1:j2])
        antes = " ".join(a[max(0, i1 - 5):i1]) or "el principio"
        difs.append(f"{'en una fórmula' if formula else 'en el texto'}, tras «{antes}»: enunciado.tex "
                    f"«{corto(a[i1:i2])}» / CSV «{corto(b[j1:j2])}»")
    return False, n_texto, len(a) - n_texto, difs


def segmentos_math(celda, tachado=False):
    """Fórmulas de una celda, en orden: [(tex, tachado)]. Entiende $…$, \\(…\\), \\[…\\], \\M, \\Ini, \\Sig, \\SigA."""
    res = []
    i = 0
    n = len(celda)
    while i < n:
        cmd_t = next((c for c in (r"\Tachado", r"\Error") if celda.startswith(c + "{", i)), None)
        if cmd_t:
            cont, j = _grupo(celda, i + len(cmd_t))
            res.extend(segmentos_math(cont, True))
            i = j
            continue
        if celda.startswith(r"\Valor", i):
            _, j = _grupo(celda, i + len(r"\Valor"))
            _, j = _grupo(celda, j)
            i = j
            continue
        for cmd in (r"\SigA", r"\Sig", r"\M"):
            if celda.startswith(cmd, i) and not celda[i + len(cmd):i + len(cmd) + 1].isalpha():
                cont, j = _grupo(celda, i + len(cmd))
                res.append((cont, tachado, cmd != r"\M"))
                i = j
                break
        else:
            if celda.startswith(r"\Ini", i) and not celda[i + 4:i + 5].isalpha():
                _, j = _opcional(celda, i + 4)
                izq, j = _grupo(celda, j)
                der, j = _grupo(celda, j)
                res.append((izq + " " + der, tachado, False))
                i = j
                continue
            if celda.startswith(r"\[", i):
                j = celda.find(r"\]", i + 2)
                res.append((celda[i + 2:j], tachado, False))
                i = j + 2
                continue
            if celda.startswith(r"\(", i):
                j = celda.find(r"\)", i + 2)
                res.append((celda[i + 2:j], tachado, False))
                i = j + 2
                continue
            if celda[i] == "$" and (i == 0 or celda[i - 1] != "\\"):
                doble = celda.startswith("$$", i)
                ini = i + (2 if doble else 1)
                j = ini
                while j < n and not (celda[j] == "$" and celda[j - 1] != "\\"):
                    j += 1
                res.append((celda[ini:j], tachado, False))
                i = j + (2 if doble else 1)
                continue
            i += 1
    return res


class Unidad:
    def __init__(self, archivo, linea, tipo, texto):
        self.archivo, self.linea, self.tipo, self.texto = archivo, linea, tipo, texto
        self.bloque = None            # tipo de la SolucionPractica (o número del SolucionIntercalado)
        self.norm = _norm(texto)
        self.resultados = []          # [(estado, desc, tachado)]
        self.cifras = False
        self.cubierta = []            # mensajes de comprobaciones explícitas
        self.exenta = None
        self.excepcion = None

    def fallas(self):
        return [d for e, d, t in self.resultados if e == "falla" and not t]

    def pendientes(self):
        return [d for e, d, t in self.resultados if e == "sin" or (e == "falla" and t)]

    def estado(self):
        if self.fallas() and not self.excepcion:
            return "falla"
        if self.exenta:
            return "exenta"
        if self.cubierta:
            return "explícita"
        if self.tipo == "formula":
            return "auto" if self.resultados and not self.pendientes() else "libre"
        if self.pendientes() or (not self.resultados and self.cifras):
            return "pendiente"
        if self.resultados:
            return "auto"
        return "libre"


class Item:
    def __init__(self, ruta_verificar):
        self.carpeta = Path(ruta_verificar).resolve().parent
        self.id = self.carpeta.name
        self.tipo = {"oficiales": "oficial", "semanas": "semana",
                     "reconstrucciones": "reconstruccion"}.get(self.carpeta.parent.name, "herramienta")
        self.meta = C.leer_json(self.carpeta / "meta.json", {}) or {}
        self.n_ok = 0
        self.fallas = []
        self._clave = None
        self._clave_llamada = False
        self._clave_ajena = []        # valores de cada llamada a V.clave_ajena
        self._enunciado_difiere = None
        self.declaraciones = []       # [dict(archivo, nombre, valor, dato, confirmada, linea)]
        if self.tipo == "reconstruccion":
            import reconstrucciones as R
            try:
                filas = R.por_id()
            except ValueError as e:
                raise SystemExit(f"[FALLA] {e}")
            if self.id not in filas:
                raise SystemExit(f"[FALLA] {self.id} no está en contenido/reconstrucciones/reconstrucciones.csv")
            self.fila = filas[self.id]
            try:
                self._grupos = R.orden_libre(self.fila)
            except ValueError:
                raise SystemExit(f"[FALLA] {self.id}: «orden_libre» mal escrito en reconstrucciones.csv "
                                 "(python scripts/reconstrucciones.py)")
            self.archivos = ["solucion", "respuestas"]        # sin «Para profundizar»
        elif self.tipo == "oficial":
            filas = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
            if self.id not in filas:
                raise SystemExit(f"[FALLA] {self.id} no está en datos/problemas.csv")
            self.fila = filas[self.id]
            self.archivos = ["solucion", "respuestas", "profundizar"]
        elif self.tipo == "semana":
            m = re.fullmatch(r"semana_(\d{2})", self.id)
            filas = {(int(r["semana"]), int(r["dia"])): r for r in C.leer_csv(C.DATOS / "dias.csv")} if m else {}
            if not m or (int(m.group(1)), 7) not in filas:
                raise SystemExit(f"[FALLA] {self.id}: la carpeta debe llamarse semana_NN, con NN entre 01 y 09")
            self.fila = filas[(int(m.group(1)), 7)]
            self.archivos = ["dia7", "respuestas_dia7"]
        else:
            filas = {r["codigo"]: r for r in C.leer_csv(C.DATOS / "herramientas.csv")}
            if self.id not in filas:
                raise SystemExit(f"[FALLA] {self.id} no está en datos/herramientas.csv")
            self.fila = filas[self.id]
            self.archivos = ["herramienta"]
        print(f"== Verificación de {self.id} ({self.tipo}) ==")
        self.unidades = {}
        for nombre in self.archivos:
            ruta = self.carpeta / f"{nombre}.tex"
            if ruta.exists():
                self.unidades[nombre] = self._analizar(nombre, ruta.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------ análisis de un .tex
    def _analizar(self, nombre, texto):
        unidades = []
        ctx = {}
        previo = None
        bloque = None
        i, n = 0, len(texto)
        while i < n:
            c = texto[i]
            if c == "%" and (i == 0 or texto[i - 1] != "\\"):
                fin = texto.find("\n", i)
                fin = n if fin < 0 else fin
                linea_txt = texto[i:fin]
                m = re.match(r"%+\s*verif(\s+dato)?\s*:(.*)", linea_txt)
                if m:
                    num_linea = texto.count("\n", 0, i) + 1
                    try:
                        hechos = L.leer_declaraciones(m.group(2).strip(), ctx)
                    except Exception as e:
                        self._falla(f"{nombre}.tex l.{num_linea}: declaración «{m.group(2).strip()}» no válida ({e})")
                        hechos = []
                    for nom, val in hechos:
                        self.declaraciones.append({"archivo": nombre, "nombre": nom, "valor": val, "bloque": bloque,
                                                   "dato": bool(m.group(1)), "confirmada": False, "linea": num_linea})
                i = fin + 1
                continue
            entorno = next((e for e in (r"\begin{SolucionPractica}", r"\begin{SolucionIntercalado}") if texto.startswith(e, i)), None)
            if entorno:
                ctx = {}
                previo = None
                i += len(entorno)
                try:
                    bloque, _ = _grupo(texto, i)
                    bloque = bloque.strip()
                except ValueError:
                    bloque = None
                continue
            if texto.startswith(r"\end{Cuenta}", i):
                previo = None
                i += len(r"\end{Cuenta}")
                continue
            if texto.startswith(r"\F{", i) or texto.startswith(r"\Fsolo{", i):
                es_solo = texto.startswith(r"\Fsolo{", i)
                linea = texto.count("\n", 0, i) + 1
                izq, j = _grupo(texto, i + (6 if es_solo else 2))
                der = ""
                if not es_solo:
                    der, j = _grupo(texto, j)
                izq, der = _sin_comentarios(izq), _sin_comentarios(der)
                u = Unidad(nombre, linea, "renglon", izq + " ‖ " + der)
                u.bloque = bloque
                for tex, tach, continua in segmentos_math(izq):
                    res, ultimo = L.relaciones_de(tex, ctx, previo if continua else None)
                    previo = ultimo or previo
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                for tex, tach, _ in segmentos_math(der):
                    res, _ = L.relaciones_de(tex, ctx, None)
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                unidades.append(u)
                i = j
                continue
            if c == "$" or texto.startswith(r"\[", i) or texto.startswith(r"\(", i):
                linea = texto.count("\n", 0, i) + 1
                # aislar la fórmula
                if texto.startswith(r"\[", i):
                    j = texto.find(r"\]", i) + 2
                elif texto.startswith(r"\(", i):
                    j = texto.find(r"\)", i) + 2
                else:
                    doble = texto.startswith("$$", i)
                    k = i + (2 if doble else 1)
                    while k < n and not (texto[k] == "$" and texto[k - 1] != "\\"):
                        k += 1
                    j = k + (2 if doble else 1)
                trozo = texto[i:j]
                tach = self._dentro_de_tachado(texto, i)
                u = Unidad(nombre, linea, "formula", trozo)
                u.bloque = bloque
                for tex, _, _ in segmentos_math(trozo):
                    res, _ = L.relaciones_de(tex, {}, None)
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                if u.resultados:
                    unidades.append(u)
                i = j
                continue
            i += 1
        return unidades

    @staticmethod
    def _dentro_de_tachado(texto, i):
        for cmd in (r"\Tachado", r"\Error"):
            k = texto.rfind(cmd + "{", 0, i)
            if k < 0:
                continue
            try:
                _, fin = _grupo(texto, k + len(cmd))
            except ValueError:
                continue
            if fin > i:
                return True
        return False

    # ------------------------------------------------------------------ comprobaciones
    def _falla(self, msg):
        self.fallas.append(msg)
        print(f"[FALLA] {msg}")

    def simbolos(self, nombres, **supuestos):
        """Símbolos reales; devuelve SIEMPRE una tupla: x, = V.simbolos("x");  x, a = V.simbolos("x a")."""
        supuestos.setdefault("real", True)
        supuestos.setdefault("seq", True)
        return sp.symbols(nombres, **supuestos)

    @staticmethod
    def _archivo_bloque(archivo):
        """«respuestas:combinada» → ("respuestas", "combinada"); «solucion» → ("solucion", None)."""
        archivo, _, bloque = archivo.partition(":")
        return archivo.replace(".tex", ""), (bloque.strip() or None)

    def _unidades_de(self, archivo):
        """Unidades de un archivo, acotadas a una entrada si el nombre lo pide («respuestas:inversa»)."""
        archivo, bloque = self._archivo_bloque(archivo)
        return [u for u in self.unidades.get(archivo, []) if bloque is None or u.bloque == bloque]

    def _cubrir(self, en, msg):
        if en is None:
            return
        pares = [en] if isinstance(en, tuple) else list(en)
        for archivo, fragmento in pares:
            archivo = archivo.replace(".tex", "")
            fr = _norm(fragmento)
            cands = [u for u in self._unidades_de(archivo) if fr in u.norm and u.tipo == "renglon"]
            if not cands:
                cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
            if len(cands) == 1:
                cands[0].cubierta.append(msg)
            elif not cands:
                self._falla(f"en=({archivo}, «{fragmento}»): el fragmento no aparece en ningún renglón de {archivo}.tex")
            else:
                lineas = ", ".join(str(u.linea) for u in cands)
                self._falla(f"en=({archivo}, «{fragmento}»): fragmento ambiguo (líneas {lineas}); usar uno más largo")

    def ok(self, cond, msg, en=None):
        """Comprobación explícita. en=("solucion", "fragmento") o lista de pares: renglones que cubre."""
        if bool(cond):
            self.n_ok += 1
            print(f"[OK] {msg}")
            self._cubrir(en, msg)
        else:
            self._falla(msg)
        return bool(cond)

    def igual(self, a, b, msg, en=None):
        try:
            d = sp.simplify(sp.sympify(a) - sp.sympify(b))
            cond = d == 0 or (d.is_number and abs(complex(sp.N(d, 30))) < 1e-20)
        except Exception:
            cond = False
        return self.ok(cond, msg, en)

    def exento(self, archivo, fragmento, motivo):
        """Renglón sin afirmaciones que comprobar (definición, enunciado de un paso). Debe llevar motivo."""
        archivo = archivo.replace(".tex", "")
        fr = _norm(fragmento)
        cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
        if len(cands) != 1:
            self._falla(f"exento({archivo}, «{fragmento}»): {len(cands)} coincidencias (debe ser 1)")
            return
        cands[0].exenta = motivo
        print(f"[EXENTO] {archivo}.tex l.{cands[0].linea}: {motivo}")

    def excepcion(self, archivo, fragmento, motivo):
        """Igualdad falsa A PROPÓSITO (p. ej., el razonamiento erróneo de una Trampa fuera de \\Tachado)."""
        archivo = archivo.replace(".tex", "")
        fr = _norm(fragmento)
        cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
        if len(cands) != 1:
            self._falla(f"excepcion({archivo}, «{fragmento}»): {len(cands)} coincidencias (debe ser 1)")
            return
        cands[0].excepcion = motivo
        print(f"[EXCEPCIÓN] {archivo}.tex l.{cands[0].linea}: {motivo}")

    def confirmar(self, archivo, nombre, valor, msg=None):
        """Confirma con un cálculo independiente un resultado declarado con «% verif: nombre = …»."""
        archivo, bloque = self._archivo_bloque(archivo)
        decl = [d for d in self.declaraciones if d["archivo"] == archivo and d["nombre"] == nombre
                and (bloque is None or d.get("bloque") == bloque)]
        if not decl:
            self._falla(f"confirmar: «{nombre}» no está declarado en {archivo}.tex")
            return
        valor = sp.sympify(valor)
        hits = []
        for d in decl:
            v = d["valor"]
            if isinstance(v, sp.Lambda) and isinstance(valor, sp.Lambda):
                igual = sp.simplify(v.expr - valor.expr.subs(dict(zip(valor.variables, v.variables)))) == 0
            elif isinstance(v, sp.Lambda) or isinstance(valor, sp.Lambda):
                igual = False
            else:
                igual = sp.simplify(v - valor) == 0
            if igual:
                d["confirmada"] = True
                hits.append(d["linea"])
        texto = msg or f"{archivo}.tex: {nombre} = {valor} (declarado en l. {', '.join(map(str, hits))})"
        self.ok(bool(hits), texto if hits else f"confirmar {archivo}.tex: ninguna declaración de «{nombre}» vale {valor}")

    def enunciado_difiere(self, motivo):
        """Permite que el enunciado de enunciado.tex difiera del CSV (por ejemplo, erratas del CSV en 2006).
        No vale en una reconstrucción: su CSV guarda el texto que se imprime y las diferencias con la fuente van en
        la columna «cambios_fuente»."""
        if self.tipo == "reconstruccion":
            self._falla("enunciado_difiere(): no vale en una reconstrucción; la columna «enunciado» de "
                        "reconstrucciones.csv es el texto impreso (las correcciones van en «cambios_fuente» y en "
                        "\\NotaReconstruccion)")
            return
        self._enunciado_difiere = motivo

    def clave_ajena(self, valores, en=None):
        """La respuesta de una práctica (lista de sus casillas, en orden) no es la clave de ningún oficial ni de
        ninguna reconstrucción, tampoco la de esta pieza. Se compara por valor (claves_oficiales.clave_completa_ajena).
        En una reconstrucción es obligatoria para la gemela, con los mismos valores que imprime su \\Respuesta en
        respuestas.tex."""
        from claves_oficiales import clave_completa_ajena
        valores = list(valores)
        self._clave_ajena.append(valores)
        try:
            choques = clave_completa_ajena(valores)
        except Exception as e:
            self._falla(f"clave_ajena({valores}): no se pudo comparar con las claves ({type(e).__name__}: {e})")
            return False
        return self.ok(not choques, f"la respuesta {valores} no es la clave de ningún oficial ni de ninguna "
                       "reconstrucción" + (f" (coincide con {', '.join(choques)})" if choques else ""), en=en)

    # ------------------------------------------------------------------ clave oficial
    def clave(self, valores, oficial=None, orden_libre=False, dominio=None):
        """Compara los valores calculados con la clave oficial de datos/problemas.csv.

        valores: lista en el orden de las casillas; cada elemento es una expresión SymPy, un número,
        una cadena LaTeX (respuestas no numéricas, p. ej. "2:3") o un conjunto {…} para «-2 or 3».
        oficial: lista explícita de casillas si la extracción automática del CSV no sirve; cada
        elemento debe aparecer literalmente en la clave oficial.
        dominio: diccionario opcional {sym: expr} que codifica el dominio del problema (p. ej. {h: u + 2}
        con u > 0) al comparar expresiones equivalentes con radicales.
        """
        self._clave_llamada = True
        self._dominio = dominio
        if self.tipo == "reconstruccion":
            self._clave_reconstruccion(valores, oficial, orden_libre)
            return
        if self.tipo != "oficial":
            self._falla("clave(): solo en problemas oficiales y reconstrucciones")
            return
        crudo = self.fila["respuesta_oficial"]
        if oficial is None:
            oficial = [s.strip() for s in self.fila["clave"].split(" | ")]
        else:
            for o in oficial:
                if _norm(C.normalizar_tex(o)) not in _norm(C.normalizar_tex(crudo)):
                    self._falla(f"clave(oficial=…): «{o}» no aparece en la clave oficial «{crudo}»")
                    return
        valores = list(valores)
        if len(valores) != len(oficial):
            self._falla(f"clave: {len(valores)} valores calculados frente a {len(oficial)} casillas en la clave «{' | '.join(oficial)}»")
            return
        pares = list(zip(valores, oficial))
        if orden_libre:
            restantes = list(oficial)
            buenos = 0
            for v in valores:
                for o in restantes:
                    if self._coincide(v, o):
                        restantes.remove(o)
                        buenos += 1
                        break
            cond = buenos == len(valores)
        else:
            cond = all(self._coincide(v, o) for v, o in pares)
        fuente = self.fila["clave_fuente"]
        self.ok(cond, f"clave ({fuente}): {', '.join(str(v) for v in valores)}  ←→  {' | '.join(oficial)}")
        if fuente.startswith("verificación propia"):
            print("     (2006: sin clave oficial; la resolución ciega independiente es obligatoria)")
        self._clave = valores

    def _clave_reconstruccion(self, valores, oficial, orden_libre):
        """V.clave en una reconstrucción: siempre contra la columna «clave» de reconstrucciones.csv; el orden libre
        lo fija la columna «orden_libre» (grupos de casillas), no un argumento."""
        if oficial is not None:
            self._falla("clave(oficial=…): no vale en una reconstrucción; la clave es la columna «clave» de "
                        "reconstrucciones.csv")
            return
        if orden_libre:
            self._falla("clave(orden_libre=True): no vale en una reconstrucción; el orden libre lo fija la columna "
                        "«orden_libre» de reconstrucciones.csv")
            return
        import reconstrucciones as R
        clave = R.clave(self.fila)
        valores = list(valores)
        if len(valores) != len(clave):
            self._falla(f"clave: {len(valores)} valores calculados frente a {len(clave)} casillas en la clave "
                        f"«{' | '.join(clave)}»")
            return
        cond = self._casan(valores, clave, self._coincide)
        libre = (" · orden libre: " + " ; ".join(" ".join(map(str, g)) for g in self._grupos)) if self._grupos else ""
        self.ok(cond, f"clave ({self.fila['clave_fuente']}): {', '.join(str(v) for v in valores)}  ←→  "
                      f"{' | '.join(clave)}{libre}")
        self._clave = valores

    def _casan(self, valores, claves, comparar):
        """valores[i] ↔ claves[i] con comparar(valor, clave); en los grupos «orden_libre» de una reconstrucción vale
        cualquier permutación dentro del grupo."""
        if len(valores) != len(claves):
            return False
        grupos = getattr(self, "_grupos", None) or []
        libres = {n - 1 for g in grupos for n in g}
        if any(i not in libres and not comparar(valores[i], claves[i]) for i in range(len(claves))):
            return False
        for g in grupos:
            idx = [n - 1 for n in g]
            if not any(all(comparar(valores[a], claves[b]) for a, b in zip(idx, perm))
                       for perm in itertools.permutations(idx)):
                return False
        return True

    def _coincide(self, valor, oficial_tex):
        if isinstance(valor, (set, frozenset)):
            partes = [p.strip() for p in re.split(r"\bor\b|\bo\b|,", oficial_tex) if p.strip()]
            return len(partes) == len(valor) and all(any(self._coincide(v, p) for p in partes) for v in valor)
        if isinstance(valor, str):
            return _norm(C.normalizar_tex(valor)) == _norm(C.normalizar_tex(oficial_tex))
        try:
            o = L.a_sympy(oficial_tex, {})
        except Exception:
            return False
        try:
            val = sp.sympify(valor)
            dom = getattr(self, "_dominio", None)
            if dom:
                subs_d = {s: expr_d for sym_d, expr_d in dom.items()
                          for s in (val.free_symbols | o.free_symbols) if s.name == sym_d.name}
                _fac = lambda ex: ex.subs(subs_d).replace(sp.Pow, lambda base, e: sp.factor(base)**e)
                d = sp.simplify(_fac(val) - _fac(o))
            else:
                d = sp.simplify(val - o)
            return d == 0 or (d.is_number and abs(complex(sp.N(d, 30))) < 1e-20)
        except Exception:
            return False

    # ------------------------------------------------------------------ comprobaciones automáticas de fin()
    def _respuesta_impresa(self):
        ruta = self.carpeta / "solucion.tex"
        if not ruta.exists():
            self._falla("falta solucion.tex")
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        k = texto.find(r"\Respuesta")
        if k < 0:
            self._falla(r"solucion.tex no tiene \Respuesta")
            return
        _, j = _opcional(texto, k + len(r"\Respuesta"))
        cuerpo, _ = _grupo(texto, j)
        valores = []
        i = 0
        while True:
            m = cuerpo.find(r"\Valor", i)
            if m < 0:
                break
            num, j = _grupo(cuerpo, m + len(r"\Valor"))
            val, j = _grupo(cuerpo, j)
            valores.append((num, val.replace("$", "").strip()))
            i = j
        if self._clave is None:
            return
        if len(valores) != len(self._clave):
            self._falla(rf"\Respuesta imprime {len(valores)} casillas (\Valor) y la clave tiene {len(self._clave)}")
            return
        if self.tipo == "reconstruccion":
            def comparar(v, tex):
                try:
                    return self._coincide(v, tex)
                except Exception:
                    return False
            cond = self._casan(self._clave, [t for _, t in valores], comparar)
            self.ok(cond, "respuesta impresa en solucion.tex = clave: " + "  ".join(f"({n}) {t}" for n, t in valores))
            return
        malos = []
        for (num, tex), v in zip(valores, self._clave):
            if isinstance(v, (set, frozenset, str)):
                if not self._coincide(v, tex) and not isinstance(v, (set, frozenset)):
                    malos.append(num)
                continue
            try:
                if not self._coincide(v, tex):
                    malos.append(num)
            except Exception:
                malos.append(num)
        self.ok(not malos, "respuesta impresa en solucion.tex = clave: "
                + "  ".join(f"({n}) {t}" for n, t in valores) + (f"  [difieren: {malos}]" if malos else ""))

    def _enunciado(self):
        ruta = self.carpeta / "enunciado.tex"
        if not ruta.exists():
            self._falla("falta enunciado.tex")
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        m = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", texto, re.S)
        if not m:
            self._falla("enunciado.tex no tiene el entorno EnunciadoOriginal")
            return
        cuerpo = m.group(1)
        casillas = re.findall(r"\\casilla\{([^}]*)\}", cuerpo)
        if self.tipo == "reconstruccion":
            self._enunciado_reconstruccion(cuerpo, casillas)
            return
        cuerpo_n = re.sub(r"\\NumExamen\{[^}]*\}\{[^}]*\}", " ", cuerpo)
        cuerpo_n = re.sub(r"\\(?:casilla|cnum|Inciso)\{[^}]*\}", " ", cuerpo_n)
        csv = self.fila["enunciado"]
        csv_n = re.sub(r"\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", csv)
        csv_n = csv_n.replace("<br>", " ")
        num = lambda s: Counter(re.findall(r"\d+(?:\.\d+)?", re.sub(r"\\[A-Za-z]+", " ", s)))
        palabras = lambda s: re.findall(r"[a-z]+", re.sub(r"\\[A-Za-z]+", " ", s).lower())
        cifras_ok = num(cuerpo_n) == num(csv_n)
        sim = difflib.SequenceMatcher(None, palabras(cuerpo_n), palabras(csv_n)).ratio()
        n_cas = len(set(casillas))
        cas_ok = str(n_cas) == self.fila["casillas"].split(".")[0]
        if self._enunciado_difiere:
            print(f"[AVISO] enunciado: difiere del CSV por decisión explícita: {self._enunciado_difiere}")
            return
        self.ok(cifras_ok, f"enunciado original: mismas cifras que el CSV ({sorted(num(cuerpo_n).elements())})"
                + ("" if cifras_ok else f" frente a {sorted(num(csv_n).elements())}"))
        self.ok(sim >= 0.85, f"enunciado original: texto igual al CSV (semejanza {sim:.2f} ≥ 0.85)")
        self.ok(cas_ok, f"enunciado original: {n_cas} casillas, como en datos ({self.fila['casillas']})")

    @staticmethod
    def _quitar_macro(texto, nombre, nargs, opcional=False):
        """Quita \\nombre[…]{…}…{…} (nargs argumentos obligatorios, con llaves anidadas)."""
        patron = re.compile(r"\\%s(?![A-Za-z])" % nombre)
        while True:
            m = patron.search(texto)
            if not m:
                return texto
            j = m.end()
            if opcional:
                _, j = _opcional(texto, j)
            try:
                for _ in range(nargs):
                    _, j = _grupo(texto, j)
            except ValueError:
                j = m.end()
            texto = texto[:m.start()] + " " + texto[j:]

    def _enunciado_reconstruccion(self, cuerpo, casillas):
        """El EnunciadoOriginal de una reconstrucción es la columna «enunciado» de reconstrucciones.csv palabra por
        palabra y fórmula por fórmula: mismas palabras y cifras del texto y, en las fórmulas, mismas letras, cifras,
        comandos (\\sin, \\log, \\pi…) y signos, en el mismo orden (ver tokens_enunciado). No cuentan los rótulos de
        sección e inciso ni la forma ($…$ frente a \\(…\\), \\frac frente a \\dfrac, \\left, espacios, llaves de un
        solo token); \\casilla{n} y \\boxed{…} cuentan como una misma casilla."""
        iguales, n_texto, n_formula, difs = cotejo_enunciado_reconstruccion(cuerpo, self.fila["enunciado"])
        if iguales:
            self.ok(True, f"enunciado original: igual a la columna «enunciado» de reconstrucciones.csv, palabra por "
                          f"palabra y fórmula por fórmula ({n_texto} palabras, cifras y signos del texto; "
                          f"{n_formula} elementos de fórmula)")
        else:
            self.ok(False, "enunciado original: difiere de la columna «enunciado» de reconstrucciones.csv ("
                    + "; ".join(difs[:3]) + (f"; y {len(difs) - 3} diferencias más" if len(difs) > 3 else "") + ")")
        n_cas = len(set(casillas))
        self.ok(str(n_cas) == self.fila["casillas"].strip(),
                f"enunciado original: {n_cas} casillas, como en reconstrucciones.csv ({self.fila['casillas']})")

    def _nota_reconstruccion(self):
        """\\NotaReconstruccion{…} en enunciado.tex si y solo si «supuestos» = sí (toda suposición o corrección del
        texto de la fuente se declara en el libro)."""
        ruta = self.carpeta / "enunciado.tex"
        if not ruta.exists():
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        notas = []
        for m in re.finditer(r"\\NotaReconstruccion(?![A-Za-z])", texto):
            try:
                cont, _ = _grupo(texto, m.end())
            except ValueError:
                cont = ""
            notas.append(cont.strip())
        supuestos = self.fila["supuestos"].strip()
        if supuestos == "sí":
            self.ok(bool(notas) and all(notas), "«supuestos» = sí y enunciado.tex lleva \\NotaReconstruccion{…}"
                    if notas else "«supuestos» = sí en reconstrucciones.csv y enunciado.tex no lleva "
                    "\\NotaReconstruccion{…} (o la lleva vacía)")
        else:
            self.ok(not notas, "«supuestos» = no y enunciado.tex no lleva \\NotaReconstruccion" if not notas else
                    "enunciado.tex lleva \\NotaReconstruccion y «supuestos» no es «sí» en reconstrucciones.csv")

    @staticmethod
    def _comparar_impreso(valor, tex):
        """True/False si el valor pasado a clave_ajena es/no es el \\Valor impreso; None si no se pueden comparar
        (uno se lee como expresión y el otro no)."""
        from claves_oficiales import valor_comparable, iguales, es_texto
        a, b = valor_comparable(valor), valor_comparable(tex)
        if isinstance(a, frozenset) and not isinstance(b, frozenset):
            partes = [p.strip() for p in re.split(r"\bor\b|\bo\b|,", tex) if p.strip()]
            b = frozenset(valor_comparable(p) for p in partes)
        texto_a = es_texto(a) or (isinstance(a, frozenset) and any(es_texto(x) for x in a))
        texto_b = es_texto(b) or (isinstance(b, frozenset) and any(es_texto(x) for x in b))
        if texto_a != texto_b:
            return None
        return iguales(a, b)

    def _clave_ajena_impresa(self):
        """Los valores pasados a V.clave_ajena son los \\Valor que imprime la respuesta de la gemela en respuestas.tex."""
        if not self._clave_ajena:
            self._falla("falta V.clave_ajena([...]) con la respuesta de la práctica gemela (los \\Valor de su "
                        "\\Respuesta en respuestas.tex)")
            return
        from claves_oficiales import valores_de_respuesta
        ruta = self.carpeta / "respuestas.tex"
        if not ruta.exists():
            self._falla("falta respuestas.tex")
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        m = re.search(r"\\begin\{SolucionPractica\}\{gemela\}(.*?)\\end\{SolucionPractica\}", texto, re.S)
        impresos = valores_de_respuesta(m.group(1)) if m else None
        if not impresos:
            self._falla("respuestas.tex: la gemela no tiene \\Respuesta{\\Valor{n}{…}…}; sin sus valores no se puede "
                        "atar V.clave_ajena a lo impreso")
            return
        informe = []
        for valores in self._clave_ajena:
            if len(valores) != len(impresos):
                informe.append(("distinto", f"{len(valores)} valores frente a {len(impresos)} \\Valor impresos"))
                continue
            res = [self._comparar_impreso(v, t) for v, t in zip(valores, impresos)]
            if all(r is True for r in res):
                self.ok(True, f"V.clave_ajena usa la respuesta impresa de la gemela en respuestas.tex: {impresos}")
                return
            nc = [f"\\Valor{{{k}}}{{{t}}} frente a {v!r}" for k, (v, t, r) in
                  enumerate(zip(valores, impresos, res), start=1) if r is None]
            if nc:
                informe.append(("no comparable", "; ".join(nc)))
            else:
                informe.append(("distinto", f"{valores} frente a {impresos}"))
        tipo, detalle = informe[-1]
        if tipo == "no comparable":
            self._falla(f"V.clave_ajena: valor que no se puede comparar con lo impreso en la gemela ({detalle}); "
                        "pasar la misma cadena LaTeX o una expresión que se lea igual")
        else:
            self._falla(f"V.clave_ajena no usa la respuesta impresa de la gemela en respuestas.tex ({detalle})")

    def _ciega_reconstruccion(self, datos):
        """Dos resoluciones independientes («resoluciones»), con «resolutor» distintos, y las dos iguales a la clave."""
        if datos is None:
            self._falla("resolución ciega: pendiente (resolucion_ciega.json no existe); en una reconstrucción es "
                        "obligatoria, con dos resoluciones independientes")
            return
        res = datos.get("resoluciones") if isinstance(datos, dict) else None
        if not isinstance(res, list) or len(res) < 2 or not all(isinstance(r, dict) for r in res):
            self._falla("resolución ciega: una reconstrucción necesita dos resoluciones independientes "
                        "(resolucion_ciega.json, lista «resoluciones»)")
            return
        nombres = [str(r.get("resolutor", "")).strip() for r in res]
        if not all(nombres) or len({n.lower() for n in nombres}) != len(nombres):
            self._falla(f"resolución ciega: cada resolución necesita un «resolutor» propio y distinto ({nombres})")
        if self._clave is None:
            return
        for k, r in enumerate(res, start=1):
            resp = r.get("respuestas", [])
            if not isinstance(resp, list):
                resp = [resp]

            def comparar(v, x):
                try:
                    return self._coincide(v, str(x))
                except Exception:
                    return False
            cond = self._casan(self._clave, resp, comparar)
            self.ok(cond, f"resolución ciega {k} ({nombres[k - 1] or '¿?'}): {resp} coincide con la clave")

    def _ciega(self):
        ruta = self.carpeta / "resolucion_ciega.json"
        datos = C.leer_json(ruta)
        if self.tipo == "reconstruccion":
            self._ciega_reconstruccion(datos)
            return
        if datos is None:
            obligatoria = self.fila.get("clave_fuente", "").startswith("verificación propia")
            msg = "resolución ciega: pendiente (resolucion_ciega.json no existe)"
            if obligatoria:
                self._falla(msg + "; en 2006 es obligatoria")
            else:
                print(f"[PENDIENTE] {msg}")
            return
        resp = datos.get("respuestas", [])
        if self._clave is None:
            return
        cond = len(resp) == len(self._clave) and all(self._coincide(v, str(r)) for v, r in zip(self._clave, resp))
        self.ok(cond, f"resolución ciega ({datos.get('resolutor', '¿?')}): {resp} coincide con la clave")

    # ------------------------------------------------------------------ cierre
    def fin(self):
        if self.tipo in ("oficial", "reconstruccion"):
            if not self._clave_llamada:
                self._falla("falta V.clave([...]): todo oficial se compara con su clave" if self.tipo == "oficial"
                            else "falta V.clave([...]): toda reconstrucción se compara con su clave consensuada")
            self._respuesta_impresa()
            self._enunciado()
            self._ciega()
        if self.tipo == "reconstruccion":
            self._nota_reconstruccion()
            self._clave_ajena_impresa()
        for d in self.declaraciones:
            if not d["dato"] and not d["confirmada"]:
                self._falla(f"{d['archivo']}.tex l.{d['linea']}: «{d['nombre']}» declarado como resultado y no confirmado "
                            f"(V.confirmar o «% verif dato:» si es un dato del enunciado)")
        cuenta = Counter()
        for archivo, unidades in self.unidades.items():
            for u in unidades:
                est = u.estado()
                cuenta[(u.tipo, est)] += 1
                if est == "falla":
                    for f_ in u.fallas():
                        self._falla(f"{archivo}.tex l.{u.linea}: igualdad falsa: {f_}")
                elif est == "pendiente":
                    det = "; ".join(u.pendientes()[:2]) or "cifras sin relación comprobable"
                    self._falla(f"{archivo}.tex l.{u.linea}: renglón sin verificar: {det}")
                elif est == "auto" and u.tipo == "renglon":
                    print(f"[OK] {archivo}.tex l.{u.linea}: automático ({len(u.resultados)} relaciones)")
        renglones = sum(1 for us in self.unidades.values() for u in us if u.tipo == "renglon")
        formulas = sum(1 for us in self.unidades.values() for u in us if u.tipo == "formula")
        r = lambda e: cuenta[("renglon", e)]  # noqa: E731
        print(f"\nResumen {self.id}: {self.n_ok} comprobaciones explícitas en verde · {renglones} renglones "
              f"(automáticos {r('auto')}, por comprobación explícita {r('explícita')}, exentos {r('exenta')}, "
              f"sin cifras ni relaciones {r('libre')}) · {formulas} fórmulas sueltas con relaciones "
              f"({cuenta[('formula', 'auto')]} verificadas solas)")
        if self.fallas:
            print(f"[FALLA] {self.id}: {len(self.fallas)} fallas")
            sys.exit(1)
        print(f"[OK] {self.id}: verificación completa")
        sys.exit(0)
