"""Lint del contenido del libro (ESTANDAR.md §5, §6 y §9).

Revisa cada .tex de contenido/ salvo la Parte 0 (ver abajo) y señala:
  ERRORES (código de salida 1)
    · registro: tuteo, «Inténtalo», «Entiéndelo», «Tus cuentas», «Mi tiempo», usted, exclamaciones («¡», «!»);
    · tono: palabras infantiles o de relleno («obviamente», «es fácil ver», «súper», «genial»…);
    · jerga interna visible: códigos de sub-tema (CAL.TANGEN), ids (B2019-1-3), «S1–S4», «Ruta», «cara A/B»,
      «ficha», «barrera», «hueco», «TODO», «FIXME», «XXX», «???» y otros términos internos;
    · maquetación a mano: \\PaginaSemana y demás \\Pagina…, minipage, \\newpage, \\clearpage, \\pagebreak,
      \\vspace, \\hspace, \\vfill, \\hfill, \\noindent, \\setlength, \\fontsize, \\color, \\textcolor, \\makebox,
      \\raisebox, \\hangindent, «\\\\» fuera de fórmulas, páginas escritas a mano («p. 204», \\pag{…});
    · piezas que genera la clase (\\CabeceraProblema, \\FichaTecnica, \\EntradaPractica, \\Continuacion…);
    · notación: «sen», «∗»/\\ast;
    · API: macros con mayúscula inicial y entornos fuera de las fórmulas que no son de ESTANDAR.md §6;
    · anatomía: piezas obligatorias y su orden en cada archivo (enunciado, solución, práctica, respuestas,
      herramienta, para profundizar con \\Puente, día 7 y sus respuestas, semana.json);
    · reconstrucciones (contenido/reconstrucciones/<id>): solo la práctica gemela, sin «Para profundizar»,
      \\NotaReconstruccion como mucho una vez y entre el enunciado original y la traducción; \\NotaReconstruccion
      fuera de la parte final es macro fuera del API; ningún id «R2026-1-3» ni número «R17» escrito a mano;
      ninguna remisión a una reconstrucción (\\VerProblema{R…}, \\VerProfundizar{R…}, ni \\Cita{R…} salvo en la
      introducción de la parte): las reconstrucciones solo remiten al cuerpo y el cuerpo no remite a ellas.
  AVISOS (no bloquean): imperativos de tú en medio de frase, \\log sin base fuera del inglés, más de dos
    \\idea por archivo, casillas fuera del enunciado en inglés, «claramente», «trivial», «simplemente»,
    macros de texto en minúscula poco habituales.

Uso:  python scripts/lint.py                      (oficiales, herramientas, semanas, simulacros y reconstrucciones)
      python scripts/lint.py contenido/oficiales/B2019-1-3   (una carpeta o un archivo)

La Parte 0 (contenido/preliminares: formulario, introducción, «Cómo está organizado este libro» y símbolos)
queda fuera por omisión: usa macros propias y códigos de sub-tema que este lint no admite en el cuerpo.
El formulario se comprueba con contenido/preliminares/verificar_formulario.py; las demás páginas de la
Parte 0 no tienen comprobación automática de texto.
"""
import json
import re
import sys
from pathlib import Path

import comun as C

C.consola_utf8()

# ---------------------------------------------------------------------------------------------
# Reglas
# ---------------------------------------------------------------------------------------------
TUTEO = r"\b(?:tú|tu|tus|ti|contigo|tuyo|tuya|tuyos|tuyas|usted|ustedes|vosotros)\b"
TE = r"\bte\b"
FRASES_PROHIBIDAS = [r"Inténtalo", r"Entiéndelo", r"Tus cuentas", r"Mi tiempo", r"Mis trampas", r"Pregúntate", r"amiguit",
                     r"\bsúper\b", r"\bgenial\b", r"\bobviamente\b", r"es fácil ver", r"\bfacilísimo\b",
                     r"\bbuenos días\b", r"\bhola\b", r"\bvamos a\b", r"\bno te preocupes\b", r"\bánimo\b"]
IMPERATIVOS_TU = ("calcula", "resuelve", "usa", "aplica", "sustituye", "despeja", "factoriza", "deriva", "integra",
                  "halla", "encuentra", "piensa", "recuerda", "fíjate", "observa", "intenta", "comprueba", "verifica",
                  "escribe", "lee", "dibuja", "suma", "resta", "multiplica", "divide", "simplifica", "toma", "elige",
                  "considera", "imagina", "nota", "mira", "checa", "ojo", "ve", "haz", "pon", "di", "sal")
