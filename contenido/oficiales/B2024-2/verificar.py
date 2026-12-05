"""Verificación de MEXT 2024 · Sección 2 (B2024-2), problema largo de tres incisos.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones.
Todas las afirmaciones sobre «número de soluciones distintas» se contrastan con un conteo exacto e independiente
(parte libre de cuadrados del polinomio), barriendo una malla fina del parámetro.
Modelo: contenido/oficiales/B2019-1-3/verificar.py y B2013-3/verificar.py.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, c, p, s, u, v, r, D = V.simbolos("x a b c p s u v r D")
R = sp.Rational
s5, s3 = sp.sqrt(5), sp.sqrt(3)
S_ = lambda arch, frag: (arch, frag)  # noqa: E731


def n_sol(poly):
    """Número de soluciones complejas DISTINTAS de poly = 0 (poly en x, coeficientes numéricos)."""
    return sp.Poly(sp.expand(poly), x).sqf_part().degree()


def n_reales(poly):
    """Número de soluciones reales DISTINTAS."""
    return sp.Poly(sp.expand(poly), x).sqf_part().count_roots()


def cociente(poly, divisor):
    q, rr = sp.div(sp.Poly(sp.expand(poly), x), sp.Poly(sp.expand(divisor), x))
    return q.as_expr(), rr.as_expr()


def caso(archivo, frag_cond):  # azúcar para listas de fragmentos
    return [(archivo, f) for f in frag_cond]


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x**3 + 2 * a * x**2 + 2 * a * x + 1
g = x**2 + (2 * a - 1) * x + 1
fa = lambda av: f.subs(a, av)  # noqa: E731

# --- (1) raíz entera común a toda la familia
V.ok(sp.expand(f - ((x**3 + 1) + 2 * a * x * (x + 1))) == 0, "(1): f_a(x) = (x³ + 1) + 2a·x(x + 1)",
     en=S_("solucion", "f_a(x) = (x^3 + 1) + 2a\\,x(x + 1)"))
P0, Q0 = x**3 + 1, x * (x + 1)
V.ok(sp.expand(f - P0 - 2 * a * Q0) == 0 and sp.expand(fa(0) - P0) == 0 and sp.expand(fa(1) - P0 - 2 * Q0) == 0,
     "(1): f_a = P + 2aQ; con a = 0 queda P = 0 y con a = 1 queda 2Q = 0, de modo que P = Q = 0",
     en=S_("solucion", "se anulan $x^3 + 1$ y $x(x + 1)$"))
# f_1 = 0 por sí sola NO equivale a x(x + 1) = 0; el factor sale de restar f_0.
V.ok(sp.expand(fa(1) - fa(0) - 2 * x * (x + 1)) == 0 and sp.rem(fa(1), Q0, x) != 0
     and set(sp.roots(sp.Poly(fa(1), x))) != {0, -1},
     "(1): f_1 − f_0 = 2x(x + 1); f_1 sola no es múltiplo de x(x + 1): la justificación debe restar",
     en=S_("solucion", "restando, $f_1(x) - f_0(x) = 2x(x + 1)$"))
V.ok(sp.solve(sp.Eq(Q0, 0), x) in ([-1, 0], [0, -1]) and P0.subs(x, 0) == 1 and P0.subs(x, -1) == 0
     and sp.solve([P0, Q0], x, dict=True) == [{x: -1}],
     "(1): x(x + 1) = 0 da x = 0 o x = −1; x = 0 no anula x³ + 1; x = −1 sí; único x = −1",
     en=S_("solucion", "$x(x + 1) = 0$ da $x = 0$ o $x = -1$"))
V.ok(sp.expand(f.subs(x, -1)) == 0, "(1): f_a(−1) = 0 para todo a",
     en=S_("solucion", "Comprobación: $f_a(-1) = -1 + 2a - 2a + 1 = 0$ para todo $a$"))
q1, r1 = cociente(f, x + 1)
# El factor común x + 1 aparece a la vista tras agrupar, sin Ruffini
V.ok(r1 == 0 and sp.Poly(q1, x).all_coeffs() == [1, 2 * a - 1, 1]
     and sp.expand((x + 1) * (x**2 - x + 1) - (x**3 + 1)) == 0
     and sp.expand(f - (x + 1) * ((x**2 - x + 1) + 2 * a * x)) == 0 and sp.expand(q1 - ((x**2 - x + 1) + 2 * a * x)) == 0,
     "(1): x³ + 1 = (x + 1)(x² − x + 1) y 2a·x(x + 1) comparten x + 1; f_a = (x + 1)((x² − x + 1) + 2ax), resto 0",
     en=[S_("solucion", "tienen el factor común $x + 1$"), S_("solucion", "$g_a = (x^2 - x + 1) + 2ax$")])
# Estrategia: la señal es la simetría 1, 2a, 2a, 1; con coeficientes centrales iguales pero extremos
# distintos no hay raíz fija (x³ + 2ax² + 2ax + 2: ni 0 ni −1 anulan x³ + 2).
fno = x**3 + 2 * a * x**2 + 2 * a * x + 2
V.ok(sp.Poly(f, x).all_coeffs() == sp.Poly(f, x).all_coeffs()[::-1] and sp.expand(f.subs(x, -1)) == 0
     and sp.solve([x**3 + 2, x * (x + 1)], x, dict=True) == [] and sp.expand(fno.subs(x, -1)) == 1,
     "Estrategia: coeficientes 1, 2a, 2a, 1 simétricos y x = −1 anula x³ + 1 y x(x + 1); x³ + 2ax² + 2ax + 2 no tiene raíz fija")
V.confirmar("solucion", "g_a", sp.Lambda(x, q1))
V.ok(sp.expand((x + 1) * g - f) == 0, "(1): (x + 1)·g_a(x) = x³ + 2ax² + 2ax + 1",
     en=S_("solucion", "\\M{f_a(x) = (x + 1)\\,g_a(x)}"))

# --- (2) número de soluciones según a
V.ok(sp.expand((x + 1) * g - f) == 0, "(2): las soluciones de f_a = 0 son −1 y las raíces de g_a (f_a = (x + 1)g_a)",
     en=S_("solucion", "Las soluciones de $f_a(x) = 0$ son $x = -1$"))
V.ok(sp.expand(g.subs(x, -1)) == 3 - 2 * a and sp.solve(g.subs(x, -1), a) == [R(3, 2)],
     "(2): g_a(−1) = 3 − 2a, nulo solo en a = 3/2", en=S_("solucion", "$g_a(-1) = 1 - (2a - 1) + 1 = 3 - 2a$"))
Dg = sp.expand(sp.discriminant(g, x))
V.ok(sp.expand(Dg - ((2 * a - 1)**2 - 4)) == 0 and sp.expand(Dg - (2 * a - 3) * (2 * a + 1)) == 0
     and sorted(sp.solve(Dg, a)) == [R(-1, 2), R(3, 2)],
     "(2): D = (2a − 1)² − 4 = (2a − 3)(2a + 1), nulo en a = −1/2 y a = 3/2",
     en=[S_("solucion", "\\Ini[Discriminante:]{D}"), S_("solucion", "$u^2 - 4 = (u - 2)(u + 2)$, con $u = 2a - 1$")])
V.ok(sp.expand((2 * a - 1 - 2) * (2 * a - 1 + 2) - (2 * a - 3) * (2 * a + 1)) == 0 and
     sp.expand((u - 2) * (u + 2) - (u**2 - 4)) == 0, "(2): u² − 4 = (u − 2)(u + 2), con u = 2a − 1")
V.ok(all(n_sol(fa(av)) == 3 for av in (R(-3), R(-1), 0, R(1, 2), 1, 2, R(5, 2))),
     "(2): para a ≠ 3/2, −1/2 hay tres soluciones distintas (muestras con tres reales y con una real y dos complejas)",
     en=S_("solucion", "$D \\neq 0$, $g_a$ tiene dos raíces distintas"))
V.ok(sp.factor(fa(R(-1, 2))) == (x + 1) * (x - 1)**2 and sp.expand(g.subs(a, R(-1, 2)) - (x - 1)**2) == 0
     and n_sol(fa(R(-1, 2))) == 2 and set(sp.roots(sp.Poly(fa(R(-1, 2)), x))) == {-1, 1},
     "(2): a = −1/2: f = (x + 1)(x − 1)², soluciones −1 y 1: dos",
     en=S_("solucion", "$a = -\\frac{1}{2}$: $g_a(x) = x^2 - 2x + 1"))
V.ok(sp.factor(fa(R(3, 2))) == (x + 1)**3 and sp.expand(g.subs(a, R(3, 2)) - (x + 1)**2) == 0
     and n_sol(fa(R(3, 2))) == 1 and set(sp.roots(sp.Poly(fa(R(3, 2)), x))) == {-1},
     "(2): a = 3/2: f = (x + 1)³, solo −1: una",
     en=S_("solucion", "$a = \\frac{3}{2}$: $g_a(x) = x^2 + 2x + 1"))
cuentas = {}
for k in range(-40, 41):
    cuentas.setdefault(n_sol(fa(R(k, 8))), []).append(R(k, 8))
V.ok(cuentas[1] == [R(3, 2)] and cuentas[2] == [R(-1, 2)] and len(cuentas[3]) == 81 - 2,
     "barrido de a ∈ [−5, 5] (paso 1/8): una solución solo en 3/2, dos solo en −1/2, tres en el resto")
V.ok(all(n_reales(fa(R(k, 8))) == (3 if R(k, 8) < R(-1, 2) or R(k, 8) > R(3, 2) else 1 if R(k, 8) not in (R(-1, 2),) else 2)
         for k in range(-40, 41)),
     "barrido: tres reales distintas si a < −1/2 o a > 3/2; una real si −1/2 < a ≤ 3/2 (a = 3/2: la triple)")

# --- (3) cubica de coeficientes racionales
f1 = fa(-1)
V.ok(sp.expand(f1 - (x**3 - 2 * x**2 - 2 * x + 1)) == 0 and sp.expand(g.subs(a, -1)) == x**2 - 3 * x + 1
     and sp.factor(f1) == (x + 1) * (x**2 - 3 * x + 1),
     "(3): g_{−1}(x) = x² − 3x + 1 y f_{−1} = (x + 1)(x² − 3x + 1)", en=S_("solucion", "$g_{-1}(x) = x^2 - 3x + 1$"))
al, be = (3 + s5) / 2, (3 - s5) / 2
V.ok(sp.discriminant(x**2 - 3 * x + 1, x) == 5 and set(sp.solve(x**2 - 3 * x + 1, x)) == {al, be}
     and all(r_.is_irrational for r_ in (al, be)) and sp.expand(f1.subs(x, -1)) == 0,
     "(3): D = 5, raíces (3 ± √5)/2 irracionales; la solución entera es −1", en=S_("solucion", "$D = 9 - 4 = 5$"))
V.ok(sp.simplify(al + be - 3) == 0 and sp.simplify(al * be - 1) == 0, "(3): α + β = 3 y αβ = 1",
     en=S_("solucion", "$\\alpha + \\beta = 3$ y $\\alpha\\beta = 1$"))
V.ok(sp.expand((x - al) * (x - be) - (x**2 - 3 * x + 1)) == 0 and all(sp.simplify(f1.subs(x, w)) == 0 for w in (al, be)),
     "(3): (x − α)(x − β) = x² − 3x + 1, y α, β anulan f_{−1}",
     en=S_("solucion", "teorema del factor con dos raíces distintas"))
bs, cs, d_ = sp.symbols("b c d", real=True)
V.ok(sp.solve(sp.Eq(((x**2 - 3 * x + 1) * (bs * x + d_)).subs(x, 0), 1), d_) == [1],
     "(3): con x = 0, 1 = d", en=S_("solucion", "Con $x = 0$: $1 = d$"))
V.ok(sp.expand((x**2 - 3 * x + 1) * (bs * x + 1) - (bs * x**3 + (1 - 3 * bs) * x**2 + (bs - 3) * x + 1)) == 0,
     "(3): desarrollo de (x² − 3x + 1)(bx + 1)", en=S_("solucion", "Desarrollo: $(x^2 - 3x + 1)(bx + 1) = bx^3"))
q3 = bs * x**3 - cs * x + 1
sol3 = sp.solve([1 - 3 * bs, bs - 3 + cs], [bs, cs], dict=True)
V.ok(sol3 == [{bs: R(1, 3), cs: R(8, 3)}] and sp.expand(q3.subs(sol3[0]) - (x**3 - 8 * x + 3) / 3) == 0,
     "(3): 1 − 3b = 0 y b − 3 = −c dan b = 1/3, c = 8/3; la cúbica es (x³ − 8x + 3)/3",
     en=[S_("solucion", "Comparamos con $bx^3 + 0\\cdot x^2 - cx + 1$"),
         S_("solucion", "de donde $b = \\frac{1}{3}$ y $c = 3 - b = \\frac{8}{3}$")])
# unicidad: α y β raíces de bx³ − cx + 1 es un sistema lineal en (b, c) con solución única (determinante ≠ 0)
M = sp.Matrix([[al**3, -al], [be**3, -be]])
V.ok(sp.simplify(M.det()) != 0 and all(sp.simplify(q3.subs(sol3[0]).subs(x, w)) == 0 for w in (al, be))
     and sp.simplify(M.solve(sp.Matrix([-1, -1])).T - sp.Matrix([[R(1, 3), R(8, 3)]])) == sp.zeros(1, 2),
     "(3): α y β solo son soluciones de bx³ − cx + 1 = 0 si b = 1/3 y c = 8/3 (sistema 2×2 con determinante no nulo)")
V.confirmar("solucion", "alpha", al)
V.confirmar("solucion", "beta", be)
V.confirmar("solucion", "gamma", -3)
V.confirmar("solucion", "b", R(1, 3))
V.confirmar("solucion", "c", R(8, 3))
V.clave([-1, R(3, 2), R(-1, 2), R(1, 3), R(8, 3)])
V.ok(float(V.fila["puntos"]) == 5 * 5 and V.fila["pts_por_casilla"].startswith("5") and V.fila["casillas"].startswith("5"),
     "nota de la respuesta: 5 puntos por casilla = los 25 del problema")

# Enunciado fiel. El CSV conserva las etiquetas (1)–(3), que en enunciado.tex van en \Inciso: se compara aquí, carácter a carácter.
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con las etiquetas de inciso y sin las casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 5 and len(re.findall(r"\\cnum\{(\d)\}", (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8"))) == 5,
     "enunciado y traducción: casillas ① a ⑤ en el orden de la clave")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: cúbicas recíprocas
cp = x**3 + p * x**2 + p * x + 1
gp = x**2 + (p - 1) * x + 1
V.ok(sp.expand(cp - (x + 1) * gp) == 0, "recíprocas: x³ + px² + px + 1 = (x + 1)(x² + (p − 1)x + 1)")
V.ok(sp.expand((x + 1) * (x**2 - x + 1) - (x**3 + 1)) == 0 and sp.expand(cp - (x**3 + 1) - p * x * (x + 1)) == 0,
     "recíprocas: x³ + 1 = (x + 1)(x² − x + 1) y px² + px = px(x + 1)")
rr1 = (-(p - 1) + sp.sqrt((p - 1)**2 - 4)) / 2
rr2 = (-(p - 1) - sp.sqrt((p - 1)**2 - 4)) / 2
V.ok(sp.simplify(rr1 * rr2 - 1) == 0 and sp.simplify(rr1 - 1 / rr2) == 0,
     "recíprocas: las raíces de x² + (p − 1)x + 1 tienen producto 1: son r y 1/r",
     en=S_("solucion", "son $r$ y $1/r$"))
Dp = sp.expand(sp.discriminant(gp, x))
V.ok(sp.expand(Dp - (p - 3) * (p + 1)) == 0 and sp.expand(Dp - ((p - 1)**2 - 4)) == 0
     and sp.factor(cp.subs(p, 3)) == (x + 1)**3 and sp.factor(cp.subs(p, -1)) == (x + 1) * (x - 1)**2
     and sp.expand(2 * R(3, 2)) == 3 and sp.expand(2 * R(-1, 2)) == -1,
     "recíprocas: D = (p − 1)² − 4 = (p − 3)(p + 1); p = 3 triple, p = −1 doble 1; con p = 2a, a = 3/2 y −1/2",
     en=S_("solucion", "$D = (p - 1)^2 - 4 = (p - 3)(p + 1)$"))
ss = sp.symbols("s", real=True, nonzero=True)
cuad_s = (x**2 - ss * x + 1) * (b * x + 1)
V.ok(sp.expand(cuad_s - (b * x**3 + (1 - ss * b) * x**2 + (b - ss) * x + 1)) == 0
     and sp.simplify(sp.solve([1 - ss * b, b - ss + c], [b, c], dict=True)[0][b] - 1 / ss) == 0
     and sp.simplify(sp.solve([1 - ss * b, b - ss + c], [b, c], dict=True)[0][c] - (ss - 1 / ss)) == 0
     and (1 / R(3), 3 - 1 / R(3)) == (R(1, 3), R(8, 3)),
     "recíprocas, inciso (3): b = 1/s y c = s − 1/s; con s = 3, b = 1/3 y c = 8/3")

# 2.2 La matemática detrás: discriminante de la cúbica
Df = sp.expand(sp.discriminant(f, x))
V.ok(sp.expand(Df - Dg * g.subs(x, -1)**2) == 0, "Δ(f_a) = D · g_a(−1)²",
     en=S_("solucion", "\\Ini{\\Delta(f_a)}"))
V.ok(sp.expand(Df - (2 * a - 3)**3 * (2 * a + 1)) == 0
     and sp.expand(Dg * g.subs(x, -1)**2 - (2 * a - 3) * (2 * a + 1) * (3 - 2 * a)**2) == 0
     and sp.expand((2 * a - 3) * (2 * a + 1) * (3 - 2 * a)**2 - (2 * a - 3)**3 * (2 * a + 1)) == 0,
     "Δ(f_a) = (2a − 3)(2a + 1)(3 − 2a)² = (2a − 3)³(2a + 1), con el discriminante estándar de SymPy",
     en=S_("solucion", "\\Sig{= (2a - 3)^3(2a + 1)}"))
V.ok(sorted(sp.solve(Df, a)) == [R(-1, 2), R(3, 2)], "Δ = 0 ⇔ a = 3/2 o a = −1/2",
     en=S_("solucion", "$\\Delta = 0 \\iff a"))
sgn = lambda av: sp.sign(Df.subs(a, av))  # noqa: E731
V.ok(all(sgn(R(k, 8)) == (-1 if R(-1, 2) < R(k, 8) < R(3, 2) else 1) for k in range(-40, 41) if R(k, 8) not in (R(-1, 2), R(3, 2)))
     and all(sgn(R(k, 8)) == (1 if (R(k, 8) < R(-1, 2) or R(k, 8) > R(3, 2)) else -1) for k in range(-40, 41)
             if R(k, 8) not in (R(-1, 2), R(3, 2)))
     and all((n_reales(fa(R(k, 8))) == 3) == (sgn(R(k, 8)) == 1) for k in range(-40, 41) if R(k, 8) not in (R(-1, 2), R(3, 2))),
     "Δ < 0 si −1/2 < a < 3/2 y Δ > 0 fuera, y coincide con tres raíces reales distintas (Δ > 0) frente a una real (Δ < 0)",
     en=S_("solucion", "$\\Delta < 0$ si"))
# polinomio mínimo: el resto de dividir una cúbica racional por m es (8b − c)x + (1 − 3b)
mm = x**2 - 3 * x + 1
qq, rem = cociente(q3, mm)
V.ok(sp.expand(q3 - (sp.expand(qq) * mm + rem)) == 0 and sp.Poly(rem, x).all_coeffs() == [8 * bs - cs, 1 - 3 * bs],
     "polinomio mínimo: q = m·k + (ux + v), con u = 8b − c y v = 1 − 3b racionales",
     en=S_("solucion", "Dividimos: $q = m\\,k + (ux + v)$"))
V.ok(sp.simplify((8 * bs - cs) * al + (1 - 3 * bs) - q3.subs(x, al)) == 0 and sp.simplify(mm.subs(x, al)) == 0,
     "polinomio mínimo: si q(α) = 0 y m(α) = 0, entonces uα + v = 0",
     en=S_("solucion", "$q(\\alpha) = 0$ y $m(\\alpha) = 0$ dan"))
V.ok(al.is_irrational and sp.simplify(al - (3 + s5) / 2) == 0 and s5.is_irrational,
     "polinomio mínimo: α = (3 + √5)/2 es irracional, de modo que uα + v = 0 con u, v racionales fuerza u = v = 0",
     en=S_("solucion", "Si $u \\neq 0$"))
uu, vv = sp.symbols("u v", rational=True)
ex = sp.expand(uu * al + vv)
V.ok(ex.coeff(s5) == uu / 2 and sp.expand(ex - ex.coeff(s5) * s5) == 3 * uu / 2 + vv
     and sp.solve([uu / 2, 3 * uu / 2 + vv], [uu, vv]) == {uu: 0, vv: 0}
     and sp.expand(8 * R(1, 3) - R(8, 3)) == 0 and sp.expand(1 - 3 * R(1, 3)) == 0,
     "general (3): uα + v = 0 con u, v racionales y α = (3 + √5)/2 fuerza u = v = 0; luego 8b − c = 0 y 1 − 3b = 0, que da b = 1/3 y c = 8/3",
     en=S_("solucion", "Como $\\alpha$ es irracional, $8b - c = 0$"))
V.ok(sp.simplify(mm.subs(x, be)) == 0 and sp.simplify(q3.subs(sol3[0]).subs(x, be)) == 0,
     "polinomio mínimo: m(β) = 0 y q(β) = 0 con la cúbica hallada", en=S_("solucion", "El resto es nulo"))

# 2.3 Método directo y método general
V.ok(sp.expand((x + 1)**3 - (x**3 + 3 * x**2 + 3 * x + 1)) == 0 and sp.solve(2 * a - 3, a) == [R(3, 2)]
     and sp.expand(f - (x + 1)**3 - (2 * a - 3) * (x**2 + x)) == 0,
     "directo (2): f_a = (x + 1)³ ⇔ 2a = 3 (los dos coeficientes dan la misma condición)",
     en=S_("solucion", "una sola solución es una raíz triple"))
# El segundo renglón del método directo no usa el discriminante de g_a.
# Dos soluciones: f_a = (x − r)²(x − s) con r ≠ s, y −1 es una de ellas. Término independiente: −r²s = 1.
#   · si s = −1: r² = 1 y r ≠ −1, luego r = 1;  · si r = −1: −s = 1, s = −1 = r (raíz triple), descartado.
rr_ = sp.symbols("rr")
V.ok(sp.solve(sp.Eq(-(rr_**2) * (-1), 1), rr_) == [-1, 1] and sp.solve(sp.Eq(-((-1)**2) * rr_, 1), rr_) == [-1]
     and sp.expand((x + 1) * (x - 1)**2 - (x**3 - x**2 - x + 1)) == 0
     and sp.solve(sp.Eq(2 * a, -1), a) == [R(-1, 2)] and sp.expand(fa(R(-1, 2)) - (x + 1) * (x - 1)**2) == 0
     and sp.Poly(sp.expand((x + 1) * (x - rr_)**2), x).all_coeffs()[-1] == rr_**2,
     "directo (2): (x + 1)(x − r)² tiene término independiente r² = 1, r = 1 (r = −1 sería la triple); "
     "(x + 1)(x − 1)² = x³ − x² − x + 1 da 2a = −1 en x² y en x",
     en=[S_("solucion", "dos soluciones, $f_a(x) = (x + 1)(x - r)^2$"),
         S_("solucion", "(x + 1)(x - 1)^2 = x^3 - x^2 - x + 1 \\implies 2a = -1")])
V.ok(sp.simplify(al + be - 3) == 0 and sp.simplify(-(al + be)) == -3 and sp.Poly(q3, x).all_coeffs()[1] == 0,
     "directo (3): bx³ − cx + 1 no tiene término en x², suma de raíces 0, γ = −(α + β) = −3 (Vieta de grado 3)",
     en=S_("solucion", "no tiene término en $x^2$"))
V.ok(sp.simplify(al * be * (-3) + 3) == 0 and sp.solve(sp.Eq(-3, -1 / b), b) == [R(1, 3)] and sp.simplify(al * be + (-3) * (al + be) + 8) == 0,
     "directo (3): αβγ = −3 = −1/b ⇒ b = 1/3; αβ + γ(α + β) = 1 − 9 = −8 = −c/b ⇒ c = 8b = 8/3",
     en=[S_("solucion", "\\alpha\\beta\\gamma = 1"), S_("solucion", "\\alpha\\beta + \\gamma(\\alpha + \\beta)")])
rcubica = sp.Poly(q3.subs(sol3[0]) * 3, x)
V.ok(sorted(sp.roots(rcubica).keys(), key=lambda t_: float(t_)) == sorted([-3, al, be], key=float)
     and sp.simplify(sum([-3, al, be])) == 0 and sp.simplify(-3 * al * be - (-1 / R(1, 3))) == 0,
     "directo (3), comprobación: las raíces de x³ − 8x + 3 son −3, α y β (suma 0, producto −3)")
V.ok(sp.simplify(Df.subs(a, R(3, 2))) == 0 and sp.factor(fa(R(3, 2))) == (x + 1)**3 and Df.subs(a, R(-1, 2)) == 0,
     "general (2): Δ se anula en 3/2 y −1/2; solo f_{3/2} = (x + 1)³ tiene la raíz triple")
V.ok(sp.expand(al**2 - 3 * al + 1) == 0 and sp.simplify(al**3 - (8 * al - 3)) == 0 and sp.expand(3 * (3 * al - 1) - al - (8 * al - 3)) == 0,
     "general (3): α² = 3α − 1 y α³ = 3α² − α = 8α − 3")
V.ok(sp.expand(bs * (8 * x - 3) - cs * x + 1 - ((8 * bs - cs) * x + (1 - 3 * bs))) == 0,
     "general (3): b(8α − 3) − cα + 1 = (8b − c)α + (1 − 3b)")

# Comprobaciones adicionales
# Generalización: raíz doble ⇔ r = 1/r ⇔ r = ±1, factores (x − 1)² y (x + 1)²
V.ok(sp.solve(sp.Eq(r, 1 / r), r) == [-1, 1] and sp.expand(gp.subs(p, -1) - (x - 1)**2) == 0
     and sp.expand(gp.subs(p, 3) - (x + 1)**2) == 0,
     "recíprocas: raíz doble r = 1/r da r = ±1: (x − 1)² con p = −1 (dos soluciones) y (x + 1)² con p = 3 (triple)",
     en=S_("solucion", "Raíz doble: $r = 1/r$"))
# Generalización de (3): basta s ≠ 0 y s ≠ ±2; la irracionalidad no hace falta (s = 5/2 da raíces 2 y 1/2 y la fórmula vale)
s52 = R(5, 2)
V.ok(set(sp.solve(x**2 - s52 * x + 1, x)) == {2, R(1, 2)}
     and sp.rem(sp.expand(R(2, 5) * x**3 - (s52 - R(2, 5)) * x + 1), x**2 - s52 * x + 1, x) == 0
     and all(sp.rem(sp.expand(x**3 / sv - (sv - 1 / sv) * x + 1), x**2 - sv * x + 1, x) == 0 for sv in (R(1, 2), 3, -5, R(7, 3)))
     and sp.discriminant(x**2 - 2 * x + 1, x) == 0 and sp.discriminant(x**2 + 2 * x + 1, x) == 0
     and sp.Poly(sp.expand((x**2 + 1) * (b * x + 1)), x).all_coeffs()[1] == 1,
     "recíprocas, (3) con x² − sx + 1: b = 1/s, c = s − 1/s con s ≠ 0, ±2 (s = 5/2, racional con raíces 2 y 1/2, también; "
     "s = ±2 da raíz doble; s = 0 exigiría coeficiente de x² nulo)")
# Δ = ∏(r_i − r_j)²: los dos pares con la raíz −1 aportan ((−1 − r₁)(−1 − r₂))² = g_a(−1)²
t1, t2 = sp.symbols("t1 t2")
gt = (x - t1) * (x - t2)
V.ok(sp.expand(sp.discriminant(sp.expand((x + 1) * gt), x) - (t1 - t2)**2 * ((-1 - t1) * (-1 - t2))**2) == 0
     and sp.expand(gt.subs(x, -1) - (-1 - t1) * (-1 - t2)) == 0,
     "Δ de la cúbica mónica = ∏(r_i − r_j)²; los pares con −1 aportan g(−1)², con g mónico de raíces r₁, r₂")
# Discusión: sin los dos datos, la racionalidad garantiza que β también es raíz (m divide a q)
V.ok(sp.simplify(q3.subs(sol3[0]).subs(x, be)) == 0 and sp.rem(sp.expand(3 * q3.subs(sol3[0])), mm, x) == 0,
     "Discusión: con q racional y q(α) = 0, m divide a q y β también es raíz")
# Método general de (2): raíz común de f_a y f_a' sin factorizar
com = sp.solve([f, sp.diff(f, x)], [x, a], dict=True)
V.ok(sorted({d_[a] for d_ in com}) == [R(-1, 2), R(3, 2)],
     "general (2): f_a y f_a' tienen raíz común exactamente para a = −1/2 y a = 3/2")
# Remisiones a otros oficiales, contra su enunciado y clave
filas = {rw["id"]: rw for rw in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
a4, = V.simbolos("a4")
V.ok("x^2 + 2x - 2 = 0" in filas["B2010-2"]["enunciado"]
     and sp.expand(sp.rem(x**3 + x**2 + a4 * x + 1, x**2 + 2 * x - 2, x) - ((a4 + 4) * x - 1)) == 0
     and "-4" in filas["B2010-2"]["respuesta_oficial"] and "-1" in filas["B2010-2"]["respuesta_oficial"],
     "cita: MEXT 2010 · Problema 2 reduce potencias con x² = −2x + 2 (a = −4, P = −1, como su clave)")
al4 = sp.sqrt(2) + sp.sqrt(3)
V.ok("\\sqrt{2} + \\sqrt{3}" in filas["B2024-1-2"]["enunciado"] and sp.expand(al4**4 - 10 * al4**2 + 1) == 0
     and "10" in filas["B2024-1-2"]["respuesta_oficial"],
     "cita: MEXT 2024 · 1-(2): √2 + √3 es raíz de x⁴ − 10x² + 1 (polinomio de coeficientes enteros; clave 10)")
lin = sp.expand((x - 3) * 1 + 1)   # recta por (3, 1) y (−1, −3): pendiente 1, y = x − 2
V.ok("x^{3} - 3x^{2} + 1" in filas["B2023-1-4"]["enunciado"] and sp.expand(lin - (x - 2)) == 0
     and lin.subs(x, -1) == -3 and set(sp.roots(sp.Poly(x**3 - 3 * x**2 + 1 - lin, x))) == {3, -1, 1}
     and 3 - 3 - (-1) == 1 and "(1, -1)" in filas["B2023-1-4"]["respuesta_oficial"],
     "cita: MEXT 2023 · 1-(4): la tercera raíz sale de la suma 3 de las tres raíces (x = 1, punto (1, −1), como su clave)")
V.ok("x^2 - x + 1" in filas["B2008-1-2"]["enunciado"] and sp.expand((x + 1) * (x**2 - x + 1) - (x**3 + 1)) == 0,
     "cita: MEXT 2008 · 1-(2) usa el factor x² − x + 1 de x³ + 1 = (x + 1)(x² − x + 1)")
# Trampa: con D < 0 hay tres soluciones distintas (dos complejas conjugadas y −1)
V.ok(all(n_sol(fa(av)) == 3 and sp.sign(Dg.subs(a, av)) == -1 for av in (R(-1, 4), 0, R(1, 2), 1, R(5, 4))),
     "Trampa: con D < 0 (−1/2 < a < 3/2) hay tres soluciones distintas, no una")
# Regla 3: dos raíces distintas ⇒ divisibilidad por (x − α)(x − β), sin hipótesis de racionalidad
V.ok(sp.rem(sp.expand((x - sp.sqrt(2)) * (x - 3) * (x**2 + 7)), sp.expand((x - sp.sqrt(2)) * (x - 3)), x) == 0,
     "regla 3: un polinomio con raíces distintas α, β es divisible por (x − α)(x − β) (coeficientes no racionales)")

# 2.4 Trampa
V.ok(all(sp.simplify(Dg.subs(a, av)) == 0 for av in (R(3, 2), R(-1, 2))) and n_sol(fa(R(-1, 2))) == 2
     and sp.factor(fa(R(-1, 2))) == (x + 1) * (x - 1)**2 and g.subs(x, -1).subs(a, R(-1, 2)) == 4,
     "Trampa: D = 0 en a = 3/2 y en a = −1/2, pero con a = −1/2 hay dos soluciones (−1 y 1), y g_a(−1) = 3 − 2a ≠ 0")

# =============================================================================================
# 3. Prácticas y sus soluciones (respuestas.tex)
# =============================================================================================
clave_oficial = [-1, R(3, 2), R(-1, 2), R(1, 3), R(8, 3)]

# ---------- Gemela: f_a(x) = x³ + 3a x² + 3a x + 1
fg = x**3 + 3 * a * x**2 + 3 * a * x + 1
gg = x**2 + (3 * a - 1) * x + 1
qg, rg = cociente(fg, x + 1)
V.ok(rg == 0 and sp.expand(qg - gg) == 0 and sp.expand(fg.subs(x, -1)) == 0 and sp.expand(fg - (x**3 + 1) - 3 * a * x * (x + 1)) == 0,
     "gemela: f_a(−1) = 0 para todo a; f_a = (x³ + 1) + 3a·x(x + 1) = (x + 1)(x² + (3a − 1)x + 1)",
     en=[S_("respuestas", "f_a(x) = (x^3 + 1) + 3a\\,x(x + 1)")])
V.confirmar("respuestas", "g_a", sp.Lambda(x, qg))
V.ok(sp.expand(gg.subs(x, -1)) == 3 - 3 * a and sp.solve(gg.subs(x, -1), a) == [1],
     "gemela: g_a(−1) = 3 − 3a, nulo solo en a = 1", en=S_("respuestas", "g_a(-1) = 1 - (3a - 1) + 1 = 3 - 3a"))
Dgg = sp.expand(sp.discriminant(gg, x))
V.ok(sp.expand(Dgg - ((3 * a - 1)**2 - 4)) == 0 and sp.expand(Dgg - (3 * a - 3) * (3 * a + 1)) == 0
     and sorted(sp.solve(Dgg, a)) == [R(-1, 3), 1] and sp.expand((u - 2) * (u + 2) - (u**2 - 4)) == 0,
     "gemela: D = (3a − 1)² − 4 = (3a − 3)(3a + 1)",
     en=[S_("respuestas", "\\Ini[Discriminante:]{D}{= (3a - 1)^2 - 4}"), S_("respuestas", "\\Sig{= (3a - 3)(3a + 1)}")])
V.ok(sp.factor(fg.subs(a, 1)) == (x + 1)**3 and sp.expand(gg.subs(a, 1) - (x + 1)**2) == 0 and n_sol(fg.subs(a, 1)) == 1,
     "gemela: a = 1 da (x + 1)³, una sola solución", en=S_("respuestas", "$a = 1$: $g_a(x) = x^2 + 2x + 1"))
V.ok(sp.factor(fg.subs(a, R(-1, 3))) == (x + 1) * (x - 1)**2 and sp.expand(gg.subs(a, R(-1, 3)) - (x - 1)**2) == 0
     and n_sol(fg.subs(a, R(-1, 3))) == 2 and set(sp.roots(sp.Poly(fg.subs(a, R(-1, 3)), x))) == {-1, 1},
     "gemela: a = −1/3 da (x + 1)(x − 1)², dos soluciones", en=S_("respuestas", "$a = -\\frac{1}{3}$: $g_a(x) = x^2 - 2x + 1"))
# Pista 2 de la gemela: una raíz doble del factor cuadrático deja DOS soluciones
# distintas si es ≠ −1 y UNA si coincide con −1. Se comprueba con todo factor x² + (3a − 1)x + 1 de
# discriminante nulo y, en general, con (x + 1)(x − r)² para varios r.
dobles = sorted(sp.solve(sp.discriminant(gg, x), a))
V.ok(dobles == [R(-1, 3), 1]
     and all(n_sol(fg.subs(a, av)) == (1 if sp.roots(sp.Poly(gg.subs(a, av), x)) == {-1: 2} else 2) for av in dobles)
     and all(n_sol((x + 1) * (x - rv)**2) == (1 if rv == -1 else 2) for rv in (-3, -1, R(-1, 2), 0, 1, 2)),
     "gemela, pista 2: raíz doble del factor cuadrático ≠ −1 da dos soluciones; = −1 da una")
cg = {}
for k in range(-45, 46):
    cg.setdefault(n_sol(fg.subs(a, R(k, 9))), []).append(R(k, 9))
V.ok(cg[1] == [1] and cg[2] == [R(-1, 3)] and len(cg[3]) == 91 - 2,
     "gemela, barrido de a ∈ [−5, 5] (paso 1/9): una solución solo en a = 1, dos solo en a = −1/3")
f_1 = fg.subs(a, -1)
al_g, be_g = 2 + s3, 2 - s3
V.ok(sp.expand(gg.subs(a, -1)) == x**2 - 4 * x + 1 and sp.expand(f_1 - (x + 1) * (x**2 - 4 * x + 1)) == 0
     and sp.discriminant(x**2 - 4 * x + 1, x) == 12 and set(sp.solve(x**2 - 4 * x + 1, x)) == {al_g, be_g}
     and all(w.is_irrational for w in (al_g, be_g)),
     "gemela: g_{−1}(x) = x² − 4x + 1, de raíces 2 ± √3 (no enteras)", en=S_("respuestas", "$g_{-1}(x) = x^2 - 4x + 1$"))
V.ok(sp.expand((x**2 - 4 * x + 1) * (bs * x + 1) - (bs * x**3 + (1 - 4 * bs) * x**2 + (bs - 4) * x + 1)) == 0,
     "gemela: desarrollo de (x² − 4x + 1)(bx + 1)", en=S_("respuestas", "Desarrollo: $(x^2 - 4x + 1)(bx + 1) = bx^3"))
solg = sp.solve([1 - 4 * bs, bs - 4 + cs], [bs, cs], dict=True)
Mg = sp.Matrix([[al_g**3, -al_g], [be_g**3, -be_g]])
V.ok(solg == [{bs: R(1, 4), cs: R(15, 4)}] and sp.simplify(Mg.det()) != 0
     and all(sp.simplify((bs * x**3 - cs * x + 1).subs(solg[0]).subs(x, w)) == 0 for w in (al_g, be_g))
     and sp.simplify(Mg.solve(sp.Matrix([-1, -1])).T - sp.Matrix([[R(1, 4), R(15, 4)]])) == sp.zeros(1, 2),
     "gemela: 1 − 4b = 0 y b − 4 = −c dan b = 1/4, c = 15/4; α y β anulan x³/4 − 15x/4 + 1 y no hay otra solución",
     en=S_("respuestas", "$1 - 4b = 0$ y $b - 4 = -c$"))
V.ok([-1, 1, R(-1, 3), R(1, 4), R(15, 4)] != clave_oficial and [-1, 1, R(-1, 3), R(1, 4), R(15, 4)][1:] != clave_oficial[1:]
     and not (set([1, R(-1, 3), R(1, 4), R(15, 4)]) & set(clave_oficial[1:])),
     "gemela: ninguna casilla (salvo la raíz fija −1, inherente a la familia) coincide con la clave del oficial")
V.ok(n_sol(fg.subs(a, R(-1, 3))) == 2 and set(sp.roots(sp.Poly(fg.subs(a, R(-1, 3)), x))) == {-1, 1},
     "gemela, «Si se obtuvo»: con a = −1/3 las soluciones son −1 y 1: dos, no una")

# ---------- Variación: f_a(x) = x³ + a x² + a x + 1, tres soluciones reales distintas y suma de cuadrados
fv = x**3 + a * x**2 + a * x + 1
gv = x**2 + (a - 1) * x + 1
qv, rv = cociente(fv, x + 1)
V.ok(rv == 0 and sp.expand(qv - gv) == 0 and sp.expand(fv - (x**3 + 1) - a * x * (x + 1)) == 0,
     "variación: f_a = (x³ + 1) + a·x(x + 1) = (x + 1)(x² + (a − 1)x + 1)",
     en=S_("respuestas", "f_a(x) = (x^3 + 1) + a\\,x(x + 1)"))
V.confirmar("respuestas", "g_a", sp.Lambda(x, qv))
V.ok(sp.expand(gv.subs(x, -1)) == 3 - a and sp.solve(gv.subs(x, -1), a) == [3],
     "variación: g_a(−1) = 3 − a, nulo solo en a = 3", en=S_("respuestas", "g_a(-1) = 1 - (a - 1) + 1 = 3 - a"))
Dv = sp.expand(sp.discriminant(gv, x))
V.ok(sp.expand(Dv - (a - 1)**2 + 4) == 0 and sp.expand(Dv - (a - 3) * (a + 1)) == 0 and sorted(sp.solve(Dv, a)) == [-1, 3]
     and sp.expand((u - 2) * (u + 2) - (u**2 - 4)) == 0,
     "variación: D = (a − 1)² − 4 = (a − 3)(a + 1)",
     en=[S_("respuestas", "\\Ini[Discriminante:]{D}{= (a - 1)^2 - 4}"), S_("respuestas", "\\Sig{= (a - 3)(a + 1)}")])
cv = {}
for k in range(-48, 49):
    av = R(k, 8)
    cv[av] = (n_reales(fv.subs(a, av)), n_sol(fv.subs(a, av)))
V.ok(all((cv[av][0] == 3) == (av < -1 or av > 3) for av in cv)
     and all(cv[av][0] == 3 for av in cv if av < -1 or av > 3) and cv[R(3)] == (1, 1) and cv[R(-1)] == (2, 2),
     "variación, barrido de a ∈ [−6, 6] (paso 1/8): tres soluciones reales distintas ⇔ a < −1 o a > 3",
     en=S_("respuestas", "(1) Hay tres soluciones reales distintas"))
# Vieta del factor cuadrático y suma de cuadrados de las tres soluciones
V.ok(sp.Poly(gv, x).all_coeffs() == [1, a - 1, 1], "variación: r₁ + r₂ = −(a − 1) = 1 − a y r₁r₂ = 1 (Vieta de g_a)",
     en=S_("respuestas", "(2) Sean $r_1$, $r_2$ las raíces de $g_a$"))
r1_, r2_ = sp.symbols("r1 r2", real=True)
V.ok(sp.expand(r1_**2 + r2_**2 - ((r1_ + r2_)**2 - 2 * r1_ * r2_)) == 0
     and sp.expand(((1 - a)**2 - 2) - (a**2 - 2 * a - 1)) == 0,
     "variación: r₁² + r₂² = (r₁ + r₂)² − 2r₁r₂ = (1 − a)² − 2 = a² − 2a − 1",
     en=[S_("respuestas", "\\Ini{r_1^2 + r_2^2}"), S_("respuestas", "\\Sig{= (1 - a)^2 - 2 = a^2 - 2a - 1}")])
V.ok(sp.expand((-1)**2 + (a**2 - 2 * a - 1) - (a**2 - 2 * a)) == 0, "variación: (−1)² + r₁² + r₂² = a² − 2a",
     en=S_("respuestas", "(-1)^2 + r_1^2 + r_2^2 = a^2 - 2a"))
V.ok(sp.Poly(fv, x).all_coeffs() == [1, a, a, 1] and sp.expand((-a)**2 - 2 * a - (a**2 - 2 * a)) == 0,
     "variación, directo: Vieta de grado 3, suma −a y suma de productos a: (−a)² − 2a = a² − 2a",
     en=S_("respuestas", "Directo, con Vieta de grado 3"))
V.ok(sp.expand((a**2 - 2 * a - 3) - (a - 3) * (a + 1)) == 0 and sp.expand((a - 3) * (a + 1) - Dv) == 0,
     "variación: a² − 2a − 3 = (a − 3)(a + 1) = D > 0",
     en=S_("respuestas", "a^2 - 2a - 3 = (a - 3)(a + 1) = D > 0"))
suma_cuad = lambda av: sum(sp.N(w**2, 30) for w in sp.Poly(fv.subs(a, av), x).nroots(n=30))  # noqa: E731
V.ok(all(abs(sp.N(suma_cuad(av) - (av**2 - 2 * av), 20)) < 1e-15 for av in (-5, -3, -2, R(-3, 2), 4, 5, 10)),
     "variación: la suma de cuadrados de las tres soluciones es a² − 2a (comprobación numérica con las raíces)")
V.ok(sp.limit(a**2 - 2 * a, a, 3) == 3 and sp.limit(a**2 - 2 * a, a, -1) == 3
     and sp.diff(a**2 - 2 * a, a).subs(a, 3) > 0 and sp.diff(a**2 - 2 * a, a).subs(a, -1) < 0
     and sp.limit(a**2 - 2 * a, a, sp.oo) == sp.oo and sp.limit(a**2 - 2 * a, a, -sp.oo) == sp.oo
     and all(a_**2 - 2 * a_ > 3 for a_ in (R(31, 10), 4, 10, R(-11, 10), -2, -10))
     and all(sp.diff(a**2 - 2 * a, a).subs(a, a_) > 0 for a_ in (R(31, 10), 4, 10))
     and all(sp.diff(a**2 - 2 * a, a).subs(a, a_) < 0 for a_ in (R(-11, 10), -2, -10)),
     "variación: en (3, ∞) crece de 3 (sin alcanzarlo) a ∞ y en (−∞, −1) decrece de ∞ a 3 (sin alcanzarlo): rango (3, ∞)",
     en=S_("respuestas", "En $(3, \\infty)$ la suma crece"))
V.ok(n_sol(fv.subs(a, -1)) == 2 and set(sp.roots(sp.Poly(fv.subs(a, -1), x))) == {-1, 1}
     and n_sol(fv.subs(a, 3)) == 1 and set(sp.roots(sp.Poly(fv.subs(a, 3), x))) == {-1}
     and (-1)**2 + 1 + 1 == 3 and (-1)**2 * 3 == 3,
     "variación, «Si se obtuvo»: con a = −1 las soluciones son −1 y 1; con a = 3, solo −1; la suma 3 no se alcanza con tres distintas")
V.ok(all(av**2 - 2 * av > 3 for av in cv if cv[av][0] == 3) and all(av**2 - 2 * av <= 3 for av in cv if cv[av][0] != 3),
     "variación: la suma a² − 2a es > 3 exactamente cuando hay tres reales distintas (barrido)")
V.ok(sorted(sp.solve(Dv, a)) == [-1, 3] and sorted(sp.solve(Dg, a)) == [R(-1, 2), R(3, 2)],
     "variación: los valores críticos (−1 y 3) no son los del oficial (−1/2 y 3/2)")

# ---------- Transferencia: h_a(x) = x³ + (a − 3)x² − a + 2
ht = x**3 + (a - 3) * x**2 - a + 2
qt = x**2 + (a - 2) * x + (a - 2)
V.ok(sp.expand(ht - ((x**3 - 3 * x**2 + 2) + a * (x**2 - 1))) == 0,
     "transferencia: h_a = (x³ − 3x² + 2) + a(x² − 1)", en=S_("respuestas", "h_a(x) = (x^3 - 3x^2 + 2) + a\\,(x^2 - 1)"))
V.ok(sp.expand((x - 1) * (x**2 - 2 * x - 2) - (x**3 - 3 * x**2 + 2)) == 0 and sp.expand((x - 1) * (x + 1) - (x**2 - 1)) == 0
     and sp.solve([x**3 - 3 * x**2 + 2, x**2 - 1], x, dict=True) == [{x: 1}] and sp.expand(ht.subs(x, 1)) == 0,
     "transferencia: ambos paréntesis se anulan solo en x = 1; h_a(1) = 0 para todo a",
     en=S_("respuestas", "la solución fija es $x = 1$"))
qh, rh = cociente(ht, x - 1)
V.ok(rh == 0 and sp.expand(qh - qt) == 0, "transferencia: h_a = (x − 1)(x² + (a − 2)x + (a − 2))",
     en=S_("respuestas", "\\M{h_a(x) = (x - 1)\\,q_a(x)}"))
V.confirmar("respuestas", "q_a", sp.Lambda(x, qh))
V.ok(sp.expand(qt.subs(x, 1)) == 2 * a - 3 and sp.solve(qt.subs(x, 1), a) == [R(3, 2)],
     "transferencia: q_a(1) = 2a − 3, nulo solo en a = 3/2", en=S_("respuestas", "q_a(1) = 1 + 2(a - 2) = 2a - 3"))
Dq = sp.expand(sp.discriminant(qt, x))
V.ok(sp.expand(Dq - ((a - 2)**2 - 4 * (a - 2))) == 0 and sp.expand(Dq - (a - 2) * (a - 6)) == 0 and sorted(sp.solve(Dq, a)) == [2, 6],
     "transferencia: D = (a − 2)² − 4(a − 2) = (a − 2)(a − 6)",
     en=[S_("respuestas", "\\Ini[Discriminante:]{D}{= (a - 2)^2 - 4(a - 2)}"), S_("respuestas", "\\Sig{= (a - 2)(a - 6)}")])
ht_a = lambda av: ht.subs(a, av)  # noqa: E731
V.ok(sp.expand(qt.subs(a, 2)) == x**2 and set(sp.roots(sp.Poly(ht_a(2), x))) == {1, 0} and n_sol(ht_a(2)) == 2,
     "transferencia: a = 2 da q = x², soluciones 1 y 0", en=S_("respuestas", "$a = 2$: $q_a(x) = x^2$"))
V.ok(sp.expand(qt.subs(a, 6) - (x + 2)**2) == 0 and set(sp.roots(sp.Poly(ht_a(6), x))) == {1, -2} and n_sol(ht_a(6)) == 2,
     "transferencia: a = 6 da q = (x + 2)², soluciones 1 y −2", en=S_("respuestas", "$a = 6$: $q_a(x) = x^2 + 4x + 4"))
V.ok(sp.expand(qt.subs(a, R(3, 2)) - (x - 1) * (x + R(1, 2))) == 0 and sp.expand(ht_a(R(3, 2)) - (x - 1)**2 * (x + R(1, 2))) == 0
     and set(sp.roots(sp.Poly(ht_a(R(3, 2)), x))) == {1, R(-1, 2)} and n_sol(ht_a(R(3, 2))) == 2,
     "transferencia: a = 3/2 da h = (x − 1)²(x + 1/2), soluciones 1 y −1/2",
     en=S_("respuestas", "$a = \\frac{3}{2}$: $q_a(x) = x^2 - \\frac{1}{2}x"))
V.ok(sp.expand(qt - (x - 1)**2 - (a * x + a - 3)) == 0 and sp.solve([a, a - 3], a) == []
     and sp.solve(a, a) == [0] and sp.solve(a - 3, a) == [3],
     "transferencia: q_a = (x − 1)² exigiría a − 2 = −2 y a − 2 = 1 a la vez: imposible, no hay raíz triple",
     en=S_("respuestas", "Una sola solución exigiría"))
ct = {}
for k in range(-40, 61):
    ct.setdefault(n_sol(ht_a(R(k, 4))), []).append(R(k, 4))
V.ok(sorted(ct[2]) == [R(3, 2), 2, 6] and 1 not in ct and all(n == 3 for n in ct if n not in (2,)) and len(ct[3]) == 101 - 3,
     "transferencia, barrido de a ∈ [−10, 15] (paso 1/4): dos soluciones solo en a ∈ {3/2, 2, 6} y ninguna a da una sola")
q4 = sp.expand(qt.subs(a, 4))
V.ok(q4 == x**2 + 2 * x + 2 and sp.discriminant(q4, x) == -4 and set(sp.roots(sp.Poly(q4, x))) == {-1 + sp.I, -1 - sp.I}
     and sp.expand(ht_a(4) - (x - 1) * q4) == 0 and sp.expand(ht_a(4) - (x**3 + x**2 - 2)) == 0,
     "transferencia: h_4 = x³ + x² − 2 = (x − 1)(x² + 2x + 2), de raíces −1 ± i (no reales)",
     en=S_("respuestas", "$q_4(x) = x^2 + 2x + 2$"))
dd = sp.symbols("d", real=True)
V.ok(sp.Poly(sp.expand((x**2 + 2 * x + 2) * (x + dd)), x).all_coeffs()[1] == dd + 2 and sp.solve(dd + 2, dd) == [-2],
     "transferencia: el coeficiente de x² en (x² + 2x + 2)(x + d) es d + 2 = 0",
     en=S_("respuestas", "donde el coeficiente de $x^2$ es $d + 2 = 0$"))
V.ok(sp.expand((x**2 + 2 * x + 2) * (x - 2) - (x**3 - 2 * x - 4)) == 0 and sp.solve(-2 + 2, dd) == [],
     "transferencia: (x² + 2x + 2)(x − 2) = x³ − 2x − 4", en=S_("respuestas", "(x^2 + 2x + 2)(x - 2) = x^3 - 2x - 4"))
alt, bet = -1 + sp.I, -1 - sp.I
solt = sp.solve([alt**3 + b * alt + c, bet**3 + b * bet + c], [b, c], dict=True)
V.ok(solt == [{b: -2, c: -4}] and all(sp.simplify((x**3 - 2 * x - 4).subs(x, w)) == 0 for w in (alt, bet))
     and set(sp.roots(sp.Poly(x**3 - 2 * x - 4, x))) == {2, alt, bet},
     "transferencia: b = −2 y c = −4 (única solución del sistema con α = −1 + i y β = −1 − i; tercera raíz 2)",
     en=S_("respuestas", "$b = -2$ y $c = -4$"))
V.ok(not ({-2, -4} & set(clave_oficial)) and {R(3, 2), 2, 6} != {R(3, 2), R(-1, 2)},
     "transferencia: las respuestas (b = −2, c = −4; a ∈ {3/2, 2, 6}) no son las del oficial")
V.ok(sp.expand(ht_a(R(3, 2)).subs(x, 1)) == 0 and n_sol(ht_a(2)) == 2 and n_sol(ht_a(6)) == 2,
     "transferencia, «Si se obtuvo {2, 6}»: falta a = 3/2, donde q_a(1) = 0 y la solución 1 es doble")

# =============================================================================================
# 4. Prácticas adicionales (ESTANDAR §4.5): combinada (d)
# =============================================================================================
import re as _re  # noqa: E402
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application  # noqa: E402
import comun as _comun  # noqa: E402


def _num_clave(s):
    """Valor numérico de una casilla de clave en LaTeX sencillo; None si no es un número."""
    s = _re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s.strip())
    s = _re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
    s = s.replace("\\cdot", "*").replace("\\left", "").replace("\\right", "").replace("{", "(").replace("}", ")").replace("^", "**")
    try:
        e = parse_expr(s, transformations=standard_transformations + (implicit_multiplication_application,))
        return e if getattr(e, "is_number", False) else None
    except Exception:
        return None


def oficiales_con_clave(valores):
    """Ids de los oficiales cuya clave numérica coincide con `valores`, en el mismo orden o como conjunto de ≥ 2 casillas distintas."""
    vals = [sp.nsimplify(v) for v in valores]
    hallados = []
    for fila in _comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv"):
        ks = [_num_clave(c) for c in fila["clave"].split(" | ")]
        if not ks or any(k is None for k in ks):
            continue
        ks = [sp.nsimplify(k) for k in ks]
        if ks == vals or (len(set(ks)) >= 2 and set(ks) == set(vals)):
            hallados.append(fila["id"])
    return hallados


# ---------- Combinada (d): k_a(x) = x³ + a x² − a x − 1  (ALG.RESTO + ALG.AMGM + ALG.SIM)
kc = x**3 + a * x**2 - a * x - 1
qc = x**2 + (a + 1) * x + 1
qk, rk = cociente(kc, x - 1)
al_ = sp.symbols("alpha", positive=True)
V.ok(sp.expand(kc - ((x**3 - 1) + a * x * (x - 1))) == 0, "combinada: k_a = (x³ − 1) + a·x(x − 1)",
     en=S_("respuestas:combinada", "k_a(x) = (x^3 - 1) + a\\,x(x - 1)"))
V.ok(sp.solve([x**3 - 1, x * (x - 1)], x, dict=True) == [{x: 1}] and sp.gcd(kc.subs(a, 0), kc.subs(a, 1)) == x - 1
     and sp.expand(kc.subs(a, 1) - kc.subs(a, 0) - x * (x - 1)) == 0 and sp.expand(kc.subs(a, 0) - (x**3 - 1)) == 0
     and (0**3 - 1) == -1 and sp.solve(x * (x - 1), x) == [0, 1],
     "combinada (1): x = 1 es la única solución común (x(x − 1) = 0 da 0 o 1; con 0, x³ − 1 = −1); k_1 − k_0 = x(x − 1) y mcd(k_0, k_1) = x − 1",
     en=S_("respuestas:combinada", "(1) Una solución común a todo $a$"))
V.ok(sp.expand(kc.subs(x, 1)) == 0, "combinada: k_a(1) = 1 + a − a − 1 = 0 para todo a",
     en=S_("respuestas:combinada", "Comprobación: $k_a(1) = 1 + a - a - 1 = 0$"))
V.ok(sp.expand((x - 1) * (x**2 + x + 1) - (x**3 - 1)) == 0 and sp.factor(a * x * (x - 1)).has(x - 1)
     and sp.expand((x**2 + x + 1) + a * x - qc) == 0 and sp.expand((x - 1) * ((x**2 + x + 1) + a * x) - kc) == 0,
     "combinada: x³ − 1 = (x − 1)(x² + x + 1) y a·x(x − 1) tienen el factor común x − 1; q_a = (x² + x + 1) + ax",
     en=S_("respuestas:combinada", "tienen el factor común $x - 1$"))
V.ok(rk == 0 and sp.expand(qk - qc) == 0 and sp.expand((x - 1) * qc - kc) == 0,
     "combinada: k_a = (x − 1)(x² + (a + 1)x + 1) (división exacta entre x − 1)")
V.confirmar("respuestas:combinada", "q_a", sp.Lambda(x, qk))
V.ok(sp.expand(kc.subs(x, al_) - (al_ - 1) * qc.subs(x, al_)) == 0 and sp.expand(qc.subs(x, al_) - (al_**2 + (a + 1) * al_ + 1)) == 0,
     "combinada (2): k_a(α) = (α − 1)q_a(α); si α ≠ 1 anula k_a, anula q_a",
     en=S_("respuestas:combinada", "(2) Si $\\alpha > 0$ y $\\alpha \\neq 1$"))
V.ok(sp.expand(qc.subs(x, al_) / al_ - (al_ + (a + 1) + 1 / al_)) == 0
     and sp.solve(al_ + (a + 1) + 1 / al_, a) == [-(al_ + 1 / al_) - 1],
     "combinada (2): q_a(α)/α = α + (a + 1) + 1/α, de donde α + 1/α = −(a + 1)",
     en=S_("respuestas:combinada", "Dividiendo entre $\\alpha \\neq 0$"))
V.ok(sp.simplify(al_ + 1 / al_ - 2 - (al_ - 1)**2 / al_) == 0 and sp.solve((al_ - 1)**2 / al_, al_) == [1]
     and all((t + 1 / t) > 2 for t in (R(1, 10), R(1, 3), R(1, 2), 2, 3, 10)) and sp.sqrt(sp.Rational(7) * (1 / sp.Rational(7))) == 1,
     "combinada (2): α + 1/α − 2 = (α − 1)²/α ≥ 0 para α > 0, con igualdad solo si α = 1 (desigualdad entre las medias)",
     en=S_("respuestas:combinada", "desigualdad entre las medias"))
V.ok(sp.solve_univariate_inequality(-(a + 1) > 2, a, relational=False) == sp.Interval.open(-sp.oo, -3) and sp.solve(-(a + 1) - 2, a) == [-3]
     and -(R(-7, 2) + 1) > 2 and not (-(R(-5, 2) + 1) > 2),
     "combinada (2): α ≠ 1 hace estricta la desigualdad: −(a + 1) > 2 ⇔ a < −3",
     en=S_("respuestas:combinada", "Como $\\alpha \\neq 1$, la desigualdad es estricta"))


def raices_pos_distintas_de_1(av):
    """Raíces reales positivas y distintas de 1 de q_a (exactas)."""
    return [rr for rr in sp.real_roots(sp.Poly(qc.subs(a, av), x)) if rr > 0 and sp.simplify(rr - 1) != 0]


ss = sp.symbols("ss", positive=True)
V.ok(all((len(raices_pos_distintas_de_1(R(k, 4))) == 2) == (R(k, 4) < -3) and (len(raices_pos_distintas_de_1(R(k, 4))) == 0) == (R(k, 4) >= -3)
         for k in range(-80, 41))
     and sp.discriminant(x**2 - ss * x + 1, x) == ss**2 - 4 and sp.expand((ss - 2) * (ss + 2) - (ss**2 - 4)) == 0
     and all(sp.discriminant(x**2 - sv * x + 1, x) > 0 for sv in (R(21, 10), 3, 10)) and sp.expand(qc.subs(a, -ss - 1) - (x**2 - ss * x + 1)) == 0
     and all(sum(rr for rr in sp.real_roots(sp.Poly(x**2 - sv * x + 1, x))) == sv for sv in (3, 10)),
     "combinada (2): para a < −3, q_a = x² − sx + 1 con s = −(a + 1) > 2 tiene D = s² − 4 > 0 y dos raíces positivas (suma s, producto 1); barrido a ∈ [−20, 10] (paso 1/4): existe α ⇔ a < −3",
     en=S_("respuestas:combinada", "Recíprocamente, si $a < -3$"))
V.ok(sp.expand(qc.subs(x, 1)) == a + 3 and sp.solve(qc.subs(x, 1), a) == [-3] and all(qc.subs({x: 1, a: av}) != 0 for av in (-4, -5, R(-13, 3))),
     "combinada (2): q_a(1) = a + 3 ≠ 0 si a < −3 (ninguna raíz vale 1)",
     en=S_("respuestas:combinada", "Ninguna de las dos es $1$"))
V.ok(sp.expand(qc.subs(a, -3) - (x - 1)**2) == 0 and sp.expand(kc.subs(a, -3) - (x - 1)**3) == 0 and n_sol(kc.subs(a, -3)) == 1,
     "combinada (2): a = −3 da q = (x − 1)² y k = (x − 1)³, una sola solución",
     en=S_("respuestas:combinada", "Con $a = -3$: $q_{-3}(x)"))
V.ok(sp.expand((al_ + 1 / al_)**2 - 2 - (al_**2 + 1 / al_**2)) == 0 and sp.expand((-(a + 1))**2 - 2 - ((a + 1)**2 - 2)) == 0,
     "combinada (3): α² + 1/α² = (α + 1/α)² − 2 = (a + 1)² − 2",
     en=S_("respuestas:combinada", "(3) \\M{\\alpha^2 + \\frac{1}{\\alpha^2}"))
a_c = R(-21, 4)
V.ok(sorted(sp.solve((a + 1)**2 - 2 - R(257, 16), a)) == [a_c, R(13, 4)] and R(257, 16) + 2 == R(289, 16) and sp.sqrt(R(289, 16)) == R(17, 4)
     and R(17, 4) - 1 == R(13, 4) and -R(17, 4) - 1 == a_c,
     "combinada (3): (a + 1)² − 2 = 257/16 ⇔ (a + 1)² = 289/16; a + 1 = ±17/4, a = 13/4 o a = −21/4",
     en=[S_("respuestas:combinada", "(a + 1)^2 - 2 = \\frac{257}{16} \\iff"), S_("respuestas:combinada", "$a + 1 = \\frac{17}{4}$ o")])
V.ok(a_c < -3 and not (R(13, 4) < -3) and -(R(13, 4) + 1) == -R(17, 4) and -R(17, 4) < 0 and -(a_c + 1) == R(17, 4) > 2,
     "combinada (3): solo a = −21/4 cumple a < −3; con a = 13/4, α + 1/α = −17/4 < 0, imposible con α > 0",
     en=S_("respuestas:combinada", "Solo vale $a = -\\frac{21}{4}$"))
V.ok(sp.expand(qc.subs(a, a_c) - (x**2 - R(17, 4) * x + 1)) == 0 and sp.expand(qc.subs(a, a_c) - R(1, 4) * (4 * x - 1) * (x - 4)) == 0
     and sp.expand((4 * x - 1) * (x - 4) - (4 * x**2 - 17 * x + 4)) == 0,
     "combinada (3): con a = −21/4, q_a = x² − (17/4)x + 1 = (1/4)(4x − 1)(x − 4)",
     en=S_("respuestas:combinada", "q_a(x) = x^2 - \\frac{17}{4}x + 1"))
V.ok(set(sp.roots(sp.Poly(kc.subs(a, a_c), x))) == {1, 4, R(1, 4)} and n_sol(kc.subs(a, a_c)) == 3 and n_reales(kc.subs(a, a_c)) == 3
     and sp.expand(kc.subs(a, a_c) - (x - 1) * (x - 4) * (4 * x - 1) / 4) == 0,
     "combinada (3): las soluciones de k_a con a = −21/4 son 1, 4 y 1/4",
     en=S_("respuestas:combinada", "Soluciones de $k_a(x) = 0$: $1$, $4$ y $\\frac{1}{4}$"))
V.ok(4 + R(1, 4) == R(17, 4) == -(a_c + 1) and 16 + R(1, 16) == R(257, 16) and R(1, 4)**2 + 4**2 == R(257, 16),
     "combinada (3): con α = 4, α + 1/α = 17/4 = −(a + 1) y α² + 1/α² = 257/16 (con α = 1/4 sale lo mismo)",
     en=S_("respuestas:combinada", "Comprobación con $\\alpha = 4$"))
V.ok(sp.expand(qc.subs(a, R(13, 4)) - R(1, 4) * (4 * x + 1) * (x + 4)) == 0 and sp.expand(qc.subs(a, R(13, 4)) - (x**2 + R(17, 4) * x + 1)) == 0
     and set(sp.roots(sp.Poly(qc.subs(a, R(13, 4)), x))) == {R(-1, 4), -4} and all(rr < 0 for rr in sp.roots(sp.Poly(qc.subs(a, R(13, 4)), x))),
     "combinada, «Si se obtuvo»: con a = 13/4, q_a = (1/4)(4x + 1)(x + 4), de raíces −1/4 y −4 (ninguna positiva)")
# Usa de verdad los tres sub-temas: sin la raíz fija no hay factor cuadrático; sin la desigualdad entre medias no hay a < −3;
# sin la simetría no se pasa de α² + 1/α² a a. Y la respuesta no coincide con la clave de ningún oficial.
V.ok(all(sp.expand(kc.subs({a: av, x: 1})) == 0 for av in (-5, -4, a_c, 7, 0)) and n_sol(kc.subs(a, -4)) == 3 and n_sol(kc.subs(a, -3)) == 1
     and n_sol(kc.subs(a, 0)) == 3,
     "combinada: x = 1 es solución de toda la familia, y el número de soluciones distintas cambia con a (tres si a ≠ −3; una si a = −3)")
V.ok(oficiales_con_clave([1, 4, R(1, 4)]) == [] and oficiales_con_clave([a_c]) == [] and oficiales_con_clave([1, R(1, 4), 4]) == []
     and oficiales_con_clave([-1, R(3, 2), R(-1, 2), R(1, 3), R(8, 3)]) == ["B2024-2"],
     "combinada: ninguna clave de oficial coincide con las soluciones (1, 4, 1/4) ni con a = −21/4; el detector sí encuentra la clave de este oficial")

V.fin()
