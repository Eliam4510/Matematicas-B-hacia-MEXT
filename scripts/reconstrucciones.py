"""Exámenes no publicados (2021, 2022, 2026 y 2027): lectura y validación de
contenido/reconstrucciones/reconstrucciones.csv, la fuente de datos de la parte final del libro.

El CSV se edita a mano. Mismo formato que los de datos/: UTF-8 con BOM, una fila por problema, en el
orden (año, sección, pregunta), que es el orden del libro (R1, R2, …). Columnas:

  id              R<año>-<sección>-<pregunta> (corta) o R<año>-<sección> (larga): «R2026-1-3», «R2027-2».
  numero          R1, R2, … consecutivos en el orden del archivo (número impreso de la pieza).
  anio            año del examen; uno de comun.ANIOS_RECONSTRUIDOS.
  seccion         «Corta» si el id lleva pregunta; «Larga» si no.
  problema        «1-(3)» (corta) o «2» (larga), coherente con el id.
  cita            «MEXT 2026 · Sección 1 · Pregunta 3» / «MEXT 2027 · Sección 2» (= cita(id)).
  cita_breve      «2026 · 1-(3)» / «2027 · 2» (= cita_breve(id)).
  supuestos       «sí» si la pieza lleva \\NotaReconstruccion (se supuso o se corrigió algo del texto de la
                  fuente); «no» si no. Obligatorio «sí» si cambios_fuente no está vacío.
  cambios_fuente  diferencias entre el enunciado impreso y el texto de la fuente, separadas por «<br>»;
                  vacío si el enunciado se imprime tal como se conservó.
  tema, subtema   tema (uno de los de build.TEMA_COLOR) y sub-tema, no vacíos.
  herramienta     código de la Herramienta principal (datos/herramientas.csv) o vacío.
  similares       ids de oficiales afines (datos/problemas.csv), separados por espacios; puede ir vacío.
  dificultad      entero de 1 a 5.
  t_obj, t_techo  minutos objetivo y límite, con t_obj < t_techo.
  puntos          puntaje de la pieza si la fuente lo da; vacío = «sin puntaje conocido».
  casillas        número de casillas distintas = número de elementos de «clave».
  orden_libre     grupos de casillas cuyos valores pueden escribirse en cualquier orden: los números de
                  casilla de un grupo separados por espacios y los grupos por « ; » («1 2», «4 5 ; 7 8»);
                  vacío si el orden de la clave es el único.
  enunciado       texto en inglés que se imprime, con el formato de la columna «enunciado» de
                  datos/problemas.csv: sin el rótulo de la sección ni el del inciso de una corta; fórmulas
                  en \\( \\) y \\[ \\]; casillas \\boxed{\\phantom{000}} (o \\boxed{\\text{①}}, … si una casilla
                  se repite en el texto); «<br>» como salto de renglón y «<br><br>» entre párrafos; los
                  incisos de una larga como «(1) …».
  respuesta       clave completa, una casilla por renglón: «① \\(2\\)<br>② \\(-\\dfrac{1}{3}\\)».
  clave           valores de las casillas en su orden, separados por « | », como en datos/problemas.csv.
  clave_fuente    procedencia de la clave (texto fijo).
  fuente          procedencia del enunciado (texto neutro).

validar() comprueba todas estas reglas y que ningún id ni ningún (año, problema) coincide con un oficial.
"""
import math
import re

import comun as C

CSV = C.RECONSTRUCCIONES / "reconstrucciones.csv"
CAMPOS = ["id", "numero", "anio", "seccion", "problema", "cita", "cita_breve", "supuestos", "cambios_fuente",
          "tema", "subtema", "herramienta", "similares", "dificultad", "t_obj", "t_techo", "puntos", "casillas",
          "orden_libre", "enunciado", "respuesta", "clave", "clave_fuente", "fuente"]
ID = re.compile(r"R(\d{4})-(\d+)(?:-(\d+))?")
CLAVE_FUENTE = "clave consensuada de la reconstrucción"
FUENTE = "reconstrucción de aspirantes, de acceso libre"


