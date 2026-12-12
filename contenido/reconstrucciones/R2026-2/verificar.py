"""Verificación de R20 · MEXT 2026 · Sección 2 (R2026-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con las distancias calculadas por proyección ortogonal sobre la recta (no con la fórmula de la
     solución) y con la ecuación de la casilla 5 escrita desde el polinomio calculado;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (valor absoluto, «±», ramas,
     derivadas, vectores), cada una con su cálculo;
  3. la Discusión (familia con k cualquiera y sus casos k = 4 y k = 2, vértice, eje, propiedad de la
     tangente como bisectriz, derivación implícita y su punto excluido), la Trampa, las reglas de «Lo que te
     llevas» en el caso general con un contraejemplo de cada hipótesis, y las citas;
  4. la práctica gemela, leída de practica.tex: misma estructura, respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex;
  5. las coordenadas de la figura.

Uso:  python contenido/reconstrucciones/R2026-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
R = sp.Rational
x, y, k = V.simbolos("x y k")
xp = sp.Symbol("xp", positive=True)          # abscisa positiva (ramas del lugar)
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
SOL = "solucion"


def cubre(archivo, cond, msg, *fragmentos):
    """Comprobación explícita que cubre los renglones que contienen cada fragmento."""
    return V.ok(cond, msg, en=[(archivo, f) for f in fragmentos])


# =============================================================================================
# Modelo: distancias calculadas por proyección ortogonal (independiente de la fórmula |ax + by + c|/√(a² + b²))
# =============================================================================================
def d2_punto(P, Q):
    return sp.expand((P[0] - Q[0])**2 + (P[1] - Q[1])**2)


def pie(P, a_, b_, c_):
    """Pie de la perpendicular desde P a la recta a_ x + b_ y + c_ = 0."""
    t = sp.S(a_ * P[0] + b_ * P[1] + c_) / sp.S(a_**2 + b_**2)
    return (P[0] - t * a_, P[1] - t * b_)


def d2_recta(P, a_, b_, c_):
    """Cuadrado de la distancia de P a la recta, como |P − pie|²."""
    return sp.simplify(d2_punto(P, pie(P, a_, b_, c_)))


def datos(tex):
    """A, P de (1) y la cota de k leídos de un enunciado («A(1, 1)», «P = (2, 0)», «k < 2» o «less than $4$»)."""
    a = re.search(r"\\mathrm\{A\}\((-?\d+), (-?\d+)\)", tex)
    p = re.search(r"Given \$\\mathrm\{P\} = \((-?\d+), (-?\d+)\)\$", tex)
    c = re.search(r"For \$k < (-?\d+)\$", tex) or re.search(r"less than \$(-?\d+)\$", tex)
    return ((int(a.group(1)), int(a.group(2))), (int(p.group(1)), int(p.group(2))), int(c.group(1)))


def estudio(A, P0, cota):
    """Todo el problema con foco A, recta x + y = k, punto P0 de (1) y la cota de k de (2)."""
    ks = sorted(sp.solve(sp.Eq(d2_punto(P0, A), d2_recta(P0, 1, 1, -k)), k))   # cuadrados: distancias ≥ 0
    menores = [kk for kk in ks if kk < cota]
    k0 = menores[0]
    ys = sorted(sp.solve(sp.Eq(d2_punto((P0[0], y), A), d2_recta((P0[0], y), 1, 1, -k0)), y))
    lugar = sp.expand(2 * (d2_punto((x, y), A) - d2_recta((x, y), 1, 1, -k0)))
    ramas = sp.solve(lugar.subs(x, xp), y)
    y4 = ys[-1]
    rama = [r_ for r_ in ramas if sp.simplify(r_.subs(xp, P0[0]) - y4) == 0]
    otra = [r_ for r_ in ramas if r_ not in rama]
    pend = sp.nsimplify(sp.simplify(sp.diff(rama[0], xp).subs(xp, P0[0])))
    Fx, Fy = sp.diff(lugar, x), sp.diff(lugar, y)
    pend_impl = sp.simplify(-Fx / Fy).subs({x: P0[0], y: y4})
    return dict(ks=ks, menores=menores, k0=k0, ys=ys, lugar=lugar, ramas=ramas, rama=rama, otra=otra,
                pend=pend, pend_impl=pend_impl, y4=y4)


def tex_ecuacion(poli):
    """Casilla de ecuación: el polinomio en orden graduado (x², xy, y², x, y, 1) igualado a 0."""
    return sp.latex(poli, order="grlex") + " = 0"


def ec_nota(tex):
    """Ecuación «$L = R$» de la nota de \\Respuesta[…] de un bloque, como L − R (forma escrita en la nota)."""
    from sympy.parsing.sympy_parser import (parse_expr, standard_transformations,
                                            implicit_multiplication_application, convert_xor)
    nota = re.search(r"\\Respuesta\[(.*?)\]\{\\Valor", tex, re.S)
    ecs = re.findall(r"\$([^$]*=[^$]*)\$", nota.group(1)) if nota else []
    if not ecs:
        return "(la \\Respuesta no lleva nota con una ecuación)", None
    ec = ecs[-1]
    tr = standard_transformations + (implicit_multiplication_application, convert_xor)
    lado_i, lado_d = (parse_expr(s_.strip(), local_dict={"x": x, "y": y}, transformations=tr) for s_ in ec.split("="))
    return ec, sp.expand(lado_i - lado_d)


def multiplo_no_nulo(p_, q_):
    """p_ es un múltiplo constante no nulo de q_ (misma curva p_ = 0 y q_ = 0)."""
    cociente = sp.cancel(p_ / q_)
    return cociente != 0 and not cociente.free_symbols


def cruz(u_, v_):
    """Producto vectorial de dos vectores del plano: 0 si y solo si son paralelos."""
    return sp.expand(u_[0] * v_[1] - u_[1] * v_[0])


enun = (CARPETA / "enunciado.tex").read_text(encoding="utf-8")
A0, P0, COTA = datos(enun)
E = estudio(A0, P0, COTA)
F = E["lugar"]
# primer miembro de l («the line given by $x + y = k$»): sus coeficientes dan la normal de l
LIN = sp.sympify(re.search(r"the line given by \$(.+?) = k\$", enun).group(1), locals={"x": x, "y": y})
NL = sp.Matrix([LIN.coeff(x), LIN.coeff(y)])


def dir_l(k_):
    """Dirección de l: k_ = LIN, diferencia de sus puntos de abscisas 0 y 1."""
    y0_, y1_ = sp.solve(LIN.subs(x, 0) - k_, y)[0], sp.solve(LIN.subs(x, 1) - k_, y)[0]
    return sp.Matrix([1, y1_ - y0_])


V.ok((A0, P0, COTA) == ((1, 1), (2, 0), 2) and LIN == x + y,
     "datos leídos del enunciado: A(1, 1), l: x + y = k, P = (2, 0) en (1) y la cota k < 2 de (2)")
V.ok(NL == sp.Matrix([1, 1]) and dir_l(0) == dir_l(k) == sp.Matrix([1, -1]) and NL.dot(dir_l(k)) == 0,
     "l: x + y = k tiene normal (1, 1) (sus coeficientes) y dirección (1, −1) (dos de sus puntos), perpendiculares, "
     "para todo k")
# la fórmula de la distancia (GEO.BISEC) coincide con la proyección ortogonal, para todo punto y todo k
V.ok(sp.simplify(d2_recta((x, y), 1, 1, -k) - (x + y - k)**2 / 2) == 0,
     "distancia a x + y = k por proyección ortogonal: d² = (x + y − k)²/2 para todo (x, y) y todo k")

# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
AP2 = d2_punto(P0, A0)
cubre(SOL, AP2 == 2 and sp.sqrt(AP2) == sp.sqrt(2) and AP2 == (2 - 1)**2 + (0 - 1)**2,
      "AP² = (2 − 1)² + (0 − 1)² = 2: AP = √2",
      r"\mathrm{AP} = \sqrt{(2 - 1)^2 + (0 - 1)^2} = \sqrt{2}")
cubre(SOL, sp.simplify(d2_recta(P0, 1, 1, -k) - (2 - k)**2 / 2) == 0
      and all(sp.simplify(sp.sqrt(d2_recta(P0, 1, 1, -kv)) - sp.Abs(2 + 0 - kv) / sp.sqrt(1**2 + 1**2)) == 0
              for kv in range(-5, 9)),
      "d(P, l) = |2 + 0 − k|/√(1² + 1²) = |2 − k|/√2 (proyección ortogonal; también con k entero de −5 a 8)",
      r"d(\mathrm{P}, l) = \dfrac{\lvert 2 + 0 - k \rvert}{\sqrt{1^2 + 1^2}}")
kr = sp.Symbol("kr", real=True)
s1 = sp.solveset(sp.Eq(sp.sqrt(2), sp.Abs(2 - kr) / sp.sqrt(2)), kr, sp.S.Reals)
s2 = sp.solveset(sp.Eq(sp.Abs(2 - kr), 2), kr, sp.S.Reals)
cubre(SOL, s1 == s2 == sp.FiniteSet(0, 4),
      "√2 = |2 − k|/√2 ⇔ |2 − k| = 2: los dos tienen el conjunto solución {0, 4}",
      r"\sqrt{2} = \dfrac{\lvert 2 - k \rvert}{\sqrt{2}} \iff \lvert 2 - k \rvert = 2")
cubre(SOL, sp.solve(2 - k - 2, k) == [0] and sp.solve(2 - k + 2, k) == [4] and E["ks"] == [0, 4],
      "2 − k = 2 da k = 0 y 2 − k = −2 da k = 4; con los cuadrados de las distancias, k ∈ {0, 4}",
      r"$2 - k = 2$ o $2 - k = -2$")
cubre(SOL, E["ks"] == [0, 4] and r"$\casilla{1}$ and $\casilla{2}$, where $\casilla{1} < \casilla{2}$" in enun,
      "casillas ① y ②: el enunciado fija ① < ②, y los dos valores de k en orden creciente son 0 y 4",
      r"Casillas \cnum{1} y \cnum{2}: $0$ y $4$")

# ---- (2): la lectura de «k < 2»
V.ok(E["menores"] == [0],
     "de los valores de (1), 0 y 4, el único menor que 2 es k = 0 (lectura de la nota de reconstrucción)")
ys_k1 = sorted(sp.solve(sp.Eq(d2_punto((2, y), A0), d2_recta((2, y), 1, 1, -1)), y))
V.ok(ys_k1 == sorted([3 - sp.sqrt(6), 3 + sp.sqrt(6)]),
     "con k = 1 (otro k < 2), los valores de y en x = 2 son 3 ± √6")
# y = 0 es solución en x = 2 solo si k ∈ {0, 4}: con cualquier otro k < 2 el conjunto cambia
V.ok(sorted(sp.solve(sp.Eq(d2_punto((2, 0), A0), d2_recta((2, 0), 1, 1, -k)), k)) == [0, 4],
     "y = 0 es solución en x = 2 solo con k = 0 o k = 4: con otro k < 2 los valores de y no son {0, 8}")
cubre(SOL, sp.expand(d2_punto((2, y), A0) - (y**2 - 2 * y + 2)) == 0,
      "AP² = (2 − 1)² + (y − 1)² = y² − 2y + 2 con P = (2, y)",
      r"\mathrm{AP}^2 = (2 - 1)^2 + (y - 1)^2 = y^2 - 2y + 2")
cubre(SOL, sp.simplify(d2_recta((2, y), 1, 1, 0) - (2 + y)**2 / 2) == 0,
      "d(P, l)² = (2 + y)²/2 con l: x + y = 0 (proyección ortogonal)",
      r"d(\mathrm{P}, l)^2 = \dfrac{(2 + y)^2}{2}")
cubre(SOL, sp.expand(2 * (d2_punto((2, y), A0) - d2_recta((2, y), 1, 1, 0)) - (2 * (y**2 - 2 * y + 2) - (y + 2)**2)) == 0,
      "AP = d ⇔ AP² = d² (no negativas) ⇔ 2(y² − 2y + 2) = (y + 2)²",
      r"\mathrm{AP} = d(\mathrm{P}, l) \iff 2\,(y^2 - 2y + 2) = (y + 2)^2")
cubre(SOL, sp.expand(2 * y**2 - 4 * y + 4 - (y**2 + 4 * y + 4)) == y**2 - 8 * y
      and sp.expand(2 * (y**2 - 2 * y + 2)) == 2 * y**2 - 4 * y + 4 and sp.expand((y + 2)**2) == y**2 + 4 * y + 4,
      "2y² − 4y + 4 = y² + 4y + 4 ⇔ y² − 8y = 0",
      r"2y^2 - 4y + 4 = y^2 + 4y + 4 \iff y^2 - 8y = 0")
cubre(SOL, sp.factor(y**2 - 8 * y) == y * (y - 8) and sorted(sp.solve(y**2 - 8 * y, y)) == [0, 8],
      "y² − 8y = y(y − 8): y = 0 o y = 8",
      r"$y\,(y - 8) = 0$, de donde")
cubre(SOL, E["ys"] == [0, 8] and r"$\casilla{3}$ and $\casilla{4}$, where $\casilla{3} < \casilla{4}$" in enun,
      "casillas ③ y ④: el enunciado fija ③ < ④, y los valores de y con k = 0 en orden creciente son 0 y 8 "
      "(proyección ortogonal)",
      r"Casillas \cnum{3} y \cnum{4}: $0$ y $8$")
V.ok(d2_punto(P0, A0) == d2_recta(P0, 1, 1, 0) and E["ys"][0] == P0[1],
     "y = 0 se anticipa: (2, 0) es el punto de (1) y cumple AP = d(P, l) con k = 0")

# ---- (3): el lugar
cubre(SOL, sp.expand(d2_punto((x, y), A0) - ((x - 1)**2 + (y - 1)**2)) == 0
      and sp.simplify(d2_recta((x, y), 1, 1, 0) - (x + y)**2 / 2) == 0,
      "AP² = (x − 1)² + (y − 1)² y d(P, l)² = (x + y)²/2 con l: x + y = 0",
      r"\mathrm{AP}^2 = (x - 1)^2 + (y - 1)^2, \qquad d(\mathrm{P}, l)^2")
cubre(SOL, sp.expand(F - (2 * ((x - 1)**2 + (y - 1)**2) - (x + y)**2)) == 0,
      "AP = d ⇔ 2[(x − 1)² + (y − 1)²] = (x + y)² (cuadrados de distancias no negativas)",
      r"\mathrm{AP} = d(\mathrm{P}, l) \iff 2\left[(x - 1)^2 + (y - 1)^2\right] = (x + y)^2")
cubre(SOL, sp.expand(2 * ((x - 1)**2 + (y - 1)**2)) == sp.expand(2 * x**2 - 4 * x + 2 + 2 * y**2 - 4 * y + 2)
      and sp.expand((x + y)**2) == x**2 + 2 * x * y + y**2,
      "2[(x − 1)² + (y − 1)²] = 2x² − 4x + 2 + 2y² − 4y + 2 y (x + y)² = x² + 2xy + y²",
      r"\Ini{2x^2 - 4x + 2 + 2y^2 - 4y + 2}{= x^2 + 2xy + y^2}")
cubre(SOL, F == x**2 - 2 * x * y + y**2 - 4 * x - 4 * y + 4,
      "lugar: x² − 2xy + y² − 4x − 4y + 4 = 0 (casilla ⑤)",
      r"todo al primer miembro: casilla")
TERM = [x**2, -2 * x * y, y**2, -4 * x, -4 * y, sp.Integer(4)]
cubre(SOL, sp.Add(*TERM) == F and [t.subs({x: 2, y: 0}) for t in TERM] == [4, 0, 0, -8, 0, 4]
      and [t.subs({x: 2, y: 8}) for t in TERM] == [4, -32, 64, -8, -32, 4]
      and F.subs({x: 2, y: 0}) == 0 and F.subs({x: 2, y: 8}) == 0,
      "término a término: en (2, 0), 4 − 0 + 0 − 8 − 0 + 4 = 0; en (2, 8), 4 − 32 + 64 − 8 − 32 + 4 = 0",
      r"En $(2, 0)$: $4 - 0 + 0 - 8 - 0 + 4 = 0$")
pA = pie(A0, NL[0], NL[1], -E["k0"])
V.ok(LIN.subs({x: A0[0], y: A0[1]}) != E["k0"] and sp.expand(F - F.subs({x: y, y: x}, simultaneous=True)) == 0
     and A0[0] == A0[1] and pA[0] == pA[1] and pA != A0
     and cruz((A0[0] - pA[0], A0[1] - pA[1]), NL) == 0 and NL.dot(dir_l(E["k0"])) == 0,
     "A no está en l (1 + 1 ≠ 0): parábola de foco A y directriz l; el lugar es simétrico respecto de y = x, "
     "recta que pasa por A y por su pie en l, con A − pie paralelo a la normal de l: la perpendicular a l por A, "
     "su eje")
TEX5 = tex_ecuacion(F)
V.ok(TEX5.replace(" ", "") == "x^{2}-2xy+y^{2}-4x-4y+4=0",
     f"casilla ⑤ escrita desde el polinomio calculado: {TEX5}")
EC_NOTA, DIF_NOTA = ec_nota((CARPETA / "solucion.tex").read_text(encoding="utf-8"))
V.ok(DIF_NOTA == F,
     f"nota de la Respuesta: {EC_NOTA} (leída de solucion.tex), pasada al primer miembro, es el polinomio de la "
     "casilla ⑤: la misma ecuación, con los términos agrupados")
res_a = sp.expand((x - y)**2 - 4 * (x + y) + 4)
V.ok(res_a == F, "resolución independiente 1: su forma (x − y)² − 4(x + y) + 4 = 0, desarrollada, es la casilla ⑤")

# ---- (4): la pendiente en (2, 8)
cubre(SOL, sp.expand(y**2 - 2 * (x + 2) * y + (x - 2)**2 - F) == 0 and sp.expand((x - 2)**2) == x**2 - 4 * x + 4,
      "la ecuación de (3) ordenada en y: y² − 2(x + 2)y + (x − 2)² = 0",
      r"\M{y^2 - 2(x + 2)\,y + (x - 2)^2 = 0}")
sup = xp + 2 + 2 * sp.sqrt(2 * xp)
inf = xp + 2 - 2 * sp.sqrt(2 * xp)
cubre(SOL, set(E["ramas"]) == {sp.simplify(sup), sp.simplify(inf)}
      and sp.expand((xp + 2)**2 - (xp - 2)**2) == 8 * xp and sp.simplify(sp.sqrt(8 * xp) - 2 * sp.sqrt(2 * xp)) == 0
      and all(sp.expand(F.subs({x: xp, y: r_})) == 0 for r_ in (sup, inf)),
      "fórmula de segundo grado: y = x + 2 ± √((x + 2)² − (x − 2)²) = x + 2 ± 2√(2x), y las dos ramas cumplen (3)",
      r"y = x + 2 \pm \sqrt{(x + 2)^2 - (x - 2)^2} = x + 2 \pm 2\sqrt{2x}")
cubre(SOL, sp.discriminant(F, y) == 32 * x and sp.simplify(sup - inf - 4 * sp.sqrt(2 * xp)) == 0
      and (4 * sp.sqrt(2 * xp)).is_positive,
      "el discriminante en y es 32x: hay puntos reales solo con x ≥ 0; con x > 0 las ramas distan 4√(2x) > 0",
      r"Hay puntos solo con $x \ge 0$")
cubre(SOL, (xp + 2).subs(xp, 2) == 4 and (2 * sp.sqrt(2 * xp)).subs(xp, 2) == 4
      and sup.subs(xp, 2) == 8 and inf.subs(xp, 2) == 0 and E["rama"] == [sp.simplify(sup)],
      "en x = 2: y = 4 ± 4; (2, 8) está en la rama superior y (2, 0) en la inferior",
      r"En $x = 2$: $y = 4 \pm 4$")
dsup = sp.diff(sup, xp)
cubre(SOL, sp.simplify(dsup - (1 + 2 * sp.sqrt(2) / (2 * sp.sqrt(xp)))) == 0
      and sp.simplify(dsup - (1 + sp.sqrt(2) / sp.sqrt(xp))) == 0,
      "derivada de la rama superior (x > 0): y' = 1 + 2√2·1/(2√x) = 1 + √2/√x",
      r"y' = 1 + 2\sqrt{2}\cdot\dfrac{1}{2\sqrt{x}}")
cubre(SOL, dsup.subs(xp, 2) == 2 == E["pend"] == E["pend_impl"],
      "y'(2) = 1 + √2/√2 = 2; la derivación implícita −F_x/F_y en (2, 8) da también 2",
      r"y'(2) = 1 + \dfrac{\sqrt{2}}{\sqrt{2}} = 2")
m = E["pend"]
tang = sp.expand(m * (x - P0[0]) + E["y4"])
cubre(SOL, tang == 2 * x + 4 and tang.subs(x, 2) == 8,
      "recta de pendiente 2 por (2, 8): y = 2(x − 2) + 8 = 2x + 4",
      r"y = 2(x - 2) + 8 = 2x + 4")
sust = sp.expand(F.subs(y, tang))
cubre(SOL, sust == sp.expand((x - 2)**2)
      and sp.expand(x**2 - 2 * x * (2 * x + 4) + (2 * x + 4)**2 - 4 * x - 4 * (2 * x + 4) + 4) == sust,
      "y = 2x + 4 en el primer miembro de (3): x² − 2x(2x + 4) + (2x + 4)² − 4x − 4(2x + 4) + 4 = x² − 4x + 4 = (x − 2)²",
      r"en el primer miembro de (3)", r"\SigA{= x^2 - 4x + 4 = (x - 2)^2}")
cubre(SOL, sp.roots(sust, x) == {2: 2} and tang.subs(x, 2) == 8 and all(sust.subs(x, v) > 0 for v in (-3, 0, 1, 3, 7)),
      "raíz doble x = 2: el único punto común es (2, 8) y en los demás puntos de la recta F > 0 (fuera del lugar)",
      r"Raíz doble $x = 2$: el único punto común es $(2, 8)$")

V.clave([E["ks"][0], E["ks"][1], E["ys"][0], E["ys"][1], TEX5, E["pend"]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización con k cualquiera
Fk = sp.expand(2 * (d2_punto((x, y), A0) - d2_recta((x, y), 1, 1, -k)))
cubre(SOL, sp.expand(Fk - (2 * ((x - 1)**2 + (y - 1)**2) - (x + y - k)**2)) == 0,
      "con k cualquiera, AP² = d² ⇔ 2[(x − 1)² + (y − 1)²] = (x + y − k)² (proyección ortogonal)",
      r"2\left[(x - 1)^2 + (y - 1)^2\right] = (x + y - k)^2")
cubre(SOL, sp.expand(Fk - (x**2 - 2 * x * y + y**2 + (2 * k - 4) * (x + y) + 4 - k**2)) == 0,
      "desarrollo: x² − 2xy + y² + (2k − 4)(x + y) + 4 − k² = 0",
      r"x^2 - 2xy + y^2 + (2k - 4)(x + y) + 4 - k^2 = 0")
cubre(SOL, sp.expand(Fk.subs(k, 0) - F) == 0,
      "con k = 0 la familia da la casilla ⑤",
      r"Con $k = 0$: $x^2 - 2xy + y^2 - 4x - 4y + 4 = 0$")
F4 = sp.expand(Fk.subs(k, 4))
cubre(SOL, 4 in E["ks"] and sp.expand(F4.subs(x, 2)) == y**2
      and sp.expand(4 - 4 * y + y**2 + 4 * (2 + y) - 12) == y**2 and sp.roots(sp.Poly(F4.subs(x, 2), y)) == {0: 2},
      "k = 4 (la otra solución de (1)) y x = 2: 4 − 4y + y² + 4(2 + y) − 12 = y², nula solo en y = 0 (doble)",
      r"Con $k = 4$ y $x = 2$")
F2 = sp.expand(Fk.subs(k, 2))
cubre(SOL, F2 == sp.expand((x - y)**2) and A0[0] + A0[1] == 2
      and all(F2.subs({x: t_, y: t_}) == 0 for t_ in (-1, 0, 3)) and F2.subs({x: 1, y: 0}) != 0,
      "k = 2: A está en l y la familia da (x − y)² = 0, la recta y = x (perpendicular a l por A)",
      r"Con $k = 2$: $(x - y)^2 = 0$")
V.ok(len(E["ys"]) == 2 and len(set(sp.solve(F4.subs(x, 2), y))) == 1,
     "con k = 4 el inciso (2) tendría un único valor de y (x = 2 tangente en (2, 0)), y no dos como con k = 0")
r0_, r1_ = sp.solve(F2.subs(x, 0), y), sp.solve(F2.subs(x, 1), y)
dir2 = sp.Matrix([1, r1_[0] - r0_[0]])                  # dirección del lugar, de dos de sus puntos
V.ok(sp.factor(F2) == (x - y)**2 and len(r0_) == len(r1_) == 1 and F2.subs({x: A0[0], y: A0[1]}) == 0
     and LIN.subs({x: A0[0], y: A0[1]}) == 2 and cruz(dir2, NL) == 0 and dir2.dot(dir_l(2)) == 0,
     "con k = 2, A está en l y el lugar degenera en la recta y = x: pasa por A(1, 1) y su dirección, sacada de dos "
     "de sus puntos, es paralela a la normal de x + y = 2 (la perpendicular a l por A)")

# 2.2 La matemática detrás
H0 = pie(A0, NL[0], NL[1], 0)
Vx = ((A0[0] + H0[0]) / 2, (A0[1] + H0[1]) / 2)
OA = (A0[0] - H0[0], A0[1] - H0[1])
cubre(SOL, H0 == (0, 0) and OA == (1, 1) and cruz(OA, NL) == 0 and sp.Matrix(OA).dot(dir_l(0)) == 0
      and H0[0] == H0[1] and A0[0] == A0[1],
      "pie de la perpendicular desde A a x + y = 0: el origen O; OA = (1, 1) es normal a l y el eje es y = x",
      r"El pie de la perpendicular desde $\mathrm{A}$ a $l\colon x + y = 0$ es el origen")
cubre(SOL, Vx == (R(1, 2), R(1, 2)) and F.subs({x: Vx[0], y: Vx[1]}) == 0
      and d2_punto(Vx, A0) == d2_recta(Vx, 1, 1, 0) == R(1, 2),
      "vértice: punto medio de A y O, (1/2, 1/2), en el lugar y a distancia √2/2 del foco y de la directriz",
      r"Vértice: punto medio de $\mathrm{A}$ y $\mathrm{O}$")
cuad = lambda P: sp.Add(*[t for t in sp.Add.make_args(sp.expand(P)) if sp.Poly(t, x, y).total_degree() == 2])  # noqa: E731
cubre(SOL, cuad(F) == sp.expand((x - y)**2) and sp.expand(cuad(Fk) - (x - y)**2) == 0,
      "parte de segundo grado (x − y)², la misma para todo k",
      r"Parte de segundo grado: $x^2 - 2xy + y^2 = (x - y)^2$")
cubre(SOL, sp.expand(F.subs(y, 0)) == sp.expand((x - 2)**2) and sp.roots(sp.Poly(F.subs(y, 0), x)) == {2: 2},
      "con y = 0: x² − 4x + 4 = (x − 2)², raíz doble: el eje x toca la parábola en (2, 0)",
      r"Con $y = 0$: $x^2 - 4x + 4 = (x - 2)^2 = 0$")
V.ok(sp.diff(inf, xp).subs(xp, 2) == 0 and sp.expand(F.subs(x, 0)) == sp.expand((y - 2)**2),
     "rama inferior: pendiente 1 − √2/√2 = 0 en (2, 0); con x = 0, (y − 2)²: el eje y toca la parábola en (0, 2)")

# 2.3 Método directo: la tangente es la bisectriz de APH (P ≠ vértice)
Pd = (P0[0], E["y4"])
Hd = pie(Pd, NL[0], NL[1], -E["k0"])
PA = sp.Matrix([A0[0] - Pd[0], A0[1] - Pd[1]])
PH = sp.Matrix([Hd[0] - Pd[0], Hd[1] - Pd[1]])
tH = R(Pd[0] + Pd[1], 2)
cubre(SOL, tH == 5 and (Pd[0] - tH, Pd[1] - tH) == Hd == (-3, 3) and Hd[0] + Hd[1] == 0,
      "pie de (2, 8) en x + y = 0: (2, 8) − 5(1, 1) = (−3, 3), con 5 = (2 + 8)/2",
      r"\mathrm{H} = (2, 8) - 5\,(1, 1) = (-3, 3)")
cubre(SOL, PA == sp.Matrix([-1, -7]) and PH == sp.Matrix([-5, -5]) and PA.norm() == PH.norm() == 5 * sp.sqrt(2),
      "PA = (−1, −7) y PH = (−5, −5), las dos de longitud 5√2",
      r"\overrightarrow{\mathrm{PA}} = (-1, -7), \qquad \overrightarrow{\mathrm{PH}} = (-5, -5)")
S = PA + PH
cos1 = S.dot(PA) / (S.norm() * PA.norm())
cos2 = S.dot(PH) / (S.norm() * PH.norm())
cubre(SOL, S == sp.Matrix([-6, -12]) and S[1] / S[0] == 2 == m and sp.simplify(cos1 - cos2) == 0,
      "PA + PH = (−6, −12), de pendiente 2: forma ángulos iguales con PA y con PH (bisectriz) y da la casilla ⑥",
      r"\overrightarrow{\mathrm{PA}} + \overrightarrow{\mathrm{PH}} = (-6, -12)")
# todo otro punto Q de la mediatriz de AH cumple QA = QH > d(Q, l): la recta solo toca la parábola en P
tq = sp.Symbol("tq", real=True)
Mq = ((A0[0] + Hd[0]) / 2, (A0[1] + Hd[1]) / 2)
dirm = (S[0], S[1])
Q = (Mq[0] + tq * dirm[0], Mq[1] + tq * dirm[1])
t_P = sp.solve(sp.Eq(Q[0], Pd[0]), tq)[0]
g = sp.factor(d2_punto(Q, A0) - d2_recta(Q, 1, 1, 0))
V.ok(sp.expand(d2_punto(Q, A0) - d2_punto(Q, Hd)) == 0 and Q[1].subs(tq, t_P) == Pd[1]
     and sp.simplify(g - 18 * (tq - t_P)**2) == 0,
     "mediatriz de AH: QA = QH para todo Q; QA² − d(Q, l)² = 18(t − t_P)² > 0 salvo en Q = P = (2, 8)")
# misma propiedad en todos los puntos de la parábola: x = (u − r)², y = (u + r)², r = √2/2
u = sp.Symbol("u", real=True)
r2 = sp.sqrt(2) / 2
Pu = ((u - r2)**2, (u + r2)**2)
Hu = pie(Pu, 1, 1, 0)
Su = sp.Matrix([A0[0] - Pu[0] + Hu[0] - Pu[0], A0[1] - Pu[1] + Hu[1] - Pu[1]])
grad = sp.Matrix([sp.diff(F, x), sp.diff(F, y)]).subs({x: Pu[0], y: Pu[1]})
V.ok(sp.expand(F.subs({x: Pu[0], y: Pu[1]})) == 0 and sp.expand(Su.dot(grad)) == 0
     and sp.expand(d2_punto(Pu, A0) - d2_punto(Pu, Hu)) == 0
     and Su.subs(u, 0) == sp.zeros(2, 1) and (Pu[0].subs(u, 0), Pu[1].subs(u, 0)) == (R(1, 2), R(1, 2)),
     "en todo punto P de la parábola, PA = PH y PA + PH es perpendicular al gradiente (dirección de la tangente); "
     "en el vértice (u = 0) la suma es nula: la hipótesis «P distinto del vértice» es necesaria")

# Método general: derivación implícita
Y = sp.Function("Y")(x)
yp = sp.Symbol("yp")
der = sp.diff(F.subs(y, Y), x).subs(sp.Derivative(Y, x), yp).subs(Y, y)
cubre(SOL, sp.expand(der - (2 * x - 2 * y - 2 * x * yp + 2 * y * yp - 4 - 4 * yp)) == 0,
      "derivada de x² − 2xy + y² − 4x − 4y + 4 con y = y(x): 2x − 2y − 2xy' + 2yy' − 4 − 4y'",
      r"2x - 2y - 2xy' + 2yy' - 4 - 4y' = 0")
sol_yp = sp.solve(der, yp)
coef_yp = sp.expand(der).coeff(yp)
cubre(SOL, len(sol_yp) == 1 and sp.simplify(sol_yp[0] - (y - x + 2) / (y - x - 2)) == 0
      and sp.expand(coef_yp - 2 * (y - x - 2)) == 0,
      "y' = (y − x + 2)/(y − x − 2); el coeficiente de y' es 2(y − x − 2), nulo solo si y − x = 2",
      r"y' = \dfrac{y - x + 2}{y - x - 2}")
cubre(SOL, sol_yp[0].subs({x: 2, y: 8}) == R(8, 4) == 2 == m,
      "en (2, 8): y' = 8/4 = 2, como en la Solución",
      r"En $(2, 8)$: $y' = \dfrac{8}{4} = 2$")
excl = sp.solve([F, y - x - 2], [x, y], dict=True)
V.ok(excl == [{x: 0, y: 2}] and sp.diff(F, y).subs({x: 0, y: 2}) == 0 and sp.diff(F, x).subs({x: 0, y: 2}) != 0
     and sp.limit(dsup, xp, 0, "+") == sp.oo,
     "y − x = 2 corta el lugar solo en (0, 2): allí F_y = 0 y F_x ≠ 0 (tangente vertical, el eje y) y la "
     "pendiente de la rama tiende a +∞ (contraejemplo de la hipótesis «coeficiente de y' no nulo» del método general)")
# método general en el caso general: F(x, y) polinomio de grado 2 con coeficientes cualesquiera y y = Y(x) una
# rama derivable de F = 0; derivar F(x, Y(x)) = 0 da F_x + F_y·Y' = 0, de donde Y' = −F_x/F_y si F_y ≠ 0
cg = sp.symbols("g0:6")
Fgen = cg[0] * x**2 + cg[1] * x * y + cg[2] * y**2 + cg[3] * x + cg[4] * y + cg[5]
dgen = sp.diff(Fgen.subs(y, Y), x).subs(sp.Derivative(Y, x), yp).subs(Y, y)
V.ok(sp.expand(dgen - (sp.diff(Fgen, x) + sp.diff(Fgen, y) * yp)) == 0
     and sp.simplify(sp.solve(dgen, yp)[0] + sp.diff(Fgen, x) / sp.diff(Fgen, y)) == 0
     and sp.expand(dgen).coeff(yp) == sp.diff(Fgen, y)
     and sp.expand(Fgen.subs(dict(zip(cg, (1, -2, 1, -4, -4, 4)))) - F) == 0,
     "método general, ejemplo de grado 2 (polinomio de grado 2 cualquiera): la derivada de F(x, y(x)) es F_x + F_y·y', el "
     "coeficiente de y' es F_y y, si no se anula, y' = −F_x/F_y; con los coeficientes de (3) es la cuenta impresa")
# método general con F cualquiera (cubre todo polinomio en x e y): la regla de la cadena da
# d/dx F(x, Y(x)) = F_x + F_y·Y', y si F_y ≠ 0, Y' = −F_x/F_y
Fn = sp.Function("Fn")
dfn = sp.diff(Fn(x, Y), x).subs(sp.Derivative(Y, x), yp)
coef_fn = dfn.coeff(yp)
resto_fn = sp.expand(dfn - coef_fn * yp)
s_, t_ = sp.symbols("s_ t_")
Fpoli = sp.Lambda((s_, t_), F.subs({x: s_, y: t_}, simultaneous=True))
V.ok(coef_fn.subs(Y, y) == sp.Derivative(Fn(x, y), y)
     and resto_fn.subs(Y, y).doit() == sp.Derivative(Fn(x, y), x) and not resto_fn.has(yp)
     and sp.solve(dfn, yp) == [-resto_fn / coef_fn]
     and sp.expand(sp.diff(Fn(x, Y), x).replace(Fn, Fpoli).doit().subs(sp.Derivative(Y, x), yp).subs(Y, y) - der) == 0,
     "método general, F(x, y) cualquiera (en particular, todo polinomio): la derivada de F(x, y(x)) es "
     "F_x + F_y·y', el coeficiente de y' es F_y y, si no se anula, y' = −F_x/F_y; con el F de (3) da la cuenta impresa")
# contraejemplo de «ecuación polinómica»: y − |x| = 0 da coeficiente de y' igual a 1 ≠ 0 en todo punto, pero la
# curva y = |x| no tiene pendiente en (0, 0) (derivadas laterales 1 y −1)
xa = sp.Symbol("xa", real=True)
Fabs = y - sp.Abs(xa)
ram_abs = sp.solve(Fabs, y)
cocab = (ram_abs[0] - ram_abs[0].subs(xa, 0)) / xa
dabs = sp.diff(Fabs.subs(y, Y.subs(x, xa)), xa)
V.ok(len(ram_abs) == 1 and Fabs.subs({xa: 0, y: 0}) == 0 and sp.diff(Fabs, y) == 1
     and dabs.coeff(sp.Derivative(Y.subs(x, xa), xa)) == 1
     and sp.limit(cocab, xa, 0, "+") == 1 and sp.limit(cocab, xa, 0, "-") == -1,
     "método general, contraejemplo de «ecuación polinómica»: en y − |x| = 0 el coeficiente de y' es 1 ≠ 0, pero en "
     "(0, 0) las derivadas laterales de y = |x| son 1 y −1: la pendiente no existe")

# 2.4 Cita: B2025-1-3 (parábola de eje vertical; el foco se lee en x² = 4py)
e25 = OFICIALES["B2025-1-3"]
coef25 = int(re.search(r"\\\((\d+)y = x\^\{2\}\\\)", e25["enunciado"]).group(1))   # «4y = x²»
pp = sp.Symbol("pp")
pc = sp.solve(sp.Eq(coef25 * y, 4 * pp * y), pp)[0]                                # x² = 4py: p = coef/4
tras = dict((eje, int(v)) for v, eje in
            re.findall(r"by \\?\(?(-?\d+)\\?\)? units? along the \\\(([xy])\\\)-axis", e25["enunciado"]))
foco25 = (0 + tras["x"], pc + tras["y"])
V.ok(pc == 1 and tras == {"x": -1, "y": 1}
     and "(" + ", ".join(str(c) for c in foco25) + ")" == e25["clave"].strip(),
     f"cita B2025-1-3: la parábola es {coef25}y = x² (eje vertical, x² = 4py con p = {pc}, foco (0, {pc})); "
     f"la traslación leída del enunciado es ({tras['x']}, {tras['y']}) y el foco trasladado {foco25} es su clave "
     "oficial")
conica = (RAIZ / "contenido" / "herramientas" / "GEO.CONICA" / "herramienta.tex").read_text(encoding="utf-8")
ej = sp.expand(2 * (d2_punto((x, y), (1, 0)) - d2_recta((x, y), 1, 1, 0)))
V.ok("foco $(1, 0)$ y directriz $x + y = 0$" in conica and "x^2 - 2xy + y^2 - 4x + 2 = 0" in conica
     and ej == x**2 - 2 * x * y + y**2 - 4 * x + 2 and "ejes paralelos a los coordenados" in conica,
     "cita GEO.CONICA («Cuándo no sirve»): las formas canónicas suponen ejes paralelos a los coordenados, y el "
     "ejemplo de directriz oblicua (foco (1, 0), directriz x + y = 0) da x² − 2xy + y² − 4x + 2 = 0")
bisec = (RAIZ / "contenido" / "herramientas" / "GEO.BISEC" / "herramienta.tex").read_text(encoding="utf-8")
V.ok(r"\frac{\lvert p_1 x + q_1 y + r_1\rvert}{\sqrt{p_1^2 + q_1^2}}" in bisec and "suma de los vectores unitarios" in bisec,
     "cita GEO.BISEC: da la distancia |p x + q y + r|/√(p² + q²) a una recta y la dirección de la bisectriz como "
     "suma de los vectores unitarios")
tangen = (RAIZ / "contenido" / "herramientas" / "CAL.TANGEN" / "herramienta.tex").read_text(encoding="utf-8")
V.ok("y = f'(t)(x - t) + f(t)" in tangen, "cita CAL.TANGEN: la tangente en el punto de contacto, y = f'(t)(x − t) + f(t)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
mal = sp.expand((x - 1)**2 + (y - 1)**2 - (x + y)**2)
V.ok(mal == -2 * (x * y + x + y - 1) and sp.expand((x + 1) * (y + 1) - 2 - (x * y + x + y - 1)) == 0,
     "Trampa: sin el √2, (x − 1)² + (y − 1)² = (x + y)² equivale a xy + x + y − 1 = 0, la hipérbola (x + 1)(y + 1) = 2")
V.ok(sp.expand((x + y)**2 - 2 * d2_recta((x, y), 1, 1, 0)) == 0,
     "Trampa: (x + y)² = 2·d(P, l)², y las dos cantidades son no negativas: |x + y| = √2·d(P, l), de modo que sin "
     "el denominador se iguala AP con √2·d(P, l)")
V.ok((x * y + x + y - 1).subs({x: 2, y: 0}) == 1 != 0 and F.subs({x: 2, y: 0}) == 0,
     "Trampa, comprobación: (2, 0) da 0 + 2 + 0 − 1 = 1 ≠ 0 en la ecuación errónea y 0 en la correcta")
# toda parábola de directriz x + y = k (foco (u, v) fuera de ella): su ecuación, multiplicada por cualquier
# λ ≠ 0, tiene parte de segundo grado λ(x − y)²; la de la ecuación errónea es xy, que no es múltiplo de (x − y)²
fu_, fv_, lam = sp.symbols("fu_ fv_ lam")
Gk = sp.expand(2 * (d2_punto((x, y), (fu_, fv_)) - d2_recta((x, y), 1, 1, -k)))
cuad_mal = cuad(x * y + x + y - 1)
V.ok(sp.expand(cuad(lam * Gk) - lam * (x - y)**2) == 0 and cuad_mal == x * y
     and not multiplo_no_nulo(cuad_mal, (x - y)**2),
     "Trampa, comprobación: la parte de segundo grado de λ·[2((x − u)² + (y − v)²) − (x + y − k)²] es λ(x − y)² "
     "(un múltiplo no nulo de (x − y)² si λ ≠ 0, para todo foco y todo k); la de xy + x + y − 1 es xy, y "
     "xy/(x − y)² no es constante: no es un múltiplo")

# =============================================================================================
# 4. Lo que te llevas: reglas generales, con contraejemplos de sus hipótesis
# =============================================================================================
a, b, c, fu, fv = V.simbolos("a b c u v")      # recta g: ax + by + c = 0 y foco F(u, v) de la regla 1
dist2_gen = d2_recta((x, y), a, b, c)
V.ok(sp.simplify(dist2_gen - (a * x + b * y + c)**2 / (a**2 + b**2)) == 0,
     "regla 1: la distancia a g: ax + by + c = 0 (proyección ortogonal) es |ax + by + c|/√(a² + b²)")
G = sp.expand((a**2 + b**2) * ((x - fu)**2 + (y - fv)**2) - (a * x + b * y + c)**2)
cuad_gen = sp.Add(*[t for t in sp.Add.make_args(G) if sp.Poly(t, x, y).total_degree() == 2])
V.ok(sp.expand(cuad_gen - (b * x - a * y)**2) == 0,
     "regla 1: la parte de segundo grado de (a² + b²)[(x − u)² + (y − v)²] − (ax + by + c)² es (bx − ay)²")
Gl = sp.expand(G.subs(c, -a * fu - b * fv))
V.ok(sp.expand(Gl - (b * (x - fu) - a * (y - fv))**2) == 0,
     "regla 1, F(u, v) en g (c = −au − bv): la ecuación es (b(x − u) − a(y − v))² = 0, la recta por F con "
     "dirección (a, b), normal a g (contraejemplo de «F no está en g»: no hay parábola)")
G00 = G.subs({a: 0, b: 0})
V.ok(sp.expand(G00) == -c**2 and sp.expand(G00.subs(c, 1)) == -1,
     "regla 1, hipótesis a² + b² ≠ 0: con a = b = 0 y c = 1 la «recta» no existe y la ecuación −1 = 0 no tiene puntos")
V.ok(sp.expand(G.subs({a: 1, b: 1, c: 0, fu: 1, fv: 1}) - F) == 0,
     "regla 1 con F = A(1, 1) y g: x + y = 0 reproduce la casilla ⑤")
# regla 2: ramas de y² + β(x) y + γ(x) = 0
beta, gamma = sp.Function("beta")(x), sp.Function("gamma")(x)
Delta = beta**2 / 4 - gamma
ok_r2 = True
for s_ in (1, -1):
    yb = -beta / 2 + s_ * sp.sqrt(Delta)
    Fb = y**2 + beta * y + gamma
    ok_r2 &= sp.simplify(Fb.subs(y, yb)) == 0
    Fy_b = sp.diff(Fb, y).subs(y, yb)
    ok_r2 &= sp.simplify(Fy_b - 2 * s_ * sp.sqrt(Delta)) == 0
    ok_r2 &= sp.simplify(sp.diff(yb, x) - (-sp.diff(Fb, x) / sp.diff(Fb, y)).subs(y, yb)) == 0
V.ok(ok_r2,
     "regla 2: cada rama −β/2 ± √Δ cumple la ecuación, las dos distan 2√Δ > 0 si Δ > 0, y su derivada es la "
     "pendiente implícita −F_x/F_y, con F_y = ±2√Δ ≠ 0")
beta0 = sp.expand(F).coeff(y, 1)
gamma0 = sp.expand(F).coeff(y, 0)
V.ok(sp.expand(F).coeff(y, 2) == 1 and sp.expand(beta0**2 / 4 - gamma0) == 8 * x
     and sup.subs(xp, 0) == inf.subs(xp, 0) == 2 and sp.limit(dsup, xp, 0, "+") == sp.oo,
     "regla 2, contraejemplo de Δ > 0: en esta parábola Δ = 8x se anula en x = 0, las ramas se juntan en (0, 2) y "
     "la derivada de la rama no existe (tiende a +∞)")
# contraejemplo de «β y γ polinomios»: β = 0 y γ = −1 − |x| dan Δ = 1 + |x| > 0 en todo punto, pero la rama
# y = √(1 + |x|) no es derivable en x = 0 (derivadas laterales ±1/2)
xr = sp.Symbol("xr", real=True)
beta1, gamma1 = sp.Integer(0), -1 - sp.Abs(xr)
Delta1 = beta1**2 / 4 - gamma1
rama1 = -beta1 / 2 + sp.sqrt(Delta1)
cociente = (rama1 - rama1.subs(xr, 0)) / xr
der_d, der_i = sp.limit(cociente, xr, 0, "+"), sp.limit(cociente, xr, 0, "-")
V.ok(sp.simplify(Delta1 - (1 + sp.Abs(xr))) == 0 and all(Delta1.subs(xr, v_) > 0 for v_ in (-3, -1, 0, 1, 3))
     and sp.simplify((rama1**2 + beta1 * rama1 + gamma1).subs(xr, 2)) == 0
     and sp.simplify((rama1**2 + beta1 * rama1 + gamma1).subs(xr, -2)) == 0
     and der_d == R(1, 2) and der_i == -R(1, 2),
     "regla 2, contraejemplo de «β y γ polinomios»: con β = 0 y γ = −1 − |x|, Δ = 1 + |x| > 0 en todo punto, pero "
     "la rama y = √(1 + |x|) tiene derivadas laterales 1/2 y −1/2 en x = 0: no es derivable")
# regla 3: forma canónica x² = 4cy (todo par foco–directriz se lleva a ella con un giro y una traslación,
# que conservan distancias, ángulos y tangentes)
cc, tt = sp.Symbol("cc", positive=True), sp.Symbol("tt", real=True)
Pc = sp.Matrix([tt, tt**2 / (4 * cc)])
Fc, Hc = sp.Matrix([0, cc]), sp.Matrix([tt, -cc])
Sc = (Fc - Pc) + (Hc - Pc)
V.ok(sp.simplify((Fc - Pc).norm()**2 - (Hc - Pc).norm()**2) == 0
     and sp.simplify(Sc[0] * sp.diff(tt**2 / (4 * cc), tt) - Sc[1]) == 0
     and Sc.subs(tt, 0) == sp.zeros(2, 1),
     "regla 3 (forma canónica x² = 4cy): PF = PH y PF + PH tiene la pendiente t/(2c) de la tangente; en el "
     "vértice (t = 0) la suma es nula y no da dirección")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
pract = (CARPETA / "practica.tex").read_text(encoding="utf-8")
AG, PG, COTAG = datos(pract)
G_ = estudio(AG, PG, COTAG)
FG = G_["lugar"]
V.ok((AG, PG, COTAG) == ((-3, 1), (4, 0), 4)
     and "Take the value of $k$ found in (1) that is less than $4$" in pract and "along the locus in (3)" in pract,
     "gemela: A(−3, 1), P = (4, 0), y el enunciado fija las dos lecturas (k de (1) menor que 4; dy/dx sobre el lugar)")
V.ok(len(G_["ks"]) == 2 and G_["menores"] == [-6] and all(kk != AG[0] + AG[1] for kk in G_["ks"])
     and G_["ks"][0] < AG[0] + AG[1] < G_["ks"][1],
     "gemela: dos valores de k, uno a cada lado de k = −2 (A en l), y solo uno menor que 4: la lectura es única")
V.ok(sp.sqrt(2 * d2_punto(PG, AG)) == 10 and sp.sqrt(2 * d2_punto(P0, A0)) == 2
     and sp.sqrt(sp.discriminant(FG, y).subs(x, PG[0]) / 4) == 12 and sp.sqrt(sp.discriminant(F, y).subs(x, P0[0]) / 4) == 4
     and G_["ys"][0] == PG[1] and E["ys"][0] == P0[1],
     "gemela, misma propiedad: √2·AP = 10 entero (valores de k enteros), y = 0 conocida de antemano y radicando "
     "16(x + 5) = 144 cuadrado perfecto en x = 4")
V.ok(G_["ks"] == [-6, 14] and G_["ys"] == [0, 24] and FG == x**2 - 2 * x * y + y**2 - 16 * y - 16
     and G_["pend"] == R(5, 3) == G_["pend_impl"],
     "gemela: k = −6 o 14; con k = −6, y = 0 o 24; lugar x² − 2xy + y² − 16y − 16 = 0; pendiente 5/3 en (4, 24) "
     "(rama y derivación implícita)")
ra = "respuestas:gemela"
cubre(ra, d2_punto(PG, AG) == 50 == (4 + 3)**2 + (0 - 1)**2 and sp.sqrt(50) == 5 * sp.sqrt(2),
      "gemela: AP = √((4 + 3)² + (0 − 1)²) = √50 = 5√2",
      r"\mathrm{AP} = \sqrt{(4 + 3)^2 + (0 - 1)^2} = \sqrt{50} = 5\sqrt{2}")
cubre(ra, sp.simplify(d2_recta(PG, 1, 1, -k) - (4 + 0 - k)**2 / 2) == 0,
      "gemela: d(P, l) = |4 + 0 − k|/√2 (proyección ortogonal)",
      r"d(\mathrm{P}, l) = \dfrac{\lvert 4 + 0 - k \rvert}{\sqrt{2}}")
cubre(ra, sp.solveset(sp.Eq(sp.Abs(4 - kr), 10), kr, sp.S.Reals) == sp.FiniteSet(-6, 14)
      and sp.sqrt(2) * sp.sqrt(d2_punto(PG, AG)) == 10,
      "gemela: 5√2 = |4 − k|/√2 ⇔ |4 − k| = 10: k = −6 o k = 14",
      r"\lvert 4 - k \rvert = 10")
cubre(ra, sp.expand(2 * (d2_punto((4, y), AG) - d2_recta((4, y), 1, 1, 6)) - (2 * (49 + (y - 1)**2) - (y + 10)**2)) == 0,
      "gemela: con k = −6 y P = (4, y), AP = d ⇔ 2[49 + (y − 1)²] = (y + 10)²",
      r"2\left[49 + (y - 1)^2\right] = (y + 10)^2")
cubre(ra, sp.expand(2 * (49 + (y - 1)**2)) == 2 * y**2 - 4 * y + 100 and sp.expand((y + 10)**2) == y**2 + 20 * y + 100,
      "gemela: 2[49 + (y − 1)²] = 2y² − 4y + 100 y (y + 10)² = y² + 20y + 100",
      r"2y^2 - 4y + 100 = y^2 + 20y + 100")
cubre(ra, sp.expand(2 * y**2 - 4 * y + 100 - (y**2 + 20 * y + 100)) == y**2 - 24 * y
      and sp.factor(y**2 - 24 * y) == y * (y - 24) and G_["ys"] == [0, 24] and G_["ys"][0] == PG[1],
      "gemela: y² − 24y = y(y − 24) = 0: y = 0 (el punto de (1)) o y = 24",
      r"$y^2 - 24y = y\,(y - 24) = 0$")
cubre(ra, sp.expand(FG - (2 * ((x + 3)**2 + (y - 1)**2) - (x + y + 6)**2)) == 0,
      "gemela: lugar con k = −6, 2[(x + 3)² + (y − 1)²] = (x + y + 6)²",
      r"2\left[(x + 3)^2 + (y - 1)^2\right] = (x + y + 6)^2")
cubre(ra, FG == x**2 - 2 * x * y + y**2 - 16 * y - 16,
      "gemela: desarrollo x² − 2xy + y² − 16y − 16 = 0 (casilla ⑤)",
      r"\M{x^2 - 2xy + y^2 - 16y - 16 = 0}")
cubre(ra, sp.expand(y**2 - (2 * x + 16) * y + x**2 - 16 - FG) == 0,
      "gemela: ordenada en y, y² − (2x + 16)y + x² − 16 = 0",
      r"y^2 - (2x + 16)\,y + x^2 - 16 = 0")
supg, infg = xp + 8 + 4 * sp.sqrt(xp + 5), xp + 8 - 4 * sp.sqrt(xp + 5)
cubre(ra, set(G_["ramas"]) == {sp.simplify(supg), sp.simplify(infg)}
      and sp.expand((xp + 8)**2 - (xp**2 - 16)) == 16 * xp + 80 == 16 * (xp + 5)
      and all(sp.expand(FG.subs({x: xp, y: r_})) == 0 for r_ in (supg, infg)),
      "gemela: y = x + 8 ± √((x + 8)² − (x² − 16)) = x + 8 ± 4√(x + 5)",
      r"\Ini{y}{= x + 8 \pm \sqrt{(x + 8)^2 - (x^2 - 16)}}", r"\Sig{= x + 8 \pm 4\sqrt{x + 5}}")
cubre(ra, (xp + 8).subs(xp, 4) == 12 and (4 * sp.sqrt(xp + 5)).subs(xp, 4) == 12
      and supg.subs(xp, 4) == 24 and infg.subs(xp, 4) == 0 and G_["rama"] == [sp.simplify(supg)],
      "gemela: en x = 4, y = 12 ± 12; (4, 24) está en la rama superior y (4, 0) en la inferior",
      r"En $x = 4$: $y = 12 \pm 12$")
dsupg = sp.diff(supg, xp)
cubre(ra, sp.simplify(dsupg - (1 + 2 / sp.sqrt(xp + 5))) == 0 and dsupg.subs(xp, 4) == 1 + R(2, 3) == R(5, 3) == G_["pend"],
      "gemela: y' = 1 + 2/√(x + 5) y y'(4) = 1 + 2/3 = 5/3",
      r"y' = 1 + \dfrac{2}{\sqrt{x + 5}}, \qquad y'(4) = 1 + \dfrac{2}{3} = \dfrac{5}{3}")
V.ok(sp.diff(infg, xp).subs(xp, 4) == R(1, 3) == 1 - R(2, 3) and infg.subs(xp, 4) == 0,
     "gemela, «Si se obtuvo 1/3»: es la pendiente 1 − 2/3 de la rama inferior, que pasa por (4, 0) y no por (4, 24)")
TEX5G = tex_ecuacion(FG)
GEM = [G_["ks"][0], G_["ks"][1], G_["ys"][0], G_["ys"][1], TEX5G, G_["pend"]]
V.ok(TEX5G.replace(" ", "") == "x^{2}-2xy+y^{2}-16y-16=0"
     and GEM[:4] != [E["ks"][0], E["ks"][1], E["ys"][0], E["ys"][1]] and TEX5G != TEX5 and GEM[5] != E["pend"],
     "gemela: su clave (−6, 14, 0, 24, ecuación, 5/3) es otra que la del problema")
EC_NOTAG, DIF_NOTAG = ec_nota((CARPETA / "respuestas.tex").read_text(encoding="utf-8"))
V.ok(DIF_NOTAG is not None and multiplo_no_nulo(DIF_NOTAG, FG) and EC_NOTAG.replace(" ", "") != TEX5G.replace(" ", ""),
     f"gemela, nota de la Respuesta: {EC_NOTAG} (leída de respuestas.tex), pasada al primer miembro, es un múltiplo "
     "no nulo del lugar de (3): una forma equivalente de la casilla ⑤, escrita de otro modo")
V.clave_ajena(GEM)

# =============================================================================================
# 6. Figura (figuras/solucion.tex)
# =============================================================================================
fig = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
ven = {kk: sp.nsimplify(v) for kk, v in re.findall(r"(xmin|xmax|ymin|ymax)=(-?[\d.]+)", fig)}
dom = re.search(r"domain=(-?[\d.]+):(-?[\d.]+), samples=140, smooth, variable=\\u\]\s*"
                r"\(\{\(\\u-([\d.]+)\)\^2\}, \{\(\\u\+([\d.]+)\)\^2\}\)", fig)
u0, u1, rr1, rr2 = (float(dom.group(i)) for i in range(1, 5))
esc = re.search(r"x=([\d.]+)mm, y=([\d.]+)mm", fig)
V.ok(esc is not None and esc.group(1) == esc.group(2) and float(esc.group(1)) * (ven["xmax"] - ven["xmin"]) < 41.9,
     f"figura: la misma escala en los dos ejes ({esc.group(1)} mm por unidad), que conserva los ángulos (el eje "
     "y = x se ve perpendicular a la directriz), y la ventana en x mide menos de 41.9 mm")
u_min = float(r2 - sp.sqrt(ven["xmax"]))    # x = (u − r)² ≤ xmax en el extremo izquierdo
u_max = float(sp.sqrt(ven["ymax"]) - r2)    # y = (u + r)² ≤ ymax en el extremo derecho
V.ok(ven == {"xmin": -1, "xmax": 4, "ymin": -1, "ymax": 9}
     and abs(rr1 - float(r2)) < 1e-5 and abs(rr2 - float(r2)) < 1e-5
     and abs(u0 - u_min) < 1e-4 and abs(u1 - u_max) < 1e-4
     and (u0 - rr1)**2 <= ven["xmax"] + 1e-3 and (u1 + rr2)**2 <= ven["ymax"] + 1e-3
     and (u0 + rr2)**2 <= ven["ymax"] and (u1 - rr1)**2 <= ven["xmax"]
     and Pd[1] <= ven["ymax"],
     "figura: la parábola es x = (u − √2/2)², y = (u + √2/2)² (en el lugar, comprobado arriba) con u de "
     "√2/2 − 2 a 3 − √2/2: el arco que cabe en la ventana [−1, 4] × [−1, 9], que contiene (2, 8)")
V.ok(re.search(r"domain=-1:1, samples=2\] \{-x\}", fig) is not None
     and all(F.subs({x: v, y: -v}) != 0 for v in (-1, 0, 1)),
     "figura: la directriz es y = −x (x + y = 0) entre x = −1 y x = 1, dentro de la ventana y sin tocar el lugar")
dt = re.search(r"domain=(-?[\d.]+):(-?[\d.]+), samples=2\] \{2\*x \+ 4\}", fig)
t0_, t1_ = (sp.nsimplify(dt.group(i)) for i in (1, 2))
V.ok(tang == 2 * x + 4 and t0_ == ven["xmin"] and tang.subs(x, t1_) == ven["ymax"]
     and ven["ymin"] <= tang.subs(x, t0_) <= ven["ymax"],
     f"figura: la tangente dibujada es y = 2x + 4, de ({t0_}, {tang.subs(x, t0_)}) a ({t1_}, {tang.subs(x, t1_)}), "
     "dentro de la ventana y hasta su borde superior")
pts = re.findall(r"\(axis cs:(-?[\d.]+),(-?[\d.]+)\) circle", fig)
V.ok([(R(a_), R(b_)) for a_, b_ in pts] == [(A0[0], A0[1]), Vx, (2, 0), (2, 8)]
     and all(F.subs({x: px_, y: py_}) == 0 for px_, py_ in [Vx, (2, 0), (2, 8)]),
     "figura: puntos A(1, 1) (foco), V(1/2, 1/2) (vértice), (2, 0) y (2, 8), los tres últimos en el lugar")
V.ok("(axis cs:-0.8,-0.8) -- (axis cs:3.6,3.6)" in fig and "(axis cs:2,0) -- (axis cs:2,8)" in fig,
     "figura: guías del eje y = x y de la recta x = 2 entre (2, 0) y (2, 8)")

V.fin()
