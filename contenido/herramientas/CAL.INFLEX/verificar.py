"""Verificación de la Herramienta «Cúbica trasladada a su punto de inflexión» (CAL.INFLEX).

Uso:  python contenido/herramientas/CAL.INFLEX/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, X, a, b, c, d, alpha = V.simbolos("x X a b c d alpha")
R = sp.Rational
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# 1. Resultado y demostración simbólica para f(x) = ax^3 + bx^2 + cx + d
F = a * x**3 + b * x**2 + c * x + d
dF = sp.diff(F, x)
d2F = sp.diff(F, x, 2)
V.ok(sp.expand(dF - (3 * a * x**2 + 2 * b * x + c)) == 0 and sp.expand(d2F - (6 * a * x + 2 * b)) == 0,
     "derivadas: f'(x) = 3ax² + 2bx + c y f''(x) = 6ax + 2b")

tras = sp.expand(F.subs(x, X + alpha) - F.subs(x, alpha))
esperada = sp.expand(a * X**3 + (d2F.subs(x, alpha) / 2) * X**2 + dF.subs(x, alpha) * X)
V.ok(tras == esperada,
     "traslación: f(X + α) - f(α) = aX³ + (f''(α)/2)X² + f'(α)X",
     en=[("herramienta", "Al mover $(\\alpha, f(\\alpha))$ al origen"),
         ("herramienta", "\\Ini{Y}{= a(X + \\alpha)^3"),
         ("herramienta", "\\Sig{= aX^3 + (3a\\alpha + b)\\,X^2"),
         ("herramienta", "\\Sig{= aX^3 + \\dfrac{f''(\\alpha)}{2}\\,X^2")])

# El coeficiente de X^k es f^(k)(α)/k! (Taylor exacto en grado 3)
V.ok(sp.diff(F, x, 3) == 6 * a
     and all(sp.simplify(sp.Poly(tras, X).coeff_monomial(X**k) - sp.diff(F, x, k).subs(x, alpha) / sp.factorial(k)) == 0
             for k in (1, 2, 3)),
     "Taylor exacto en grado 3: f''' = 6a y el coeficiente de X^k es f^(k)(α)/k! (k = 1, 2, 3)",
     en=[("herramienta", "Como $f'''(x) = 6a$")])

# «Cuándo sirve» 1: el desarrollo de Taylor en r (f(r), f'(r)) da el resto entre (x - r)^2 y la raíz doble en cualquier grado
r_, = V.simbolos("r_")
G5 = sum(sp.Symbol(f"g{k}") * x**k for k in range(6))
resto = sp.rem(sp.Poly(G5, x), sp.Poly((x - r_)**2, x))
V.ok(sp.expand(resto.as_expr() - (G5.subs(x, r_) + sp.diff(G5, x).subs(x, r_) * (x - r_))) == 0,
     "resto de un polinomio de grado 5 entre (x - r)² = f(r) + f'(r)(x - r) (ALG.RESTO)")
# Criterio de raíz doble en ambos sentidos: resto nulo ⇔ f(r) = f'(r) = 0 (mismas soluciones en g0, g1)
g0, g1 = sp.Symbol("g0"), sp.Symbol("g1")
V.ok(sp.solve(resto.all_coeffs(), [g0, g1], dict=True)
     == sp.solve([G5.subs(x, r_), sp.diff(G5, x).subs(x, r_)], [g0, g1], dict=True)
     and sp.rem(sp.Poly((x - 1)**2 * (x + 3), x), sp.Poly((x - 1)**2, x)).is_zero
     and ((x - 1)**2 * (x + 3)).subs(x, 1) == 0 and sp.diff((x - 1)**2 * (x + 3), x).subs(x, 1) == 0
     and not sp.rem(sp.Poly((x - 1) * (x + 3), x), sp.Poly((x - 1)**2, x)).is_zero
     and sp.diff((x - 1) * (x + 3), x).subs(x, 1) != 0,
     "criterio de raíz doble: (x - r)² | f ⇔ f(r) = f'(r) = 0 (ambos sentidos en grado 5 genérico; ejemplos (x - 1)²(x + 3) y (x - 1)(x + 3), este con f'(1) ≠ 0)")

# Punto de inflexión alpha = -b/(3a), forma impar y simetría central
alpha_inf = sp.solve(sp.Eq(d2F.subs(x, alpha), 0), alpha)
V.ok(alpha_inf == [-b / (3 * a)]
     and sp.expand(d2F - 6 * a * (x - (-b / (3 * a)))) == 0,
     "f''(α) = 0 ⇔ α = -b/(3a) y f''(x) = 6a(x - α) cambia de signo en α (a ≠ 0)")
p_inf = sp.simplify(dF.subs(x, -b / (3 * a)))
V.igual(p_inf, c - b**2 / (3 * a), "p = f'(-b/(3a)) = c - b²/(3a)")
Y_odd = sp.expand(tras.subs(alpha, -b / (3 * a)))
V.ok(sp.simplify(Y_odd - (a * X**3 + p_inf * X)) == 0
     and sp.simplify(Y_odd.subs(X, -X) + Y_odd) == 0
     and sp.simplify(F.subs(x, -b / (3 * a) + X) + F.subs(x, -b / (3 * a) - X) - 2 * F.subs(x, -b / (3 * a))) == 0,
     "en α = -b/(3a): Y = aX³ + pX es impar y f(α + X) + f(α - X) = 2f(α)",
     en=[("herramienta", "El coeficiente de $X^2$ se anula si y solo si"),
         ("herramienta", "Así resulta $Y = aX^3 + pX$")])

# Forma centrada (último renglón de la Demostración): f(x) = a(x - α)³ + p(x - α) + f(α)
al0 = -b / (3 * a)
V.ok(sp.simplify(a * (x - al0)**3 + p_inf * (x - al0) + F.subs(x, al0) - F) == 0,
     "forma centrada: f(x) = a(x - α)³ + p(x - α) + f(α) con α = -b/(3a)")
# Notación de «Cuándo sirve» 1 para la cúbica mónica x³ + Ax² + Bx + C: α = -A/3 y p = B - A²/3
A_, B_, C_ = V.simbolos("A_ B_ C_")
monica = {a: 1, b: A_, c: B_}
V.ok(sp.simplify(al0.subs(monica) + A_ / 3) == 0 and sp.simplify(p_inf.subs(monica) - (B_ - A_**2 / 3)) == 0,
     "cúbica mónica x³ + ax² + bx + c: α = -a/3 y p = b - a²/3 («Cuándo sirve» 1)")

# Propiedad de «Cuándo sirve»: cuando existen dos extremos locales, equidistan de α y f(α) es su media
# Si f(x) = a(x - α)^3 - 3a h^2 (x - α) + β con h > 0, extremos en α ± h
h, beta = V.simbolos("h beta")
F_sym = a * (x - alpha)**3 - 3 * a * h**2 * (x - alpha) + beta
V.ok(sp.solve(sp.diff(F_sym, x), x) in ([alpha - h, alpha + h], [alpha + h, alpha - h])
     and sp.simplify((F_sym.subs(x, alpha - h) + F_sym.subs(x, alpha + h)) / 2 - F_sym.subs(x, alpha)) == 0,
     "cuándo sirve: los extremos locales α ± h son simétricos respecto de α y f(α) es la media aritmética")

# «Cuándo sirve» 1 y «Cuándo no sirve»: reducir a y = aX³ exige además f'(α) = 0 ⇔ b² = 3ac
ambas = sp.solve([d2F.subs(x, alpha), dF.subs(x, alpha)], [alpha, c], dict=True)
V.ok(len(ambas) == 1 and sp.simplify(ambas[0][alpha] + b / (3 * a)) == 0
     and sp.simplify(ambas[0][c] - b**2 / (3 * a)) == 0
     and sp.simplify(sp.discriminant(dF, x) - 4 * (b**2 - 3 * a * c)) == 0,
     "f'' = 0 y f' = 0 a la vez ⇔ α = -b/(3a) y b² = 3ac (disc f' = 4(b² - 3ac): α raíz doble de f')")
# «Cuándo no sirve»: ninguna traslación (x = X + α, y = Y + β) lleva la cúbica a Y = aX³ salvo p = 0 (b² = 3ac)
be, = V.simbolos("be")
gen = sp.Poly(sp.expand(F.subs(x, X + alpha) - be - a * X**3), X)
red = sp.solve([gen.coeff_monomial(X**2), gen.coeff_monomial(X), gen.coeff_monomial(1)], [alpha, be, c], dict=True)
V.ok(len(red) == 1 and sp.simplify(red[0][alpha] + b / (3 * a)) == 0
     and sp.simplify(red[0][c] - b**2 / (3 * a)) == 0
     and sp.simplify(red[0][be] - F.subs({x: -b / (3 * a), c: b**2 / (3 * a)})) == 0,
     "cuándo no sirve: f(X + α) - β ≡ aX³ exige α = -b/(3a), β = f(α) y c = b²/(3a) (p = 0): con p ≠ 0 ninguna traslación la reduce a Y = aX³")
# ejemplo x³ - 3x (p = -3 ≠ 0): ningún α anula a la vez X² y X; trasladar al extremo x = 1 sí quita X pero deja X²
f33 = x**3 - 3 * x
t33 = sp.Poly(sp.expand(f33.subs(x, X + alpha) - f33.subs(x, alpha)), X)
V.ok(sp.solve([t33.coeff_monomial(X**2), t33.coeff_monomial(X)], [alpha], dict=True) == []
     and sp.expand(f33.subs(x, X + 1) - f33.subs(x, 1) - (X**3 + 3 * X**2)) == 0,
     "cuándo no sirve (x³ - 3x, p = -3): ningún α anula X² y X a la vez; en el extremo α = 1 queda X³ + 3X²")

# «Cuándo sirve» 2: α es el punto medio de las raíces de f' y hay extremos locales ⇔ ap < 0
V.ok(sp.simplify((-2 * b / (3 * a)) / 2 - al0) == 0
     and sp.simplify(sp.discriminant(dF, x) + 12 * a * p_inf) == 0,
     "las raíces de f' suman -2b/(3a), de punto medio α, y disc(f') = -12ap (extremos locales ⇔ ap < 0)")
V.ok(sp.simplify(sp.diff(F_sym, x).subs(x, alpha + h)) == 0 and sp.simplify(-3 * a * h**2 - (F_sym.diff(x, 1).subs(x, alpha) )) == 0,
     "con p = -3ah² (h real si ap < 0) la derivada se anula en α ± h")
for ejemplo, hay in (((1, 0, -3, 0), True), ((1, 0, 0, 0), False), ((1, 0, 3, 0), False)):
    ea, eb, ec, ed = ejemplo
    pe = ec - R(eb**2, 3 * ea)
    raices = [r for r in sp.solve(3 * ea * x**2 + 2 * eb * x + ec, x) if r.is_real]
    # un extremo local exige cambio de signo de f': dos raíces simples distintas
    V.ok((len(raices) == 2) == hay and (ea * pe < 0) == hay,
         f"extremos locales ⇔ ap < 0: ejemplo ({ea}, {eb}, {ec}) con p = {pe}")

# Remisiones de «Cuándo sirve» 2 (contra la clave oficial): la media de los extremos es f(α)
# MEXT 2014 · Sección 3 (2): y = X³ - 9X² + 15X, máx. 7 en X = 1 y mín. -25 en X = 5
y14 = X**3 - 9 * X**2 + 15 * X
cl14 = [s.strip() for s in probs["B2014-3"]["clave"].split("|")]
V.ok(sp.solve(sp.diff(y14, X), X) == [1, 5] and y14.subs(X, 1) == 7 and y14.subs(X, 5) == -25
     and sp.solve(sp.diff(y14, X, 2), X) == [3] and y14.subs(X, 3) == R(7 - 25, 2)
     and cl14[0] == "X^3 - 9X^2 + 15X" and cl14[1:5] == ["7", "1", "-25", "5"],
     "cita B2014-3: extremos 7 (X = 1) y -25 (X = 5); α = 3 y f(α) = -9 = (7 - 25)/2 (clave oficial)")
# MEXT 2023 · Sección 2: f = x³/3 - 2x² + 3x - 4/3, extremos en x = 1 y x = 3
y23 = R(1, 3) * x**3 - 2 * x**2 + 3 * x - R(4, 3)
cl23 = [s.strip() for s in probs["B2023-2"]["clave"].split("|")]
V.ok(sp.solve(sp.diff(y23, x), x) == [1, 3] and y23.subs(x, 1) == 0 and y23.subs(x, 3) == R(-4, 3)
     and sp.solve(sp.diff(y23, x, 2), x) == [2] and y23.subs(x, 2) == R(0 - R(4, 3), 2)
     and cl23[:2] == ["1", "4"] and cl23[6:8] == ["1", "3"],
     "cita B2023-2: f'(x) = (x - 1)(x - 3), α = 2 y f(2) = -2/3 es la media de f(1) = 0 y f(3) = -4/3 (clave oficial)")

# «Cuándo sirve» 3: las abscisas de una recta con la cúbica suman 3α = -b/a
mm, kk = V.simbolos("mm kk")
inter = sp.Poly(F - (mm * x + kk), x)
V.ok(sp.simplify(-inter.coeff_monomial(x**2) / inter.coeff_monomial(x**3) + b / a) == 0
     and sp.simplify(-b / a - 3 * al0) == 0,
     "la recta y = mx + k corta a f en abscisas de suma -b/a = 3α (restar la recta no altera x³ ni x²)")
# MEXT 2023 · Sección 1 · Pregunta 4: y = x³ - 3x² + 1, puntos (3, 1) y (-1, -3); tercera intersección (1, -1)
c23 = x**3 - 3 * x**2 + 1
P1, P2 = (3, c23.subs(x, 3)), (-1, c23.subs(x, -1))
recta23 = P1[1] + R(P2[1] - P1[1], P2[0] - P1[0]) * (x - P1[0])
V.ok(P1 == (3, 1) and P2 == (-1, -3)
     and R(P1[0] + P2[0], 2) == sp.solve(sp.diff(c23, x, 2), x)[0] and R(P1[1] + P2[1], 2) == c23.subs(x, 1)
     and recta23.subs(x, 1) == -1
     and sp.expand(c23 - recta23 - (x - 3) * (x + 1) * (x - 1)) == 0
     and 3 + (-1) + 1 == 3 * sp.solve(sp.diff(c23, x, 2), x)[0]
     and probs["B2023-1-4"]["clave"].replace(" ", "") == "(1,-1)",
     "cita B2023-1-4: el punto medio de (3, 1) y (-1, -3) es la inflexión (1, -1); la recta pasa por él y 3 + (-1) + 1 = 3α (clave oficial)")
# MEXT 2006 · Sección 3: la tangente en x = q pasa por P(u, 2u³) (en el problema, abscisa p) si 2q + u = 3α = 0, con la pendiente de la clave
u2, q2 = V.simbolos("u2 q2")
C06 = 2 * x**3
tang = C06.subs(x, q2) + sp.diff(C06, x).subs(x, q2) * (x - q2)
V.ok(sp.simplify(sp.expand(C06.subs(x, u2) - tang.subs(x, u2)) - (u2 - q2)**2 * (u2 + 2 * q2) * 2) == 0
     and sp.solve(sp.diff(C06, x, 2), x) == [0]
     and sp.solve(2 * q2 + u2, q2) == [-u2 / 2]
     and sp.simplify(sp.diff(C06, x).subs(x, -u2 / 2) - R(3, 2) * u2**2) == 0
     and r"\dfrac{3}{2}p^2" in probs["B2006-3"]["clave"],
     "cita B2006-3: la tangente en q pasa por el punto de abscisa u si 2q + u = 3α = 0 (α = 0), es decir q = -u/2, y la pendiente 3u²/2 coincide con la clave oficial ① (allí u se llama p)")

# «Cuándo sirve» 4: sumas en abscisas equidistantes, f(α - t) + f(α + t) = 2f(α)
t_, = V.simbolos("t_")
V.ok(sp.simplify(F.subs(x, al0 - t_) + F.subs(x, al0 + t_) - 2 * F.subs(x, al0)) == 0,
     "sumas simétricas: f(α - t) + f(α + t) = 2f(α) para cualquier cúbica")

# Contraejemplo de «Cuándo no sirve»: grado 4 centrado sin simetría central
P4 = X**4 + X**2 + X
V.ok(sp.simplify(P4.subs(X, -X) + P4) != 0 and sp.simplify(P4.subs(X, -X) - P4) != 0,
     "cuándo no sirve: en grado 4, X⁴ + X² + X tiene término cúbico nulo pero no es par ni impar")

# 2. Figura genérica (figuras/herramienta.tex)
# f(x) = 1/2 (x - 2)^3 - 3/2 (x - 2) + 12/5; g(x) = 1/2 x^3 - 3/2 x
Fg = R(1, 2) * (x - 2)**3 - R(3, 2) * (x - 2) + R(12, 5)
Gg = R(1, 2) * x**3 - R(3, 2) * x
V.ok(sp.solve(sp.diff(Fg, x, 2), x) == [2] and Fg.subs(x, 2) == R(12, 5),
     "figura: punto de inflexión de f en (2, 2.4)")
V.ok(sp.expand(Fg.subs(x, X + 2) - Fg.subs(x, 2) - Gg.subs(x, X)) == 0
     and sp.expand(Gg.subs(x, -x) + Gg) == 0,
     "figura: la trasladada de f desde (2, 2.4) al origen es la cúbica impar g(x) = (1/2)x³ - (3/2)x")
V.ok(all(-1.7 < float(Gg.subs(x, z)) < 3.9 for z in (-2, -1, 0, 1, 2))
     and all(-1.7 < float(Fg.subs(x, z)) < 3.9 for z in (0.15, 1, 2, 3, 3.55))
     and all(float(Fg.subs(x, z)) > float(Gg.subs(x, z)) + 0.5 for z in (0.2, 0.5, 1, 1.5, 2)),
     "figura: ambos arcos caben en [-2.2, 3.8] × [-1.7, 3.9] y no se cruzan en el dominio dibujado")

V.fin()