def partes(rid):
    """'R2026-1-3' -> (2026, 1, 3);  'R2027-2' -> (2027, 2, None)."""
    m = ID.fullmatch(rid or "")
    if not m:
        raise ValueError(f"id de reconstrucción mal formado: {rid}")
    return int(m.group(1)), int(m.group(2)), (int(m.group(3)) if m.group(3) else None)


def problema(rid):
    """'R2026-1-3' -> '1-(3)';  'R2027-2' -> '2'."""
    _, sec, preg = partes(rid)
    return f"{sec}-({preg})" if preg is not None else f"{sec}"


def cita(rid):
    """Cita impresa: 'MEXT 2026 · Sección 1 · Pregunta 3', 'MEXT 2027 · Sección 2'."""
    anio, sec, preg = partes(rid)
    return f"MEXT {anio} · Sección {sec} · Pregunta {preg}" if preg is not None else f"MEXT {anio} · Sección {sec}"


def cita_breve(rid):
    """'R2026-1-3' -> '2026 · 1-(3)';  'R2027-2' -> '2027 · 2'."""
    anio, _, _ = partes(rid)
    return f"{anio} · {problema(rid)}"


def leer():
    """Filas en el orden del archivo; [] si el CSV no existe. ValueError si faltan columnas."""
    if not CSV.exists():
        return []
    filas = C.leer_csv(CSV)
    falta = [c for c in CAMPOS if filas and c not in filas[0]]
    if falta:
        raise ValueError(f"reconstrucciones.csv: faltan las columnas {', '.join(falta)}")
    return filas


def por_id():
    return {r["id"]: r for r in leer()}


def clave(fila):
    """Lista de casillas (texto LaTeX) de la columna «clave»."""
    return [s.strip() for s in fila["clave"].split(" | ")] if fila["clave"].strip() else []


def orden_libre(fila):
    """Grupos de casillas de orden libre: [[1, 2], [4, 5]]; [] si no hay."""
    return [[int(n) for n in g.split()] for g in fila["orden_libre"].split(";") if g.strip()]


