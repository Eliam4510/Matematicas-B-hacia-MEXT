"""Verificación del Formulario (contenido/preliminares/formulario.tex).

Uso (desde libro/):  PYTHONIOENCODING=utf-8 python contenido/preliminares/verificar_formulario.py [-v]

Qué comprueba, entrada por entrada (\\FFormula, \\FTexto, \\FNota, \\FAtencion y FTabla):
  1. Automático: cada relación (=, <, >, ≤, ≥, ≠, ≈, ⇔) de las fórmulas se traduce a SymPy con
     scripts/latexsym.py, el mismo traductor que usa la verificación de los ítems del libro
     (\\FY separa fórmulas independientes de un mismo renglón). Además se leen del texto impreso
     las derivadas «(F)' = G», los límites «\\lim_{x \\to a} E = L» y las primitivas
     «\\int f\\,dx = F + C» (se derivan o se calculan con SymPy), y cada casilla de la tabla de
     valores trigonométricos. Una relación falsa es [FALLA]. Cada fórmula tiene 20 s: si SymPy
     no la cierra, queda sin interpretar y la cubre la comprobación explícita.
  2. Explícito: lo que el traductor no interpreta solo (identidades con ±, desigualdades con
     letras, conjuntos solución, límites, sumas finitas, geometría, conteo…) lleva debajo una o
     varias líneas «% verif: <expresión de Python/SymPy>» que deben valer True.
  3. Exento: «% verif-exento: motivo», solo para definiciones, notación y procedimientos.
  Una entrada que no queda verificada por 1, 2 o 3 es [FALLA] (cobertura total, como en §7).
Además: cada \\FRemite nombra una Herramienta que existe (contenido/herramientas/<código>/herramienta.tex).
Sale con código 1 si algo falla.
"""
import itertools
import math
import multiprocessing as mp
import random
import re
import sys
import time
from pathlib import Path

import sympy as sp

AQUI = Path(__file__).resolve().parent
LIBRO = AQUI.parents[1]
sys.path.insert(0, str(LIBRO / "scripts"))
import latexsym  # noqa: E402

Abs = sp.Abs

TEX = AQUI / "formulario.tex"
HERR = LIBRO / "contenido" / "herramientas"
VERBOSO = "-v" in sys.argv

# ---------------------------------------------------------------------------------------------
# Espacio de nombres de las líneas «% verif:»
# ---------------------------------------------------------------------------------------------
NS = {"sp": sp, "Abs": sp.Abs, "itertools": itertools, "math": math}
for _n in "a b c d e f g h k l m n p q r s t u v w x y z M N".split():
    NS[_n] = sp.Symbol(_n, real=True)
for _n in "a b c d e f r M".split():
    NS[_n + "p"] = sp.Symbol(_n, positive=True)
for _n, _s in (("al", "alpha"), ("be", "beta"), ("ga", "gamma"), ("th", "theta")):
    NS[_n] = sp.Symbol(_s, real=True)
for _i in (1, 2, 3):
    for _l in "abc":
        NS[f"{_l}{_i}"] = sp.Symbol(f"{_l}_{_i}", real=True)

_RANGO_POR_DEFECTO = (0.3, 2.6)


def I(L, R, **rangos):
    """Identidad L = R: simplificación simbólica o, si SymPy no la cierra, igualdad a 30 cifras en
    12 puntos al azar (cada símbolo en su rango; por defecto, en (0.3, 2.6))."""
    D = L - R
    if isinstance(D, sp.MatrixBase):
        return all(I(di, 0, **rangos) for di in D)
    D = sp.sympify(D)
    if D == 0:
        return True
    libres = sorted(D.free_symbols, key=lambda s_: s_.name)
    rnd = random.Random(2027)
    for _ in range(12):
        sub = {}
        for s_ in libres:
            lo, hi = rangos.get(s_.name, _RANGO_POR_DEFECTO)
            sub[s_] = sp.Rational(round(rnd.uniform(lo, hi), 4)).limit_denominator(10000)
        val = complex(sp.N(D.subs(sub), 30))
        if not (abs(val) < 1e-20):
            return False
    return True


NS["I"] = I


# Ayudas de geometría y de conteo para las líneas «% verif:» (puntos como sp.Matrix)
def dist(P, Q):
    """Distancia entre dos puntos."""
    return sp.sqrt((P - Q).dot(P - Q))


