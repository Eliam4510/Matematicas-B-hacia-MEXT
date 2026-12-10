"""Valores numéricos de las claves oficiales, para comprobar que una práctica no repite la respuesta de un oficial.

Uso en un verificar.py (ESTANDAR §4.5, requisito de las prácticas adicionales):

    from claves_oficiales import clave_de_algun_oficial
    V.ok(not clave_de_algun_oficial(sp.Rational(63, 16)), "la respuesta 63/16 no es la clave de ningún oficial")

`clave_de_algun_oficial(v)` devuelve los ids de los oficiales cuya clave completa es el número v (clave de una sola casilla,
leída de datos/problemas.csv, columna respuesta_oficial). `casilla_de_algun_oficial(v)` amplía a cualquier casilla de
cualquier clave: sirve de aviso, no de falla, porque los enteros pequeños aparecen como casilla suelta en muchos oficiales.

Reconstrucciones (contenido/reconstrucciones/reconstrucciones.csv): `clave_completa_ajena(valores)` devuelve los ids de
los oficiales y de las reconstrucciones (todas, también la de la propia pieza) cuya clave completa es la misma respuesta
que `valores`, comparada por valor casilla a casilla (en los grupos «orden_libre» de una reconstrucción, en cualquier
orden). La usa Item.clave_ajena de verif.py. `clave_de_alguna_reconstruccion(v)` es el análogo de clave_de_algun_oficial,
y `practicas_del_cuerpo_con_clave_r()` lista las prácticas del cuerpo cuya respuesta impresa coincide con la clave de una
reconstrucción (aviso, no falla: el cuerpo no se cambia por la parte final).
"""
import re
from functools import lru_cache

import sympy as sp

import comun as C
import latexsym as L


def _simple(linea):
    """Número exacto que es la casilla entera, o None si no es un número simple (intervalos, pares, expresiones con letras)."""
    s = re.sub(r"Puntuaci.n.*", "", linea).strip()
    s = s.replace(r"\(", "").replace(r"\)", "").strip()
    s = re.sub(r"\((?:tambi.n|el |es decir|la desv)[^)]*\)", "", s).strip()
    s = re.sub(r"^[①-⑨]\s*", "", s)
    s = re.sub(r"^\([0-9]\)\s*", "", s)
    s = re.sub(r"^[A-I]\s*=\s*", "", s).strip()
    t = s.replace(r"\dfrac", "").replace(r"\frac", "").replace("−", "-")
    t = re.sub(r"\\sqrt\{(\d+)\}", r"sqrt(\1)", t)
    t = re.sub(r"\{(-?[^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", t)
    t = t.replace(r"\pi", "pi").replace(" ", "")
    t = re.sub(r"(\d)(sqrt|pi)", r"\1*\2", t)
    try:
        v = sp.sympify(t, rational=True)
    except Exception:
        return None
    if not isinstance(v, sp.Basic) or v.free_symbols:
        return None
    return sp.nsimplify(v)


@lru_cache(maxsize=1)
def _tablas():
    unica, cualquiera = {}, {}
    for fila in C.leer_csv(C.DATOS / "problemas.csv"):
        lineas = [x for x in fila["respuesta_oficial"].split("<br>") if x.strip() and not x.strip().startswith("Puntuaci")]
        valores = [_simple(x) for x in lineas]
        for v in valores:
            if v is not None:
                cualquiera.setdefault(v, []).append(fila["id"])
        if len(lineas) == 1 and valores[0] is not None:
            unica.setdefault(valores[0], []).append(fila["id"])
    return unica, cualquiera


def clave_de_algun_oficial(valor):
    """Ids de los oficiales cuya clave de una sola casilla es exactamente `valor` (lista vacía si ninguno)."""
    return list(_tablas()[0].get(sp.nsimplify(sp.sympify(valor)), []))


def casilla_de_algun_oficial(valor):
    """Ids de los oficiales con alguna casilla igual a `valor` (aviso informativo)."""
    return list(_tablas()[1].get(sp.nsimplify(sp.sympify(valor)), []))


# ---------------------------------------------------------------------------------------------
# Claves completas (oficiales y reconstrucciones), comparadas por valor
# ---------------------------------------------------------------------------------------------
def _texto(s):
    return ("tex", re.sub(r"\s+", "", C.normalizar_tex(s)))