def _numero(s):
    try:
        x = float(s)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def validar():
    """Lista de errores (vacía si el CSV es coherente): reglas del docstring del módulo."""
    from build import TEMA_COLOR

    try:
        filas = leer()
    except ValueError as e:
        return [str(e)]
    if not filas:
        return [f"{CSV.relative_to(C.LIBRO).as_posix()} no existe o está vacío"]
    oficiales = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
    herramientas = {r["codigo"] for r in C.leer_csv(C.DATOS / "herramientas.csv")}
    ocupados = {(r["anio"], r["problema"]) for r in oficiales.values()}
    errores, vistos, claves_orden = [], set(), []

    for k, f in enumerate(filas, start=1):
        rid = f["id"]
        err = lambda msg: errores.append(f"{rid or f'fila {k}'}: {msg}")
        try:
            anio, sec, preg = partes(rid)
        except ValueError as e:
            err(str(e))
            continue
        if rid in vistos:
            err("id repetido")
        vistos.add(rid)
        claves_orden.append((anio, sec, preg or 0))
        if rid in oficiales or f"B{rid[1:]}" in oficiales or (str(anio), problema(rid)) in ocupados:
            err("coincide con un oficial de datos/problemas.csv")

        if f["numero"] != f"R{k}":
            err(f"numero «{f['numero']}»: en esta posición del archivo va «R{k}»")
        if f["anio"] != str(anio) or anio not in C.ANIOS_RECONSTRUIDOS:
            err(f"anio «{f['anio']}»: debe ser {anio} y uno de {C.ANIOS_RECONSTRUIDOS}")
        seccion = "Corta" if preg is not None else "Larga"
        if f["seccion"] != seccion:
            err(f"seccion «{f['seccion']}»: el id indica «{seccion}»")
        if f["problema"] != problema(rid):
            err(f"problema «{f['problema']}»: el id indica «{problema(rid)}»")
        if f["cita"] != cita(rid):
            err(f"cita «{f['cita']}»: debe ser «{cita(rid)}»")
        if f["cita_breve"] != cita_breve(rid):
            err(f"cita_breve «{f['cita_breve']}»: debe ser «{cita_breve(rid)}»")

        if f["supuestos"] not in ("sí", "no"):
            err(f"supuestos «{f['supuestos']}»: debe ser «sí» o «no»")
        if f["cambios_fuente"].strip() and f["supuestos"] != "sí":
            err("tiene cambios_fuente y supuestos no es «sí» (toda corrección lleva nota)")

        if not f["tema"].strip() or not f["subtema"].strip():
            err("tema y subtema no pueden ir vacíos")
        elif f["tema"] not in TEMA_COLOR:
            err(f"tema «{f['tema']}» desconocido (temas: {', '.join(TEMA_COLOR)})")
        if f["herramienta"] and f["herramienta"] not in herramientas:
            err(f"herramienta «{f['herramienta']}» no está en datos/herramientas.csv")
        for s in f["similares"].split():
            if s not in oficiales:
                err(f"similar «{s}» no es un oficial de datos/problemas.csv")

        if f["dificultad"] not in [str(n) for n in range(1, 6)]:
            err(f"dificultad «{f['dificultad']}»: entero de 1 a 5")
        t_obj, t_techo = _numero(f["t_obj"]), _numero(f["t_techo"])
        if t_obj is None or t_techo is None or not 0 < t_obj < t_techo:
            err(f"tiempos «{f['t_obj']}», «{f['t_techo']}»: números con 0 < t_obj < t_techo")
        if f["puntos"].strip() and _numero(f["puntos"]) is None:
            err(f"puntos «{f['puntos']}»: número o vacío")

        cas = clave(f)
        if not f["casillas"].isdigit() or int(f["casillas"]) != len(cas) or not cas:
            err(f"casillas «{f['casillas']}»: debe ser el número de elementos de la clave ({len(cas)})")
        if any(not c for c in cas):
            err("clave con una casilla vacía")
        try:
            grupos = orden_libre(f)
        except ValueError:
            err(f"orden_libre «{f['orden_libre']}»: grupos de números de casilla separados por « ; »")
            grupos = []
        planos = [n for g in grupos for n in g]
        if any(len(g) < 2 for g in grupos) or len(planos) != len(set(planos)) \
                or any(not 1 <= n <= len(cas) for n in planos):
            err(f"orden_libre «{f['orden_libre']}»: grupos de dos o más casillas distintas, entre 1 y {len(cas)}")

        enun = f["enunciado"]
        if not enun.strip():
            err("enunciado vacío")
        elif re.search(r"\\casilla|\$", enun):
            err(r"enunciado: usa \( \) y \boxed{…}, no $ ni \casilla (formato de datos/problemas.csv)")
        else:
            cajas = re.findall(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}", enun)
            rotulos = {c for c in cajas if "phantom" not in c}
            if len(cajas) < len(cas) or (rotulos and len(rotulos) != len(cas)):
                err(f"enunciado: {len(cajas)} casillas \\boxed ({len(rotulos)} rotuladas) para {len(cas)} en la clave")

        extraida = [C.normalizar_tex(v) for v in C.extraer_clave(f["respuesta"])]
        if extraida != [C.normalizar_tex(v) for v in cas]:
            err("respuesta y clave no dicen lo mismo (casillas extraídas de «respuesta» ≠ «clave»)")
        if f["clave_fuente"] != CLAVE_FUENTE:
            err(f"clave_fuente: debe ser «{CLAVE_FUENTE}»")
        if not f["fuente"].strip():
            err("fuente vacía")

    if claves_orden != sorted(claves_orden):
        errores.append("las filas no están en el orden (año, sección, pregunta)")
    return errores


if __name__ == "__main__":
    C.consola_utf8()
    errores = validar()
    for e in errores:
        print(f"[FALLA] {e}")
    if not errores:
        print(f"[OK] {CSV.relative_to(C.LIBRO).as_posix()}: {len(leer())} reconstrucciones, sin errores")
    raise SystemExit(1 if errores else 0)