def ang(V, U, W):
    """Ángulo UVW (en el vértice V), entre 0 y π."""
    return sp.acos((U - V).dot(W - V) / (dist(U, V) * dist(W, V)))


def area(P, Q, R):
    """Área del triángulo PQR (plano)."""
    return Abs((Q - P)[0] * (R - P)[1] - (Q - P)[1] * (R - P)[0]) / 2


def caminos(m_, n_):
    """Caminos mínimos en una cuadrícula m × n contados vértice a vértice: cada vértice suma
    los caminos que llegan a sus dos predecesores (izquierda y abajo)."""
    N_ = [[1] * (n_ + 1) for _ in range(m_ + 1)]
    for i_ in range(1, m_ + 1):
        for j_ in range(1, n_ + 1):
            N_[i_][j_] = N_[i_ - 1][j_] + N_[i_][j_ - 1]
    return N_[m_][n_]


def P2(u_, v_):
    return sp.Matrix([u_, v_])


NS.update(dist=dist, ang=ang, area=area, caminos=caminos, P2=P2)


# ---------------------------------------------------------------------------------------------
# Lectura del .tex
# ---------------------------------------------------------------------------------------------
def grupo(texto, i, abre="{", cierra="}"):
    """Devuelve (contenido, índice tras el cierre) del grupo que empieza en texto[i] == abre.
    Para «[…]», el cierre es el primer «]» fuera de llaves."""
    assert texto[i] == abre, texto[i:i + 20]
    llaves, j = 0, i + 1
    while j < len(texto):
        ch = texto[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "{":
            llaves += 1
        elif ch == "}":
            if abre == "{" and llaves == 0:
                return texto[i + 1:j], j + 1
            llaves -= 1
        elif ch == cierra and abre != "{" and llaves == 0:
            return texto[i + 1:j], j + 1
        j += 1
    raise ValueError("grupo sin cerrar: " + texto[i:i + 40])


def segmentos_math(texto):
    """Fórmulas en línea $…$ de un texto."""
    return [m.group(1) for m in re.finditer(r"(?<!\\)\$(.+?)(?<!\\)\$", texto)]


def entradas(lineas):
    """[(n.º de línea, tipo, condición, contenido, [verif], exento)]"""
    res, i = [], 0
    while i < len(lineas):
        ln = lineas[i].strip()
        m = re.match(r"\\(FFormula|FTexto|FNota|FAtencion)(?![A-Za-z])\*?", ln)
        tabla = ln.startswith(r"\begin{FTabla}")
        if not (m or tabla):
            i += 1
            continue
        ini = i
        if tabla:
            cuerpo = []
            while not lineas[i].strip().startswith(r"\end{FTabla}"):
                cuerpo.append(lineas[i])
                i += 1
            tipo, cond, cont = "FTabla", "", "\n".join(cuerpo)
        else:
            tipo = m.group(1)
            k = m.end()
            cond = ""
            if k < len(ln) and ln[k] == "[":
                cond, k = grupo(ln, k, "[", "]")
            cont, k = grupo(ln, k)
        i += 1
        verifs, exento = [], None
        while i < len(lineas) and lineas[i].lstrip().startswith("% verif"):
            com = lineas[i].strip()
            if com.startswith("% verif-exento:"):
                exento = com.split(":", 1)[1].strip()
            elif com.startswith("% verif:"):
                verifs.append((i + 1, com.split(":", 1)[1].strip()))
            else:
                raise ValueError(f"línea {i + 1}: comentario de verificación no reconocido")
            i += 1
        res.append((ini + 1, tipo, cond, cont, verifs, exento))
    return res


# ---------------------------------------------------------------------------------------------
# Comprobación automática con límite de tiempo
# ---------------------------------------------------------------------------------------------
LIMITE_AUTO = 20          # segundos por fórmula


def _relaciones(f):
    try:
        rels, _ = latexsym.relaciones_de(f, {})
    except Exception as e:                              # el traductor no entiende la fórmula
        rels = [("sin", f"{f[:60]}  [{type(e).__name__}]")]
    return rels + _lectura(f)


# Lectura del texto impreso de derivadas, límites y primitivas, que latexsym no compara por sí
# solo: así la comprobación queda atada a lo que se imprime, además de la «% verif:» explícita.
_X = latexsym.simbolo("x")
_RE_DERIVADA = re.compile(r"^\((.+)\)' = (.+)$")
_RE_LIMITE = re.compile(r"^\\lim_\{(\w) \\to ([^}]+)\}(.+?) = (.+)$")
_RE_PRIMITIVA = re.compile(r"^\\int (.+?)\\,dx = (.+) \+ C$")
_RE_PRIMITIVA_FRAC = re.compile(r"^\\int \\frac\{dx\}\{(.+)\} = (.+) \+ C$")


def _igual(L, R):
    """L = R como identidad: simplificación o, si no cierra, valores en puntos de (0.3, 1.4)."""
    return I(L, R, x=(0.3, 1.4))


def _generica(*es):
    """¿Aparece una función sin definir (f, g…)? Entonces no hay nada que calcular."""
    from sympy.core.function import AppliedUndef
    return any(e.atoms(AppliedUndef) or e.has(sp.Derivative) for e in es)


def _lectura(f):
    f = f.strip()
    try:
        m = _RE_DERIVADA.match(f)
        if m:
            L, R = latexsym.a_sympy(m.group(1)), latexsym.a_sympy(m.group(2))
            if _generica(L, R):
                return []
            return [("ok" if _igual(sp.diff(L, _X), R) else "falla", f"derivada impresa: {f[:60]}")]
        m = _RE_LIMITE.match(f)
        if m:
            v = latexsym.simbolo(m.group(1))
            punto = sp.oo if m.group(2).strip() == r"\infty" else latexsym.a_sympy(m.group(2))
            L, R = latexsym.a_sympy(m.group(3)), latexsym.a_sympy(m.group(4))
            if _generica(L, R):
                return []
            return [("ok" if sp.simplify(sp.limit(L, v, punto) - R) == 0 else "falla", f"límite impreso: {f[:60]}")]
        m = _RE_PRIMITIVA_FRAC.match(f)
        if m:
            L, R = 1 / latexsym.a_sympy(m.group(1)), latexsym.a_sympy(m.group(2))
            if _generica(L, R):
                return []
            return [("ok" if _igual(sp.diff(R, _X), L) else "falla", f"primitiva impresa: {f[:60]}")]
        m = _RE_PRIMITIVA.match(f)
        if m:
            L, R = latexsym.a_sympy(m.group(1)), latexsym.a_sympy(m.group(2))
            if _generica(L, R):
                return []
            return [("ok" if _igual(sp.diff(R, _X), L) else "falla", f"primitiva impresa: {f[:60]}")]
    except latexsym.NoSoportado:
        return []                                        # no se lee: queda la comprobación explícita
    return []


def tabla_trig(cuerpo):
    """Compara cada casilla de una tabla de valores trigonométricos con SymPy."""
    funciones = {r"\sin": sp.sin, r"\cos": sp.cos, r"\tan": sp.tan}
    filas = [[c.strip() for c in fila.split("&")] for fila in re.split(r"\\\\", cuerpo)
             if "&" in fila]
    filas = [[re.sub(r"\\hline|\\end\{FTabla\}|\\begin\{FTabla\}\{[^\n]*", "", c).strip() for c in fila]
             for fila in filas]
    angulos = [latexsym.a_sympy(c) for c in filas[0][1:]]
    res = []
    for fila in filas[1:]:
        nombre = fila[0].replace(r"\theta", "").strip()
        fn = funciones[nombre]
        for ang_, casilla in zip(angulos, fila[1:]):
            exacto = fn(ang_)
            if casilla in (r"\text{---}", "---"):
                ok = exacto == sp.zoo
            else:
                ok = sp.simplify(latexsym.a_sympy(casilla) - exacto) == 0
            res.append(("ok" if ok else "falla", f"{nombre}({ang_}) = {casilla}"))
    return res


class Auto:
    """Pasa cada fórmula a latexsym en un proceso aparte. Si SymPy no la cierra en LIMITE_AUTO
    segundos (p. ej., una suma con límite simbólico), la relación queda «sin» interpretar y la
    entrada tiene que cubrirse con «% verif:», como cualquier otra que el traductor no entiende."""

    def __init__(self):
        self.pool = None

    def relaciones(self, f):
        if self.pool is None:
            self.pool = mp.Pool(1)
        r = self.pool.apply_async(_relaciones, (f,))
        try:
            return r.get(LIMITE_AUTO)
        except mp.TimeoutError:
            self.pool.terminate()
            self.pool = None
            return [("sin", f"{f[:60]}  [más de {LIMITE_AUTO} s]")]

    def cerrar(self):
        if self.pool is not None:
            self.pool.terminate()


# ---------------------------------------------------------------------------------------------
def main():
    texto = TEX.read_text(encoding="utf-8")
    lineas = texto.splitlines()
    fallas, n_auto, n_expl, n_exentas, n_ent = [], 0, 0, 0, 0
    temas = [grupo(l.strip(), len(r"\FTema"))[0] for l in lineas if l.strip().startswith(r"\FTema{")]
    apartados = [grupo(l.strip(), len(r"\FApartado"))[0] for l in lineas if l.strip().startswith(r"\FApartado{")]

    auto = Auto()
    for (num, tipo, cond, cont, verifs, exento) in entradas(lineas):
        n_ent += 1
        t0 = time.perf_counter()
        if tipo == "FFormula":                          # \FY separa fórmulas de un mismo renglón
            maths = [m_.strip() for m_ in cont.split(r"\FY")]
        else:
            maths = [] if tipo == "FTabla" else segmentos_math(cont)
        ok_auto, falla_auto, sin_auto = [], [], []
        for f in maths:
            rels = auto.relaciones(f)
            for est, desc in rels:
                {"ok": ok_auto, "falla": falla_auto, "sin": sin_auto}[est].append(desc)
        if tipo == "FTabla":                            # cada casilla de la tabla, contra SymPy
            for est, desc in tabla_trig(cont):
                {"ok": ok_auto, "falla": falla_auto, "sin": sin_auto}[est].append(desc)
        n_auto += len(ok_auto)
        for d in falla_auto:
            fallas.append(f"línea {num}: relación falsa: {d}")
        ok_expl = True
        for (nl, codigo) in verifs:
            try:
                v = eval(codigo, dict(NS))
            except Exception as e:
                v = False
                fallas.append(f"línea {nl}: error al evaluar «{codigo[:70]}…»: {type(e).__name__}: {e}")
            else:
                if v is not True and v != sp.true:
                    fallas.append(f"línea {nl}: la comprobación no vale True: «{codigo[:90]}»")
            ok_expl = ok_expl and (v is True or v == sp.true)
            n_expl += 1
        if exento:
            n_exentas += 1
        cubierta = bool(verifs) or bool(exento) or (ok_auto and not sin_auto)
        if tipo in ("FNota", "FAtencion") and not maths and not verifs:
            cubierta = True                              # aviso en prosa, sin relaciones
        if not cubierta:
            fallas.append(f"línea {num}: {tipo} sin verificar ({'; '.join(sin_auto) or 'sin relaciones'})")
        if VERBOSO:
            marca = "OK " if cubierta and not falla_auto and ok_expl else "!! "
            print(f"{marca}{num:4d} {time.perf_counter() - t0:6.1f}s {tipo:<9} auto {len(ok_auto)}/{len(ok_auto) + len(sin_auto) + len(falla_auto)}"
                  f"  explícitas {len(verifs)}{'  exenta' if exento else ''}  {cont[:60]!r}", flush=True)

    auto.cerrar()

    # Remisiones a Herramientas
    codigos = re.findall(r"\\FRemite\{([^}]*)\}", texto)
    n_rem = 0
    for grupo_c in codigos:
        for cod in [c.strip() for c in grupo_c.split(",") if c.strip()]:
            n_rem += 1
            if not (HERR / cod / "herramienta.tex").exists():
                fallas.append(f"\\FRemite{{{cod}}}: la Herramienta no existe en contenido/herramientas/")

    print(f"Formulario: {len(temas)} temas, {len(apartados)} apartados, {n_ent} entradas, {n_rem} remisiones.")
    print(f"  relaciones verificadas solas (latexsym): {n_auto}")
    print(f"  comprobaciones explícitas (% verif):     {n_expl}")
    print(f"  entradas exentas (definición/procedimiento): {n_exentas}")
    if fallas:
        print(f"[FALLA] {len(fallas)} problema(s):")
        for f in fallas:
            print("  · " + f)
        sys.exit(1)
    print("[OK] Todo verificado.")


if __name__ == "__main__":
    main()