AMBIGUOS_SUSTANTIVO = {"suma", "resta", "nota", "toma", "ojo", "di", "ve", "sal"}
JERGA = [(r"\b[A-Z]{2,4}\.[A-Z0-9]{2,}\b", "código de sub-tema"), (r"\bB20\d\d-\d", "id interno"),
         (r"\bR20\d\d-\d", "id interno"),
         (r"\[B \d{4}", "cita interna «[B …]»"), (r"\bS[1-4]\b", "«S1–S4»"), (r"\bRuta\b", "«Ruta»"),
         (r"\bR[12]\b", "«R1/R2»"), (r"\bcara [AB]\b", "«cara A/B»"), (r"\bfichas?\b", "«ficha» (el término es «Herramienta»)"),
         (r"\bbarrera\b", "«barrera»"), (r"\bhueco\b", "«hueco»"), (r"\bagentes?\b", "«agente»"), (r"\bpiloto\b", "«piloto»"),
         (r"\bD\d{1,2}\b", "código interno"), (r"\bTeoría necesaria\b", "pieza que el libro no tiene"),
         (r"\bIdea clave\b", "pieza que el libro no tiene"), (r"\bFundamento\b", "pieza que el libro no tiene"),
         (r"\bSolución breve\b", "pieza que el libro no tiene"),
         (r"\bVentana\b", "pieza que el libro no tiene"), (r"\bverif\b", "marca de verificación"),
         (r"TODO|FIXME|XXX|\?\?\?", "marca de trabajo pendiente")]
MAQUETACION = [r"\\Pagina[A-Z][A-Za-z]*", r"\\begin\{minipage\}", r"\\newpage\b", r"\\clearpage\b", r"\\cleardoublepage\b",
               r"\\pagebreak\b", r"\\enlargethispage\b", r"\\vspace\b", r"\\hspace\b", r"\\vfill\b", r"\\hfill\b",
               r"\\noindent\b", r"\\setlength\b", r"\\fontsize\b", r"\\selectfont\b", r"\\color\b", r"\\textcolor\b",
               r"\\makebox\b", r"\\raisebox\b", r"\\hangindent\b", r"\\rule\b", r"\\kern\b", r"\\pag\{", r"\\enlace\{",
               r"\\multicols\b", r"\\begin\{multicols\}", r"\\begin\{tabular", r"\\begin\{center\}", r"\\centering\b"]
GENERADAS = [r"\\CabeceraProblema\b", r"\\CabeceraDia\b", r"\\FichaTecnica\b", r"\\EntradaPractica\b",
             r"\\EntradaRespuesta\b", r"\\Continuacion\b", r"\\PieDePagina\b", r"\\Desarrollo\b", r"\\PlanDia\b",
             r"\\Tarea\b", r"\\Portadilla\b", r"\\RespuestaSol\b", r"\\Herramienta\{", r"\\Practica\b(?!\})",
             r"\\Discusion\b(?!\})", r"\\ParaProfundizar\{", r"\\AlDorso\b", r"\\LineaRegistro\b", r"\\Semana\{", r"\\Dia\{"]
NO_IMPRESOS = ("VerHerramienta", "VerProblema", "VerProfundizar", "VerDia", "Cita", "label", "ref", "pageref",
               "FiguraLateral", "Figura", "input", "include")

# Prácticas (ESTANDAR.md §4.5 y §6.4): las tres de siempre y las nuevas, opcionales, siempre en este orden
PRACTICAS_FIJAS = [("gemela", r"\Gemela"), ("variacion", r"\Variacion"), ("transferencia", r"\Transferencia")]
PRACTICAS_NUEVAS = [("combinada", r"\Combinada"), ("inversa", r"\Inversa"), ("intencion", r"\Intencion")]


def practicas_nuevas_de(fuente_practica):
    """Tipos de las prácticas nuevas que trae practica.tex (sin comentarios), en el orden fijo."""
    sin_coment = re.sub(r"(?<!\\)%.*", "", fuente_practica)
    return [tipo for tipo, mk in PRACTICAS_NUEVAS if re.search(re.escape(mk) + r"(?![A-Za-z])", sin_coment)]


def tipos_respuestas_de(fuente_respuestas):
    """Tipos de las SolucionPractica de respuestas.tex (sin comentarios), en su orden."""
    sin_coment = re.sub(r"(?<!\\)%.*", "", fuente_respuestas)
    return re.findall(r"\\begin\{SolucionPractica\}\{(\w+)\}", sin_coment)


AVISOS_PALABRAS = [r"\bclaramente\b", r"\btrivial\b", r"\bsimplemente\b"]

# API de contenido (ESTANDAR.md §6). Fuera de las fórmulas solo valen estas macros con mayúscula inicial y
# estos entornos; las minúsculas permitidas en el texto son las de API_MINUSCULAS. Una macro nueva se añade
# a la vez aquí, en ESTANDAR.md §6 y en la clase.
API_MACROS = {
    "NumExamen", "Inciso", "Vocab", "NotaEnunciado", "FiguraLateral", "Figura", "Parte", "Respuesta", "Valor",
    "Apartado", "TituloMetodo", "Error", "DondeError", "Comprobacion", "Regla", "F", "Fsolo", "M", "Ini", "Sig",
    "SigA", "FinDemostracion", "Gemela", "Variacion", "Transferencia", "Combinada", "Inversa", "Intencion", "Puente", "Subtema", "NotaBreve", "Pista",
    "SiSeObtuvo", "Cita", "VerProblema", "VerHerramienta", "VerProfundizar", "VerDia", "Tachado", "Entrada",
    "Subtitulo", "Esencial", "Intercalado",
}
API_ENTORNOS = {
    "EnunciadoOriginal", "Traduccion", "Vocabulario", "Estrategia", "Solucion", "Discusion", "MetodoDirecto",
    "Trampa", "LoQueTeLlevas", "Cuenta", "Practica", "VozExamen", "Herramienta", "Resultado", "Demostracion",
    "CuandoSirve", "CuandoNoSirve", "ParaProfundizar", "Formula", "SolucionPractica", "Lista", "LoEsencial",
    "Mixto", "SolucionIntercalado",
}
MAQUETACION_NOMBRES = {"newpage", "clearpage", "cleardoublepage", "pagebreak", "enlargethispage", "vspace", "hspace",
                       "vfill", "hfill", "noindent", "setlength", "fontsize", "selectfont", "color", "textcolor",
                       "makebox", "raisebox", "hangindent", "rule", "kern", "pag", "enlace", "multicols", "centering"}
