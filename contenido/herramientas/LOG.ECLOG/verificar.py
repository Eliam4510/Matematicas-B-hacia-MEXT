"""Verificación de la Herramienta «Ecuaciones logarítmicas» (LOG.ECLOG).

Comprueba las equivalencias logarítmicas fundamentales, la regla de base potencia
log_{b^k} u = (1/k) log_b u = log_b(u^{1/k}), el ejemplo de solución extraña al agrupar
log_3 x + log_3(x - 8) = 2 y el ejemplo de «Cuándo no sirve» x + log_2 x = 3.

Uso:  python contenido/herramientas/LOG.ECLOG/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, c, k, t, w = V.simbolos("x c k t w")
b, u, v = sp.symbols("b u v", positive=True)

# 1. Definición e inyectividad (b > 0, b != 1, u, v > 0)
V.ok(sp.simplify(sp.log(b**c, b) - c) == 0 and sp.simplify(b**sp.log(u, b) - u) == 0,
     "log_b u = c ⇔ u = b^c (con u > 0 y b^c > 0 automático)",
     en=("herramienta", "Con $u > 0$, $\\log_b u = c \\iff u = b^c$"))
V.ok(sp.simplify(sp.log(b**t, b) - t) == 0 and sp.diff(sp.log(u, b), u) == 1 / (u * sp.log(b)),
     "log_b es estrictamente monótona (derivada 1/(u ln b) != 0) e inyectiva en (0, +∞)",
     en=("herramienta", "Si $\\log_b u = \\log_b v = t$"))

# 2. Regla de base potencia: log_{b^k} u = (1/k) log_b u = log_b(u^{1/k}).
#    La igualdad de la base potencia se demuestra en LOG.PROP (que lo comprueba con su propia verificación); aquí se usa.
knz = sp.Symbol("k", real=True, nonzero=True)
V.ok(sp.simplify(sp.log(u, b**knz) - sp.log(u, b) / knz) == 0
     and sp.simplify(sp.log(u**(1 / knz), b) - sp.log(u, b) / knz) == 0,
     "log_{b^k} u = (1/k) log_b u = log_b(u^{1/k}) para u > 0, k != 0",
     en=("herramienta", r"\log_{b^k} u = \frac{1}{k}\log_b u = \log_b u^{1/k}"))
V.ok(sp.simplify(sp.log(b**c, b) - c) == 0
     and sp.simplify(sp.log(u**knz, b**knz) - sp.log(u**knz, b) / knz) == 0
     and sp.simplify(sp.log(u**knz, b**knz) - sp.log(u, b)) == 0,
     "c = log_b(b^c) y, con la primera igualdad aplicada a u^k, log_{b^k} u^k = (1/k) log_b u^k = log_b u",
     en=("herramienta", r"$c = \log_b b^c$ y, con la primera igualdad aplicada a $u^k$"))

# 3. Ejemplo de ampliación de dominio y raíz extraña: log_3 x + log_3(x - 8) = 2
raices_prod = sorted(sp.solve(sp.Eq(x * (x - 8), 3**2), x))
V.ok(raices_prod == [-1, 9]
     and sp.simplify(sp.log((-1) * (-1 - 8), 3) - 2) == 0
     and sp.simplify(sp.log(9, 3) + sp.log(9 - 8, 3) - 2) == 0
     and (-1 < 0 and -1 - 8 < 0),
     "log_3(x(x - 8)) = 2 tiene raíces x = 9 y x = -1; en log_3 x + log_3(x - 8) = 2 solo vale x = 9 (dominio x > 8)",
     en=("herramienta", "\\log_3\\bigl(x(x - 8)\\bigr) = 2"))

# 3 bis. Base válida b^k (b > 0, b != 1, k != 0 ⇒ b^k > 0 y b^k != 1) y regla de la base potencia
V.ok(all(bb**kk > 0 and bb**kk != 1 for bb in (sp.Rational(1, 3), 2, 5) for kk in (-2, sp.Rational(-1, 2), 3)),
     "la base b^k es válida: b^k > 0 y b^k != 1 si b > 0, b != 1, k != 0",
     en=("herramienta", "la base $b^k$ es válida"))

# 3 ter. Ampliación de dominio con el cuadrado: log_3 x = log_9(x + 2)
sol_cuad = sorted(sp.solve(sp.Eq(x**2, x + 2), x))
V.ok(sol_cuad == [-1, 2]
     and sp.simplify(sp.log(2, 3) - sp.log(2 + 2, 9)) == 0          # x = 2 cumple la ecuación original
     and sp.simplify(sp.log((-1)**2, 9) - sp.log(-1 + 2, 9)) == 0    # x = -1 cumple la forma con cuadrado
     and (-1 < 0),                                                  # pero log_3(-1) no existe
     "log_3 x = log_9 (x + 2): x^2 = x + 2 da x = 2 y x = -1; solo x = 2 cumple x > 0 (x = -1 entra al escribir log_9 x^2)",
     en=("herramienta", "\\log_3 x = \\log_9 x^2"))

# 3 quater. Sentido contrario: bajar un exponente par pierde soluciones
V.ok(sorted(sp.solve(sp.Eq(x**2, 2**4), x)) == [-4, 4]
     and sp.solve(sp.Eq(2 * sp.log(sp.Symbol("xp", positive=True), 2), 4), sp.Symbol("xp", positive=True)) == [4]
     and sp.simplify(sp.log((-4)**2, 2) - 2 * sp.log(4, 2)) == 0,
     "log_2 x^2 = 4 da x = ±4, mientras 2 log_2 x = 4 solo da x = 4; log_b x^2 = 2 log_b |x|",
     en=("herramienta", "\\log_2 x^2 = 4"))

# 3 quinquies. Un exponente fraccionario con la base como potencia de un primo; restricción de t
V.ok(sp.simplify(sp.Integer(16)**sp.Rational(3, 8) - 2 * sp.sqrt(2)) == 0
     and (sp.Integer(2)**4)**sp.Rational(3, 8) == sp.Integer(2)**sp.Rational(3, 2),
     "16^{3/8} = (2^4)^{3/8} = 2^{3/2} = 2√2")
V.ok(all((sp.log(xx, bb) > 0) == (xx > 1) for bb in (2, 10) for xx in (sp.Rational(1, 2), 2, 5))
     and all((sp.log(xx, bb) < 0) == (xx > 1) for bb in (sp.Rational(1, 2), sp.Rational(1, 10)) for xx in (sp.Rational(1, 2), 2, 5)),
     "x > 1 equivale a t = log_b x > 0 si b > 1 (y a t < 0 si 0 < b < 1)")

# 3 sexies. Las remisiones a oficiales usan de verdad estas identidades (se dice qué idea, no su resultado)
V.ok(sp.simplify(sp.log(81, 3) - 4) == 0
     and sp.simplify(sp.Integer(81)**sp.Rational(5, 8) - 3**sp.Rational(5, 2)) == 0,
     "B2023-1-1: log_{81} X = c con 81 = 3^4 se despeja con X = 81^c = 3^{4c}")
V.ok(sp.simplify(sp.log(9, 4) - sp.log(3, 2)) == 0 and sp.simplify(sp.log(9, 4) - sp.log(9, 2) / 2) == 0,
     "B2012-1-1: log_4 9 = log_2 3 (log_{b^k} u^k = log_b u con k = 2)")
V.ok(sp.simplify(sp.log(u, 4) - sp.log(u, 2) / 2) == 0,
     "B2006-1-3: log_4 x = (1/2) log_2 x, es decir, t/2 si t = log_2 x")
V.ok(sp.simplify(4 * sp.log(8, 16) - 3) == 0 and sp.simplify(sp.log(8, 16) - sp.Rational(3, 4)) == 0,
     "B2014-1-4: log_{16} 8 = log_{2^4} 2^3 = 3/4 (la misma regla, leída al revés)")
V.ok(sp.simplify(sp.log(9, 3) - 2) == 0 and sp.simplify(sp.log(9, 9) - sp.log(3, 3)) == 0,
     "B2016-1-1: pareja de bases 3 y 9 = 3^2")

# 4. «Cuándo no sirve»: x + log_2 x = 3 tiene solución única x = 2 en x > 0
g = u + sp.log(u, 2) - 3
V.ok(sp.simplify(g.subs(u, 2)) == 0 and sp.simplify(sp.diff(g, u) - (1 + 1 / (u * sp.log(2)))) == 0,
     "x + log_2 x = 3 se cumple en x = 2 y g'(x) = 1 + 1/(x ln 2) > 0 en x > 0: solución única")

V.fin()
