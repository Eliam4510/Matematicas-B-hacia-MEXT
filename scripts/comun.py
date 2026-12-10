"""Rutas, lectura y escritura de CSV y utilidades compartidas por los scripts del libro.

Solo biblioteca estándar (sin pandas). Todos los CSV se leen con utf-8-sig y se escriben en utf-8
con BOM, para que Excel los abra bien y csv.DictReader los lea igual.
"""
import csv
import json
import re
import sys
from pathlib import Path

LIBRO = Path(__file__).resolve().parents[1]              # carpeta del repositorio
MATEMATICAS = LIBRO.parent                               # carpeta superior: corpus y tablas de planificación (solo datos.py)
PLANEACION = MATEMATICAS / "planeacion"
DATOS_PLAN = PLANEACION / "datos"
DATOS = LIBRO / "datos"
CONTENIDO = LIBRO / "contenido"
OFICIALES = CONTENIDO / "oficiales"
HERRAMIENTAS = CONTENIDO / "herramientas"
SEMANAS = CONTENIDO / "semanas"
SIMULACROS = CONTENIDO / "simulacros"      # semana 9: los scripts no imprimen su contenido
RECONSTRUCCIONES = CONTENIDO / "reconstrucciones"   # parte final: exámenes no publicados reconstruidos
SALIDA = LIBRO / "salida"

# Fuentes de solo lectura
MATH_B = MATEMATICAS / "Matematicas_B" / "Math_B.CSV"
MATH_B_ANALISIS = MATEMATICAS / "Matematicas_B" / "Math_B_analisis.CSV"
OFICIAL_2023_2025 = DATOS_PLAN / "Math_B_2023_2025_oficial.CSV"
ANALISIS_2023_2025 = DATOS_PLAN / "Math_B_analisis_2023_2025_oficial.CSV"
CORPUS = DATOS_PLAN / "corpus_oficial_B.csv"
PLAN_DIAS = DATOS_PLAN / "plan_9sem_B.csv"
PLAN_ITEMS = DATOS_PLAN / "plan_9sem_B_items.csv"

ANIOS_OFICIALES = list(range(2006, 2011)) + list(range(2012, 2021)) + [2023, 2024, 2025]
ANIOS_RECONSTRUIDOS = [2021, 2022, 2026, 2027]


def consola_utf8():
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except Exception:
            pass


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def escribir_csv(ruta, filas, campos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        for f in filas:
            w.writerow({k: f.get(k, "") for k in campos})


def leer_json(ruta, defecto=None):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return defecto


def id_de(anio, problema):
    """(2019, '1-(3)') -> 'B2019-1-3';  (2012, '2') -> 'B2012-2'."""
    m = re.fullmatch(r"(\d+)-\((\d+)\)", problema.strip())
    if m:
        return f"B{anio}-{m.group(1)}-{m.group(2)}"
    return f"B{anio}-{problema.strip()}"


def partes_id(pid):
    m = re.fullmatch(r"B(\d{4})-(\d+)(?:-(\d+))?", pid)
    if not m:
        raise ValueError(f"id de oficial mal formado: {pid}")
    return int(m.group(1)), int(m.group(2)), (int(m.group(3)) if m.group(3) else None)


def cita_libro(pid):
    """Cita impresa: 'MEXT 2019 · Sección 1 · Pregunta 3', 'MEXT 2012 · Sección 2', 'MEXT 2010 · Problema 3'."""
    anio, sec, preg = partes_id(pid)
    if preg is not None:
        return f"MEXT {anio} · Sección {sec} · Pregunta {preg}"
    if anio == 2010:
        return f"MEXT {anio} · Problema {sec}"
    return f"MEXT {anio} · Sección {sec}"


def cita_breve(pid):
    """'B2016-1-1' -> '2016 · 1-(1)';  'B2012-2' -> '2012 · 2'."""
    anio, sec, preg = partes_id(pid)
    return f"{anio} · {sec}-({preg})" if preg is not None else f"{anio} · {sec}"


# ---------------------------------------------------------------------------------------------
# Clave oficial: extracción de las casillas desde el campo Answer de los CSV maestros
# ---------------------------------------------------------------------------------------------
_CIRC = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"


_NOTAS = ("también", "tambien", "es decir", "el límite", "la desviación", "equivalente", "i.e.", "o sea", "nota")


def _quitar_notas(linea):
    """Quita los paréntesis de comentario «(también se acepta: \\(…\\))», respetando \\( \\)."""
    salida, i = [], 0
    while i < len(linea):
        if linea[i] == "(" and (i == 0 or linea[i - 1] != "\\") and \
                linea[i + 1:i + 30].lower().startswith(_NOTAS):
            nivel, j = 0, i
            while j < len(linea):
                if linea[j] == "(" and linea[j - 1] != "\\":
                    nivel += 1
                elif linea[j] == ")" and linea[j - 1] != "\\":
                    nivel -= 1
                    if nivel == 0:
                        break
                j += 1
            i = j + 1
            continue
        salida.append(linea[i])
        i += 1
    return "".join(salida)


def _limpiar_valor(s):
    s = s.strip().strip(",;.").strip()
    s = re.sub(r"\s*(?:<|>|\\le|\\ge)\s*$", "", s)
    s = re.sub(r"^\\\((.*)\\\)$", r"\1", s, flags=re.S).strip()
    s = s.replace(r"\(", "").replace(r"\)", "")
    return re.sub(r"\s+", " ", s).strip()


def extraer_clave(answer):
    """Lista de casillas (texto LaTeX, sin delimitadores) en el orden de la clave.

    Mejor esfuerzo: separa por <br>, quita las líneas de puntuación y los comentarios entre
    paréntesis («(es decir, …)», «(también se acepta …)», notas tras doble espacio) y corta en
    las etiquetas ①…⑳, «A =», «(i)». Las etiquetas de inciso «(1)» se descartan. Si la extracción
    no sirve para un problema, verificar.py pasa la lista correcta con V.clave(..., oficial=[...]):
    cada elemento debe aparecer literalmente en la clave oficial.
    """
    casillas = []
    for linea in re.split(r"<br\s*/?>", answer or ""):
        linea = linea.strip()
        if not linea or re.match(r"(?i)puntuaci[oó]n", linea):
            continue
        if linea.startswith("(") and not re.match(r"\((?:\d+|i|ii|iii|iv|v|vi)\)", linea):
            continue                                            # línea de comentario: «(① y ② pueden ir en cualquier orden)»
        linea = re.sub(r"\s{2,}\(.*$", "", linea)               # nota tras doble espacio: «A = 1  (t = e)»
        linea = re.sub(r"\s+", " ", _quitar_notas(linea))
        linea = re.sub(r"^\(\d+\)\s*", "", linea)              # etiqueta de inciso «(1)»
        trozos = re.split(r"(?:^|\s|,\s*)(?:[%s]|\((?:i|ii|iii|iv|v|vi|vii|viii)\)|\b[A-Z]\s*=)\s*" % _CIRC, linea)
        trozos = [t for t in (_limpiar_valor(t) for t in trozos) if t]
        if not trozos:
            continue
        casillas.extend(trozos)
    return casillas


def normalizar_tex(s):
    """Normaliza LaTeX para comparar textos: sin espacios, sin \\left/\\right, \\dfrac = \\frac."""
    s = s or ""
    s = s.replace(r"\(", "").replace(r"\)", "")
    s = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|big|Big|displaystyle|,|;|!|:)", "", s)
    s = re.sub(r"\\[dt]frac", r"\\frac", s)
    s = s.replace("−", "-")
    return re.sub(r"\s+", "", s)