API_MINUSCULAS = {"casilla", "cnum", "idea", "ingles", "textbf", "textit", "emph", "newline", "item", "begin", "end",
                  "label", "ref", "pageref", "input", "ldots", "dots", "quad", "qquad", "enspace", "thinspace",
                  "nobreakspace", "frac", "tfrac", "dfrac"}


# ---------------------------------------------------------------------------------------------
# Utilidades: blanquear trozos conservando los saltos de línea (para no perder los números de línea)
# ---------------------------------------------------------------------------------------------
def blanco(s):
    return "".join("\n" if c == "\n" else " " for c in s)


def sin_comentarios(t):
    return re.sub(r"(?<!\\)%[^\n]*", lambda m: blanco(m.group()), t)


def cierre_llave(t, i):
    """t[i] == '{' → índice de la llave que cierra."""
    prof = 0
    j = i
    while j < len(t):
        c = t[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return j
        j += 1
    return len(t) - 1


def quitar_mates(t):
    """Blanquea las fórmulas: $…$, \\(…\\), \\[…\\], \\M{…}, \\Ini[..]{..}{..}, \\Sig{…}, \\SigA{…}."""
    out = list(t)
    i = 0
    n = len(t)
    def tapar(a, b):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "
    while i < n:
        if t.startswith("\\[", i):
            j = t.find("\\]", i + 2)
            j = n - 2 if j < 0 else j
            tapar(i, j + 2)
            i = j + 2
            continue
        if t.startswith("\\(", i):
            j = t.find("\\)", i + 2)
            j = n - 2 if j < 0 else j
            tapar(i, j + 2)
            i = j + 2
            continue
        m = re.match(r"\\(SigA|Sig|M|Ini)(?![A-Za-z])", t[i:])
        if m:
            j = i + len(m.group(0))
            if m.group(1) == "Ini":
                if j < n and t[j] == "[":
                    j = t.find("]", j) + 1
                for _ in range(2):
                    while j < n and t[j] in " \n":
                        j += 1
                    if j < n and t[j] == "{":
                        j = cierre_llave(t, j) + 1
            else:
                while j < n and t[j] in " \n":
                    j += 1
                if j < n and t[j] == "{":
                    j = cierre_llave(t, j) + 1
            tapar(i, j)
            i = j
            continue
        if t[i] == "$" and (i == 0 or t[i - 1] != "\\"):
            doble = t.startswith("$$", i)
            k = i + (2 if doble else 1)
            while k < n and not (t[k] == "$" and t[k - 1] != "\\"):
                k += 1
            fin = k + (2 if doble else 1)
            tapar(i, min(fin, n))
            i = fin
            continue
        i += 1
    return "".join(out)


def mates(t):
    """Lista de (línea, fórmula) para las reglas de notación."""
    res = []
    for m in re.finditer(r"(?<!\\)\$(.+?)(?<!\\)\$|\\\[(.+?)\\\]|\\\((.+?)\\\)", t, re.S):
        f = next(g for g in m.groups() if g is not None)
        res.append((t.count("\n", 0, m.start()) + 1, f))
    for m in re.finditer(r"\\(?:M|Sig|SigA)\{", t):
        j = cierre_llave(t, m.end() - 1)
        res.append((t.count("\n", 0, m.start()) + 1, t[m.end():j]))
    return res


def bloques(t, entorno):
    return [(m.start(), m.end()) for m in re.finditer(r"\\begin\{%s\}.*?\\end\{%s\}" % (entorno, entorno), t, re.S)]


def texto_impreso_es(t):
    """Texto en español que se imprime: sin comentarios, sin inglés, sin fórmulas, sin argumentos no impresos."""
    t = sin_comentarios(t)
    for env in ("VozExamen", "EnunciadoOriginal"):
        for a, b in bloques(t, env):
            t = t[:a] + blanco(t[a:b]) + t[b:]
    t = quitar_mates(t)
    # argumentos que no se imprimen
    for cmd in NO_IMPRESOS:
        for m in list(re.finditer(r"\\%s(?![A-Za-z])\s*(\[[^\]]*\])?\s*\{" % cmd, t)):
            a = m.start()
            b = cierre_llave(t, m.end() - 1) + 1
            if cmd == "FiguraLateral" or cmd == "Figura":   # el pie [ … ] sí se imprime
                pie = m.group(1) or ""
                t = t[:a] + blanco(t[a:a + len(m.group(0)) - len(pie) - 1]) + pie + blanco(t[a + len(m.group(0)) - 1:b]) + t[b:]
            else:
                t = t[:a] + blanco(t[a:b]) + t[b:]
    t = re.sub(r"\\(?:begin|end)\{[A-Za-z]+\}(?:\{(?:gemela|variacion|transferencia|combinada|inversa|intencion)\})?", lambda m: blanco(m.group()), t)
    t = re.sub(r"\\[A-Za-z]+\*?", lambda m: blanco(m.group()), t)
    t = t.replace("{", " ").replace("}", " ")
    return t


# ---------------------------------------------------------------------------------------------
# Revisión de un archivo
# ---------------------------------------------------------------------------------------------
class Informe:
    def __init__(self):
        self.errores, self.avisos = [], []

    def error(self, ruta, linea, msg):
        self.errores.append(f"{ruta}:{linea}: {msg}")

    def aviso(self, ruta, linea, msg):
        self.avisos.append(f"{ruta}:{linea}: {msg}")


def linea_de(t, pos):
    return t.count("\n", 0, pos) + 1


def revisar_tex(ruta, inf):
    crudo = ruta.read_text(encoding="utf-8")
    rel = ruta.relative_to(C.LIBRO).as_posix()
    fuente = sin_comentarios(crudo)
    simulacro = ruta.parent.parent == C.SIMULACROS
    examen_sim = simulacro and ruta.name == "examen.tex"
    if examen_sim:
        imp = blanco(crudo)
    else:
        imp = texto_impreso_es(crudo)
    macros, entornos = API_MACROS, API_ENTORNOS
    if simulacro:
        macros = macros | {"ProblemaSim", "PreguntaSim", "FiguraSim", "SolSim", "IdeaSim", "TrampaSim",
                           "PautaSim", "RepasoSim"}
    elif ruta.parent == C.SEMANAS / "semana_09":
        macros = macros | {"TituloSimulacros", "FilaRegistroSim"}
        entornos = entornos | {"RegistroSim", "PlanSemanaSim"}
    reconstruccion = ruta.parent.parent == C.RECONSTRUCCIONES      # archivo de una pieza R (no la introducción)
    if reconstruccion:
        macros = macros | {"NotaReconstruccion"}
    # remisiones a una reconstrucción: ninguna (solo la introducción de la parte puede citarlas con \Cita)
    intro_parte = ruta == C.RECONSTRUCCIONES / "introduccion.tex"
    for m in re.finditer(r"\\(VerProblema|VerProfundizar|Cita)\s*(?:\[[^\]]*\])?\s*\{\s*(R[^}]*)\}", fuente):
        if m.group(1) == "Cita" and intro_parte:
            continue
        inf.error(rel, linea_de(fuente, m.start()), f"remisión a una reconstrucción: «{m.group()}» (las "
                  "reconstrucciones solo remiten al cuerpo del libro y el cuerpo no remite a ellas)")

    # registro y tono
    for m in re.finditer(TUTEO, imp, re.I):
        inf.error(rel, linea_de(imp, m.start()), f"tuteo/usted: «{m.group()}»")
    for m in re.finditer(TE, imp, re.I):
        contexto = imp[max(0, m.start() - 8):m.end() + 8]
        if "que te llevas" not in contexto.lower():
            inf.error(rel, linea_de(imp, m.start()), "tuteo: «te»")
    for pat in FRASES_PROHIBIDAS:
        for m in re.finditer(pat, imp, re.I):
            inf.error(rel, linea_de(imp, m.start()), f"registro: «{m.group()}»")
    for m in re.finditer(r"[¡!]", imp):
        inf.error(rel, linea_de(imp, m.start()), "exclamación")
    for m in re.finditer(r"(?:^|[.:;?!¡]\s*|\n\s*)(%s)\b(\s*\S*)" % "|".join(w.capitalize() for w in IMPERATIVOS_TU), imp):
        # «Suma de raíces», «Nota: …», «Toma y daca»: sustantivos, no imperativos
        sig = m.group(2).strip().lower()
        if m.group(1).lower() in AMBIGUOS_SUSTANTIVO and (sig in ("de", "del", "y", "e", "o") or sig[:1] in ":.,;"):
            continue
        inf.error(rel, linea_de(imp, m.start(1)), f"imperativo de tú al inicio de frase: «{m.group(1)}» (usar infinitivo o 1.ª plural)")
    for m in re.finditer(r"(?<!\bse )(?<!\bque )(?<!\blo )(?<!\bla )\b(%s)\b" % "|".join(IMPERATIVOS_TU[:20]), imp):
        inf.aviso(rel, linea_de(imp, m.start(1)), f"posible imperativo de tú: «{m.group(1)}»")
    for pat in AVISOS_PALABRAS:
        for m in re.finditer(pat, imp, re.I):
            inf.aviso(rel, linea_de(imp, m.start()), f"tono: «{m.group()}»")
    # jerga visible (en todo lo impreso, también el inglés)
    imp_todo = re.sub(r"\\(?:begin|end)\{[A-Za-z]+\}", lambda m: blanco(m.group()), sin_comentarios(crudo))
    for cmd in NO_IMPRESOS:
        imp_todo = re.sub(r"\\%s(?![A-Za-z])\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}" % cmd, lambda m: blanco(m.group()), imp_todo)
    imp_todo = re.sub(r"\\[A-Za-z]+", lambda m: blanco(m.group()), imp_todo)
    imp_todo_sin_mates = quitar_mates(imp_todo)
    for pat, que in JERGA:
        fuente_busqueda = imp if que in ("«S1–S4»", "«R1/R2»", "código interno") else imp_todo_sin_mates
        for m in re.finditer(pat, fuente_busqueda):
            inf.error(rel, linea_de(fuente_busqueda, m.start()), f"jerga interna visible ({que}): «{m.group()}»")
    if reconstruccion:
        # el número de la pieza (R1 … R29) lo pone la clase; escrito a mano sería una remisión sin enlace
        for m in re.finditer(r"\bR\d{1,2}\b", imp):
            inf.error(rel, linea_de(imp, m.start()), f"número de reconstrucción escrito a mano: «{m.group()}»")
    for m in re.finditer(r"\bpp?\.\s*~?\s*\d+", imp):
        inf.error(rel, linea_de(imp, m.start()), f"página escrita a mano: «{m.group()}» (usar \\VerProblema, \\VerHerramienta…)")
    # maquetación a mano y piezas generadas
    for pat in MAQUETACION:
        for m in re.finditer(pat, fuente):
            inf.error(rel, linea_de(fuente, m.start()), f"maquetación a mano: «{m.group()}» (la decide la clase)")
    for pat in GENERADAS:
        for m in re.finditer(pat, fuente):
            inf.error(rel, linea_de(fuente, m.start()), f"pieza que genera la clase: «{m.group()}»")
    sin_m = quitar_mates(fuente)
    for m in re.finditer(r"\\\\", sin_m):
        inf.error(rel, linea_de(sin_m, m.start()), "salto de línea «\\\\» fuera de una fórmula (usar \\newline solo dentro de \\F)")
    # API: fuera de las fórmulas solo valen los entornos y macros de ESTANDAR.md §6
    for m in re.finditer(r"\\begin\{([A-Za-z*]+)\}", sin_m):
        if m.group(1) not in entornos and m.group(1) not in ("minipage", "multicols", "center", "tabular", "tabular*"):
            inf.error(rel, linea_de(sin_m, m.start()), f"entorno fuera del API: «{m.group(1)}» (ESTANDAR.md §6)")
    ya_reportadas = {"CabeceraProblema", "CabeceraDia", "FichaTecnica", "EntradaPractica", "EntradaRespuesta",
                     "Continuacion", "PieDePagina", "Desarrollo", "PlanDia", "Tarea", "Portadilla", "RespuestaSol",
                     "AlDorso", "LineaRegistro", "Semana", "Dia", "Herramienta", "Practica", "Discusion",
                     "ParaProfundizar"}
    for m in re.finditer(r"\\([A-Za-z]+)", sin_m):
        nom = m.group(1)
        if nom[0].isupper():
            if nom not in macros and nom not in ya_reportadas and not nom.startswith("Pagina"):
                inf.error(rel, linea_de(sin_m, m.start()), f"macro fuera del API: «\\{nom}» (ESTANDAR.md §6)")
        elif nom not in API_MINUSCULAS and nom not in MAQUETACION_NOMBRES:
            inf.aviso(rel, linea_de(sin_m, m.start()), f"macro de texto poco habitual: «\\{nom}» (¿hace falta? ESTANDAR.md §6)")
    # notación
    for ln, f in mates(fuente):
        if re.search(r"\\(?:operatorname|mathrm)\{sen\}|\bsen\b", f):
            inf.error(rel, ln, "notación: «sen» (se escribe \\sin, como el examen)")
        if re.search(r"\\ast\b|∗", f):
            inf.error(rel, ln, "notación: «∗» (usar \\cdot o \\times)")
    eng = fuente if examen_sim else "".join(
        fuente[a:b] for env in ("VozExamen", "EnunciadoOriginal") for a, b in bloques(fuente, env)
    )
    for ln, f in mates(fuente):
        if re.search(r"\\log(?!_)", f) and f not in eng:
            inf.aviso(rel, ln, "notación: \\log sin base (usar \\ln o \\log_b)")
    if len(re.findall(r"\\idea\{", fuente)) > 2:
        inf.aviso(rel, 1, f"{len(re.findall(r'\\idea\{', fuente))} \\idea en el archivo (máximo uno por página)")
    fuera_ingles = "" if examen_sim else fuente
    for env in ("VozExamen", "EnunciadoOriginal"):
        for a, b in bloques(fuente, env):
            fuera_ingles = fuera_ingles[:a] + blanco(fuera_ingles[a:b]) + fuera_ingles[b:]
    for m in re.finditer(r"\\casilla\{", fuera_ingles):
        inf.aviso(rel, linea_de(fuera_ingles, m.start()), "\\casilla fuera del enunciado en inglés (en español va \\cnum)")
    # anatomía
    anatomia(ruta, fuente, rel, inf)


def orden(fuente, marcas):
    pos = []
    for mk in marcas:
        m = re.search(re.escape(mk), fuente)
        pos.append(m.start() if m else -1)
    return pos


def exige_orden(fuente, marcas, rel, inf, que):
    pos = orden(fuente, marcas)
    faltan = [mk for mk, p in zip(marcas, pos) if p < 0]
    for mk in faltan:
        inf.error(rel, 1, f"anatomía ({que}): falta «{mk}»")
    presentes = [p for p in pos if p >= 0]
    if presentes != sorted(presentes):
        inf.error(rel, 1, f"anatomía ({que}): el orden debe ser {' → '.join(marcas)}")


def _anatomia_solucion(fuente, rel, inf):
    """solucion.tex de un oficial o de una reconstrucción."""
    exige_orden(fuente, [r"\begin{Estrategia}", r"\begin{Solucion}", r"\Respuesta", r"\begin{Discusion}",
                         r"\begin{Trampa}", r"\begin{LoQueTeLlevas}"], rel, inf, "solución")
    for env in ("Estrategia", "Solucion", "Discusion", "Trampa", "LoQueTeLlevas"):
        if len(re.findall(r"\\begin\{%s\}" % env, fuente)) > 1:
            inf.error(rel, 1, f"anatomía: {env} aparece más de una vez")
    if r"\Valor{" not in fuente:
        inf.error(rel, 1, "anatomía: \\Respuesta sin \\Valor{n}{…} (casillas de la clave)")
    d = re.search(r"\\begin\{Discusion\}(.*?)\\end\{Discusion\}", fuente, re.S)
    if d and not re.search(r"\\Apartado\{", d.group(1)):
        inf.error(rel, 1, "anatomía: la Discusión necesita al menos un \\Apartado")
    tr = re.search(r"\\begin\{Trampa\}(.*?)\\end\{Trampa\}", fuente, re.S)
    if tr:
        exige_orden(tr.group(1), [r"\Error{", r"\DondeError{", r"\Comprobacion{"], rel, inf, "Trampa")
    lq = re.search(r"\\begin\{LoQueTeLlevas\}(.*?)\\end\{LoQueTeLlevas\}", fuente, re.S)
    if lq and not 1 <= len(re.findall(r"\\Regla\b", lq.group(1))) <= 3:
        inf.error(rel, 1, "anatomía: «Lo que te llevas» lleva de 1 a 3 \\Regla")


def _anatomia_soluciones_practica(fuente, rel, inf):
    """Cada SolucionPractica de respuestas.tex: 1–3 pistas, \\Respuesta y solución completa (Cuenta), en ese orden."""
    for m in re.finditer(r"\\begin\{SolucionPractica\}\{(\w+)\}(.*?)\\end\{SolucionPractica\}", fuente, re.S):
        cuerpo = m.group(2)
        n_p = len(re.findall(r"\\Pista\{", cuerpo))
        if not 1 <= n_p <= 3:
            inf.error(rel, linea_de(fuente, m.start()), f"respuestas ({m.group(1)}): {n_p} pistas (deben ser 1–3)")
        if len(re.findall(r"\\Respuesta\b", cuerpo)) != 1:
            inf.error(rel, linea_de(fuente, m.start()), f"respuestas ({m.group(1)}): falta \\Respuesta o está repetida")
        if r"\begin{Cuenta}" not in cuerpo:
            inf.error(rel, linea_de(fuente, m.start()), f"respuestas ({m.group(1)}): falta la solución completa (Cuenta)")
        exige_orden(cuerpo, [r"\Pista{", r"\Respuesta", r"\begin{Cuenta}"], rel, inf, f"respuestas ({m.group(1)})")


def _anatomia_reconstruccion(nombre, fuente, rel, inf):
    """Pieza R: como un oficial, pero solo con la gemela, sin «Para profundizar» y con \\NotaReconstruccion opcional
    entre el enunciado original y la traducción."""
    if nombre == "enunciado.tex":
        exige_orden(fuente, [r"\begin{EnunciadoOriginal}", r"\begin{Traduccion}", r"\begin{Vocabulario}"], rel, inf,
                    "enunciado")
        notas = [m.start() for m in re.finditer(r"\\NotaReconstruccion(?![A-Za-z])", fuente)]
        if len(notas) > 1:
            inf.error(rel, linea_de(fuente, notas[1]), "anatomía: \\NotaReconstruccion aparece más de una vez")
        fin_eo = fuente.find(r"\end{EnunciadoOriginal}")
        ini_tr = fuente.find(r"\begin{Traduccion}")
        for p in notas:
            if not (0 <= fin_eo < p and (ini_tr < 0 or p < ini_tr)):
                inf.error(rel, linea_de(fuente, p), "anatomía: \\NotaReconstruccion va entre \\end{EnunciadoOriginal} "
                                                    "y \\begin{Traduccion}")
    elif nombre == "solucion.tex":
        _anatomia_solucion(fuente, rel, inf)
    elif nombre == "practica.tex":
        exige_orden(fuente, [r"\begin{Practica}", r"\Gemela"], rel, inf, "práctica")
        if len(re.findall(r"\\Gemela(?![A-Za-z])", fuente)) != 1:
            inf.error(rel, 1, "anatomía: \\Gemela debe aparecer exactamente una vez")
        for _, mk in PRACTICAS_FIJAS[1:] + PRACTICAS_NUEVAS:
            if re.search(re.escape(mk) + r"(?![A-Za-z])", fuente):
                inf.error(rel, 1, f"anatomía: una reconstrucción solo lleva la gemela (sobra {mk})")
    elif nombre == "respuestas.tex":
        tipos = tipos_respuestas_de(fuente)
        if tipos != ["gemela"]:
            inf.error(rel, 1, "anatomía (respuestas): una reconstrucción lleva exactamente una "
                              f"SolucionPractica{{gemela}} y ninguna otra (hay: {', '.join(tipos) or 'ninguna'})")
        _anatomia_soluciones_practica(fuente, rel, inf)
    elif nombre == "profundizar.tex":
        inf.error(rel, 1, "anatomía: las reconstrucciones no llevan «Para profundizar»")


def anatomia(ruta, fuente, rel, inf):
    nombre = ruta.name
    carpeta = ruta.parent.parent.name
    if ruta.parent.parent == C.RECONSTRUCCIONES:
        _anatomia_reconstruccion(nombre, fuente, rel, inf)
    elif carpeta == "oficiales" or ruta.parent.parent.name == "oficiales":
        if nombre == "enunciado.tex":
            exige_orden(fuente, [r"\begin{EnunciadoOriginal}", r"\begin{Traduccion}", r"\begin{Vocabulario}"], rel, inf, "enunciado")
        elif nombre == "solucion.tex":
            _anatomia_solucion(fuente, rel, inf)
        elif nombre == "practica.tex":
            exige_orden(fuente, [r"\begin{Practica}", r"\Gemela", r"\Variacion", r"\Transferencia"], rel, inf, "práctica")
            for mk in (r"\Gemela", r"\Variacion", r"\Transferencia"):
                if len(re.findall(re.escape(mk) + r"\b", fuente)) != 1:
                    inf.error(rel, 1, f"anatomía: {mk} debe aparecer exactamente una vez")
            # prácticas nuevas: opcionales, como mucho una de cada tipo, tras la transferencia y en orden
            presentes = [mk for _, mk in PRACTICAS_NUEVAS if re.search(re.escape(mk) + r"\b", fuente)]
            for mk in presentes:
                if len(re.findall(re.escape(mk) + r"\b", fuente)) != 1:
                    inf.error(rel, 1, f"anatomía: {mk} aparece más de una vez")
            if presentes:
                exige_orden(fuente, [r"\Transferencia"] + presentes, rel, inf, "práctica")
        elif nombre == "respuestas.tex":
            exige_orden(fuente, [r"\begin{SolucionPractica}{gemela}", r"\begin{SolucionPractica}{variacion}",
                                 r"\begin{SolucionPractica}{transferencia}"], rel, inf, "respuestas")
            tipos = tipos_respuestas_de(fuente)
            validos = [tp for tp, _ in PRACTICAS_FIJAS + PRACTICAS_NUEVAS]
            for tp in sorted(set(tipos)):
                if tp not in validos:
                    inf.error(rel, 1, f"anatomía (respuestas): tipo de SolucionPractica desconocido «{tp}» "
                                      f"(valen {', '.join(validos)})")
                elif tipos.count(tp) > 1:
                    inf.error(rel, 1, f"anatomía (respuestas): SolucionPractica{{{tp}}} aparece más de una vez")
            conocidos = [tp for tp in tipos if tp in validos]
            if conocidos != sorted(conocidos, key=validos.index):
                inf.error(rel, 1, "anatomía (respuestas): el orden debe ser " + " → ".join(validos)
                          + " (de las tres últimas, solo las que existan)")
            _anatomia_soluciones_practica(fuente, rel, inf)
        elif nombre == "profundizar.tex":
            m = re.search(r"\\begin\{ParaProfundizar\}\{[^}]*\}\s*(\\[A-Za-z]+)", fuente)
            if not m or m.group(1) != r"\Puente":
                inf.error(rel, 1, "anatomía: «Para profundizar» empieza con \\Puente{…} (frase que la une con el problema)")
    elif carpeta == "herramientas":
        if nombre == "herramienta.tex":
            exige_orden(fuente, [r"\begin{Herramienta}", r"\begin{Resultado}", r"\begin{Demostracion}",
                                 r"\begin{CuandoSirve}", r"\begin{CuandoNoSirve}", r"\end{Herramienta}"], rel, inf, "herramienta")
    elif carpeta == "semanas":
        if nombre == "dia7.tex":
            exige_orden(fuente, [r"\begin{LoEsencial}", r"\begin{Mixto}"], rel, inf, "día 7")
            le = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", fuente, re.S)
            if le and not 8 <= len(re.findall(r"\\Esencial\{", le.group(1))) <= 12:
                inf.error(rel, 1, "anatomía (día 7): «Lo esencial de la semana» lleva de 8 a 12 \\Esencial")
            mx = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", fuente, re.S)
            if mx and len(re.findall(r"\\Intercalado\{", mx.group(1))) != 4:
                inf.error(rel, 1, "anatomía (día 7): el mixto lleva exactamente 4 \\Intercalado (los 2 en frío los pone la clase)")
        elif nombre == "respuestas_dia7.tex":
            nums = re.findall(r"\\begin\{SolucionIntercalado\}\{(\d+)\}", fuente)
            if nums != ["1", "2", "3", "4"]:
                inf.error(rel, 1, "anatomía (respuestas del día 7): SolucionIntercalado {1} a {4}, en orden")
            for m in re.finditer(r"\\begin\{SolucionIntercalado\}\{(\d+)\}(.*?)\\end\{SolucionIntercalado\}", fuente, re.S):
                cuerpo = m.group(2)
                if not 1 <= len(re.findall(r"\\Pista\{", cuerpo)) <= 3:
                    inf.error(rel, linea_de(fuente, m.start()), f"respuestas del día 7 ({m.group(1)}): deben ser 1–3 pistas")
                exige_orden(cuerpo, [r"\Pista{", r"\Respuesta", r"\begin{Cuenta}"], rel, inf, f"respuestas del día 7 ({m.group(1)})")


def revisar_semana(carpeta, inf):
    """Una semana está en producción cuando tiene dia7.tex; sin él solo se valida semana.json."""
    rel = carpeta.relative_to(C.LIBRO).as_posix()
    js = carpeta / "semana.json"
    datos = None
    if js.exists():
        try:
            datos = json.loads(js.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            inf.error(rel + "/semana.json", e.lineno, f"JSON no válido: {e.msg}")
    if not (carpeta / "dia7.tex").exists():
        return
    for r in ("semana.json", "dia7.tex", "respuestas_dia7.tex", "verificar.py"):
        if not (carpeta / r).exists():
            inf.error(rel, 0, f"falta {r}")
    if datos is not None:
        for campo in ("titulo", "lema", "presentacion"):
            if not str(datos.get(campo, "")).strip():
                inf.error(rel + "/semana.json", 1, f"falta «{campo}»")
        if len(str(datos.get("titulo", "")).split()) > 6:
            inf.error(rel + "/semana.json", 1, "el título de la semana tiene más de 6 palabras")
        texto = " ".join(str(datos.get(c, "")) for c in ("titulo", "lema", "presentacion"))
        for pat, que in JERGA:
            for m in re.finditer(pat, texto):
                inf.error(rel + "/semana.json", 1, f"jerga interna visible ({que}): «{m.group()}»")
        if re.search(r"[¡!]", texto) or re.search(TUTEO, texto, re.I):
            inf.error(rel + "/semana.json", 1, "registro: exclamaciones o tuteo")


def revisar_carpeta_item(carpeta, inf):
    rel = carpeta.relative_to(C.LIBRO).as_posix()
    tipo = carpeta.parent.name
    if tipo == "semanas":
        revisar_semana(carpeta, inf)
        return
    req = (["enunciado.tex", "solucion.tex", "practica.tex", "respuestas.tex", "meta.json", "verificar.py"]
           if tipo in ("oficiales", "reconstrucciones") else
           ["examen.tex", "soluciones.tex", "meta.json", "verificar.py"] if tipo == "simulacros" else
           ["herramienta.tex", "meta.json", "verificar.py"])
    for r in req:
        if not (carpeta / r).exists():
            inf.error(rel, 0, f"falta {r}")
    if tipo == "oficiales" and (carpeta / "practica.tex").exists() and (carpeta / "respuestas.tex").exists():
        nuevas_p = practicas_nuevas_de((carpeta / "practica.tex").read_text(encoding="utf-8"))
        tipos_r = tipos_respuestas_de((carpeta / "respuestas.tex").read_text(encoding="utf-8"))
        nuevas_r = [tp for tp, _ in PRACTICAS_NUEVAS if tp in tipos_r]
        if nuevas_p != nuevas_r:
            inf.error(rel, 0, f"prácticas nuevas: practica.tex trae [{', '.join(nuevas_p)}] y respuestas.tex "
                              f"[{', '.join(nuevas_r)}]; deben ser las mismas")
    if (carpeta / "meta.json").exists():
        try:
            json.loads((carpeta / "meta.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            inf.error(rel + "/meta.json", e.lineno, f"JSON no válido: {e.msg}")


def objetivos(args):
    if args:
        rutas = [Path(a).resolve() for a in args]
    else:
        rutas = [C.CONTENIDO / sub for sub in ("oficiales", "herramientas", "semanas", "simulacros", "reconstrucciones")]
    tex, carpetas = [], []
    subs = ("oficiales", "herramientas", "semanas", "simulacros", "reconstrucciones")
    for r in rutas:
        if r.is_file():
            tex.append(r)
        else:
            tex += sorted(r.rglob("*.tex"))
            for sub in subs:
                carpetas += [c for c in sorted(r.rglob("*")) if c.is_dir() and c.parent.name == sub]
            if r.parent.name in subs:
                carpetas.append(r)
    tex = [t for t in tex if "figuras" not in t.parts]
    return tex, sorted(set(carpetas))


def main(args=None):
    args = sys.argv[1:] if args is None else args
    tex, carpetas = objetivos(args)
    inf = Informe()
    for c in carpetas:
        revisar_carpeta_item(c, inf)
    for t in tex:
        revisar_tex(t, inf)
    for a in inf.avisos:
        print(f"[AVISO] {a}")
    for e in inf.errores:
        print(f"[FALLA] {e}")
    print(f"\nLint: {len(tex)} archivos .tex, {len(carpetas)} ítems · {len(inf.errores)} errores · {len(inf.avisos)} avisos")
    if inf.errores:
        sys.exit(1)
    print("[OK] lint en verde")


if __name__ == "__main__":
    main()