def _sin_supuestos(e):
    """Símbolos sin supuestos, para que x (real) de verificar.py y x de la clave se comparen como el mismo."""
    try:
        return e.xreplace({s: sp.Symbol(s.name) for s in e.free_symbols})
    except Exception:
        return e


def valor_comparable(x):
    """Forma comparable de una casilla: expresión SymPy (se compara por valor) o ("tex", texto normalizado) si es una
    cadena que no se lee como expresión (por ejemplo «2:3», «yes», un intervalo). Un conjunto {a, b} (respuesta «a or b»)
    da un frozenset."""
    if isinstance(x, (set, frozenset)):
        return frozenset(valor_comparable(v) for v in x)
    if isinstance(x, str):
        s = C.normalizar_tex(x.replace("$", "")).strip()
        if not s:
            return _texto(x)
        try:
            return _sin_supuestos(L.a_sympy(s, {}))
        except Exception:
            return _texto(x)
    try:
        e = sp.sympify(x)
    except Exception:
        return _texto(str(x))
    if e.has(sp.Float):
        e = sp.nsimplify(e)
    return _sin_supuestos(e)


def es_texto(v):
    """La forma comparable es texto (no se pudo leer como expresión)."""
    return isinstance(v, tuple)


def iguales(a, b):
    """Dos formas comparables (de valor_comparable) son el mismo valor."""
    if isinstance(a, frozenset) or isinstance(b, frozenset):
        return (isinstance(a, frozenset) and isinstance(b, frozenset) and len(a) == len(b)
                and all(any(iguales(x, y) for y in b) for x in a))
    if es_texto(a) or es_texto(b):
        return a == b
    try:
        if a == b:
            return True
        d = a - b
        if d.is_number:
            return abs(complex(sp.N(d, 30))) < 1e-20
        return sp.simplify(d) == 0
    except Exception:
        return False


def coinciden(valores, clave, grupos=()):
    """`valores` y `clave` (tuplas de formas comparables) son la misma respuesta: casilla a casilla y en orden, salvo en
    los grupos de orden libre (números de casilla desde 1), donde vale cualquier permutación del grupo."""
    from itertools import permutations
    if len(valores) != len(clave):
        return False
    libres = {n - 1 for g in grupos for n in g}
    if any(i not in libres and not iguales(valores[i], clave[i]) for i in range(len(clave))):
        return False
    for g in grupos:
        idx = [n - 1 for n in g]
        if not any(all(iguales(valores[a], clave[b]) for a, b in zip(idx, perm)) for perm in permutations(idx)):
            return False
    return True


@lru_cache(maxsize=1)
def _claves_completas():
    """[(id, (casillas comparables…), grupos de orden libre)] de los oficiales (columna «clave» de datos/problemas.csv)
    y de las reconstrucciones (columna «clave» de reconstrucciones.csv)."""
    import reconstrucciones as R
    res = []
    for fila in C.leer_csv(C.DATOS / "problemas.csv"):
        cas = [s.strip() for s in fila["clave"].split(" | ") if s.strip()]
        if cas:
            res.append((fila["id"], tuple(valor_comparable(c) for c in cas), ()))
    for fila in R.leer():
        cas = R.clave(fila)
        if cas:
            try:
                grupos = tuple(tuple(g) for g in R.orden_libre(fila))
            except ValueError:
                grupos = ()
            res.append((fila["id"], tuple(valor_comparable(c) for c in cas), grupos))
    return res


def clave_completa_ajena(valores):
    """Ids cuya clave completa es la misma respuesta que `valores` (lista de casillas: expresiones, números, cadenas
    LaTeX o conjuntos), entre todos los oficiales y todas las reconstrucciones; si `valores` tiene una sola casilla,
    también los oficiales cuya clave de una sola casilla (columna respuesta_oficial) es ese número."""
    vals = tuple(valor_comparable(v) for v in valores)
    choques = [pid for pid, clave, grupos in _claves_completas() if coinciden(vals, clave, grupos)]
    if len(vals) == 1 and not es_texto(vals[0]) and not isinstance(vals[0], frozenset):
        try:
            choques += clave_de_algun_oficial(vals[0])
        except Exception:
            pass
    return list(dict.fromkeys(choques))


