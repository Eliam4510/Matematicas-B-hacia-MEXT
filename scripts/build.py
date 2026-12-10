"""Construye los PDF del libro con la clase definitiva (clase/mextlibro.cls).

Genera el .tex de cada semana desde datos/plan.csv y datos/dias.csv: portadilla, páginas de día con el
Plan del día (actividades, página y minutos que suman la duración), cada Herramienta antes del primer
oficial de su sub-tema, Problema / Solución / Práctica de cada oficial en el orden del plan, «Para
profundizar» cuando exista, el día 7 si ya está escrito y, al final, Pistas y respuestas de la semana.
Compila con latexmk -lualatex y revisa el resultado.

Uso (Git Bash, PYTHONIOENCODING=utf-8):
  python scripts/build.py --semana 1                    salida/semana_01.pdf
  python scripts/build.py --semana 1 --dias 1.1,1.2     solo esos días: salida/semana_01_dias_1.1-1.2.pdf
  python scripts/build.py --libro                       el libro completo (semanas terminadas): salida/Matematicas_B_hacia_MEXT.pdf
  python scripts/build.py --item B2019-1-3              vista previa de un ítem (con su Herramienta si es
                                                        el primer oficial de su sub-tema) y PNG por página
                                                        en salida/previa/<id>/
  python scripts/build.py --item R2026-1-3              vista previa de una pieza de la parte final
                                                        (reconstrucción) con sus pistas y respuestas
  python scripts/build.py --reconstrucciones            vista previa de la parte final completa con los
                                                        folios del libro: salida/previa/reconstrucciones/
Opciones:
  --folio N          primer folio (por omisión: el que tiene en el libro, de salida/folios.json; con --item,
                     si ese archivo no existe o no trae el día, el folio impar FOLIO_PREVIA)
  --png [CARPETA]    renderiza cada página a 110 ppp (pagina_N.png); por omisión, solo con --item y
                     --reconstrucciones
  --sin-dia          con --item: sin la cabecera ni el plan del día
  --borradores       incluye los ítems que aún tienen «TODO» (por omisión se omiten con un aviso)
  --sin-reconstrucciones   con --libro: compone el libro sin la parte final aunque esté lista
  --sin-compilar     solo escribe el .tex

Parte final «Reconstrucciones» (contenido/reconstrucciones/, datos en reconstrucciones.csv): problemas de
los exámenes no publicados, después del solucionario de los simulacros. En --libro entra solo completa
(todas las piezas con meta.json «terminado» y la introducción escrita); con --borradores, las piezas que
tengan contenido. Las vistas previas (--item R…, --reconstrucciones) toman los folios del último libro
compuesto (salida/folios.json y salida/build/libro/libro.aux): las remisiones al cuerpo imprimen las
mismas páginas que en el libro.

Un ítem sin contenido todavía (carpeta que falta, archivo obligatorio que falta, plantilla con TODO o
figura que no existe) se omite con un aviso, sin romper la compilación.

Al terminar revisa el log y el PDF y sale con código ≠ 0 si hay:
  · errores de compilación, caracteres sin glifo o remisiones que no se estabilizaron;
  · cajas sobrellenas de más de 0.5 pt;
  · folios duplicados o saltados;
  · barrera rota (el problema ocupa más de un pliego, o la solución no está al dorso en otro pliego;
    pista y respuesta en el mismo pliego);
  · remisiones a un «Para profundizar» que no existe;
  · una casilla □ a menos de 0.4 mm de un filete de su tabla;
  · un pie «Pistas: p. N · Respuestas: p. M» o «Primera aplicación: …» que no coincide con las
    etiquetas, o un pie que empieza o acaba en «·»;
  · letra cursiva en el marco de la página (folio, cornisa, rótulo de continuación, pie, lateral);
  · el texto «al dorso de la última página de pistas» cuando las respuestas no están al dorso.
Avisa (sin fallar) de los ítems omitidos, las remisiones sin resolver, los renglones con huecos
(Underfull badness 10000), las hojas de trabajo (enteras o bajo la cola de una pieza) y las páginas
con más de la mitad de la caja vacía fuera de las excepciones (última de la semana, página de un
problema, última de pistas).

Folios entre PDF (salida/folios.json): cada semana guarda su primer y último folio y una huella de su
contenido (ítems que entraron, sus archivos, la clase y datos/). Si la huella de la semana anterior ya
no coincide, esa semana se recompila antes de dar el primer folio de la siguiente.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import comun as C
import reconstrucciones as R

C.consola_utf8()

PRIMER_FOLIO = 25          # folio de la portadilla de la semana 1 (recto): la Parte 0 ocupa las pp. 1-24
                           # (portada, Formulario, portada interior, índice, plan general, introducción,
                           # «Cómo está organizado este libro», símbolos y notación; Generador.preliminares)
FOLIO_PREVIA = PRIMER_FOLIO   # primer folio de una vista previa (--item) si salida/folios.json no trae el del día
                              # (clon limpio): impar, como una página de apertura, y de la Parte 1, para que el
                              # número de un problema no se tome por una remisión de la Parte 0 (pp. < PRIMER_FOLIO)
MIN_PROFUNDIZAR = 12       # minutos de «Para profundizar» en lo opcional
MIN_CIERRE = 5             # «escribir de memoria Lo que te llevas»
MIN_CALENTAMIENTO_TEXTO = 8
SEMANAS_LIBRO = range(1, 9)  # semanas de contenido; la 9 (simulacros) la arma Generador.bloque_simulacros
SEMANA_SIM = 9
SIMULACROS = range(1, 7)     # seis simulacros, uno por era (ESTANDAR §18); su contenido no se imprime en la terminal
ERAS = {1: "2006–2009", 2: "2010", 3: "2012–2016", 4: "2017–2020", 5: "2021–2023", 6: "2024–2027"}
ADVERTENCIA_SIM = ("Cada uno sirve una sola vez: hojearlo antes de su día lo convierte en un ejercicio más. "
                   "Se abren el día que indica el plan, con el reloj en marcha.")
MIN_ANALISIS_SIM, MIN_REINTENTOS_SIM, MIN_SIMULACRO, MIN_CORRECCION_SIM = 30, 15, 60, 15
MIN_PREPARACION_SIM, MIN_FORMULAS_CIERRE, MIN_PLAN_EXAMEN = 5, 20, 10
FOLIOS = C.SALIDA / "folios.json"
NOMBRE_PDF_LIBRO = "Matematicas_B_hacia_MEXT.pdf"   # el libro completo (--libro)
PORTADA_EXTERIOR = C.LIBRO.parent / "portada" / "final" / "portada_exterior.pdf"   # portada ilustrada, fuera del repositorio; si existe, va en la p. 1 (--libro)
CLASE = C.LIBRO / "clase"
REPO_URL = "https://github.com/Eliam4510/Matematicas-B-hacia-MEXT"   # remoto del libro
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre")


def version_del_libro():
    """Versionario de la portada interior: versión (archivo VERSION), fecha de compilación y commit.

    Se calcula al arrancar, antes de compilar nada, para que los archivos que el propio build regenera
    (clase/comousar/) no cuenten como cambios locales. Un «+» tras el commit indica cambios sin commit."""
    archivo = C.LIBRO / "VERSION"
    version = archivo.read_text(encoding="utf-8").strip() if archivo.exists() else ""
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=C.LIBRO, capture_output=True,
                                text=True, check=True).stdout.strip()
        sucio = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=C.LIBRO,
                               capture_output=True, text=True, check=True).stdout.strip()
        if sucio:
            commit += "+"
    except (OSError, subprocess.CalledProcessError):
        commit = "sin git"
    import datetime
    hoy = datetime.date.today()
    fecha = f"{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}"
    return version, fecha, commit


VERSION_LIBRO = version_del_libro()

TEMA_COLOR = {"Cálculo": "calculo", "Logaritmos": "logaritmos", "Exponentes": "logaritmos",
              "Exponenciales": "logaritmos", "Álgebra": "algebra", "Cuadráticas": "algebra",
              "Complejos": "algebra", "Trigonometría": "trigonometria", "Geometría": "geometria",
              "Vectores": "geometria", "Sucesiones": "sucesiones", "Combinatoria": "probabilidad",
              "Probabilidad": "probabilidad", "Estadística": "probabilidad"}
OBLIG_OFICIAL = ["enunciado.tex", "solucion.tex", "practica.tex", "respuestas.tex"]
OBLIG_RECONS = ["enunciado.tex", "solucion.tex", "practica.tex", "respuestas.tex"]   # pieza de la parte final
VERSION_CON_PARTE = (1, 1, 0)   # desde esta versión (archivo VERSION), --libro sin la parte final es [FALLA]
LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Prácticas nuevas, opcionales y tras a, b y c, en este orden (ESTANDAR.md §4.5): tipo, macro y clave de
# meta.json con su nivel. Su letra sigue a la c por orden de aparición (d, e, f solo para las que existan).
PRACTICAS_NUEVAS = [("combinada", r"\Combinada", "nivel_combinada"), ("inversa", r"\Inversa", "nivel_inversa"),
                    ("intencion", r"\Intencion", "nivel_intencion")]

AVISOS = []


def aviso(msg):
    AVISOS.append(msg)
    print(f"[AVISO] {msg}")


# ---------------------------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------------------------
class Datos:
    def __init__(self):
        self.probs = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
        self.herrs = {r["codigo"]: r for r in C.leer_csv(C.DATOS / "herramientas.csv")}
        self.plan = sorted(C.leer_csv(C.DATOS / "plan.csv"), key=lambda r: int(r["orden_global"]))
        self.dias = {(int(r["semana"]), int(r["dia"])): r for r in C.leer_csv(C.DATOS / "dias.csv")}
        self.plan_id = {r["id"]: r for r in self.plan}
        # parte final: un CSV mal formado no rompe el cuerpo (se compone sin la parte, con un aviso)
        try:
            self.recons, self.recons_error = {r["id"]: r for r in R.leer()}, None
        except ValueError as e:
            aviso(f"{e}: se compone sin la parte final")
            self.recons, self.recons_error = {}, str(e)

    def filas_dia(self, s, d):
        return [r for r in self.plan if int(r["semana"]) == s and int(r["dia"]) == d]

    def dias_semana(self, s):
        return sorted(d for (ss, d) in self.dias if ss == s)

    def semana_json(self, s):
        return C.leer_json(C.SEMANAS / f"semana_{s:02d}" / "semana.json", {}) or {}

    def titulo_semana(self, s):
        """semana.json → «titulo»; si aún no existe, los temas de la semana («Álgebra y cuadráticas»)."""
        t = (self.semana_json(s).get("titulo") or "").strip()
        if t:
            return t
        temas = []
        for r in self.plan:
            if int(r["semana"]) == s and r["tipo"] == "oficial":
                tm = self.probs[r["id"]]["tema"]
                if tm and tm not in temas:
                    temas.append(tm)
        return y_temas(temas[:3]) if temas else f"Semana {s}"


def tex(s):
    """Escapa texto plano de los CSV."""
    s = s or ""
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                 ("$", r"\$")):
        s = s.replace(a, b)
    return s


def num(x):
    x = (x or "").strip()
    if not x:
        return ""
    v = float(x)
    return str(int(v)) if v == int(v) else str(v)


def nb(t):
    """Sin cortes entre una cifra y su unidad ni antes de « · » / « › »: «10~puntos», «MEXT~2019~· …»."""
    t = re.sub(r"(?<![\w.])(\d+(?:[.,]\d+)?) (min|puntos|casillas?|de)\b", r"\1~\2", t)
    t = re.sub(r"\b(MEXT|Sección|Pregunta|Problema|intento|solución|gemela|día|días) (\d)", r"\1~\2", t)
    return t.replace(" · ", "~· ").replace(" › ", "~› ")


def cita(c):
    """«MEXT 2019 · Sección 1 · Pregunta 3»: el corte, solo tras « · »."""
    return nb(tex(c))


def breve(pid, D):
    return tex(D.probs[pid]["cita_breve"]).replace(" · ", r"\pmedio ")


def practicas_nuevas(pid):
    """[(tipo, letra, clave del nivel)] de las prácticas nuevas que trae practica.tex, en su orden."""
    ruta = C.OFICIALES / pid / "practica.tex"
    if not ruta.exists():
        return []
    fuente = re.sub(r"(?<!\\)%.*", "", ruta.read_text(encoding="utf-8"))
    presentes = [(tipo, clave) for tipo, macro, clave in PRACTICAS_NUEVAS if re.search(re.escape(macro) + r"(?![A-Za-z])", fuente)]
    return [(tipo, "def"[k], clave) for k, (tipo, clave) in enumerate(presentes)]


def y_lista(xs):
    xs = list(xs)
    if len(xs) <= 1:
        return "".join(xs)
    return ", ".join(xs[:-1]) + " y " + xs[-1]


def y_temas(temas):
    """«Álgebra y cuadráticas»: los temas de datos/ («Cuadráticas») en caja baja salvo la inicial del
    primero."""
    temas = list(temas)
    return y_lista(temas[:1] + [t[:1].lower() + t[1:] for t in temas[1:]])


def sin_comentarios(t):
    return re.sub(r"(?<!\\)%[^\n]*", "", t)


# ---------------------------------------------------------------------------------------------
# ¿Hay contenido?
# ---------------------------------------------------------------------------------------------
def figuras_que_faltan(carpeta, textos):
    falta = []
    for t in textos:
        for m in re.finditer(r"\\(?:FiguraLateral|Figura)\s*(?:\[[^\]]*(?:\[[^\]]*\][^\]]*)*\])?\s*\{([^}]+)\}", t):
            if not (carpeta / "figuras" / f"{m.group(1).strip()}.tex").exists():
                falta.append(m.group(1).strip())
    return falta


def motivo_sin_contenido(carpeta, obligatorios, opcionales, borradores):
    if not carpeta.is_dir():
        return "sin carpeta"
    falta = [f for f in obligatorios if not (carpeta / f).exists()]
    if falta:
        return "falta " + ", ".join(falta)
    textos = []
    for f in obligatorios + opcionales:
        if (carpeta / f).exists():
            t = sin_comentarios((carpeta / f).read_text(encoding="utf-8"))
            textos.append(t)
            if not borradores and re.search(r"\bTODO\b", t):
                return f"{f} es todavía una plantilla (TODO)"
    figs = figuras_que_faltan(carpeta, textos)
    if figs:
        return "figura que no existe: " + ", ".join(sorted(set(figs)))
    return None


def oficial_listo(pid, args):
    m = motivo_sin_contenido(C.OFICIALES / pid, OBLIG_OFICIAL, ["profundizar.tex"], args.borradores)
    return m


def herramienta_lista(cod, args):
    return motivo_sin_contenido(C.HERRAMIENTAS / cod, ["herramienta.tex"], [], args.borradores)


def dia7_listo(s, args):
    return motivo_sin_contenido(C.SEMANAS / f"semana_{s:02d}", ["dia7.tex", "respuestas_dia7.tex"], [],
                                args.borradores)


def simulacro_meta(n):
    return C.leer_json(C.SIMULACROS / f"S{n}" / "meta.json", {}) or {}


def simulacro_listo(n, args):
    """Un simulacro entra en el libro cuando su meta.json dice «terminado» (o «borrador», con --borradores)
    y están examen.tex y soluciones.tex."""
    car = C.SIMULACROS / f"S{n}"
    m = simulacro_meta(n)
    if not m or not (car / "examen.tex").exists() or not (car / "soluciones.tex").exists():
        return False
    estado = (m.get("estado") or "").strip()
    return estado == "terminado" or (bool(getattr(args, "borradores", False)) and estado == "borrador")


def dias_simulacro(D):
    """{n: (semana, día)}: los días «simulacro» de datos/dias.csv, en orden, son los de los simulacros 1…6."""
    return {n: k for n, k in enumerate(sorted(k for k, f in D.dias.items() if f["tipo"] == "simulacro"), start=1)}


def semana_tiene_contenido(D, s, borradores=False):
    """Una semana entra en --libro cuando está terminada (semana.json con estado 'terminado'), o con
    --borradores si tiene algún ítem listo. Evita arrastrar semanas solo con el ejemplo de oro (semana 3).
    La semana 9 entra cuando hay algún simulacro listo."""
    if s == SEMANA_SIM:
        ns = argparse.Namespace(borradores=borradores)
        return any(simulacro_listo(n, ns) for n in SIMULACROS)
    if borradores:
        ns = argparse.Namespace(borradores=True)
        for d in D.dias_semana(s):
            for r in D.filas_dia(s, d):
                fn = oficial_listo if r["tipo"] == "oficial" else herramienta_lista
                if (r["id"] in D.probs or r["id"] in D.herrs) and fn(r["id"], ns) is None:
                    return True
        return False
    return (D.semana_json(s).get("estado") or "").strip() == "terminado"


def reconstruccion_meta(rid):
    return C.leer_json(C.RECONSTRUCCIONES / rid / "meta.json", {}) or {}


def reconstruccion_con_contenido(rid, args):
    """None si la pieza de la parte final tiene contenido (sin «TODO», salvo con --borradores); si no, el motivo."""
    return motivo_sin_contenido(C.RECONSTRUCCIONES / rid, OBLIG_RECONS, [], args.borradores)


def reconstruccion_lista(rid, args):
    """None si la pieza entra en --libro (con contenido y, sin --borradores, meta.json «terminado»)."""
    m = reconstruccion_con_contenido(rid, args)
    if m or args.borradores:
        return m
    estado = (reconstruccion_meta(rid).get("estado") or "").strip()
    return None if estado == "terminado" else f"meta.json en «{estado or 'sin estado'}»"


def reconstrucciones_listas(D, args):
    """Ids de la parte final que entran en --libro, en el orden de reconstrucciones.csv. Sin --borradores la
    parte entra solo completa: todas las piezas listas y la introducción escrita. Con --borradores, las que
    tengan contenido (también las plantillas). Vacía con --sin-reconstrucciones o sin reconstrucciones.csv."""
    if getattr(args, "sin_reconstrucciones", False) or not D.recons:
        return []
    if motivo_sin_contenido(C.RECONSTRUCCIONES, ["introduccion.tex"], [], args.borradores):
        return []
    listas = [r for r in D.recons if reconstruccion_lista(r, args) is None]
    return listas if (args.borradores or len(listas) == len(D.recons)) else []


def version_tupla(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3])


def parte_final_omitida(D, args, rec_listas):
    """Si existe la fuente de la parte final y el libro se compone sin ella: aviso, o [FALLA] desde la versión
    VERSION_CON_PARTE (salvo con --sin-reconstrucciones, que la omite a propósito). Devuelve las fallas."""
    if rec_listas or getattr(args, "sin_reconstrucciones", False) or not (D.recons or D.recons_error):
        return []
    if D.recons_error:
        msg = f"la parte final no entra: {D.recons_error}"
    else:
        pendientes = [r for r in D.recons if reconstruccion_lista(r, args) is not None]
        partes = []
        if pendientes:
            partes.append(f"{len(pendientes)} de {len(D.recons)} piezas sin terminar: "
                          + " ".join(pendientes[:10]) + (" …" if len(pendientes) > 10 else ""))
        intro = motivo_sin_contenido(C.RECONSTRUCCIONES, ["introduccion.tex"], [], args.borradores)
        if intro:
            partes.append(f"introducción de la parte: {intro}")
        msg = "la parte final no entra: " + "; ".join(partes or ["ninguna pieza tiene contenido"])
    if version_tupla(VERSION_LIBRO[0]) >= VERSION_CON_PARTE:
        msg += (f" (desde la versión {'.'.join(map(str, VERSION_CON_PARTE))} el libro lleva la parte final; "
                f"--sin-reconstrucciones la omite a propósito)")
        print(f"[FALLA] {msg}")
        return [msg]
    aviso(msg)
    return []


def primer_folio_parte(folios):
    """Primer folio de la parte final en el último libro compuesto: el de salida/folios.json o, si ese libro
    no la llevaba, el recto que sigue a su última página (salida/build/libro/libro.aux). None sin libro."""
    f = (folios.get("reconstrucciones") or {}).get("primera")
    if f:
        return f
    aux = C.SALIDA / "build" / "libro" / "libro.aux"
    etq = leer_etiquetas(aux)
    if "reconstrucciones" in etq:
        return etq["reconstrucciones"]
    m = re.search(r"\\gdef\s*\\@abspage@last\{(\d+)\}", aux.read_text(encoding="utf-8", errors="replace")) \
        if aux.exists() else None
    if not m:
        return None
    siguiente = int(m.group(1)) + 1
    return siguiente if siguiente % 2 else siguiente + 1


def folio_reconstruccion(rid, folios):
    """Folio del Problema de una pieza de la parte final en el último libro compuesto; si no lo tuvo, el recto
    que sigue a la portadilla y a la introducción de la parte (impar, como una página de apertura)."""
    f = ((folios.get("reconstrucciones") or {}).get("items") or {}).get(rid) \
        or leer_etiquetas(C.SALIDA / "build" / "libro" / "libro.aux").get(f"prob:{rid}")
    if f:
        return f
    p = primer_folio_parte(folios)
    return p + 2 if p else None


def es_etiqueta_parte(lbl):
    """Etiquetas que pone la parte final (portadilla, introducción, piezas R… y sus pistas y respuestas)."""
    return lbl in ("reconstrucciones", "intro-reconstrucciones") or re.search(r":R(?:\d{4}-|$)", lbl) is not None


# ---------------------------------------------------------------------------------------------
# Generación del .tex
# ---------------------------------------------------------------------------------------------
class Generador:
    def __init__(self, D, args, dirb):
        self.D, self.args, self.dirb = D, args, dirb
        self.rel = os.path.relpath(C.LIBRO, dirb).replace("\\", "/")
        self.omitidos = []
        self._listo = {}

    # -- disponibilidad (con caché y aviso una sola vez)
    def listo(self, item):
        if item not in self._listo:
            if item in self.D.probs:
                m = oficial_listo(item, self.args)
            elif item in self.D.herrs:
                m = herramienta_lista(item, self.args)
            else:
                m = "id desconocido"
            self._listo[item] = m
            if m:
                self.omitidos.append(item)
                aviso(f"se omite {item}: {m}")
        return self._listo[item] is None

    def carpeta(self, tipo, item):
        return f"{self.rel}/contenido/{tipo}/{item}"

    def carpeta_recons(self, rid=""):
        """Carpeta de la parte final (o de una de sus piezas), relativa a la de compilación."""
        return os.path.relpath(C.RECONSTRUCCIONES / rid, self.dirb).replace("\\", "/")

    # -- refs.tex: citas, días y nombres de todo el libro
    def refs(self, recons=False):
        L = ["% Generado por scripts/build.py: datos de remisión de todo el libro"]
        for r in self.D.probs.values():
            L.append(rf"\RefProb{{{r['id']}}}{{{cita(r['cita'])}}}{{{r['semana']}}}{{{r['dia']}}}"
                     rf"{{{r['numero']}}}{{{r['dificultad']}}}{{{tex(r['cita_breve'])}}}")
            if (C.OFICIALES / r["id"] / "profundizar.tex").exists():
                L.append(rf"\RefProf{{{r['id']}}}")       # \VerProfundizar a uno que no existe: [FALLA]
        for r in self.D.herrs.values():
            L.append(rf"\RefHerr{{{r['codigo']}}}{{{tex(r['nombre'])}}}{{{r['semana']}}}{{{r['dia']}}}")
        if recons:          # solo si el documento carga mextreconstruccion (define \RefRecons)
            for r in self.D.recons.values():
                L.append(rf"\RefRecons{{{r['id']}}}{{{cita(r['cita'])}}}{{{r['numero']}}}{{{r['dificultad']}}}"
                         rf"{{{tex(r['cita_breve'])}}}")
        return "\n".join(L) + "\n"

    def refs_libro(self):
        """Folios del cuerpo en el último libro compuesto (\\mx@ext@<etiqueta>): con ellos, la vista previa de la
        parte final imprime las mismas remisiones al cuerpo («p. 205») que el libro."""
        etq = leer_etiquetas(C.SALIDA / "build" / "libro" / "libro.aux")
        if not etq:
            aviso("no hay salida/build/libro/libro.aux: las remisiones al cuerpo salen como «día s.d» y los "
                  "folios de la vista previa pueden no ser los del libro")
        return "\n".join(["% Generado por scripts/build.py: folios del cuerpo en el libro"] +
                         [rf"\csgdef{{mx@ext@{lbl}}}{{{p}}}" for lbl, p in sorted(etq.items())
                          if re.match(r"(?:(?:prob|sol|prof|prac):B|herr:|dia:)", lbl)]) + "\n"

    # -- títulos de día
    def titulo_dia(self, s, d):
        sj = self.D.semana_json(s)
        propio = (sj.get("dias") or {}).get(str(d))
        if propio:
            return propio
        if d == 7 and self.D.dias[(s, d)]["tipo"] == "repaso":
            return "Repaso de la semana"
        return self.D.dias[(s, d)]["titulo"]

    @staticmethod
    def cornisa(titulo, maximo=52):
        if len(titulo) <= maximo:
            return titulo
        partes, out = titulo.split(" · "), []
        for p in partes:
            if len(" · ".join(out + [p])) > maximo:
                break
            out.append(p)
        return " · ".join(out) if out else titulo[:maximo].rsplit(" ", 1)[0]

    def tema_dia(self, s, d):
        temas = []
        for r in self.D.filas_dia(s, d):
            t = (self.D.probs[r["id"]]["tema"] if r["tipo"] == "oficial" else self.D.herrs[r["id"]]["tema"])
            if t and t not in temas:
                temas.append(t)
        if not temas:
            return "Repaso", "repaso"
        return y_temas(temas), TEMA_COLOR.get(temas[0], "repaso")

    # -- portadilla
    def portadilla(self, s):
        D = self.D
        sj = D.semana_json(s)
        titulo = D.titulo_semana(s)
        lema = sj.get("lema") or ""
        pres = sj.get("presentacion") or ""
        # título en dos líneas equilibradas si es largo
        tit_port = tex(titulo)
        if len(titulo) > 20:
            palabras = titulo.split()
            mejor = min(range(1, len(palabras)), key=lambda k: abs(len(" ".join(palabras[:k])) - len(" ".join(palabras[k:]))))
            tit_port = tex(" ".join(palabras[:mejor])) + r"\\" + tex(" ".join(palabras[mejor:]))
        # tira de temas, proporcional a los días
        grupos = []
        for d in D.dias_semana(s):
            if D.dias[(s, d)]["tipo"] != "contenido":
                nombre = "Simulacros" if D.dias[(s, d)]["tipo"] in ("simulacro", "cierre", "descanso") else "Repaso"
                color = "repaso"
            else:
                nombre, color = self.tema_dia(s, d)
                nombre = nombre.split(" y ")[0]
            if grupos and grupos[-1][1] == color:         # mismo color: un solo tramo con los dos nombres
                if nombre not in grupos[-1][0]:
                    grupos[-1][0].append(nombre)
                grupos[-1][2] += 1
            else:
                grupos.append([[nombre], color, 1])
        tira = ", ".join(f"{c}/{n}/{tex(y_temas(nom))}" for nom, c, n in grupos)
        L = [rf"\IniciarSemana{{{s}}}{{{tex(titulo)}}}",
             rf"\PortadillaSemana{{{s}}}{{{tit_port}}}{{{tex(lema)}}}{{{tira}}}"]
        if pres:
            L.append(tex(pres) + r"\par")
        L += [r"\Subtitulo{Plan de la semana}", r"\begin{PlanSemana}"]
        total = 0
        for d in D.dias_semana(s):
            fila = D.dias[(s, d)]
            if fila["tipo"] == "contenido":
                probs = "".join(rf"\Prob{{{D.probs[r['id']]['numero']}}}{{{breve(r['id'], D)}"
                                + (" (largo)" if D.probs[r["id"]]["seccion"] == "Larga" else "") + "}"
                                for r in D.filas_dia(s, d) if r["tipo"] == "oficial")
                tit = tex(self.titulo_dia(s, d))
            elif fila["tipo"] == "repaso":
                probs = r"Resolver de nuevo:\hspace{1.6mm}" + "".join(
                    rf"\Prob{{{D.probs[i]['numero']}}}{{{breve(i, D)}}}" for i in fila["en_frio"].split())
                tit = "Repaso de la semana"
            else:
                tit, probs = self.fila_portadilla_sim(s, d)
            minutos = int(fila["min_esencial"])
            total += minutos
            L.append(rf"\DiaSemana{{{d}}}{{{tit}}}{{{probs}}}{{{minutos}}}{{\PaginasDe{{dia:{s}.{d}}}}}")
        L.append(r"\end{PlanSemana}")
        L.append(rf"\par\vspace{{2.4mm}}\noindent\hfill{{\fDatos Total: \textbf{{{total} min}} "
                 rf"({total // 60} h {total % 60} min)"
                 + (", sin las prácticas opcionales." if s != SEMANA_SIM else ".") + r"}\par")
        if s == SEMANA_SIM:          # la tabla de la semana 9 no lista problemas oficiales
            L = [x.replace(r"{PlanSemana}", r"{PlanSemanaSim}") for x in L]
        return L

    # -- plan del día
    def plan_dia(self, s, d):
        D, filas, fila_dia = self.D, self.D.filas_dia(s, d), self.D.dias[(s, d)]
        T = []          # (texto, páginas, minutos)
        # calentamiento
        cal = fila_dia["calentamiento"].split()
        if cal:
            dias_origen = sorted({f"{D.probs[i]['semana']}.{D.probs[i]['dia']}" for i in cal},
                                 key=lambda x: tuple(map(int, x.split("."))))
            numeros = y_lista([rf"{D.probs[i]['numero']}~c" for i in cal])
            minutos = sum(int(num(D.plan_id[i]["s3_min"]) or 0) for i in cal)
            T.append((rf"Calentamiento: prácticas de transferencia {numeros} "
                      rf"({'día' if len(dias_origen) == 1 else 'días'} {y_lista(dias_origen)})",
                      r"\PaginasDe{" + ",".join(f"prac:{i}" for i in cal) + "}", minutos))
        elif fila_dia["calentamiento_texto"]:
            T.append((f"Calentamiento: {tex(fila_dia['calentamiento_texto'])}", "—", MIN_CALENTAMIENTO_TEXTO))
        oficiales = []
        for r in filas:
            m = int(float(r["min_esencial"]))
            if r["tipo"] == "herramienta":
                T.append((rf"Herramienta · {tex(D.herrs[r['id']]['nombre'])}", rf"\PaginasDe{{herr:{r['id']}}}", m))
            else:
                p = D.probs[r["id"]]
                oficiales.append(r["id"])
                intento, gemela = float(p["t_techo"]), float(p["t_obj"])
                estudio = m - intento - gemela
                largo = " (largo)" if p["seccion"] == "Larga" else ""
                if estudio > 0:
                    det = (f"intento {num(str(intento))} + estudio de la solución {num(str(estudio))} + "
                           f"práctica gemela {num(str(gemela))}")
                else:
                    det = "intento, estudio de la solución y práctica gemela"
                T.append((rf"\textbf{{{p['numero']}}}\pmedio {breve(r['id'], D)}{largo}: {det}",
                          rf"\PaginasDe{{prob:{r['id']}}}", m))
        if oficiales:
            T.append(("Cierre: escribir de memoria «Lo que te llevas» "
                      + ("del problema" if len(oficiales) == 1 else f"de los {len(oficiales)} problemas"),
                      "—", MIN_CIERRE))
        total = sum(t[2] for t in T)
        if oficiales and total != int(fila_dia["min_esencial"]):
            aviso(f"día {s}.{d}: las filas del plan suman {total} min y datos/dias.csv dice {fila_dia['min_esencial']}")
        # opcional: variaciones y Para profundizar
        var = [(i, int(float(D.plan_id[i]["min_completo"]) - float(D.plan_id[i]["min_esencial"]))) for i in oficiales]
        var = [(i, v) for i, v in var if v > 0]
        prof = [i for i in oficiales if (C.OFICIALES / i / "profundizar.tex").exists()]
        nuevas = [(i, [letra for _, letra, _ in practicas_nuevas(i)]) for i in oficiales]
        nuevas = [(i, ls) for i, ls in nuevas if ls]
        opc_txt, opc_min = [], 0
        if var:
            etq_var = ("variación " if len(var) == 1 else "variaciones ") if prof else \
                ("práctica con variación " if len(var) == 1 else "prácticas con variación ")
            opc_txt.append(etq_var
                           + y_lista([rf"{D.probs[i]['numero']}~b" for i, _ in var])
                           + f" ({sum(v for _, v in var)} min)")
            opc_min += sum(v for _, v in var)
        if nuevas:
            # sin minutos: los de la ruta completa (datos/) solo cuentan la variación
            n_nuevas = sum(len(ls) for _, ls in nuevas)
            opc_txt.append(("práctica adicional " if n_nuevas == 1 else "prácticas adicionales ")
                           + y_lista([rf"{D.probs[i]['numero']}~{ls[0]}" + (f"--{ls[-1]}" if len(ls) > 1 else "")
                                      for i, ls in nuevas]))
        if prof:
            opc_txt.append("Para profundizar" + f" ({MIN_PROFUNDIZAR * len(prof)} min)")
            opc_min += MIN_PROFUNDIZAR * len(prof)
        opc_pag = (r"\PaginasDe{" + ",".join(f"prof:{i}" for i in prof) + "}") if prof else \
            (r"\PaginasDe{" + ",".join(f"prac:{i}" for i in oficiales if i in {j for j, _ in var + nuevas}) + "}")
        if len(opc_txt) > 2:   # variación, prácticas adicionales y Para profundizar
            opc_txt = [", ".join(opc_txt[:-1]), opc_txt[-1]]
        return T, total, (("Opcional: " + " y ".join(opc_txt)) if opc_txt else ""), opc_pag, opc_min

    def cabecera_dia(self, s, d):
        T, total, opc, opc_pag, opc_min = self.plan_dia(s, d)
        tema, color = self.tema_dia(s, d)
        titulo = self.titulo_dia(s, d)
        linea = (rf"{tex(tema)}\hspace{{2.2mm}}·\hspace{{2.2mm}}\textbf{{Duración prevista:}} {total} min"
                 + (f"; {total + opc_min} con lo opcional" if opc_min else ""))
        # «Extremos/optimización» puede partirse tras la barra; «Cambio de base / telescópico» conserva sus
        # espacios (un «\allowbreak » tras ellos se comería el siguiente) y no empieza renglón con la barra
        tit = re.sub(r"/(?=\S)", r"/\\allowbreak{}", tex(titulo).replace(" / ", "~/ ").replace(" · ", "~· "))
        L = [rf"\AbrirDia{{{s}}}{{{d}}}{{{tit}}}{{{tex(self.cornisa(titulo))}}}{{{color}}}{{{linea}}}",
             r"\begin{PlanDia}"]
        L += [rf"\Tarea{{{nb(t)}}}{{{p}}}{{{m}}}" for t, p, m in T]
        L.append(rf"\TareaTotal{{Duración prevista}}{{{total}}}")
        if opc:
            L.append(rf"\TareaOpcional{{{nb(opc)}}}{{{opc_pag}}}{{+ {opc_min}}}")
        L.append(r"\end{PlanDia}")
        largo = (r"\textbf{Día largo.} Si no alcanza el tiempo, la práctica gemela del último problema pasa al "
                 r"día siguiente.") if total > 125 else ""
        L.append(rf"\CerrarDia{{{largo}}}")
        return L

    # -- piezas
    def herramienta(self, cod):
        h = self.D.herrs[cod]
        car = self.carpeta("herramientas", cod)
        return [rf"\IniciarHerramienta{{{cod}}}{{{tex(h['nombre'])}}}{{{h['primer_oficial']}}}{{{car}}}",
                rf"\input{{{car}/herramienta}}"]

    def datos_oficial(self, pid):
        D = self.D
        p, pl = D.probs[pid], D.plan_id[pid]
        corto = "Problema corto" if p["seccion"] == "Corta" else "Problema largo"
        cas = int(p["casillas"] or 1)
        puntos = f"{num(p['puntos'])} puntos" if p["puntos"] else "sin puntaje oficial"
        ficha = nb(rf"{corto} · {tex(p['tema'])} › {tex(p['subtema'])} · Tiempo objetivo \textbf{{{num(p['t_obj'])} min}} · "
                   rf"Tiempo límite \textbf{{{num(p['t_techo'])} min}} · {puntos} · {cas} {'casilla' if cas == 1 else 'casillas'}")
        h = D.herrs.get(p["herramienta"])
        partes = []
        if h:
            partes.append(rf"Herramienta: {tex(h['nombre'])}, \PagODia{{herr:{h['codigo']}}}{{{h['semana']}.{h['dia']}}}")
        afines = [a for a in p["similares"].split() if a in D.probs]
        if afines:
            partes.append("Problemas afines: " + y_lista(
                [rf"{D.probs[a]['numero']}\pmedio {cita(D.probs[a]['cita'])} (\PagODia{{prob:{a}}}{{{D.probs[a]['semana']}.{D.probs[a]['dia']}}})"
                 for a in afines]))
        anios = p["anios_subtema"].split()
        if len(anios) > 1:
            partes.append(f"El tema aparece en {len(anios)} de los 17 exámenes: {y_lista(anios)}")
        elif anios:
            partes.append("Única aparición del tema en los 17 exámenes")
        etiquetas = ",".join(LETRAS[k] if p["anio"] == "2010" else str(k + 1) for k in range(cas))
        meta = C.leer_json(C.OFICIALES / pid / "meta.json", {}) or {}
        sin_nivel = [k for k in ("nivel_variacion", "nivel_transferencia") if not meta.get(k)]
        if sin_nivel:
            aviso(f"{pid}: meta.json sin {' ni '.join(sin_nivel)}: {p['numero']} b/c salen sin «Nivel n de 5»")
        nuevas = practicas_nuevas(pid)
        sin_nivel_n = [clave for _, _, clave in nuevas if not meta.get(clave)]
        if sin_nivel_n:
            aviso(f"{pid}: meta.json sin {' ni '.join(sin_nivel_n)}: sus prácticas nuevas salen sin «Nivel n de 5»")
        tvar = int(float(pl["min_completo"]) - float(pl["min_esencial"]))
        datos = {"id": pid, "num": p["numero"], "cita": cita(p["cita"]), "nivel": p["dificultad"],
                 "dia": f"{p['semana']}.{p['dia']}", "ficha": ficha, "ficharef": nb(" · ".join(partes)),
                 "techo": num(p["t_techo"]), "tobj": num(p["t_obj"]), "casillas": str(cas), "etiquetas": etiquetas,
                 "diac": p["transferencia_dia"], "tvar": str(tvar) if tvar > 0 else "", "tc": num(pl["s3_min"]),
                 "nivelb": str(meta.get("nivel_variacion") or ""), "nivelc": str(meta.get("nivel_transferencia") or ""),
                 "primero": "sí" if p["primero_de_subtema"] == "sí" else "no", "herr": p["herramienta"]}
        datos.update({f"nivel{tipo}": str(meta.get(clave) or "") for tipo, _, clave in nuevas})
        return [rf"\Dato{{{k}}}{{{v}}}" for k, v in datos.items()]

    def oficial(self, pid):
        car = self.carpeta("oficiales", pid)
        L = self.datos_oficial(pid)
        L += [rf"\IniciarProblema{{{pid}}}{{{car}}}", rf"\input{{{car}/enunciado}}", r"\FinCaraA",
              r"\IniciarSolucion", rf"\input{{{car}/solucion}}", rf"\input{{{car}/practica}}"]
        if (C.OFICIALES / pid / "profundizar.tex").exists():
            L.append(rf"\input{{{car}/profundizar}}")
        L += [rf"\input{{{car}/respuestas}}", r"\FinOficial"]
        return L

    # -- parte final: reconstrucciones (clase/mextreconstruccion.sty)
    def datos_reconstruccion(self, rid, primero_del_examen):
        """\\Dato de una pieza R…, como los de un oficial: ficha técnica sin puntaje oficial ni apariciones del
        tema; todas las claves, también las vacías (\\Dato conserva el valor del último oficial)."""
        D, r = self.D, self.D.recons[rid]
        corto = "Problema corto" if r["seccion"] == "Corta" else "Problema largo"
        cas = int(r["casillas"] or 1)
        puntos = f"{num(r['puntos'])} puntos" if r["puntos"] else "sin puntaje conocido"
        ficha = nb(rf"{corto} · {tex(r['tema'])} › {tex(r['subtema'])} · Tiempo objetivo \textbf{{{num(r['t_obj'])} min}} · "
                   rf"Tiempo límite \textbf{{{num(r['t_techo'])} min}} · {puntos} · {cas} {'casilla' if cas == 1 else 'casillas'}")
        partes = []
        h = D.herrs.get(r["herramienta"])
        if h:
            partes.append(rf"Herramienta: {tex(h['nombre'])}, \PagODia{{herr:{h['codigo']}}}{{{h['semana']}.{h['dia']}}}")
        afines = [a for a in r["similares"].split() if a in D.probs]
        if afines:
            partes.append("Problemas afines: " + y_lista(
                [rf"{D.probs[a]['numero']}\pmedio {cita(D.probs[a]['cita'])} (\PagODia{{prob:{a}}}{{{D.probs[a]['semana']}.{D.probs[a]['dia']}}})"
                 for a in afines]))
        datos = {"id": rid, "num": r["numero"], "cita": cita(r["cita"]), "nivel": r["dificultad"], "dia": "",
                 "ficha": ficha, "ficharef": nb(" · ".join(partes)), "techo": num(r["t_techo"]), "tobj": num(r["t_obj"]),
                 "casillas": str(cas), "etiquetas": ",".join(str(k + 1) for k in range(cas)), "diac": "", "tvar": "",
                 "tc": "", "nivelb": "", "nivelc": "", "nivelcombinada": "", "nivelinversa": "", "nivelintencion": "",
                 "primero": "no", "herr": r["herramienta"], "marcaexamen": r["anio"] if primero_del_examen else ""}
        return [rf"\Dato{{{k}}}{{{v}}}" for k, v in datos.items()]

    def reconstruccion(self, rid, primero_del_examen=False):
        """Pieza R…: Problema (recto), Solución al dorso y práctica gemela, como un oficial."""
        r, car = self.D.recons[rid], self.carpeta_recons(rid)
        L = [f"% ---------------- {r['numero']} · {rid}",
             rf"\IniciarReconstruccion{{{rid}}}{{{r['anio']}}}{{{r['numero']}}}{{{cita(r['cita'])}}}"]
        L += self.datos_reconstruccion(rid, primero_del_examen)
        L += [rf"\IniciarProblema{{{rid}}}{{{car}}}", rf"\input{{{car}/enunciado}}", r"\FinCaraA",
              r"\IniciarSolucion", rf"\input{{{car}/solucion}}", rf"\input{{{car}/practica}}",
              rf"\input{{{car}/respuestas}}", r"\FinOficial"]
        return L

    def examenes_recons(self, ids):
        """[(año, [ids])] en orden de año; los ids, en el de reconstrucciones.csv."""
        grupos = {}
        for rid in ids:
            grupos.setdefault(int(self.D.recons[rid]["anio"]), []).append(rid)
        return sorted(grupos.items())

    def rango_recons(self, ids, rotulo=True):
        """«Problemas R1 a R6» (o «R1 a R6» sin rótulo); «Problema R5» si es uno solo."""
        a, b = self.D.recons[ids[0]]["numero"], self.D.recons[ids[-1]]["numero"]
        if a == b:
            return f"Problema {a}" if rotulo else a
        return f"Problemas {a} a {b}" if rotulo else f"{a} a {b}"

    def bloque_reconstrucciones(self, ids):
        """Parte final, tras el solucionario de los simulacros: portadilla (recto) con índice por examen, «Qué es
        una reconstrucción» al dorso, los problemas por examen (Problema en recto, Solución al dorso, práctica
        gemela) y sus pistas y respuestas. Acaba en verso."""
        filas = [r"\FilaIndiceRecons{Introducción}{Qué es una reconstrucción}{\PaginasDe{intro-reconstrucciones}}"]
        for anio, grupo in self.examenes_recons(ids):
            filas.append(rf"\FilaIndiceRecons{{MEXT {anio}}}{{{self.rango_recons(grupo)}}}"
                         rf"{{\PaginasDe{{prob:{grupo[0]},finprac:{grupo[-1]}}}}}")
        filas += [r"\FilaIndiceRecons{Pistas}{Papel crema}{\PaginasDe{pistas:R,finpistas:R}}",
                  r"\FilaIndiceRecons{Respuestas}{Papel blanco}{\PaginasDe{respuestas:R,finresp:R}}"]
        L = ["% ================ Parte final · Reconstrucciones", r"\IniciarReconstrucciones",
             rf"\PortadillaReconstrucciones{{{''.join(filas)}}}",
             r"\IntroduccionReconstrucciones{Qué es una reconstrucción}"]
        if (C.RECONSTRUCCIONES / "introduccion.tex").exists():
            L.append(rf"{{\ParrafosIntroReconstrucciones\input{{{self.carpeta_recons()}/introduccion}}\par}}")
        else:
            aviso("falta contenido/reconstrucciones/introduccion.tex: la introducción de la parte sale vacía")
        for anio, grupo in self.examenes_recons(ids):
            for k, rid in enumerate(grupo):
                L += self.reconstruccion(rid, primero_del_examen=(k == 0))
        return L + [r"\PistasYRespuestasReconstrucciones", r"\FinReconstrucciones"]

    def dia7(self, s):
        D = self.D
        fila = D.dias[(s, 7)]
        m = dia7_listo(s, self.args)
        if m:
            aviso(f"se omite el día {s}.7: {m}")
            return []
        car = f"{self.rel}/contenido/semanas/semana_{s:02d}"
        frio = fila["en_frio"].split()
        frio_txt = y_lista([rf"\textbf{{{D.probs[i]['numero']}}}\pmedio {breve(i, D)}" for i in frio])
        precargas = []
        for i in frio:
            if i in D.probs and (C.OFICIALES / i / "enunciado.tex").exists():
                p_f = D.probs[i]
                cas_f = int(p_f["casillas"] or 1)
                etq_f = ",".join(LETRAS[k] if p_f["anio"] == "2010" else str(k + 1) for k in range(cas_f))
                precargas.append(rf"\PrecargarEnFrio{{{i}}}{{{etq_f}}}{{{self.carpeta('oficiales', i)}/enunciado}}")
        L = [rf"\AbrirDia{{{s}}}{{7}}{{Repaso de la semana}}{{Repaso de la semana}}{{repaso}}"
             rf"{{Repaso\hspace{{2.2mm}}·\hspace{{2.2mm}}\textbf{{Duración prevista:}} {fila['min_esencial']} min}}",
             r"\begin{PlanDia}",
             rf"\Tarea{{Lo esencial de la semana: cada regla, «la sé» o «la repaso»}}{{\PaginasDe{{dia:{s}.7}}}}{{10}}",
             rf"\Tarea{{Mixto cronometrado: 4 problemas intercalados y, en frío, {frio_txt}}}{{\PaginasDe{{mixto:{s}}}}}{{35}}",
             rf"\Tarea{{Corrección con pistas}}{{\PaginasDe{{repaso:{s}}}}}{{15}}",
             rf"\Tarea{{Reintentos de lo que quedó incorrecto}}{{\PaginasDe{{repaso:{s}}}}}{{10}}",
             rf"\Tarea{{Hoja de fórmulas de memoria y registro de trampas}}{{\PaginasDe{{repaso:{s}}}}}{{10}}",
             rf"\TareaTotal{{Duración prevista}}{{{fila['min_esencial']}}}",
             r"\end{PlanDia}", r"\CerrarDia{}",
             rf"\IniciarDiaSiete{{S{s:02d}D7}}{{{car}}}",
             *precargas,
             r"\DefinirEnFrio{" + "".join(rf"\EnFrio{{{k}}}{{{i}}}" for k, i in enumerate(frio, start=5)) + "}",
             rf"\input{{{car}/dia7}}",
             rf"\PaginasRepaso{{ (\PagODia{{pistas:{s}}}{{{s}.7}})}}",
             rf"\input{{{car}/respuestas_dia7}}"]
        return L

    def dia(self, s, d, solo_items=None, con_cabecera=True):
        D = self.D
        fila = D.dias[(s, d)]
        if fila["tipo"] == "repaso":
            return self.dia7(s) if s <= 7 else []
        if fila["tipo"] in ("simulacro", "cierre", "descanso"):
            return self.dia_simulacro(s, d)
        if fila["tipo"] != "contenido":
            return []
        L = [f"% ---------------- Día {s}.{d}"]
        if con_cabecera:
            L += self.cabecera_dia(s, d)
            filas_dia = D.filas_dia(s, d)
            if solo_items is None and filas_dia and all(r["tipo"] == "oficial" for r in filas_dia) \
                    and len(filas_dia) == 1 and D.probs[filas_dia[0]["id"]]["seccion"] == "Larga":
                p0 = D.probs[filas_dia[0]["id"]]
                cal = fila["calentamiento"].split()
                if cal:
                    cal_txt = ("las prácticas de transferencia " if len(cal) > 1 else "la práctica de transferencia ") + \
                        y_lista([rf"{D.probs[i]['numero']}~c" for i in cal])
                else:
                    cal_txt = "el calentamiento del plan"
                L.append(rf"\NotaDiaLargo{{{num(p0['t_techo'])}}}{{{cal_txt}}}")
        for r in D.filas_dia(s, d):
            if solo_items is not None and r["id"] not in solo_items:
                continue
            if not self.listo(r["id"]):
                continue
            L += self.herramienta(r["id"]) if r["tipo"] == "herramienta" else self.oficial(r["id"])
        return L

    # -- semana 9: simulacros de examen (ESTANDAR §18)
    def era_sim(self, n):
        return simulacro_meta(n).get("era") or ERAS[n]

    def fila_portadilla_sim(self, s, d):
        """Título y detalle de un día sin contenido en el plan de la portadilla (semanas 8 y 9)."""
        D, fila = self.D, self.D.dias[(s, d)]
        num_sim = {k: n for n, k in dias_simulacro(D).items()}
        cal = [rf"práctica {D.probs[i]['numero']}~c" for i in fila["calentamiento"].split()]
        if fila["tipo"] == "simulacro":
            n = num_sim[(s, d)]
            if cal and n > 1:
                det = f"Análisis del simulacro {n - 1} y calentamiento con la {y_lista(cal)}"
            elif n > 1:
                det = f"Análisis del simulacro {n - 1}"
            else:
                det = "Primer simulacro: el cuadernillo está al final de la semana 8"
            return tex(f"Simulacro {n} · Era {self.era_sim(n)}"), det
        if fila["tipo"] == "cierre":
            return tex(self.titulo_dia(s, d)), "Hoja de fórmulas de memoria, registro de trampas y plan del día del examen"
        if fila["tipo"] == "descanso":
            return "Descanso", "Solo la hoja de fórmulas"
        return tex(fila["titulo"].split(" (")[0]), r"{\color{gris60}—}"

    def dia_simulacro(self, s, d):
        """Página del día de un simulacro (8.7 y 9.1–9.5), del cierre (9.6) o del descanso (9.7): plan del día
        con remisiones al cuadernillo, a la clave y a las soluciones del simulacro anterior."""
        D, fila = self.D, self.D.dias[(s, d)]
        num_sim = {k: n for n, k in dias_simulacro(D).items()}
        n = num_sim.get((s, d))
        T = []
        cal = fila["calentamiento"].split()
        if cal:
            dias_origen = sorted({f"{D.probs[i]['semana']}.{D.probs[i]['dia']}" for i in cal},
                                 key=lambda x: tuple(map(int, x.split("."))))
            numeros = y_lista([rf"{D.probs[i]['numero']}~c" for i in cal])
            T.append((rf"Calentamiento: {'práctica' if len(cal) == 1 else 'prácticas'} de transferencia {numeros} "
                      rf"({'día' if len(dias_origen) == 1 else 'días'} {y_lista(dias_origen)})",
                      r"\PaginasDe{" + ",".join(f"prac:{i}" for i in cal) + "}",
                      sum(int(num(D.plan_id[i]["s3_min"]) or 0) for i in cal)))
        anterior = (n - 1) if n else (len(num_sim) if fila["tipo"] == "cierre" else 0)
        if anterior:
            T.append((f"Análisis del simulacro {anterior}: soluciones completas y «Qué repasar» de cada pregunta "
                      f"con error", rf"\PaginasDe{{solsim:{anterior}}}", MIN_ANALISIS_SIM))
            T.append(("Reintentos de las preguntas con error, sin mirar la solución", "—", MIN_REINTENTOS_SIM))
        if n == 1:
            T.append(("Preparación: mesa despejada, hojas en blanco y reloj de 60 minutos; sin calculadora, "
                      "formulario ni libro", r"\PaginasDe{como-presentar}", MIN_PREPARACION_SIM))
        if n:
            T.append((f"Simulacro {n} · Era {self.era_sim(n)}: cuadernillo completo con el reloj en marcha",
                      rf"\PaginasDe{{sim:{n}}}", MIN_SIMULACRO))
            T.append(("Corrección con la clave al dorso del sello y registro de resultados", rf"\PaginasDe{{solsim:{n}}}",
                      MIN_CORRECCION_SIM))
        if fila["tipo"] == "cierre":
            T.append(("Hoja de fórmulas de memoria y registro de trampas de las ocho semanas",
                      r"\PaginasDe{formulario}", MIN_FORMULAS_CIERRE))
            T.append(("Plan del día del examen: orden de los problemas, reparto de los 60 minutos y qué revisar "
                      "al final", r"\PaginasDe{como-presentar}", MIN_PLAN_EXAMEN))
        if fila["tipo"] == "descanso":
            T.append(("Hoja de fórmulas de memoria; ningún problema nuevo", r"\PaginasDe{formulario}",
                      int(fila["min_esencial"])))
        total = sum(t[2] for t in T)
        if total != int(fila["min_esencial"]):
            aviso(f"día {s}.{d}: las filas del plan suman {total} min y datos/dias.csv dice {fila['min_esencial']}")
        titulo = self.titulo_dia(s, d)
        tema = {"simulacro": "Simulacros", "cierre": "Cierre", "descanso": "Descanso"}[fila["tipo"]]
        linea = rf"{tema}\hspace{{2.2mm}}·\hspace{{2.2mm}}\textbf{{Duración prevista:}} {total} min"
        tit = tex(titulo).replace(" · ", "~· ")
        L = [f"% ---------------- Día {s}.{d}",
             rf"\AbrirDia{{{s}}}{{{d}}}{{{tit}}}{{{tex(self.cornisa(titulo))}}}{{repaso}}{{{linea}}}",
             r"\begin{PlanDia}"]
        L += [rf"\Tarea{{{nb(t)}}}{{{p}}}{{{m}}}" for t, p, m in T]
        L += [rf"\TareaTotal{{Duración prevista}}{{{total}}}", r"\end{PlanDia}"]
        if n:
            nota = (r"\textbf{Sin consultar nada.} El cuadernillo se abre al poner en marcha el reloj y la clave, "
                    r"solo al terminar. Las soluciones completas se leen al día siguiente, en el análisis.")
            if total > 125:
                nota += r" Si el día no alcanza, el análisis puede adelantarse a la tarde del día anterior."
        elif fila["tipo"] == "cierre":
            nota = r"El último simulacro ya está analizado: lo que queda es repaso de fórmulas y trampas."
        else:
            nota = ""
        L.append(rf"\CerrarDia{{{nota}}}")
        return L

    def simulacro(self, n):
        """Cuadernillo del simulacro n: portada en inglés, problemas y hoja de respuestas."""
        m = simulacro_meta(n)
        car = f"{self.rel}/contenido/simulacros/S{n}"
        era = self.era_sim(n)
        preg = m.get("preguntas") or []
        probs = []
        for q in preg:
            k = int(q["problema"])
            if k not in probs:
                probs.append(k)
        total = sum(float(q.get("puntos") or 0) for q in preg)
        partes = []
        for k in probs:
            qs = [q for q in preg if int(q["problema"]) == k]
            pts = [float(q.get("puntos") or 0) for q in qs]
            txt = f"Problem {k}, {num(str(sum(pts)))} points"
            if len(qs) > 1 and len(set(pts)) == 1:
                unidad = "per scoring unit" if m.get("unidades_por_problema") is True else "for each question"
                txt += f" ({num(str(pts[0]))} {unidad})"
            partes.append(txt)
        puntos = "; ".join(partes)
        # problemas de desarrollo (con puntos parciales; meta.json: "desarrollo": true en sus preguntas)
        desarrollo = [k for k in probs if any(q.get("desarrollo") for q in preg if int(q["problema"]) == k)]
        if desarrollo:
            lista = " and ".join(str(k) for k in desarrollo)
            casillas_txt = (rf"\item For Problem{'s' if len(desarrollo) > 1 else ''} {lista}, write your solution "
                            r"with its working on separate sheets; partial credit is given. For the other problems, "
                            r"write only the final answer in each box of the answer sheet. Fractions must be in "
                            r"lowest terms, and radicals in simplest form.")
        else:
            casillas_txt = (r"\item Write only the final answer in each box of the answer sheet. Fractions must be "
                            r"in lowest terms, and radicals in simplest form.")
        extra = "".join(rf"\item {x}" for x in m.get("instrucciones_extra") or [])
        instr = (r"\item Do not open this booklet until you have started a 60-minute timer."
                 rf"\item This booklet contains Problems 1 to {len(probs)} on pages "
                 rf"\PaginasDe{{simex:{n},finsimex:{n}}}. See the answer sheet at the end of the booklet "
                 rf"(\PaginasDe{{hojasim:{n},finhojasim:{n}}})."
                 + casillas_txt + extra +
                 r"\item Calculators, formula sheets, notes and this book may not be used."
                 rf"\item Points: {puntos}.")
        nota = (rf"Al terminar los 60 minutos, consultar solo la clave al dorso de la página de sello "
                rf"(p.~\PaginasDe{{solsim:{n}}}) y anotar los puntos en el registro "
                r"(p.~\PaginasDe{como-presentar}). Las soluciones completas se leen al día siguiente, en el análisis.")
        grupos = [(q["pregunta"], q["casillas"]) for q in preg]
        if m.get("unidades_por_problema") is True:
            por_problema = {k: [] for k in probs}
            for q in preg:
                por_problema[int(q["problema"])].extend(q["casillas"])
            # Si la misma etiqueta se reutiliza, se conserva el rótulo de
            # cada unidad para distinguir sus casillas en la hoja.
            if all(len(casillas) == len(set(casillas)) for casillas in por_problema.values()):
                grupos = list(por_problema.items())
        filas = []
        for i, (rotulo, casillas) in enumerate(grupos, start=1):
            campos = "".join(rf"\CampoSim{{{c}}}" for c in casillas)
            ancla = f"[finhojasim:{n}]" if i == len(grupos) else ""
            filas.append(rf"\FilaRespuestaSim{ancla}{{{rotulo}}}{{{campos}}}")
        return [f"% ================ Simulacro {n}",
                rf"\AbrirSimulacro{{{n}}}{{{tex(era)}}}{{{car}}}",
                rf"\PortadaSimulacro{{{n}}}{{{tex(era)}}}{{Time allowed: 60 minutes\enspace·\enspace "
                rf"Total: {num(str(total))} points}}{{{nota}}}{{{instr}}}",
                rf"\begin{{ExamenSim}}{{{n}}}", rf"\input{{{car}/examen}}", r"\end{ExamenSim}",
                rf"\HojaRespuestasSim{{{n}}}{{{''.join(filas)}}}",
                r"\CerrarSimulacro"]

    def bloque_simulacros(self, listos):
        """Semana 9: advertencia, portadilla, «Cómo se presenta un simulacro» al dorso y, en orden, cada
        cuadernillo precedido de la página de su día (el del simulacro 1, el 8.7, cierra la semana 8)."""
        D, s = self.D, SEMANA_SIM
        L = [f"% ================ Semana {s} · Simulacros de examen",
             rf"\AdvertenciaSimulacros{{Simulacros de examen}}{{{tex(ADVERTENCIA_SIM)}}}"]
        L += self.portadilla(s)
        L += [r"\PaginaSemanaSim", rf"\input{{{self.rel}/contenido/semanas/semana_{s:02d}/como_presentar}}"]
        sim_dia = dias_simulacro(D)
        for n in SIMULACROS:
            sd = sim_dia.get(n)
            if sd and sd[0] == s:
                L += self.dia(*sd)
            if n in listos:
                L += self.simulacro(n)
        for d in D.dias_semana(s):
            if D.dias[(s, d)]["tipo"] != "simulacro":
                L += self.dia(s, d)
        L.append(r"\FinSemana")
        return L

    def solucionario_simulacros(self, listos):
        """Al final del libro: portadilla sellada y, por simulacro, página de sello, clave y soluciones."""
        sim_dia = dias_simulacro(self.D)
        indice = "".join(rf"\IndiceEntrada{{Simulacro {n} · Era {tex(self.era_sim(n))}}}{{\PaginasDe{{solsim:{n}}}}}"
                         for n in listos)
        L = ["% ================ Solucionario de los simulacros", rf"\PortadillaSolSimulacros{{{indice}}}"]
        for n in listos:
            m = simulacro_meta(n)
            car = f"{self.rel}/contenido/simulacros/S{n}"
            s, d = sim_dia[n]
            altura = "[6.4mm]" if m.get("unidades_por_problema") is True else ""
            L += [rf"\SelloSolSimulacro{{{n}}}{{{tex(self.era_sim(n))}}}{{{s}.{d}}}",
                  rf"\begin{{ClaveSim}}{altura}{{{n}}}"]
            for q in m.get("preguntas") or []:
                resp = r"\quad ".join(rf"\cnum{{{c}}}\,${v}$" for c, v in zip(q["casillas"], q["clave_tex"]))
                L.append(rf"\FilaClaveSim{{{q['pregunta']}}}{{{resp}}}{{{num(str(q.get('puntos') or ''))}}}")
            L += [r"\end{ClaveSim}", rf"\input{{{car}/soluciones}}", rf"\CerrarSolSimulacro{{{n}}}"]
        L.append(r"\FinSemana")
        return L

    def preliminares(self, semanas_listas, sim_listos=(), rec_listas=()):
        """Parte 0 del libro (pp. 1 a PRIMER_FOLIO - 1), en el orden del Chart:
        portada en blanco y su dorso (pp. 1-2), Formulario (recto, p. 3), portada interior (recto) y
        colofón, índice general (recto), plan general de nueve semanas, introducción, «Cómo está
        organizado este libro» y «Símbolos y notación» (los dos en verso, para que cada pliego se vea
        entero) y relleno de paridad hasta la semana 1 (recto, PRIMER_FOLIO). Los saltos de paridad
        (PreliminarEnRecto, PreliminarEnVerso) ponen una página en blanco limpia solo si hace falta.
        Con la parte final (rec_listas), la línea de edición, el colofón, el índice y el plan general la
        mencionan; la introducción, con \\SiReconstrucciones (mextreconstruccion.sty)."""
        D = self.D
        prel = f"{self.rel}/contenido/preliminares"
        completa = len(semanas_listas) == len(list(SEMANAS_LIBRO)) and len(sim_listos) == len(SIMULACROS)
        if completa:
            ed = "Edición completa · Semanas 1 a 9 (125 problemas oficiales y seis simulacros)"
            colof = ("Incluye las ocho semanas de estudio, la semana de simulacros de examen y, al final del "
                     "volumen, el solucionario unificado y el de los simulacros.")
        elif len(semanas_listas) == len(list(SEMANAS_LIBRO)):
            ed = "Edición completa · Semanas 1 a 8 (125 problemas oficiales)"
            colof = "Incluye las ocho semanas de estudio completo y el solucionario unificado al final del volumen."
        else:
            n_of = sum(1 for r in D.plan if int(r["semana"]) in semanas_listas and r["tipo"] == "oficial")
            sem_txt = y_lista([str(s) for s in semanas_listas])
            ed = f"Edición en curso · Semanas {sem_txt} ({n_of} problemas oficiales)"
            colof = (f"Volumen en construcción: incluye las semanas {sem_txt} completas "
                     f"({n_of} problemas oficiales, herramientas, prácticas y días de repaso), "
                     f"con el solucionario agrupado al final del libro.")
        n_rec = len(rec_listas)
        anios_rec = y_lista(str(a) for a, _ in self.examenes_recons(rec_listas)) if rec_listas else ""
        if rec_listas:
            parte = (f"la parte «Reconstrucciones»: {n_rec} {'problema' if n_rec == 1 else 'problemas'} de los "
                     f"exámenes de {anios_rec}, sin cuadernillo publicado, reconstruidos de memoria por aspirantes y "
                     f"reproducidos con su crédito.")
            ed += f" · {n_rec} {'reconstrucción' if n_rec == 1 else 'reconstrucciones'}"
            if completa:
                colof = ("Incluye las ocho semanas de estudio, la semana de simulacros de examen y, al final del "
                         "volumen, el solucionario unificado, el de los simulacros y " + parte)
            else:
                colof += " Al final del volumen va " + parte
        if PORTADA_EXTERIOR.exists():      # la portada va a la carpeta de compilación (su ruta tiene espacios)
            shutil.copy2(PORTADA_EXTERIOR, self.dirb / "portada_exterior.pdf")
            portada = r"\PortadaExterior{portada_exterior.pdf}"
        else:
            portada = r"\PortadaEnBlanco"
        L = [f"% ================ Parte 0 · Preliminares (pp. 1-{PRIMER_FOLIO - 1})",
             portada,
             r"\PreliminarEnRecto",
             rf"\input{{{prel}/formulario}}",
             r"\PreliminarEnRecto",
             (rf"\VersionDelLibro{{{VERSION_LIBRO[0]}}}{{{VERSION_LIBRO[1]}}}{{{VERSION_LIBRO[2]}}}"
              rf"{{{REPO_URL}}}{{{REPO_URL.removeprefix('https://')}}}" if VERSION_LIBRO[0] else "%"),
             rf"\PortadaInterior{{{tex(ed)}}}",
             rf"\DorsoPortadaInterior{{{tex(colof)}}}",
             r"\PreliminarEnRecto",
             r"\TituloPreliminar{indice}{Índice general}",
             r"\IndiceGrupo{PRELIMINARES}",
             r"\IndiceEntrada{Formulario}{\PaginasDe{formulario}}",
             r"\IndiceEntrada{Plan general de nueve semanas}{\PaginasDe{mapa-semanas}}",
             r"\IndiceEntrada{Introducción}{\PaginasDe{introduccion}}",
             r"\IndiceEntrada{Cómo está organizado este libro}{\PaginasDe{organizado}}",
             r"\IndiceEntrada{Símbolos y notación}{\PaginasDe{simbolos}}",
             r"\IndiceGrupo{CONTENIDO POR SEMANAS}"]
        for s in SEMANAS_LIBRO:
            tit = tex(D.titulo_semana(s))
            if s in semanas_listas:
                L.append(rf"\IndiceSemana{{{s}}}{{{tit}}}{{\PaginasDe{{semana:{s}}}}}")
                for d in D.dias_semana(s):
                    dtit = tex(self.titulo_dia(s, d))
                    L.append(rf"\IndiceDia{{Día {s}.{d}}}{{{dtit}}}{{\PaginasDe{{dia:{s}.{d}}}}}")
            else:
                n_of_s = sum(1 for r in D.plan if int(r["semana"]) == s and r["tipo"] == "oficial")
                L.append(rf"\IndicePendiente{{{s}}}{{{tit}}}{{{n_of_s} problemas · en preparación}}")
        sim_dia = dias_simulacro(D)
        if sim_listos:
            # la semana 9 empieza en su página de advertencia, antes de la portadilla
            L.append(rf"\IndiceSemana{{{SEMANA_SIM}}}{{{tex(D.titulo_semana(SEMANA_SIM))}}}"
                     r"{\PaginasDe{advertencia-simulacros}}")
            for n in sim_listos:
                s_, d_ = sim_dia[n]
                L.append(rf"\IndiceDia{{Día {s_}.{d_}}}{{Simulacro {n} · Era {tex(self.era_sim(n))}}}"
                         rf"{{\PaginasDe{{sim:{n}}}}}")
            for d_ in D.dias_semana(SEMANA_SIM):
                if D.dias[(SEMANA_SIM, d_)]["tipo"] in ("cierre", "descanso"):
                    L.append(rf"\IndiceDia{{Día {SEMANA_SIM}.{d_}}}{{{tex(self.titulo_dia(SEMANA_SIM, d_))}}}"
                             rf"{{\PaginasDe{{dia:{SEMANA_SIM}.{d_}}}}}")
        else:
            L.append(r"\IndicePendiente{9}{Simulacros de examen}{seis simulacros · en preparación}")
        L.append(r"\IndiceGrupo{SOLUCIONARIO (AL FINAL DEL LIBRO)}")
        L.append(r"\IndiceEntrada{Pistas y respuestas · Portadilla}{\PaginasDe{solucionario}}")
        for s in semanas_listas:
            L.append(rf"\IndiceDia{{Semana {s}}}{{Pistas (papel crema)}}{{\PaginasDe{{pistas:{s},finpistas:{s}}}}}")
            L.append(rf"\IndiceDia{{Semana {s}}}{{Respuestas completas (papel blanco)}}{{\PaginasDe{{respuestas:{s},finresp:{s}}}}}")
        if sim_listos:
            L.append(r"\IndiceEntrada{Soluciones de los simulacros · Portadilla (sellada)}{\PaginasDe{solsimulacros}}")
        if rec_listas:
            L.append(r"\IndiceGrupo{RECONSTRUCCIONES (AL FINAL DEL LIBRO)}")
            L.append(r"\IndiceEntrada{Reconstrucciones · Portadilla}{\PaginasDe{reconstrucciones}}")
            L.append(r"\IndiceDia{Introducción}{Qué es una reconstrucción}{\PaginasDe{intro-reconstrucciones}}")
            for anio, grupo in self.examenes_recons(rec_listas):
                L.append(rf"\IndiceDia{{MEXT {anio}}}{{{self.rango_recons(grupo)}}}"
                         rf"{{\PaginasDe{{prob:{grupo[0]},finprac:{grupo[-1]}}}}}")
            todas = self.rango_recons(rec_listas, rotulo=False)
            L.append(rf"\IndiceDia{{{todas}}}{{Pistas (papel crema)}}{{\PaginasDe{{pistas:R,finpistas:R}}}}")
            L.append(rf"\IndiceDia{{{todas}}}{{Respuestas completas (papel blanco)}}"
                     r"{\PaginasDe{respuestas:R,finresp:R}}")
        frase_rec = (rf" Al final del libro, fuera del plan, la parte \textbf{{Reconstrucciones}} ofrece {n_rec} "
                     rf"{'problema' if n_rec == 1 else 'problemas'} de los exámenes de {anios_rec}, reconstruidos de "
                     r"memoria por aspirantes; se trabajan después de la semana~8 y, de preferencia, al terminar "
                     r"la semana~9.") if rec_listas else ""
        # plan general de las 9 semanas (una página, tras el índice)
        L += [r"\TituloPreliminar{mapa-semanas}{Plan general de nueve semanas}",
              r"El estudio completo se organiza en ocho semanas de contenido, de seis días de trabajo y un séptimo día de repaso cronometrado, y una novena semana de simulacros de examen: seis simulacros inéditos de 60 minutos, uno por era del examen. El primero se presenta el día 8.7, en lugar del repaso de esa semana."
              + frase_rec + r"\par\vspace{3mm}",
              r"{\fDatos\renewcommand\arraystretch{1}\setlength\tabcolsep{0pt}\arrayrulecolor{gris15}\setlength\arrayrulewidth{.4pt}",
              r"\noindent\begin{tabularx}{\linewidth}{@{}p{8mm}>{\bandera}X@{\hspace{2.5mm}}>{\raggedleft\arraybackslash\fTab}p{10mm}@{\hspace{2.5mm}}>{\raggedleft\arraybackslash\fTab}p{10mm}@{\hspace{3mm}}>{\raggedleft\arraybackslash\fTab}p{33mm}@{}}",
              r"{\fontsize{8}{10}\selectfont\color{gris60}Sem.} & {\fontsize{8}{10}\selectfont\color{gris60}Bloque temático} & {\fontsize{8}{10}\selectfont\color{gris60}Ofic.} & {\fontsize{8}{10}\selectfont\color{gris60}Herr.} & {\fontsize{8}{10}\selectfont\color{gris60}Duración / estado}\\[1mm]",
              r"\noalign{{\color{azul}\hrule height .6pt}}"]
        for s in SEMANAS_LIBRO:
            tit = tex(D.titulo_semana(s))
            n_of_s = sum(1 for r in D.plan if int(r["semana"]) == s and r["tipo"] == "oficial")
            n_h_s = sum(1 for r in D.plan if int(r["semana"]) == s and r["tipo"] == "herramienta")
            mins_s = sum(int(D.dias[(s, d)]["min_esencial"]) for d in D.dias_semana(s))
            col_s = self.tema_dia(s, 1)[1]
            est_s = (f"{mins_s // 60} h {mins_s % 60:02d} min · p.~" + rf"\PaginasDe{{semana:{s}}}") if s in semanas_listas else f"{mins_s // 60} h {mins_s % 60:02d} min · próx."
            L.append(rf"\FilaMapaSemana{{{s}}}{{{col_s}}}{{{tit}}}{{{n_of_s}}}{{{n_h_s}}}{{{est_s}}}")
        mins_9 = sum(int(D.dias[(SEMANA_SIM, d)]["min_esencial"]) for d in D.dias_semana(SEMANA_SIM))
        est_9 = (f"{mins_9 // 60} h {mins_9 % 60:02d} min · p.~" + rf"\PaginasDe{{semana:{SEMANA_SIM}}}") \
            if sim_listos else f"{mins_9 // 60} h {mins_9 % 60:02d} min · próx."
        L += [rf"\FilaMapaSemana{{9}}{{repaso}}{{Simulacros de examen}}{{—}}{{—}}{{{est_9}}}",
              r"\end{tabularx}\par}",
              r"\vspace{4mm}\Subtitulo{Ritmo diario sugerido}",
              r"\begin{Lista}",
              r"\item \textbf{Plan base (75–125 min/día):} calentamiento (práctica de transferencia de 3 días antes), Herramienta nueva si corresponde, intento cronometrado de los oficiales del día, estudio de la Solución y práctica gemela.",
              r"\item \textbf{Ampliación opcional (+15–30 min):} prácticas con variación (inciso \textbf{b}) y páginas exclusivas de \textbf{Para profundizar} para ganar margen de seguridad en problemas de nivel 4 y 5.",
              r"\item \textbf{Día 7 (80 min):} autoevaluación de «Lo esencial», Mixto cronometrado de 35 min sin consultar el libro, corrección con pistas, reintentos y hoja de fórmulas de memoria.",
              r"\end{Lista}"]
        L += [rf"\input{{{prel}/introduccion}}",
              r"\PreliminarEnVerso",
              rf"\input{{{prel}/como_usar}}",
              r"\PreliminarEnVerso",
              rf"\input{{{prel}/simbolos}}",
              rf"\FinPreliminares[{PRIMER_FOLIO}]"]
        return L

    def semana(self, s, dias_sel=None, con_solucionario=True):
        if s == SEMANA_SIM:
            listos = [n for n in SIMULACROS if simulacro_listo(n, self.args)]
            return self.bloque_simulacros(listos) + (self.solucionario_simulacros(listos) if con_solucionario else [])
        sj = self.D.semana_json(s)
        L = [f"% ================ Semana {s}"]
        if dias_sel is None:
            L += self.portadilla(s)
        else:
            L.append(rf"\FijarSemana{{{s}}}{{{tex(self.D.titulo_semana(s))}}}")
        for d in self.D.dias_semana(s):
            if dias_sel is not None and f"{s}.{d}" not in dias_sel:
                continue
            L += self.dia(s, d)
        if con_solucionario:
            L.append(r"\PistasYRespuestas")
        if dias_sel is None:
            L.append(r"\FinSemana")
        return L

    def documento(self, cuerpo, folio, titulo, recons=None):
        """recons: None (sin la parte final), «libro» (el libro con la parte) o «previa» (vista previa de la
        parte o de una pieza, con los folios del cuerpo en refs_libro.tex)."""
        pre = {"libro": [r"\usepackage{mextreconstruccion}"],
               "previa": [r"\usepackage[previa]{mextreconstruccion}"]}.get(recons, [])
        ext = [r"\input{refs_libro}"] if recons == "previa" else []
        return "\n".join([
            "% Generado por scripts/build.py: no editar a mano",
            r"\documentclass{mextlibro}",
            r"\usepackage{mextsimulacro}", *pre,
            r"\input{refs}", *ext,
            rf"\hypersetup{{pdftitle={{{titulo}}}}}",
            r"\begin{document}",
            rf"\setcounter{{page}}{{{folio}}}",
            *cuerpo,
            r"\end{document}", ""])


# ---------------------------------------------------------------------------------------------
# Compilación y revisión
# ---------------------------------------------------------------------------------------------
def compilar(dirb, nombre):
    env = dict(os.environ)
    env["TEXINPUTS"] = str(CLASE) + "//" + os.pathsep
    latexmk = shutil.which("latexmk") or "latexmk"
    # hasta 10 pasadas: en el libro, un cambio de folios en el cuerpo tarda varias en llegar al índice
    # y a las remisiones de la Parte 0 (con 5, las de latexmk por omisión, a veces no se estabiliza)
    proc = subprocess.run([latexmk, "-lualatex", "-interaction=nonstopmode", "-file-line-error", "-f",
                           "-e", "$max_repeat=10", f"{nombre}.tex"], cwd=dirb, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    (dirb / "latexmk_salida.txt").write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")
    return proc.returncode


def leer_etiquetas(aux):
    """{etiqueta: página} desde el .aux (formato de hyperref: \\newlabel{x}{{ref}{pág}{…}{ancla}{}})."""
    paginas = {}
    if not aux.exists():
        return paginas
    t = aux.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{", t):
        i = m.end()
        grupos = []
        while len(grupos) < 2 and i < len(t) and t[i] == "{":
            nivel, j = 0, i
            while j < len(t):
                if t[j] == "{":
                    nivel += 1
                elif t[j] == "}":
                    nivel -= 1
                    if nivel == 0:
                        break
                j += 1
            grupos.append(t[i + 1:j])
            i = j + 1
        if len(grupos) == 2 and grupos[1].strip().isdigit():
            paginas[m.group(1)] = int(grupos[1])
    return paginas


def leer_blancas(aux):
    """{folio: motivo} de páginas en blanco de paridad escritas por \\mx@pagBlanca en el .aux."""
    blancas = {}
    if not aux.exists():
        return blancas
    t = aux.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\mx@pagBlanca\{(\d+)\}\{([^}]*)\}", t):
        blancas[int(m.group(1))] = m.group(2)
    return blancas


def revisar_log(log_path):
    fallas, avisos = [], []
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    if not log:
        return ["no hay log de la compilación"], avisos
    for e in re.findall(r"^(?:! .*|[^\s:]*(?:\.tex|\.sty|\.cls):\d+: .*)$", log, re.M)[:15]:
        fallas.append(f"error: {e.strip()}")
    for m in re.finditer(r"Overfull \\([hv])box \(([\d.]+)pt too (?:wide|high)\)[^\n]*", log):
        if float(m.group(2)) > 0.5:
            fallas.append(f"caja sobrellena: {m.group(0).strip()}")
    for m in re.finditer(r"Missing character[^\n]*", log):
        fallas.append(f"carácter sin glifo: {m.group(0).strip()}")
    for m in re.finditer(r"destination with the same identifier[^\n]*", log):
        fallas.append(f"folio o ancla duplicada: {m.group(0).strip()}")
    for r in sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log))):
        avisos.append(f"remisión sin resolver: {r}")
    for r in sorted(set(re.findall(r"Label `([^']+)' multiply defined", log))):
        fallas.append(f"etiqueta repetida: {r}")
    for r in sorted(set(re.findall(r"Remisión a un id desconocido: (\S+)", log))):
        fallas.append(f"remisión a un id que no existe: {r}")
    for r in sorted(set(re.findall(r"Para profundizar inexistente: ([\w.-]+)", log))):
        fallas.append(f"\\VerProfundizar{{{r}}} remite a un «Para profundizar» que no existe")
    for fig, pt in sorted(set(re.findall(r"Figura lateral (\S+) sobresale ([\d.]+)pt", log))):
        avisos.append(f"la figura lateral «{fig}» sobresale {float(pt) / MM:.0f} mm de su bloque y deja un hueco "
                      f"junto a él (reducirla o adosarla a un bloque más alto)")
    if re.search(r"Label\(s\) may have changed", log):
        fallas.append("las remisiones no se estabilizaron (la última pasada aún cambió etiquetas): recompilar")
    # renglones con huecos (badness 10000), con el archivo de contenido en que están (en el log, los
    # renglones de 79 caracteres siguen en el siguiente)
    log1 = re.sub(r"(?m)^(.{79})\n", r"\1", log)
    for m in re.finditer(r"Underfull \\hbox \(badness 10000\) in paragraph at lines (\d+)--(\d+)", log1):
        donde = archivo_abierto(log1, m.start())
        donde = ("contenido/" + donde.split("contenido/", 1)[1]) if "contenido/" in donde else "?"
        avisos.append(f"renglón con huecos (Underfull, badness 10000) en {donde}, "
                      f"líneas {m.group(1)}-{m.group(2)}")
    return fallas, avisos


def archivo_abierto(log, pos):
    """Archivo que TeX está leyendo en la posición pos del log: cada «(ruta.tex» abre uno, cada «(» que
    no es un archivo abre un paréntesis normal y cada «)» cierra lo último abierto."""
    pila = []
    for m in re.finditer(r"\(\"?([^()\n\"]*?\.tex)\"?(?=[\s()]|$)|\(|\)", log[:pos]):
        if m.group(0) == ")":
            if pila:
                pila.pop()
        else:
            pila.append(m.group(1))
    abiertos = [a for a in pila if a]
    return abiertos[-1] if abiertos else ""


MM = 72 / 25.4


def ocupacion(pagina):
    """Fracción de la caja de texto (24-236 mm desde arriba) ocupada, por bloques de texto y dibujos."""
    top, bottom = 24 * MM, 236 * MM
    x0, x1 = 12 * MM, 166 * MM
    ymax = None
    for b in pagina.get_text("blocks"):
        bx0, by0, bx1, by1 = b[:4]
        if by1 < top - 2 or by0 > bottom + 2 or bx1 < x0 or bx0 > x1:
            continue
        ymax = by1 if ymax is None else max(ymax, by1)
    for dib in pagina.get_drawings():
        r = dib["rect"]
        if r.width > 140 * MM and r.height > 200 * MM:
            continue                      # papel / marco de página (incl. caja crema de Para profundizar)
        if r.y1 < top - 2 or r.y0 > bottom + 2 or r.x1 < x0 or r.x0 > x1:
            continue
        ymax = r.y1 if ymax is None else max(ymax, min(r.y1, bottom))
    if ymax is None:
        return 0.0
    return max(0.0, min(1.0, (ymax - top) / (bottom - top)))


def bordes(d):
    """Borde superior e inferior de la tinta de un trazo de PyMuPDF (con medio grosor de línea)."""
    r, w = d["rect"], d.get("width") or 0
    if d.get("type") in ("s", "fs"):
        return r.y0 - w / 2, r.y1 + w / 2
    return r.y0, r.y1


MIN_CASILLA = 0.4          # mm de aire mínimos entre una casilla □ y los filetes de su tabla


def revisar_casillas(doc, folios):
    """Hueco tinta a tinta entre cada casilla □ de 3 mm y el filete de su tabla de arriba y de abajo."""
    fallas = []
    for i, p in enumerate(doc):
        cajas, filetes = [], []
        for d in p.get_drawings():
            r = d["rect"]
            w, h = r.width / MM, r.height / MM
            if d.get("type") == "s" and 2.8 < w < 3.3 and 2.8 < h < 3.3 and abs((d.get("width") or 0) - .5) < .05:
                cajas.append(d)            # \cuadro: 3 mm, trazo de 0.5 pt
            elif d.get("type") == "f" and w > 15 and h < 0.7:
                filetes.append(d)          # filetes de tabla (\hline, \hrule): rellenos, no trazos de figura
        for c in cajas:
            ct, cb = bordes(c)
            r = c["rect"]
            junto = [f for f in filetes if f["rect"].x0 <= r.x1 and f["rect"].x1 >= r.x0]
            arriba = [ct - bordes(f)[1] for f in junto if bordes(f)[1] <= ct + 0.6 * MM]
            abajo = [bordes(f)[0] - cb for f in junto if bordes(f)[0] >= cb - 0.6 * MM]
            for lado, huecos in (("arriba", arriba), ("abajo", abajo)):
                if huecos and min(huecos) / MM < MIN_CASILLA:
                    fallas.append(f"p. {folios[i]}: casilla □ a {min(huecos) / MM:.2f} mm del filete de {lado} "
                                  f"(y = {r.y0 / MM:.1f} mm; mínimo {MIN_CASILLA} mm)")
    return fallas


def texto_pie(p):
    """Texto del pie de página (8.5 pt gris en el margen inferior), en un renglón."""
    import pymupdf as fitz
    return " ".join(p.get_text("text", clip=fitz.Rect(12 * MM, 238 * MM, 166 * MM, p.rect.height)).split())


def revisar_pies(doc, folios, etiquetas, D):
    """Cada pie contra las etiquetas: «Pistas: p. N · Respuestas: p. M» donde acaba cada Práctica y
    «Primera aplicación: Problema n …» en la primera página de cada Herramienta."""
    fallas = []
    por_folio = {f: doc[i] for i, f in enumerate(folios) if f is not None}
    for i, p in enumerate(doc):
        pie = texto_pie(p)
        if pie.startswith("·") or pie.endswith("·") or "· ·" in pie:
            fallas.append(f"p. {folios[i]}: pie con un «·» suelto: «{pie}»")
    for lbl, pag in sorted(etiquetas.items(), key=lambda kv: kv[1]):
        if pag not in por_folio:
            continue
        esperado = []                      # trozos que deben estar en el pie de esa página
        if lbl.startswith("finprac:"):
            pid = lbl.split(":", 1)[1]
            partes = [f"{nombre}: p. {etiquetas[e]}" for nombre, e in (("Pistas", f"pist:{pid}-a"),
                                                                    ("Respuestas", f"resp:{pid}-a")) if e in etiquetas]
            if partes:
                esperado = [" · ".join(partes)]
        elif lbl.startswith("finherr:"):
            h = D.herrs.get(lbl.split(":", 1)[1])
            prim = D.probs.get(h["primer_oficial"]) if h else None
            if prim:
                esperado = [f"Primera aplicación: Problema {prim['numero']}"]
                if f"prob:{prim['id']}" in etiquetas:
                    esperado.append(f", p. {etiquetas['prob:' + prim['id']]}.")
        pie = texto_pie(por_folio[pag])
        if esperado and not all(e in pie for e in esperado):
            fallas.append(f"p. {pag}: el pie no dice «{' … '.join(esperado)}» ({lbl}); dice «{pie}»")
    return fallas


def revisar_remisiones(doc, folios, etiquetas):
    """Cada número de página impreso en un vínculo interno («p. 205», o «387» y «503–519» en el índice, el
    plan general y la portadilla del solucionario) debe ser el folio de la página a la que lleva el vínculo.
    Si el .aux no se estabilizó, el vínculo acierta (ancla) y el número impreso no (pasada anterior)."""
    import pymupdf as fitz
    patron = re.compile(r"^(pp?\.\s*)?(\d+)(?:\s*[–-]\s*\d+)?$")
    # portadillas del solucionario y de la parte final (sus índices imprimen números sueltos)
    con_numero = {etiquetas[e] for e in ("solucionario", "reconstrucciones") if e in etiquetas}
    malos = []
    for i, p in enumerate(doc):
        f = folios[i]
        for ln in p.get_links():
            dest = ln.get("page")
            if dest is None or dest < 0 or dest >= len(folios) or folios[dest] is None:
                continue
            txt = " ".join(p.get_textbox(ln["from"] + (.5, .5, -.5, -.5)).split())
            m = patron.match(txt)
            # «p. N» en todo el libro; un número solo, en la Parte 0 y en las portadillas del solucionario y
            # de la parte final (en el cuerpo, un número solo es el de un problema o de un día)
            if not m or not (m.group(1) or (f is not None and (f < PRIMER_FOLIO or f in con_numero))):
                continue
            if int(m.group(2)) != folios[dest]:
                malos.append(f"p. {f}: «{txt}» lleva a la p. {folios[dest]}")
    if not malos:
        return []
    return [f"remisiones con un número de página distinto del de su vínculo ({len(malos)}): "
            + "; ".join(malos[:12]) + (" …" if len(malos) > 12 else "")]


def revisar_marco_cursiva(doc, folios):
    """Letra cursiva en el marco: franja, cornisa y rótulo de continuación (arriba de 22 mm), pie (debajo de
    238 mm) y rótulo lateral y pestaña (fuera de 12–166 mm)."""
    fallas = []
    for i, p in enumerate(doc):
        malas = set()
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln["spans"]:
                    x0, y0, x1, y1 = sp["bbox"]
                    marco = y1 < 22 * MM or y0 > 238 * MM or x1 < 12 * MM or x0 > 166 * MM
                    fuente = sp["font"].split("+")[-1]
                    if marco and sp["text"].strip() and re.search(r"(It|Italic|Oblique)$", fuente):
                        malas.add(f"«{sp['text'].strip()[:30]}» en {fuente}")
        if malas:
            fallas.append(f"p. {folios[i]}: marco en cursiva: {'; '.join(sorted(malas)[:3])}")
    return fallas


def rotulo_hoja(p):
    """y (mm) del rótulo «Hoja de trabajo» de la página, o None."""
    for b in p.get_text("blocks"):
        if b[4].strip().startswith("Hoja de trabajo"):
            return b[1] / MM
    return None


def ocupacion_texto(p, hasta):
    """Fracción de la caja (24–236 mm) ocupada por el texto que hay por encima de «hasta» (mm)."""
    ys = [b[3] / MM for b in p.get_text("blocks") if b[1] / MM < hasta - 1 and 22 <= b[1] / MM]
    return max(0.0, (max(ys) - 24) / 212) if ys else 0.0


def revisar_pdf(pdf, etiquetas, folio_inicial, D, blancas_aux=None, es_libro=False):
    import pymupdf as fitz
    fallas, avisos, info = [], [], {}
    doc = fitz.open(pdf)
    folios = []
    for i, p in enumerate(doc):
        lab = p.get_label()
        if lab.isdigit():
            folios.append(int(lab))
        elif lab == "" and folio_inicial == 1:
            folios.append(i + 1)          # hyperref omite /PageLabels cuando el PDF empieza en 1
        else:
            folios.append(None)
    esperado = list(range(folio_inicial, folio_inicial + len(doc)))
    if folios != esperado:
        malos = [f"{i + 1}:{f}" for i, (f, e) in enumerate(zip(folios, esperado)) if f != e][:8]
        fallas.append(f"folios no consecutivos o duplicados (pág. del PDF:folio) {', '.join(malos)}")
    if len(set(f for f in folios if f is not None)) != len([f for f in folios if f is not None]):
        fallas.append("folios duplicados en el PDF")
    if es_libro and "semana:1" in etiquetas and etiquetas["semana:1"] != PRIMER_FOLIO:
        fallas.append(f"Parte 0 desbordó el presupuesto pp. 1-{PRIMER_FOLIO - 1}: Semana 1 empieza en p. {etiquetas['semana:1']} (esperado p. {PRIMER_FOLIO})")
    # parte final: empieza en recto, justo después de lo anterior (sin página en blanco de paridad delante:
    # así nada de lo anterior cambia de folio ni de hoja), todo lo demás va antes y el documento acaba en verso
    if "reconstrucciones" in etiquetas:
        ini = etiquetas["reconstrucciones"]
        if ini % 2 == 0:
            fallas.append(f"la parte «Reconstrucciones» empieza en verso (p. {ini})")
        if (blancas_aux or {}).get(ini - 1) == "portadilla-reconstrucciones":
            fallas.append(f"la parte «Reconstrucciones» no empieza justo después de lo anterior: página en blanco "
                          f"de paridad en la p. {ini - 1}")
        despues = sorted(lbl for lbl, pag in etiquetas.items() if pag >= ini and not es_etiqueta_parte(lbl))
        if despues:
            fallas.append(f"{len(despues)} etiquetas de fuera de la parte final quedan en ella o después "
                          f"(desde la p. {ini}): {', '.join(despues[:5])}")
        if folios and folios[-1] is not None and folios[-1] % 2:
            fallas.append(f"el documento acaba en recto (p. {folios[-1]}): falta la página en blanco final")
    # barrera: el problema ocupa un solo pliego (un recto o, si es de dos páginas, verso + recto) y la
    # solución empieza en verso, en el pliego siguiente; pista y respuesta, en pliegos distintos
    pliego = lambda f: f // 2
    for lbl, pag in etiquetas.items():
        if lbl.startswith("prob:"):
            pid = lbl[5:]
            sol, fin = etiquetas.get(f"sol:{pid}"), etiquetas.get(f"finprob:{pid}", pag)
            if sol is None:
                continue
            if (pliego(pag) != pliego(fin) or (pag % 2 == 0 and fin == pag) or sol % 2
                    or pliego(sol) == pliego(fin)):
                fallas.append(f"barrera rota en {pid}: problema pp. {pag}-{fin}, solución p. {sol}")
            elif sol != fin + 1:
                avisos.append(f"{pid}: la solución (p. {sol}) no está al dorso del problema (p. {fin})")
        if lbl.startswith("pist:"):
            r = etiquetas.get("resp:" + lbl[5:])
            if r is not None and pliego(r) == pliego(pag):
                fallas.append(f"barrera rota en {lbl[5:]}: pista p. {pag} y respuesta p. {r} en el mismo pliego")
    # «Las respuestas están al dorso de la última página de pistas» solo si es verdad
    for lbl, pag in etiquetas.items():
        if lbl.startswith("pistas:"):
            s = lbl.split(":", 1)[1]
            r, fp = etiquetas.get(f"respuestas:{s}"), etiquetas.get(f"finpistas:{s}")
            p = doc[folios.index(pag)] if pag in folios else None
            txt = " ".join(re.sub(r"-\n", "", p.get_text()).split()) if p is not None else ""
            if "están al dorso de la última página de pistas" in txt:
                if not (r and fp and r == fp + 1 and fp % 2):
                    fallas.append(f"p. {pag}: dice que las respuestas están al dorso de las pistas, pero las "
                                  f"pistas acaban en la p. {fp} y las respuestas empiezan en la p. {r}")
    fallas += revisar_casillas(doc, folios)
    fallas += revisar_pies(doc, folios, etiquetas, D)
    fallas += revisar_remisiones(doc, folios, etiquetas)
    fallas += revisar_marco_cursiva(doc, folios)
    # espacio muerto y páginas en blanco de paridad (en modo libro formal, el blanco al cerrar un día
    # o antes de un salto editorial obligatorio es natural; se avisa solo de huecos inesperados y se
    # falla si aparecen dos páginas en blanco seguidas)
    exentas = set()
    saltos = set()
    prel_etq = ("formulario", "portada-interior", "colofon", "indice", "mapa-semanas", "introduccion", "organizado",
                "simbolos", "solucionario", "reconstrucciones", "intro-reconstrucciones")
    for lbl, pag in etiquetas.items():
        if lbl.startswith(("prob:", "finprob:", "prof:", "finprof:", "finpistas:", "semana:")) or lbl in prel_etq:
            exentas.add(pag)
        if lbl.startswith(("dia:", "prob:", "prac:", "prof:", "herr:", "pistas:", "respuestas:", "semana:", "mixto:", "repaso:",
                           "sim:", "simex:", "hojasim:", "solsim:", "clave:")) or lbl in prel_etq \
                or lbl in ("advertencia-simulacros", "solsimulacros", "como-presentar"):
            saltos.add(pag)
    blancas_aux = blancas_aux or {}
    blancas = {folios[i] for i, p in enumerate(doc)
               if ocupacion(p) == 0.0 and not p.get_text("text").strip()}
    for i, p in enumerate(doc):
        f = folios[i]
        y = rotulo_hoja(p)
        if y is not None:
            if y < 35:
                avisos.append(f"p. {f}: hoja de trabajo (página entera)")
            else:
                avisos.append(f"p. {f}: hoja de trabajo desde los {y:.0f} mm, bajo la cola de la pieza anterior "
                              f"(texto en el {100 * ocupacion_texto(p, y):.0f} % de la caja)")
            continue
        if f in blancas:
            es_portada = (blancas_aux.get(f) == "dorso-portada"
                          and i > 0 and blancas_aux.get(folios[i - 1]) == "portada-pendiente")
            if i > 0 and folios[i - 1] in blancas and not es_portada:
                fallas.append(f"p. {f}: dos páginas en blanco seguidas (pp. {folios[i - 1]}-{f})")
            continue
        if i == len(doc) - 1 or f in exentas or (es_libro and f is not None and f < PRIMER_FOLIO):
            continue
        if f is not None and (f + 1 in saltos or (f + 1 in blancas and f + 2 in saltos)):
            continue                       # fin de día o pieza antes de un salto editorial obligatorio
        occ = ocupacion(p)
        if occ < 0.5:
            avisos.append(f"p. {f}: {100 * (1 - occ):.0f} % de la caja vacía")
    if blancas:
        det = ", ".join(f"{x} ({blancas_aux[x]})" if x in blancas_aux else str(x) for x in sorted(blancas))
        avisos.append(f"{len(blancas)} páginas en blanco de paridad: pp. {det}")
    info["paginas"] = len(doc)
    info["folios"] = (folios[0], folios[-1]) if folios else None
    return fallas, avisos, info


def png(pdf, carpeta):
    import pymupdf as fitz
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob("pagina_*.png"):
        viejo.unlink()
    doc = fitz.open(pdf)
    for i, pag in enumerate(doc, start=1):
        pag.get_pixmap(dpi=110).save(carpeta / f"pagina_{i}.png")
    return len(doc)


# ---------------------------------------------------------------------------------------------
# Folios entre PDF
# ---------------------------------------------------------------------------------------------
def leer_folios():
    return C.leer_json(FOLIOS, {}) or {}


def guardar_folios(nuevos):
    f = leer_folios()
    for k, v in nuevos.items():
        f.setdefault(k, {}).update(v)
    FOLIOS.parent.mkdir(parents=True, exist_ok=True)
    FOLIOS.write_text(json.dumps(f, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def huella_semana(D, s, borradores=False):
    """Huella del contenido que entra en el PDF de la semana s: ids de los ítems que entran (los que no
    tienen contenido se omiten), sus archivos, el día 7, la clase, build.py y datos/. Si cambia, los
    folios guardados de esa semana ya no valen."""
    h = hashlib.sha1()
    archivos = [CLASE / "mextlibro.cls", CLASE / "mextestilo.sty", CLASE / "mextsimulacro.sty", Path(__file__)] + \
        [C.DATOS / n for n in ("plan.csv", "dias.csv", "problemas.csv", "herramientas.csv")]
    for d in D.dias_semana(s):
        for r in D.filas_dia(s, d):
            oficial = r["tipo"] == "oficial"
            m = (oficial_listo if oficial else herramienta_lista)(r["id"], argparse.Namespace(borradores=borradores)) \
                if (r["id"] in D.probs or r["id"] in D.herrs) else "id desconocido"
            if m is None:
                h.update(r["id"].encode())
                car = (C.OFICIALES if oficial else C.HERRAMIENTAS) / r["id"]
                archivos += sorted(car.rglob("*.tex"))
                if oficial:
                    archivos.append(car / "meta.json")
    sem = C.SEMANAS / f"semana_{s:02d}"
    if s <= 7 and dia7_listo(s, argparse.Namespace(borradores=borradores)) is None:
        archivos += sorted(sem.glob("*.tex"))
    archivos.append(sem / "semana.json")
    if s == SEMANA_SIM:
        archivos += sorted(sem.glob("*.tex"))
        for n in SIMULACROS:
            if simulacro_listo(n, argparse.Namespace(borradores=borradores)):
                h.update(f"S{n}".encode())
                archivos += sorted((C.SIMULACROS / f"S{n}").rglob("*.tex")) + [C.SIMULACROS / f"S{n}" / "meta.json"]
    for a in archivos:
        if a.exists():
            h.update(a.name.encode())
            h.update(a.read_bytes())
    return h.hexdigest()[:16]


def folio_semana(s, args):
    """Primer folio de la semana s: el siguiente al último folio del cuerpo de la semana s - 1 (siempre
    impar), de modo que el cuerpo de cada PDF semanal conserve exactamente los mismos folios que en libro.pdf
    (donde el solucionario va agrupado al final de todas las semanas). Si la semana s - 1 no se ha compilado
    o su contenido cambió desde entonces (huella), se compila antes."""
    if s == 1:
        return PRIMER_FOLIO
    f = leer_folios().get(f"semana_{s - 1:02d}", {})
    ult_key = "ultima_cuerpo" if "ultima_cuerpo" in f else "ultima"
    if ult_key in f and f.get("huella") == huella_semana(Datos(), s - 1, args.borradores):
        return f[ult_key] + 1
    motivo = "no se conoce su último folio" if ult_key not in f else "su contenido cambió desde que se compiló"
    print(f"[--] semana {s - 1}: {motivo}; se compila antes para dar el primer folio de la semana {s}")
    sub = argparse.Namespace(**vars(args))
    sub.semana, sub.dias, sub.item, sub.libro, sub.folio, sub.png = s - 1, None, None, False, None, None
    sub.reconstrucciones = False
    construir(sub)
    f = leer_folios().get(f"semana_{s - 1:02d}", {})
    return f.get("ultima_cuerpo", f.get("ultima", PRIMER_FOLIO - 1)) + 1


def registrar(etiquetas, info):
    nuevos = {}
    for lbl, pag in etiquetas.items():
        m = re.fullmatch(r"dia:(\d+)\.(\d+)", lbl)
        if m:
            nuevos.setdefault(f"semana_{int(m.group(1)):02d}", {}).setdefault("dias", {})[f"{m.group(1)}.{m.group(2)}"] = pag
    return nuevos


# ---------------------------------------------------------------------------------------------
# Miniaturas de «Cómo está organizado este libro» (Parte 0)
# ---------------------------------------------------------------------------------------------
SEMANA_MINIATURAS = 3      # la del ejemplo de oro (Problema 55 · MEXT 2019 · Sección 1 · Pregunta 3)
OFICIAL_ORO, HERRAMIENTA_ORO = "B2019-1-3", "CAL.TANGEN"
MINIATURAS = CLASE / "comousar" / "mx-comousar.pdf"
MINIATURAS_POS = CLASE / "comousar" / "mx-comousar-pos.tex"


def primer_folio_pdf(pdf):
    import pymupdf as fitz
    try:
        with fitz.open(pdf) as doc:
            lab = doc[0].get_label() if len(doc) else ""
    except Exception:
        return None
    return int(lab) if lab.isdigit() else None


def folios_miniaturas():
    """{pieza: folio} de las páginas que muestran las miniaturas (mx-comousar-pos.tex)."""
    if not MINIATURAS_POS.exists():
        return {}
    return {k: int(f) for k, f in re.findall(r"\\CUdefPagina\{([\w-]+)\}\{\d+\}\{(\d+)\}",
                                             MINIATURAS_POS.read_text(encoding="utf-8"))}


def revisar_miniaturas(etiquetas):
    """[FALLA] si una miniatura de «Cómo está organizado este libro» muestra una página del cuerpo con un
    folio distinto del que tiene en el libro (las pistas y respuestas van aparte: en el libro están al final)."""
    fm = folios_miniaturas()
    esperado = {"semana": etiquetas.get(f"semana:{SEMANA_MINIATURAS}"),
                "dia7": etiquetas.get(f"dia:{SEMANA_MINIATURAS}.7"),
                "herramienta": etiquetas.get(f"herr:{HERRAMIENTA_ORO}"),
                "problema": etiquetas.get(f"prob:{OFICIAL_ORO}"),
                "solucion": etiquetas.get(f"sol:{OFICIAL_ORO}"),
                "profundizar": etiquetas.get(f"prof:{OFICIAL_ORO}")}
    malos = [f"{k} p. {fm.get(k)} (en el libro, p. {v})" for k, v in esperado.items()
             if v is not None and fm.get(k) != v]
    if not malos:
        return []
    return [f"las miniaturas de «Cómo está organizado este libro» no muestran los folios del libro: "
            f"{', '.join(malos)}; hay que regenerarlas (scripts/miniaturas_como_usar.py, que build.py --libro "
            f"ejecuta) y componer el libro otra vez"]


def folio_portadilla_miniaturas():
    """Folio de la portadilla de la semana que muestran las miniaturas (lo escribe miniaturas_como_usar.py)."""
    if not MINIATURAS_POS.exists():
        return None
    m = re.search(r"\\CUdefPagina\{semana\}\{\d+\}\{(\d+)\}", MINIATURAS_POS.read_text(encoding="utf-8"))
    return int(m.group(1)) if m else None


def asegurar_miniaturas(args, D):
    """«Cómo está organizado este libro» muestra páginas reales de la semana 3, congeladas en clase/comousar/
    (scripts/miniaturas_como_usar.py las extrae de salida/semana_03.pdf). Antes de componer el libro:
      1. si salida/semana_03.pdf no es del contenido actual de la semana 3 (huella_pdf en folios.json) o no
         empieza en el folio que le toca, se compila (y, si hace falta, antes las semanas 1 y 2);
      2. si las miniaturas son más antiguas que ese PDF, se regeneran.
    Si no se pueden regenerar pero hay unas anteriores, se conservan (congeladas) con un aviso; sin
    ninguna, es una falla (saldrían cajas grises). Devuelve (fallas, avisos, regeneradas_o_vigentes)."""
    s = SEMANA_MINIATURAS
    hay = MINIATURAS.exists() and MINIATURAS_POS.exists()

    def no_se_pudo(motivo):
        if hay:
            return [], [f"{motivo}; se conservan las miniaturas anteriores de clase/comousar/ (portadilla de la "
                        f"semana {s} en la p. {folio_portadilla_miniaturas()}): hay que adaptar "
                        f"scripts/miniaturas_como_usar.py o como_usar.tex a la semana {s} actual"], False
        return [f"{motivo}; faltan las miniaturas de «Cómo está organizado este libro»"], [], False

    if not semana_tiene_contenido(D, s, args.borradores):
        return no_se_pudo(f"miniaturas: la semana {s} no tiene contenido para generarlas")
    pdf = C.SALIDA / f"semana_{s:02d}.pdf"
    primera = folio_semana(s, args)
    huella = huella_semana(D, s, args.borradores)
    vigente = (pdf.exists() and leer_folios().get(f"semana_{s:02d}", {}).get("huella_pdf") == huella
               and primer_folio_pdf(pdf) == primera)
    if not vigente:
        print(f"[--] miniaturas: salida/semana_{s:02d}.pdf no corresponde al contenido o a los folios actuales "
              f"(primer folio {primera}); se compila la semana {s}", flush=True)
        sub = argparse.Namespace(**vars(args))
        sub.semana, sub.dias, sub.item, sub.libro, sub.folio, sub.png = s, None, None, False, None, None
        sub.reconstrucciones = False
        construir(sub)
        if not pdf.exists() or primer_folio_pdf(pdf) != primera:
            return no_se_pudo(f"miniaturas: no se pudo obtener salida/semana_{s:02d}.pdf con el primer folio {primera}")
    if hay and MINIATURAS.stat().st_mtime >= pdf.stat().st_mtime and folio_portadilla_miniaturas() == primera:
        return [], [], True
    print(f"[--] miniaturas: se regeneran clase/comousar/ desde salida/semana_{s:02d}.pdf", flush=True)
    proc = subprocess.run([sys.executable, str(C.LIBRO / "scripts" / "miniaturas_como_usar.py"), str(pdf)],
                          cwd=C.LIBRO, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    salida = (proc.stdout + proc.stderr).strip()
    if proc.returncode != 0:
        return no_se_pudo(f"miniaturas_como_usar.py terminó con error: "
                          f"{salida.splitlines()[-1] if salida else proc.returncode}")
    print(salida.splitlines()[-1] if salida else "[ok] miniaturas")
    return [], [], True


# ---------------------------------------------------------------------------------------------
def construir(args):
    D = Datos()
    parte = getattr(args, "reconstrucciones", False)      # vista previa de la parte final
    if args.simulacro:
        nombre = f"simulacro_S{args.simulacro}"
    elif args.item:
        item = args.item
        if item in D.recons:
            s = d = None
        elif item in D.probs:
            p = D.probs[item]
            s, d = int(p["semana"]), int(p["dia"])
        elif item in D.herrs:
            s, d = int(D.herrs[item]["semana"]), int(D.herrs[item]["dia"])
        elif R.ID.fullmatch(item):
            raise SystemExit(f"[FALLA] {item} no está en contenido/reconstrucciones/reconstrucciones.csv")
        else:
            raise SystemExit(f"[FALLA] {item} no está en datos/problemas.csv ni en datos/herramientas.csv")
        nombre = f"previa_{item}"
    elif args.libro:
        nombre = "libro"
    elif parte:
        nombre = "previa_reconstrucciones"
    else:
        s = args.semana
        if (s, 1) not in D.dias:
            raise SystemExit(f"[FALLA] no hay semana {s} en datos/dias.csv")
        nombre = f"semana_{s:02d}" + (f"_dias_{'-'.join(args.dias)}" if args.dias else "")
    dirb = C.SALIDA / "build" / nombre
    dirb.mkdir(parents=True, exist_ok=True)
    G = Generador(D, args, dirb)
    folios = leer_folios()
    recons = None              # «libro» o «previa» si el documento compone la parte final
    fallas_parte = []

    if args.simulacro:
        n = args.simulacro
        if not simulacro_listo(n, argparse.Namespace(borradores=True)):
            raise SystemExit(f"[FALLA] contenido/simulacros/S{n}: falta meta.json, examen.tex o soluciones.tex")
        cuerpo = [rf"\FijarSemana{{{SEMANA_SIM}}}{{{tex(D.titulo_semana(SEMANA_SIM))}}}"] + G.simulacro(n) + \
            G.solucionario_simulacros([n])
        folio = args.folio or 1001
        titulo = f"Simulacro {n} (vista previa sellada)"
    elif args.item and item in D.recons:
        m = reconstruccion_con_contenido(item, args)
        if m:
            raise SystemExit(f"[FALLA] {item}: {m}")
        cuerpo = [r"\IniciarReconstrucciones"] + G.reconstruccion(item, primero_del_examen=True) + \
            [r"\PistasYRespuestasReconstrucciones", r"\FinReconstrucciones"]
        folio = args.folio or folio_reconstruccion(item, folios)
        if not folio:
            folio = FOLIO_PREVIA
            aviso(f"no hay libro compuesto (salida/build/libro/libro.aux): la vista previa empieza en la p. {folio}")
        titulo, recons = f"Vista previa {item}", "previa"
    elif args.item:
        solo = [item]
        if item in D.probs and D.probs[item]["primero_de_subtema"] == "sí":
            solo.insert(0, D.probs[item]["herramienta"])
        cuerpo = [rf"\FijarSemana{{{s}}}{{{tex(D.titulo_semana(s))}}}"]
        if not args.sin_dia:
            cuerpo += G.cabecera_dia(s, d)
        for r in D.filas_dia(s, d):
            if r["id"] in solo and G.listo(r["id"]):
                cuerpo += G.herramienta(r["id"]) if r["tipo"] == "herramienta" else G.oficial(r["id"])
        cuerpo.append(r"\PistasYRespuestas")
        folio = args.folio or folios.get(f"semana_{s:02d}", {}).get("dias", {}).get(f"{s}.{d}") or FOLIO_PREVIA
        titulo = f"Vista previa {item}"
    elif args.libro:
        semanas_listas = [s_ for s_ in SEMANAS_LIBRO if semana_tiene_contenido(D, s_, args.borradores)]
        fallas_previas, avisos_previos, miniaturas_al_dia = asegurar_miniaturas(args, D)
        sim_listos = [n for n in SIMULACROS if simulacro_listo(n, args)]
        rec_listas = reconstrucciones_listas(D, args)
        fallas_parte = parte_final_omitida(D, args, rec_listas)
        if rec_listas and args.borradores:
            for rid in D.recons:
                if rid not in rec_listas:
                    G.omitidos.append(rid)
                    aviso(f"se omite {rid}: {reconstruccion_lista(rid, args)}")
        cuerpo = G.preliminares(semanas_listas, sim_listos, rec_listas)
        for s_ in semanas_listas:
            cuerpo += G.semana(s_, con_solucionario=False)
        if sim_listos:
            cuerpo += G.bloque_simulacros(sim_listos)
        cuerpo.append(r"\SolucionarioLibro")
        if sim_listos:
            cuerpo += G.solucionario_simulacros(sim_listos)
        if rec_listas:                      # parte final, tras el solucionario de los simulacros
            cuerpo += G.bloque_reconstrucciones(rec_listas)
            recons = "libro"
        folio = args.folio or 1
        titulo = "Matemáticas B hacia MEXT"
    elif parte:
        ids = []
        for rid in D.recons:
            m = reconstruccion_con_contenido(rid, args)
            if m:
                G.omitidos.append(rid)
                aviso(f"se omite {rid}: {m}")
            else:
                ids.append(rid)
        if not ids:
            raise SystemExit("[FALLA] ninguna reconstrucción tiene contenido todavía"
                             + ("" if args.borradores else " (con --borradores entran también las plantillas)"))
        cuerpo = G.bloque_reconstrucciones(ids)
        folio = args.folio or primer_folio_parte(folios)
        if not folio:
            folio = FOLIO_PREVIA
            aviso(f"no hay libro compuesto (salida/build/libro/libro.aux): la vista previa empieza en la p. {folio}")
        titulo, recons = "Reconstrucciones (vista previa)", "previa"
    else:
        if args.dias:
            fs = folios.get(f"semana_{s:02d}", {})
            folio = args.folio or fs.get("dias", {}).get(args.dias[0]) \
                or ((fs["primera"] + 1) if "primera" in fs else folio_semana(s, args) + 1)
            if not args.folio and fs and fs.get("huella") != huella_semana(D, s, args.borradores):
                aviso(f"los folios de la semana {s} en salida/folios.json son de una versión anterior de su "
                      f"contenido: el día {args.dias[0]} empieza en la p. {folio} según esa versión "
                      f"(python scripts/build.py --semana {s} los actualiza)")
        else:
            folio = args.folio or folio_semana(s, args)
        cuerpo = G.semana(s, args.dias)
        titulo = f"Matemáticas B hacia MEXT · Semana {s}"

    (dirb / "refs.tex").write_text(G.refs(recons=bool(recons)), encoding="utf-8")
    if recons == "previa":
        (dirb / "refs_libro.tex").write_text(G.refs_libro(), encoding="utf-8")
    (dirb / f"{nombre}.tex").write_text(G.documento(cuerpo, folio, titulo, recons), encoding="utf-8")
    print(f"[--] {nombre}.tex escrito en {dirb.relative_to(C.LIBRO).as_posix()} (primer folio {folio})")
    if args.sin_compilar:
        return 1 if fallas_parte else 0

    print(f"[--] compilando {nombre} con latexmk -lualatex …", flush=True)
    compilar(dirb, nombre)
    pdf = dirb / f"{nombre}.pdf"
    fallas, avisos_log = revisar_log(dirb / f"{nombre}.log")
    if args.libro:
        fallas = fallas_previas + fallas_parte + fallas
        avisos_log = avisos_previos + avisos_log
    etiquetas = leer_etiquetas(dirb / f"{nombre}.aux")
    blancas_aux = leer_blancas(dirb / f"{nombre}.aux")
    info = {}
    if pdf.exists():
        f2, a2, info = revisar_pdf(pdf, etiquetas, folio, D, blancas_aux, es_libro=args.libro)
        fallas += f2
        avisos_log += a2
    else:
        fallas.insert(0, "no se generó el PDF")

    # destino
    destino = None
    if pdf.exists():
        if args.simulacro:
            destino = C.SALIDA / "previa_SELLADO" / f"S{args.simulacro}" / "previa.pdf"
        elif args.item:
            destino = C.SALIDA / "previa" / args.item / "previa.pdf"
        elif args.libro:
            destino = C.SALIDA / NOMBRE_PDF_LIBRO
        elif parte:
            destino = C.SALIDA / "previa" / "reconstrucciones" / "previa.pdf"
        else:
            destino = C.SALIDA / f"{nombre}.pdf"
        destino.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copyfile(pdf, destino)
        except OSError:
            avisos_log.append(f"no se pudo escribir {destino} (¿abierto en un visor?); el PDF está en {pdf}")
            destino = pdf
        if args.libro and destino != pdf:   # versión digital: la de imprenta sin las páginas en blanco
            import version_digital
            ruta_dig, quitadas, av_dig = version_digital.generar(destino, dirb / f"{nombre}.aux")
            avisos_log += av_dig
            print(f"[--] versión digital sin {len(quitadas)} páginas en blanco: {ruta_dig}")
        carpeta_png = Path(args.png) if args.png else (C.SALIDA / "previa" / args.item if args.item else
                                                       C.SALIDA / "previa" / "reconstrucciones" if parte else None)
        if args.simulacro and args.png:
            carpeta_png = C.SALIDA / "previa_SELLADO" / f"S{args.simulacro}"
        if carpeta_png:
            if not carpeta_png.is_absolute():
                carpeta_png = C.LIBRO / carpeta_png
            n = png(pdf, carpeta_png)
            print(f"[--] {n} páginas en PNG (110 ppp) en {carpeta_png}")

    # folios para los PDF siguientes: se guardan aunque haya [FALLA] (los folios valen si son
    # consecutivos y la compilación terminó), con la huella del contenido de cada semana
    errores = [x for x in fallas if x.startswith(("error:", "folios", "no se generó", "las remisiones"))]
    if pdf.exists() and not errores and info.get("folios") and not args.item and not args.dias \
            and not args.simulacro and not parte:
        nuevos = registrar(etiquetas, info)
        if args.libro:
            # folios de la parte final en el libro (los usan sus vistas previas); un libro sin la parte los borra
            if "reconstrucciones" in etiquetas:
                nuevos["reconstrucciones"] = {
                    "primera": etiquetas["reconstrucciones"], "ultima": info["folios"][1],
                    "items": {lbl[5:]: p for lbl, p in etiquetas.items() if lbl.startswith("prob:R")}}
            elif "reconstrucciones" in leer_folios():
                nuevos["reconstrucciones"] = {"primera": None, "ultima": None, "items": {}}
            sem_ini = {int(l.split(":")[1]): p for l, p in etiquetas.items() if l.startswith("semana:")}
            orden = sorted(sem_ini)
            fin_cuerpo = etiquetas.get("solucionario", info["folios"][1] + 1) - 1
            for k, s_ in enumerate(orden):
                ult_c = (sem_ini[orden[k + 1]] - 1) if k + 1 < len(orden) else fin_cuerpo
                nuevos.setdefault(f"semana_{s_:02d}", {}).update(
                    {"primera": sem_ini[s_], "ultima_cuerpo": ult_c,
                     "pistas_libro": etiquetas.get(f"pistas:{s_}"),
                     "respuestas_libro": etiquetas.get(f"respuestas:{s_}"),
                     "huella": huella_semana(D, s_, args.borradores)})
        else:
            ult_c = (etiquetas[f"pistas:{s}"] - 1) if f"pistas:{s}" in etiquetas else info["folios"][1]
            huella = huella_semana(D, s, args.borradores)
            nuevos.setdefault(f"semana_{s:02d}", {}).update(
                {"primera": info["folios"][0], "ultima_cuerpo": ult_c, "ultima": info["folios"][1],
                 "huella": huella})
            if destino == C.SALIDA / f"{nombre}.pdf":
                nuevos[f"semana_{s:02d}"]["huella_pdf"] = huella   # salida/semana_NN.pdf es de esta versión
        guardar_folios(nuevos)
        if fallas:
            print(f"[--] folios guardados en salida/folios.json pese a las fallas (los folios son consecutivos)")
        # las miniaturas de «Cómo está organizado» deben mostrar los folios del libro: si la portadilla de
        # la semana 3 cambió de folio con esta compilación, se regeneran y se compone el libro otra vez
        f_sem = etiquetas.get(f"semana:{SEMANA_MINIATURAS}")
        if (args.libro and miniaturas_al_dia and f_sem and folio_portadilla_miniaturas() not in (None, f_sem)
                and not getattr(args, "reintento", False)):
            print(f"[--] las miniaturas muestran la portadilla de la semana {SEMANA_MINIATURAS} en la p. "
                  f"{folio_portadilla_miniaturas()} y en el libro está en la p. {f_sem}: se regeneran y se "
                  f"compone el libro otra vez", flush=True)
            args.reintento = True
            return construir(args)

    if args.libro and pdf.exists():
        fallas += revisar_miniaturas(etiquetas)

    for a in avisos_log:
        print(f"[AVISO] {a}")
    for f_ in fallas:
        print(f"[FALLA] {f_}")
    resumen = (f"{info.get('paginas', 0)} páginas, folios {info['folios'][0]}-{info['folios'][1]}"
               if info.get("folios") else "sin PDF")
    if G.omitidos:
        print(f"[AVISO] {len(G.omitidos)} ítems omitidos por no tener contenido todavía: {' '.join(G.omitidos)}")
    if fallas:
        print(f"[FALLA] {nombre}: {len(fallas)} problemas · {resumen} · {destino or dirb}")
        return 1
    print(f"[OK] {nombre}: sin errores, sin cajas sobrellenas y sin folios duplicados · {resumen} · {destino}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--semana", type=int)
    g.add_argument("--libro", action="store_true")
    g.add_argument("--item")
    g.add_argument("--simulacro", type=int, choices=list(SIMULACROS),
                   help="vista previa sellada de un simulacro y sus soluciones (salida/previa_SELLADO/)")
    g.add_argument("--reconstrucciones", action="store_true",
                   help="vista previa de la parte final con los folios del libro (salida/previa/reconstrucciones/)")
    ap.add_argument("--dias", type=lambda x: [d.strip() for d in x.split(",") if d.strip()])
    ap.add_argument("--folio", type=int)
    ap.add_argument("--png", nargs="?", const="__defecto__")
    ap.add_argument("--sin-dia", action="store_true")
    ap.add_argument("--borradores", action="store_true")
    ap.add_argument("--sin-reconstrucciones", action="store_true",
                    help="con --libro: compone el libro sin la parte final aunque esté lista")
    ap.add_argument("--sin-compilar", action="store_true")
    args = ap.parse_args()
    if args.dias and args.semana is None:
        ap.error("--dias va con --semana")
    if args.dias:
        malos = [d for d in args.dias if not re.fullmatch(rf"{args.semana}\.\d", d)]
        if malos:
            ap.error(f"días que no son de la semana {args.semana}: {', '.join(malos)}")
    if args.sin_reconstrucciones and not args.libro:
        ap.error("--sin-reconstrucciones va con --libro")
    if args.png == "__defecto__":
        args.png = (C.SALIDA / "previa" / args.item) if args.item else \
            (C.SALIDA / "previa" / "reconstrucciones") if args.reconstrucciones else (C.SALIDA / "previa" / "png")
    sys.exit(construir(args))


if __name__ == "__main__":
    main()
