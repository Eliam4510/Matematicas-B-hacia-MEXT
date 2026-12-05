"""Verificación de MEXT 2008 · Sección 1 · Pregunta 2 (B2008-1-2).

Los renglones con «≡» (congruencia módulo un polinomio) no los entiende la máquina sola: aquí se
comprueban con el resto exacto de la división de polinomios (sp.rem), uno por renglón (en=…).
También se comprueban las cifras de las prácticas, la afirmación sobre la raíz doble de otro oficial
(con su clave) y el sentido de la Trampa.

Uso:  python contenido/oficiales/B2008-1-2/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, a, b, p, q = V.simbolos("x a b p q")

D = x**2 - x + 1          # divisor del oficial
D2 = x**2 + x + 1         # divisor de la gemela
E = x**2 + 1              # divisor del inciso (2) de la transferencia


def resto(P, div=D):
    """Resto de dividir P entre div (polinomios en x)."""
    return sp.rem(sp.Poly(P, x), sp.Poly(div, x)).as_expr()


def cong(A, B, div=D):
    """A ≡ B módulo div: div divide a A − B."""
    return sp.Poly(sp.expand(A - B), x).rem(sp.Poly(div, x)).is_zero


def divide(A, B):
    """B divide a A en Z[x]: (¿resto cero?, cociente)."""
    cociente, r = sp.div(sp.Poly(A, x), sp.Poly(B, x))
    return r.is_zero, cociente


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
r3, r2007 = resto(x**3), resto(x**2007)
V.ok(r3 == -1 and r2007 == -1, "resto de x³ y de x²⁰⁰⁷ entre x² − x + 1: −1 y −1 (división exacta de polinomios)")
V.clave([r3, r2007])
V.ok(sp.expand((x + 1) * D) == x**3 + 1 and sp.expand((x + 1) * D - 1) == x**3,
     "x³ + 1 = (x + 1)(x² − x + 1) y x³ = (x + 1)D − 1: cociente x + 1, resto −1")

# u⁶⁶⁹ + 1 divisible por u + 1 (669 impar); S = (x²⁰⁰⁷ + 1)/(x³ + 1) es un polinomio
u = sp.Symbol("u")
ok_u, S = divide(x**2007 + 1, x**3 + 1)
V.ok(sp.Poly(u**669 + 1, u).rem(sp.Poly(u + 1, u)).is_zero and (-1)**669 + 1 == 0 and ok_u and 669 % 2 == 1
     and sp.expand(S.as_expr() * (x**3 + 1) - (x**2007 + 1)) == 0 and sp.Poly(S.as_expr(), x).degree() == 2004
     and sp.expand((x + 1) * D * S.as_expr() - 1 - x**2007) == 0,
     "u⁶⁶⁹ + 1 es divisible por u + 1 (valor 0 en u = −1, 669 impar); S = (x²⁰⁰⁷ + 1)/(x³ + 1) es polinomio de grado 2004 "
     "y x²⁰⁰⁷ = (x + 1) D(x) S(x) − 1",
     en=("solucion", "Con $u = x^3$, el polinomio $u^{669} + 1$"))
# comprobación con x = 2: D(2) = 3 divide a P(2) − r(2)
V.ok(D.subs(x, 2) == 3 and 2**3 + 1 == 9 and (2**2007 + 1) % 3 == 0 and (2**3 + 1) % 3 == 0,
     "x = 2: D(2) = 3 divide a 2³ + 1 = 9 y a 2²⁰⁰⁷ + 1",
     en=("solucion", "Comprobación con $x = 2$: $D(2) = 3$"))
V.ok(all((m**2007 + 1) % (m * m - m + 1) == 0 and (m**3 + 1) % (m * m - m + 1) == 0 for m in range(-30, 31)),
     "D(m) divide a P(m) − r(m) para todo entero m (−30 ≤ m ≤ 30), con P = x²⁰⁰⁷ y r = −1")
# La comprobación con x = 2 cubre también la segunda casilla (paridad de 2007)
V.ok(2**2007 - (-1) == 2**2007 + 1 and (2**2007 + 1) % (2 + 1) == 0 and 2007 % 2 == 1
     and all(sp.Poly(u**n + 1, u).rem(sp.Poly(u + 1, u)).is_zero == (n % 2 == 1) for n in range(1, 30)),
     "segunda casilla con x = 2: 2²⁰⁰⁷ + 1 es múltiplo de 2 + 1 = 3; uⁿ + 1 es múltiplo de u + 1 si y solo si n es impar",
     en=("solucion", "Segunda casilla: $2^{2007} - (-1)"))
# Estrategia: la división de x³ entre D ocupa dos pasos (x³ = x·D + (x² − x); x² − x = D − 1) y da cociente x + 1, resto −1
V.ok(sp.expand(x**3 - (x * D + (x**2 - x))) == 0 and sp.expand(x**2 - x - (D - 1)) == 0
     and sp.div(sp.Poly(x**3, x), sp.Poly(D, x)) == (sp.Poly(x + 1, x), sp.Poly(-1, x)),
     "Estrategia: la división de x³ entre x² − x + 1 son dos pasos y da cociente x + 1 y resto −1")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: tabla de restos
V.ok(cong(x**2, x - 1), "x² ≡ x − 1", en=("solucion", "$x^2 = D(x) + (x - 1)$, es decir, $x^2 \\equiv x - 1$"))
V.ok(cong(x * x**2, x * (x - 1)) and cong(x**2 - x, (x - 1) - x) and cong(x**3, -1),
     "x³ = x·x² ≡ x(x − 1) = x² − x ≡ (x − 1) − x = −1",
     en=("solucion", "$x^3 = x \\cdot x^2 \\equiv x(x - 1)"))
V.ok(cong(x * x**3, -x) and cong(x**4, -x), "x⁴ = x·x³ ≡ −x", en=("solucion", "$x^4 = x \\cdot x^3 \\equiv -x$"))
V.ok(cong(x * x**4, -x**2) and cong(-x**2, -(x - 1)) and cong(x**5, 1 - x),
     "x⁵ = x·x⁴ ≡ −x² ≡ −(x − 1) = 1 − x", en=("solucion", "$x^5 = x \\cdot x^4 \\equiv -x^2"))
V.ok(cong(x * x**5, x * (1 - x)) and cong(x - x**2, x - (x - 1)) and cong(x**6, 1),
     "x⁶ = x·x⁵ ≡ x(1 − x) = x − x² ≡ x − (x − 1) = 1", en=("solucion", "$x^6 = x \\cdot x^5 \\equiv x(1 - x)"))
V.ok(2007 == 6 * 334 + 3 and cong((x**6)**334 * x**3, 1**334 * (-1)) and cong(x**2007, -1),
     "2007 = 6·334 + 3 y x²⁰⁰⁷ ≡ (x⁶)³³⁴ x³ ≡ −1", en=("solucion", "$2007 = 6 \\times 334 + 3$"))
tabla = [1, x, x - 1, -1, -x, 1 - x]
V.ok([resto(x**n) for n in range(6)] == tabla, "restos de x⁰, …, x⁵ entre D: 1, x, x − 1, −1, −x, 1 − x")
V.ok(all(resto(x**n) == tabla[n % 6] for n in range(0, 200)), "el resto de x^n depende solo de n módulo 6 (0 ≤ n < 200)")
V.ok(all(resto(x**(3 * m)) == (-1)**m for m in range(0, 60)), "x^(3m) deja resto (−1)^m (0 ≤ m < 60)")
A_, B_, C_, E_ = sp.symbols("A B C E")
V.ok(sp.expand(A_ * C_ - B_ * E_ - (A_ * (C_ - E_) + E_ * (A_ - B_))) == 0,
     "AC − BE = A(C − E) + E(A − B): las congruencias se multiplican")

# 2.2 La matemática detrás: evaluación en las raíces
X = sp.Symbol("X")                                   # símbolo sin supuestos para resolver en ℂ
cero = lambda z: sp.simplify(sp.expand_complex(sp.expand(z))) == 0  # noqa: E731
w = (1 + sp.sqrt(3) * sp.I) / 2
r2 = (1 - sp.sqrt(3) * sp.I) / 2
V.ok(set(sp.solve(X**2 - X + 1, X)) == {w, r2} and sp.discriminant(D, x) == -3 and 1 - 4 == -3
     and cero(sp.exp(sp.I * sp.pi / 3).rewrite(sp.cos) - w) and cero(sp.exp(-sp.I * sp.pi / 3).rewrite(sp.cos) - r2)
     and cero(D.subs(x, w)) and cero(sp.conjugate(w) - r2),
     "las raíces de D son (1 ± i√3)/2 = e^(±iπ/3), de discriminante −3",
     en=[("solucion", r"x^2 - x + 1 = 0 \iff x = \dfrac{1 \pm i\sqrt{3}}{2}"),
         ("solucion", r"cumple $\omega^2 = \omega - 1$")])
V.ok(cero(w**2 - (w - 1)) and cero(w**6 - 1) and sp.simplify(sp.arg(w) - sp.pi / 3) == 0,
     "ω² = ω − 1; ω⁶ = 1; arg ω = π/3 (giro de 60°)")
V.ok(cero(w * w**2 - w * (w - 1)) and cero(w * (w - 1) - (w**2 - w)) and cero(w**3 + 1),
     "ω³ = ω·ω² = ω(ω − 1) = ω² − ω = −1", en=("solucion", r"$\omega^3 = \omega \cdot \omega^2"))
V.ok(cero(w**2007 + 1) and cero((w**3)**669 + 1),
     "ω²⁰⁰⁷ = (ω³)⁶⁶⁹ = (−1)⁶⁶⁹ = −1", en=("solucion", r"$\omega^{2007} = (\omega^3)^{669}"))
V.ok(cero(w**2007 - (p * w + q).subs({p: 0, q: -1})),
     "r(ω) = ω²⁰⁰⁷ = −1 con r(x) = px + q (p, q reales)", en=("solucion", "Resto de $x^{2007}$: $r(x) = px + q$"))
V.ok(cero(p * w + q - ((q + p / 2) + p * sp.sqrt(3) / 2 * sp.I))
     and cero(((q + p / 2) + p * sp.sqrt(3) / 2 * sp.I).subs({p: 0, q: -1}) + 1),
     "pω + q = (q + p/2) + (p√3/2) i, que vale −1 con p = 0 y q = −1",
     en=("solucion", r"$p\omega + q = \left(q + \dfrac{p}{2}\right)"))
V.ok(sp.solve([p * sp.sqrt(3) / 2, q + p / 2 + 1], [p, q], dict=True) == [{p: 0, q: -1}],
     "parte imaginaria p√3/2 = 0 ⇒ p = 0; parte real q + p/2 = −1 ⇒ q = −1 (resto −1)",
     en=("solucion", r"Parte imaginaria: $\dfrac{p\sqrt{3}}{2} = 0$"))
V.ok(cero(w**2007 - resto(x**2007).subs(x, w)) and cero(w**3 - resto(x**3).subs(x, w)),
     "P(ω) = r(ω) para P = x²⁰⁰⁷ y P = x³ (el resto se lee en la raíz)")

# Cita: raíz doble en B2018-1-3 (necesita P′(α)); clave oficial a = −3, b = 11
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
P18 = x**4 + a * x**3 + a * x**2 + b * x - 6
sol_doble = sp.solve([P18.subs(x, 1), sp.diff(P18, x).subs(x, 1)], [a, b], dict=True)
sol_simple = sp.solve([P18.subs(x, 1)], [a, b], dict=True)
V.ok("(x - 1)^{2}" in filas["B2018-1-3"]["enunciado"] and sol_doble == [{a: -3, b: 11}] and len(sol_simple[0]) == 1
     and "-3" in filas["B2018-1-3"]["respuesta_oficial"] and "11" in filas["B2018-1-3"]["respuesta_oficial"],
     "cita: MEXT 2018 · 1-(3) pide divisibilidad por (x − 1)²: con P(1) = 0 sola queda una ecuación para dos incógnitas; "
     "con P′(1) = 0 también, a = −3 y b = 11 (clave oficial)")

# Citas a otros problemas: MEXT 2018 · 1-(5) usa el mismo ω (z = cos π/3 + i sen π/3, z³ = −1, z⁶ = 1)
# y MEXT 2009 · 1-(1), el divisor x² + x + 1 (raíces con x³ = 1, periodo 3); ambas contra su clave oficial.
zz = sp.cos(sp.pi / 3) + sp.I * sp.sin(sp.pi / 3)
f185, f091 = filas["B2018-1-5"], filas["B2009-1-1"]
V.ok("\\cos\\dfrac{1}{3}\\pi" in f185["enunciado"] and cero(zz - w) and cero(zz**3 + 1) and cero(zz**6 - 1)
     and cero(sum(zz**k for k in range(1, 6)) + 1) and f185["respuesta_oficial"].strip() == "-1",
     "cita: MEXT 2018 · 1-(5) usa z = cos π/3 + i sen π/3 = ω (raíz de x² − x + 1); z + … + z⁵ = −1, como su clave")
W = sp.Symbol("W")
V.ok("x^2 + x + 1 = 0" in f091["enunciado"] and resto(x**3, D2) == 1
     and all(resto(x**n, D2) == resto(x**(n % 3), D2) for n in range(0, 60))
     and sp.rem(W**10 + W**5 + 3, W**2 + W + 1, W) == 2 and f091["respuesta_oficial"].strip() == "2",
     "cita: MEXT 2009 · 1-(1): raíces de x² + x + 1 con x³ = 1 y periodo 3; ω¹⁰ + ω⁵ + 3 = 2, como su clave")
# Método general: con raíces reales y sencillas (x² − 1) la evaluación es inmediata
V.ok(set(sp.solve(x**2 - 1, x)) == {-1, 1} and sp.Poly(D, x).count_roots() == 0,
     "método general: x² − 1 tiene raíces reales ±1; x² − x + 1 no tiene raíces reales (evaluar exige aritmética compleja)")

# 2.3 Método directo y general
V.ok(cong(x**3, -1) and sp.expand((x + 1) * D) == x**3 + 1, "método directo: x³ + 1 = (x + 1) D, de donde x³ ≡ −1",
     en=("solucion", "$x^3 + 1 = (x + 1)\\,D(x)$, de donde $x^3 \\equiv -1$"))
V.ok(cong((x**3)**669, (-1)**669) and (-1)**669 == -1 and cong(x**2007, -1),
     "método directo: x²⁰⁰⁷ = (x³)⁶⁶⁹ ≡ (−1)⁶⁶⁹ = −1",
     en=("solucion", "$x^{2007} = (x^3)^{669} \\equiv (-1)^{669} = -1$"))

# =============================================================================================
# 3. Trampa y reglas
# =============================================================================================
V.ok(sp.expand((x - 1) * D2) == x**3 - 1 and resto(x**3, D2) == 1 and resto(x**3) != 1 and 1**669 == 1
     and sp.expand((x + 1) * D) == x**3 + 1 and (-1)**669 == -1,
     "Trampa: x³ − 1 = (x − 1)(x² + x + 1) es del divisor x² + x + 1; para x² − x + 1 vale x³ + 1 = (x + 1)(x² − x + 1)")
V.ok(D.subs(x, 2) == 3 and (2**3 - 1) % 3 != 0 and (2**3 + 1) % 3 == 0 and 2**3 - 1 == 7 and 2**3 + 1 == 9,
     "Trampa, comprobación: con x = 2, D(2) = 3 no divide a 2³ − 1 = 7 pero sí a 2³ + 1 = 9")
V.ok(all(resto(x**(3 * m)) == (-1)**m for m in range(0, 20)) and resto(x**3, D2) == 1
     and all(resto(x**(3 * m), D2) == 1 for m in range(0, 20)),
     "reglas: con x³ + 1 ⇒ x³ ≡ −1 y x^(3m) ≡ (−1)^m; con x³ − 1 ⇒ x³ ≡ 1")
# Trampa: el control con x = 2 también descarta la segunda casilla errónea, (−1)⁶⁶⁹ = 1
V.ok((2**2007 + 1) % 3 == 0 and (2**2007 - 1) % 3 != 0 and 2007 % 2 == 1 and resto(x**2007) != 1,
     "Trampa: 2²⁰⁰⁷ + 1 es múltiplo de 3 y 2²⁰⁰⁷ − 1 no (2007 impar): detecta el resto 1 de la segunda casilla")
# Regla 2 (hipótesis de raíces distintas): con divisor (x − 1)², P(1) no basta; P(1) y P'(1) sí
Dd = (x - 1)**2
V.ok(resto(x**3, Dd) == 3 * x - 2 and resto(x**2, Dd) == 2 * x - 1 and (x**3).subs(x, 1) == (x**2).subs(x, 1)
     and all(sp.expand(resto(Pp, Dd) - (sp.diff(Pp, x).subs(x, 1) * (x - 1) + Pp.subs(x, 1))) == 0
             for Pp in (x**3, x**2, x**7 - 2 * x, x**2007)),
     "regla 2: con raíz doble, x³ y x² valen lo mismo en 1 y tienen restos distintos; P(1) y P'(1) determinan el resto")
# Regla 3: condición necesaria, no suficiente (un resto erróneo congruente pasa la prueba con m = 2)
V.ok((2**3 - 2) % 3 == 0 and resto(x**3) != 2,
     "regla 3: el resto erróneo 2 también pasa el control con m = 2 (2³ − 2 = 6): la prueba solo descarta errores")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: x³ y x²⁰¹³ entre x² + x + 1
g3, g2013 = resto(x**3, D2), resto(x**2013, D2)
V.ok(g3 == 1 and g2013 == 1 and 2013 == 3 * 671, "gemela: resto de x³ y de x²⁰¹³ entre x² + x + 1: 1 y 1")
V.ok((g3, g2013) != (-1, -1), "gemela: la respuesta (1, 1) no es la del oficial (−1, −1)")
V.ok(sp.expand((x - 1) * D2 + 1) == x**3, "gemela: x³ = (x − 1)(x² + x + 1) + 1")
ok_g, Sg = divide(x**2013 - 1, x**3 - 1)
V.ok(sp.Poly(u**671 - 1, u).rem(sp.Poly(u - 1, u)).is_zero and 1**671 - 1 == 0 and ok_g
     and sp.expand((x - 1) * D2 * Sg.as_expr() + 1 - x**2013) == 0,
     "gemela: u⁶⁷¹ − 1 es divisible por u − 1 y x²⁰¹³ = (x − 1) D(x) S(x) + 1 con S polinomio",
     en=("respuestas", "Con $u = x^3$, el polinomio $u^{671} - 1$"))
V.ok(D2.subs(x, 2) == 7 and 2**3 - 1 == 7 and (2**2013 - 1) % 7 == 0 and (2**3 + 1) % 7 != 0 and 2**3 + 1 == 9,
     "gemela: con x = 2, D(2) = 7 divide a 2³ − 1 = 7 y a 2²⁰¹³ − 1; no divide a 2³ + 1 = 9 («Si se obtuvo −1»)",
     en=("respuestas", "Comprobación con $x = 2$: $D(2) = 7$"))
V.ok(resto(x**3, D) == -1 and resto(x**2013, D) == -1 and sp.expand((x + 1) * D) == x**3 + 1,
     "gemela, «Si se obtuvo −1 y −1»: son los restos entre x² − x + 1 (el oficial), no entre x² + x + 1")

# Variación: x¹⁰⁰ + x⁵⁰ + x entre x² − x + 1
Pv = x**100 + x**50 + x
V.ok(resto(Pv) == x - 1, "variación: el resto de x¹⁰⁰ + x⁵⁰ + x entre x² − x + 1 es x − 1")
V.ok(cong(x**3, -1) and cong(x**6, 1), "variación: x³ ≡ −1 y x⁶ ≡ 1",
     en=("respuestas", "$x^3 \\equiv -1$, de donde $x^6 \\equiv 1$"))
V.ok(100 == 6 * 16 + 4 and cong((x**6)**16 * x**4, x**4) and cong(x**100, x**4),
     "variación: x¹⁰⁰ = (x⁶)¹⁶ x⁴ ≡ x⁴", en=("respuestas", "$100 = 6 \\times 16 + 4$"))
V.ok(cong(x * x**3, -x) and cong(x**4, -x), "variación: x⁴ = x·x³ ≡ −x",
     en=("respuestas", "$x^4 = x \\cdot x^3 \\equiv -x$"))
V.ok(50 == 6 * 8 + 2 and cong(x**50, x**2) and cong(x**2, x - 1) and cong(x**50, x - 1),
     "variación: x⁵⁰ ≡ x² ≡ x − 1", en=("respuestas", "$50 = 6 \\times 8 + 2$"))
V.ok(cong(Pv, -x + (x - 1) + x), "variación: x¹⁰⁰ + x⁵⁰ + x ≡ −x + (x − 1) + x",
     en=("respuestas", "$x^{100} + x^{50} + x \\equiv -x + (x - 1) + x$"))
V.ok(D.subs(x, 2) == 3 and 2**100 + 2**50 + 2 - (2 - 1) == 2**100 + 2**50 + 1 and (2**100 + 2**50 + 1) % 3 == 0
     and 2**2 % 3 == 1,
     "variación: con x = 2, D(2) = 3 divide a 2¹⁰⁰ + 2⁵⁰ + 1",
     en=("respuestas", "Comprobación con $x = 2$: $D(2) = 3$ divide a"))
V.ok(resto(x**50) == x - 1 and sp.expand(-x + x**2 + x) == x**2 and sp.Poly(x**2, x).degree() == 2,
     "variación, «Si se obtuvo x²»: −x + x² + x = x², de grado 2, sin reducir x⁵⁰ ≡ x² ≡ x − 1")
V.ok(resto(Pv) not in (resto(x**3), resto(x**2007)), "variación: respuesta distinta de la del oficial")

# Transferencia: f = x²⁰¹⁰ + x¹⁰⁰⁵ + 1
f = x**2010 + x**1005 + 1
t1, t2 = resto(f, D), resto(f, E)
V.ok(t1 == 1 and t2 == x, "transferencia: el resto de f entre x² − x + 1 es 1 y entre x² + 1, x")
V.ok(cong(x**3, -1) and cong(x**2010, 1) and cong(x**1005, -1) and 2010 == 3 * 670 and 1005 == 3 * 335
     and (-1)**670 == 1 and (-1)**335 == -1,
     "transferencia (1): x³ ≡ −1, x²⁰¹⁰ ≡ 1, x¹⁰⁰⁵ ≡ −1",
     en=[("respuestas", "(1) Con $D(x) = x^2 - x + 1$"), ("respuestas", "$2010 = 3 \\times 670$"),
         ("respuestas", "$1005 = 3 \\times 335$")])
V.ok(cong(f, 1 + (-1) + 1) and resto(f) == 1, "transferencia (1): f ≡ 1 + (−1) + 1 = 1",
     en=("respuestas", "$f(x) \\equiv 1 + (-1) + 1 = 1$"))
V.ok(cong(x**2, -1, E) and sp.expand(E - 1) == x**2 and cong(x**2010, -1, E) and cong(x**1005, x, E)
     and 2010 == 2 * 1005 and 1005 == 1 + 2 * 502 and (-1)**1005 == -1 and (-1)**502 == 1,
     "transferencia (2): x² ≡ −1, x²⁰¹⁰ ≡ −1, x¹⁰⁰⁵ ≡ x entre x² + 1",
     en=[("respuestas", "(2) Con $E(x) = x^2 + 1$"), ("respuestas", "$x^{2010} = (x^2)^{1005}"),
         ("respuestas", "$x^{1005} = x\\,(x^2)^{502}")])
V.ok(cong(f, -1 + x + 1, E) and resto(f, E) == x, "transferencia (2): f ≡ −1 + x + 1 = x",
     en=("respuestas", "$f(x) \\equiv -1 + x + 1 = x$"))
V.ok(E.subs(x, 2) == 5 and 2**4 == 16 and 16 % 5 == 1 and 4 + 2 - 1 == 5 and (2**2010 + 2**1005 - 1) % 5 == 0,
     "transferencia (2): con x = 2, E(2) = 5 divide a 2²⁰¹⁰ + 2¹⁰⁰⁵ − 1",
     en=("respuestas", "Comprobación con $x = 2$: $E(2) = 5$"))
V.ok(resto(f, D2) == 3 and resto(x**3, D2) == 1 and resto(x**1005, D) == -1,
     "transferencia, «Si se obtuvo (1) 3»: es el resto entre x² + x + 1 (x³ ≡ 1); entre x² − x + 1 el central deja −1")
V.ok((t1, t2) != (-1, -1) and t1 != r3, "transferencia: respuesta distinta de la del oficial")

# ---------------------------------------------------------------------------------------------
# Prácticas adicionales (d combinada, e números con intención) y propiedad que conserva la gemela
# ---------------------------------------------------------------------------------------------
def coincide_con_alguna_clave(valores):
    """Devuelve el id del oficial cuya clave (casilla por casilla) coincide con valores, o None."""
    for fila in filas.values():
        claves = [c_.strip() for c_ in fila["clave"].split(" | ")]
        if len(claves) == len(valores) and all(V._coincide(v_, o_) for v_, o_ in zip(valores, claves)):
            return fila["id"]
    return None


def es_constante(P_):
    return sp.Poly(P_, x).degree() <= 0


# --- Gemela: conserva la propiedad «exponente múltiplo de 3 (impar)», con x² + x + 1 (donde la paridad no influye)
V.ok(2007 % 3 == 0 and 669 % 2 == 1 and 2013 % 3 == 0 and 671 % 2 == 1 and es_constante(resto(x**2013, D2))
     and es_constante(resto(x**2007, D)) and resto(x**2013, D2) == 1,
     "gemela: conserva la propiedad del oficial: 2007 = 3·669 y 2013 = 3·671 son múltiplos impares de 3 y dejan resto constante")

# --- d · Combinada: ALG.RESTO con CUA.VIETA. α, β raíces de x² − x + 1 (α + β = 1, αβ = 1)
import mpmath  # noqa: E402

mpmath.mp.dps = 80
wm = [mpmath.mpc(mpmath.mpf(1) / 2, mpmath.sqrt(3) / 2), mpmath.mpc(mpmath.mpf(1) / 2, -mpmath.sqrt(3) / 2)]   # α, β


def casi(z, v=0):
    return abs(z - v) < mpmath.mpf(10)**-50


def pot(n):
    """α^n + β^n con 80 cifras."""
    return wm[0]**n + wm[1]**n


def pq(n):
    """(p, q) con px + q el resto de x^n entre x² − x + 1."""
    r_ = sp.Poly(resto(x**n), x)
    return r_.coeff_monomial(x), r_.coeff_monomial(1)


raices = sp.solve(sp.Symbol("X")**2 - sp.Symbol("X") + 1, sp.Symbol("X"))
V.ok(sp.simplify(raices[0] + raices[1] - 1) == 0 and sp.simplify(sp.expand(raices[0] * raices[1]) - 1) == 0
     and all(casi(w**2 - w + 1) for w in wm) and casi(wm[0] + wm[1], 1) and casi(wm[0] * wm[1], 1)
     and sp.Poly(D, x).all_coeffs() == [1, -1, 1],
     "combinada: α + β = −(−1) = 1 y αβ = 1 (relaciones entre raíces y coeficientes de x² − x + 1)",
     en=("respuestas:combinada", "Relaciones entre raíces y coeficientes"))
V.ok(sp.expand((x + 1) * D) == x**3 + 1 and cong(x**3, -1) and all(casi(w**3, -1) for w in wm),
     "combinada: x³ + 1 = (x + 1)(x² − x + 1), de donde x³ ≡ −1 (y α³ = β³ = −1)",
     en=("respuestas:combinada", "$x^3 + 1 = (x + 1)(x^2 - x + 1)$, de donde"))
V.ok(2025 == 3 * 675 and 675 % 2 == 1 and cong((x**3)**675, (-1)**675) and (-1)**675 == -1 and cong(x**2025, -1)
     and resto(x**2025) == -1,
     "combinada: 2025 = 3·675 y x²⁰²⁵ = (x³)⁶⁷⁵ ≡ (−1)⁶⁷⁵ = −1",
     en=("respuestas:combinada", r"$2025 = 3 \times 675$"))
V.ok(all(casi(w**2 - w + 1) for w in wm) and all(casi(w**2025, -1) for w in wm)
     and sp.simplify(sp.expand_complex(sp.exp(sp.I * sp.pi / 3)**2025 + 1)) == 0,
     "combinada: α y β anulan el divisor y α²⁰²⁵ = β²⁰²⁵ = −1 (80 cifras; α = e^(iπ/3))",
     en=("respuestas:combinada", "anulan el divisor"))
V.ok(casi(pot(2025), -2) and (-1) + (-1) == -2,
     "combinada: α²⁰²⁵ + β²⁰²⁵ = −1 + (−1) = −2",
     en=("respuestas:combinada", r"$\alpha^{2025} + \beta^{2025} = -1 + (-1) = -2$"))
V.ok(1000 == 6 * 166 + 4 and cong(x**6, 1) and cong(x**1000, x**4) and cong(x**4, -x) and cong(x**1000, -x)
     and resto(x**1000) == -x,
     "combinada: 1000 = 6·166 + 4, x⁶ ≡ 1 y x¹⁰⁰⁰ ≡ x⁴ = x·x³ ≡ −x",
     en=("respuestas:combinada", r"$1000 = 6 \times 166 + 4$ y $x^6 \equiv 1$"))
V.ok(all(casi(w**1000, -w) for w in wm) and casi(pot(1000), -(wm[0] + wm[1])) and casi(pot(1000), -1),
     "combinada: α¹⁰⁰⁰ = −α, β¹⁰⁰⁰ = −β y α¹⁰⁰⁰ + β¹⁰⁰⁰ = −(α + β) = −1",
     en=("respuestas:combinada", r"$\alpha^{1000} = -\alpha$"))
# Con el resto px + q: α^n + β^n = p(α + β) + 2q
V.ok(all(casi(pq(n)[0] * (wm[0] + wm[1]) + 2 * pq(n)[1], pot(n)) for n in range(0, 60))
     and [pq(2025)[0] + 2 * pq(2025)[1], pq(1000)[0] + 2 * pq(1000)[1]] == [-2, -1],
     "combinada: α^n + β^n = p(α + β) + 2q con px + q el resto de x^n (0 ≤ n < 60); n = 2025 da −2 y n = 1000 da −1")
# Comprobación solo con Vieta: s_n = s_{n−1} − s_{n−2}
sn = [2, 1]
for _ in range(2, 2100):
    sn.append(sn[-1] - sn[-2])
V.ok(all(sp.expand(x**n - x**(n - 1) + x**(n - 2) - x**(n - 2) * D) == 0 for n in range(2, 40))
     and sn[:2] == [2, 1] and sp.Poly(D, x).all_coeffs() == [1, -1, 1]
     and all(casi(pot(n), sn[n]) for n in range(0, 60)),
     "combinada: s_n = αⁿ + βⁿ cumple s_n = s_{n−1} − s_{n−2} (de α² = α − 1, β² = β − 1), con s_0 = 2 y s_1 = 1; coincide con los valores numéricos (0 ≤ n < 40)",
     en=("respuestas:combinada", "Comprobación solo con Vieta"))
V.ok(sn[:7] == [2, 1, -1, -2, -1, 1, 2] and sn[6] == sn[0] and sn[7] == sn[1] and all(sn[n + 6] == sn[n] for n in range(0, 2000)),
     "combinada: s_0, …, s_6 = 2, 1, −1, −2, −1, 1, 2 y s_{n+6} = s_n (periodo 6)",
     en=("respuestas:combinada", r"$s_0, s_1, \dots, s_6 = 2, 1, -1, -2, -1, 1, 2$"))
V.ok(2025 == 6 * 337 + 3 and 1000 == 6 * 166 + 4 and sn[2025] == sn[3] == -2 and sn[1000] == sn[4] == -1,
     "combinada: 2025 = 6·337 + 3 y 1000 = 6·166 + 4, de donde s_2025 = s_3 = −2 y s_1000 = s_4 = −1",
     en=("respuestas:combinada", r"$2025 = 6 \times 337 + 3$"))
# Si se obtuvo 0: solo el término independiente del resto −x da 2q = 0; falta p(α + β) = −1
V.ok(pq(1000)[1] * 2 == 0 and casi(pq(1000)[0] * (wm[0] + wm[1]), -1),
     "combinada, «Si se obtuvo 0»: 2q = 0 y p(α + β) = −1 con el resto −x")
V.ok(coincide_con_alguna_clave([-2, -1]) is None and (-2, -1) != (-1, -1),
     "combinada: la respuesta (−2, −1) no coincide con la clave de ningún oficial ni con la del oficial (−1, −1)")

# --- f · Números con intención: n múltiplo de 3 deja resto constante (±1 entre D, 1 entre D2); n = 3m + 1, 3m + 2, no
V.ok(sp.expand((x + 1) * D) == x**3 + 1 and sp.expand((x - 1) * D2) == x**3 - 1 and cong(x**3, -1) and cong(x**3, 1, D2),
     "intención: x³ + 1 = (x + 1)D y x³ − 1 = (x − 1)E, de donde x³ ≡ −1 módulo D y x³ ≡ 1 módulo E",
     en=("respuestas:intencion", "$x^3 + 1 = (x + 1)\\,D(x)$ y $x^3 - 1 = (x - 1)\\,E(x)$"))
V.ok(1995 == 3 * 665 and 665 % 2 == 1 and cong((x**3)**665, (-1)**665) and resto(x**1995) == -1 and resto(x**1995, D2) == 1
     and cong(x**1995, -1) and cong(x**1995, 1, D2),
     "intención (1): 1995 = 3·665, x¹⁹⁹⁵ ≡ −1 módulo D y ≡ 1 módulo E",
     en=("respuestas:intencion", "(1) $1995 = 3 \\times 665$"))
V.ok(1998 == 3 * 666 and 666 % 2 == 0 and resto(x**1998) == 1 and resto(x**1998, D2) == 1,
     "intención (1): 1998 = 3·666, x¹⁹⁹⁸ ≡ 1 módulo D y ≡ 1 módulo E",
     en=("respuestas:intencion", "$1998 = 3 \\times 666$"))
V.ok(1996 == 3 * 665 + 1 and resto(x**1996) == -x and resto(x**1996, D2) == x
     and cong(x * (x**3)**665, -x) and cong(x * (x**3)**665, x, D2),
     "intención (2): 1996 = 3·665 + 1, x¹⁹⁹⁶ ≡ −x módulo D y ≡ x módulo E",
     en=("respuestas:intencion", "(2) $1996 = 3 \\times 665 + 1$"))
V.ok(all(resto(x**n, D) == (-1)**(n // 3) and resto(x**n, D2) == 1 for n in range(0, 150, 3)),
     "intención (3): n = 3m deja el resto constante (−1)^m entre D y 1 entre E (0 ≤ n < 150)",
     en=("respuestas:intencion", "(3) Si $n = 3m$"))
V.ok(all(resto(x**(3 * m + 1), D) == (-1)**m * x and resto(x**(3 * m + 1), D2) == x
         and resto(x**(3 * m + 2), D) == (-1)**m * (x - 1) and resto(x**(3 * m + 2), D2) == -x - 1
         and not es_constante(resto(x**(3 * m + 1), D)) and not es_constante(resto(x**(3 * m + 2), D2))
         and not es_constante(resto(x**(3 * m + 2), D)) and not es_constante(resto(x**(3 * m + 1), D2))
         for m in range(0, 50))
     and cong(x**2, x - 1) and cong(x**2, -x - 1, D2),
     "intención (3): n = 3m + 1 deja (−1)^m x entre D y x entre E; n = 3m + 2, (−1)^m (x − 1) y −x − 1; ninguno es constante (0 ≤ m < 50)",
     en=("respuestas:intencion", "Si $n = 3m + 1$: restos"))
V.ok([resto(x**n, D) for n in range(6)] == [1, x, x - 1, -1, -x, 1 - x]
     and [resto(x**n, D2) for n in range(3)] == [1, x, -x - 1]
     and all(resto(x**n, D) == resto(x**(n % 6), D) and resto(x**n, D2) == resto(x**(n % 3), D2) for n in range(0, 150))
     and [n for n in range(6) if es_constante(resto(x**n, D))] == [0, 3],
     "intención (3): restos de x⁰, …, x⁵ entre D: 1, x, x − 1, −1, −x, 1 − x (periodo 6); entre E: 1, x, −x − 1 (periodo 3); solo x⁰ y x³ constantes",
     en=("respuestas:intencion", r"Restos de $x^0, \dots, x^5$ entre $D$"))
# La propiedad: el resto de x^n es constante exactamente cuando n es múltiplo de 3 (D y E); el contraejemplo 1996 no la cumple
V.ok(all(es_constante(resto(x**n, D)) == (n % 3 == 0) and es_constante(resto(x**n, D2)) == (n % 3 == 0) for n in range(0, 200))
     and 1995 % 3 == 0 and 1998 % 3 == 0 and 1996 % 3 != 0
     and es_constante(resto(x**1995, D)) and es_constante(resto(x**1998, D)) and not es_constante(resto(x**1996, D))
     and es_constante(resto(x**1995, D2)) and es_constante(resto(x**1998, D2)) and not es_constante(resto(x**1996, D2)),
     "intención: el resto de x^n es constante si y solo si 3 divide a n (con D y con E, 0 ≤ n < 200); 1995 y 1998 cumplen la propiedad y 1996 no")
V.ok(D.subs(x, 2) == 3 and D2.subs(x, 2) == 7
     and all((2**1995 + 1) % 3 == 0 and (2**1998 - 1) % 3 == 0 and (2**1996 + 2) % 3 == 0
             and (2**1995 - 1) % 7 == 0 and (2**1998 - 1) % 7 == 0 and (2**1996 - 2) % 7 == 0 for _ in [0])
     and (2**1995 - 1) % 3 != 0 and (2**1996 + 2 - 4) % 3 != 0,
     "intención: con x = 2, D(2) = 3 divide a 2¹⁹⁹⁵ + 1, 2¹⁹⁹⁸ − 1 y 2¹⁹⁹⁶ + 2; E(2) = 7 divide a 2¹⁹⁹⁵ − 1, 2¹⁹⁹⁸ − 1 y 2¹⁹⁹⁶ − 2",
     en=("respuestas:intencion", "Comprobación con $x = 2$, con $D(2) = 3$"))
V.ok(resto(x**1996, D2) == x and resto(x**1996, D) == -x and resto(x**1996, D2) != -x and cong((x**3)**665, 1, D2),
     "intención, «Si se obtuvo (2) −x entre E»: con E, (x³)⁶⁶⁵ ≡ 1 y el resto es x, no −x")
V.ok(coincide_con_alguna_clave([-1, 1, 1, 1]) is None and coincide_con_alguna_clave([-1, 1, 1, 1, -x, x]) is None
     and coincide_con_alguna_clave([-x, x]) is None and (-1, 1, 1, 1) != (1, 1),
     "intención: la respuesta completa (−1, 1, 1, 1 | −x, x | múltiplos de 3) no coincide con la clave de ningún oficial ni con la gemela (1, 1)")

V.fin()