def clave_de_alguna_reconstruccion(valor):
    """Ids de las reconstrucciones cuya clave de una sola casilla es `valor` (lista vacía si ninguna)."""
    v = valor_comparable(valor)
    return [pid for pid, clave, _ in _claves_completas() if pid.startswith("R") and len(clave) == 1
            and iguales(v, clave[0])]


# ---------------------------------------------------------------------------------------------
# Respuestas impresas de las prácticas
# ---------------------------------------------------------------------------------------------
def _cierre(t, i):
    """t[i] == '{' → índice tras la llave que cierra (o len(t) si no cierra)."""
    prof, j = 0, i
    while j < len(t):
        if t[j] == "\\":
            j += 2
            continue
        if t[j] == "{":
            prof += 1
        elif t[j] == "}":
            prof -= 1
            if prof == 0:
                return j + 1
        j += 1
    return len(t)


def _argumento(t, i):
    """(contenido del grupo {…} que empieza en t[i] tras espacios, índice tras él) o (None, i)."""
    while i < len(t) and t[i] in " \t\n":
        i += 1
    if i >= len(t) or t[i] != "{":
        return None, i
    j = _cierre(t, i)
    return t[i + 1:j - 1], j


def valores_de_respuesta(bloque):
    """Casillas impresas (texto de cada \\Valor{n}{…}, sin «$») del primer \\Respuesta[…]{…} de un bloque de texto;
    None si el bloque no tiene \\Respuesta."""
    bloque = re.sub(r"(?<!\\)%[^\n]*", "", bloque)
    m = re.search(r"\\Respuesta(?![A-Za-z])", bloque)
    if not m:
        return None
    i = m.end()
    while i < len(bloque) and bloque[i] in " \t\n":
        i += 1
    if i < len(bloque) and bloque[i] == "[":
        prof = 0
        while i < len(bloque):
            prof += {"[": 1, "]": -1}.get(bloque[i], 0)
            i += 1
            if prof == 0:
                break
    cuerpo, _ = _argumento(bloque, i)
    if cuerpo is None:
        return None
    res = []
    for mv in re.finditer(r"\\Valor(?![A-Za-z])", cuerpo):
        _, j = _argumento(cuerpo, mv.end())
        val, _ = _argumento(cuerpo, j)
        if val is not None:
            res.append(val.replace("$", "").strip())
    return res


def respuestas_de_practicas(texto):
    """[(tipo, [casillas impresas])] de las SolucionPractica (y SolucionIntercalado) de un archivo de respuestas."""
    texto = re.sub(r"(?<!\\)%[^\n]*", "", texto)
    res = []
    for m in re.finditer(r"\\begin\{(SolucionPractica|SolucionIntercalado)\}\{(\w+)\}(.*?)\\end\{\1\}", texto, re.S):
        vals = valores_de_respuesta(m.group(3))
        if vals:
            res.append((m.group(2), vals))
    return res


def practicas_del_cuerpo_con_clave_r():
    """[(ruta relativa, tipo de práctica, casillas impresas, ids R)] de las prácticas de los oficiales y de los días 7 de
    las semanas 1–8 cuya respuesta impresa es la clave completa de alguna reconstrucción. Es un aviso: el cuerpo no
    remite a la parte final y no se cambia por ella."""
    reconstrucciones = [(pid, clave, grupos) for pid, clave, grupos in _claves_completas() if pid.startswith("R")]
    if not reconstrucciones:
        return []
    archivos = sorted(C.OFICIALES.glob("*/respuestas.tex"))
    archivos += [C.SEMANAS / f"semana_{n:02d}" / "respuestas_dia7.tex" for n in range(1, 9)]
    res = []
    for ruta in archivos:
        if not ruta.exists():
            continue
        for tipo, impresas in respuestas_de_practicas(ruta.read_text(encoding="utf-8")):
            vals = tuple(valor_comparable(v) for v in impresas)
            choques = [pid for pid, clave, grupos in reconstrucciones if coinciden(vals, clave, grupos)]
            if choques:
                res.append((ruta.relative_to(C.LIBRO).as_posix(), tipo, impresas, choques))
    return res
