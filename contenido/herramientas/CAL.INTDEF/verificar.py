"""Verificación de la Herramienta «Integral definida e integración por partes» (CAL.INTDEF).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py. Cubre:
  · la demostración (regla del producto, Barrow, despeje) con funciones genéricas y con ejemplos;
  · cada ejemplo de «Cuándo no sirve» (sustitución, valor absoluto, singularidad);
  · las remisiones de «Cuándo sirve» contra la clave del CSV;
  · la figura (regiones bajo y a la izquierda de la curva, rectángulo de lados v(b) y u(b)).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t, a, b = V.simbolos("x t a b")
u, v = sp.Function("u"), sp.Function("v")
_csv = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# =============================================================================================
# 1. Resultado y demostración
# =============================================================================================
# Regla del producto con funciones genéricas
V.ok(sp.simplify(sp.diff(u(x) * v(x), x) - (sp.diff(u(x), x) * v(x) + u(x) * sp.diff(v(x), x))) == 0,
     "regla del producto: (uv)′ = u′v + uv′ (funciones genéricas)", en=("herramienta", "Regla del producto"))
# Barrow aplicado a uv, primitiva de (uv)′
w = sp.Function("w")
_ib = sp.integrate(sp.diff(w(x), x), (x, a, b)).subs(w, sp.Lambda(x, u(x) * v(x)))
V.ok(sp.simplify(_ib - (u(b) * v(b) - u(a) * v(a))) == 0,
     "∫ₐᵇ (uv)′ dx = [uv]ₐᵇ (Barrow con la primitiva uv, genérica)",
     en=("herramienta", r"\Ini{\int_a^b (u\,v)'\,dx}"))
# La fórmula completa con varios pares (u, v) de ejemplo y límites distintos, con derivada continua
for U, W, lo, hi in ((x**2, x**3, 0, 2), (x, -sp.cos(x), 0, sp.pi / 2), (sp.log(x), x**2 / 2, 1, sp.E),
                     (x, sp.exp(-x), 0, 2), (sp.sin(x), x, 0, 1)):
    izq = sp.integrate(U * sp.diff(W, x), (x, lo, hi))
    der = (U * W).subs(x, hi) - (U * W).subs(x, lo) - sp.integrate(sp.diff(U, x) * W, (x, lo, hi))
    V.ok(sp.simplify(izq - der) == 0, f"fórmula de partes con u = {U}, v = {W} en [{lo}, {hi}]")
# Resultado: monotonía (con a < b); ejemplo con f ≤ g
V.ok(sp.integrate(x**2, (x, 0, 1)) <= sp.integrate(x, (x, 0, 1)),
     "monotonía: x² ≤ x en [0, 1] ⇒ ∫x² = 1/3 ≤ ∫x = 1/2")
# Si a > b la desigualdad se invierte: la hipótesis a < b es necesaria
V.ok(sp.integrate(x**2, (x, 1, 0)) > sp.integrate(x, (x, 1, 0)),
     "con a > b la monotonía se invierte (∫₁⁰ x² = −1/3 > −1/2 = ∫₁⁰ x): hace falta a < b")

# =============================================================================================
# 2. Cuándo sirve: remisiones contra el CSV
# =============================================================================================
# B2010-7: el análisis integra 2 log x entre 1 y e (por partes con u = ln x, v' = 1)
f1 = 2 * sp.log(x)
V.ok(sp.simplify(sp.integrate(f1, (x, 1, sp.E)) - 2) == 0 and sp.simplify(sp.integrate(f1, x) - (2 * x * sp.log(x) - 2 * x)) == 0
     and "2log x dx" in _csv["B2010-7"]["metodo"] and "y = 2 \\log x" in _csv["B2010-7"]["enunciado"],
     "B2010-7: el área bajo y = 2 ln x requiere ∫ ln x dx (u = ln x, v′ = 1), según el análisis y el enunciado")
# u = ln x deriva en 1/x
V.ok(sp.diff(sp.log(x), x) == 1 / x and sp.simplify(sp.integrate(sp.log(x) * x, x) - (x**2 * sp.log(x) / 2 - x**2 / 4)) == 0,
     "u = ln x da u′ = 1/x, que deja una integral de polinomios (∫ x ln x dx = x² ln x/2 − x²/4)")
# B2019-3, inciso (3): ∫₋₁⁰ |e^x − 1 − x| dx con signo decidido antes (e^x ≥ 1 + x)
g3 = sp.exp(x) - 1 - x
V.ok(sp.simplify(sp.integrate(g3, (x, -1, 0)) - (sp.Rational(1, 2) - 1 / sp.E)) == 0 and g3.subs(x, 0) == 0
     and all(float(g3.subs(x, sp.Rational(k, 10))) >= 0 for k in range(-10, 1))
     and r"\dfrac{1}{2} - \dfrac{1}{e}" in _csv["B2019-3"]["clave"] and "|f(x) - g(x)|" in _csv["B2019-3"]["enunciado"],
     "B2019-3 (3): |e^x − 1 − x| = e^x − 1 − x en [−1, 0] y se integra con Barrow; el enunciado tiene valor absoluto")

# =============================================================================================
# 3. Cuándo no sirve: tres ejemplos verdaderos
# =============================================================================================
# 3.1 Sustitución: ∫₀¹ x e^{x²} dx = (e − 1)/2 = ½∫₀¹ e^t dt, con t = x²
V.ok(sp.simplify(sp.integrate(x * sp.exp(x**2), (x, 0, 1)) - (sp.E - 1) / 2) == 0
     and sp.simplify(sp.Rational(1, 2) * sp.integrate(sp.exp(t), (t, 0, 1)) - (sp.E - 1) / 2) == 0
     and sp.diff(x**2, x) == 2 * x,
     "sustitución: ∫₀¹ x e^{x²} dx = ½ ∫₀¹ eᵗ dt = (e − 1)/2 con t = x²")
# por partes con u = e^{x²}, v′ = x: v = x²/2 y u′ v = x³ e^{x²}
V.ok(sp.simplify(sp.diff(sp.exp(x**2), x) * x**2 / 2 - x**3 * sp.exp(x**2)) == 0 and sp.diff(x**2 / 2, x) == x,
     "por partes con u = e^{x²}, v′ = x: u′v = 2x e^{x²}·x²/2 = x³ e^{x²}")
# 3.2 Valor absoluto
V.ok(sp.integrate(sp.Abs(x), (x, -1, 1)) == 1 and (x**2 / 2).subs(x, 1) - (x**2 / 2).subs(x, -1) == 0
     and sp.integrate(-x, (x, -1, 0)) + sp.integrate(x, (x, 0, 1)) == 1,
     "∫₋₁¹ |x| dx = 1 (partido en x = 0), mientras que [x²/2]₋₁¹ = 0")
V.ok("|" in _csv["B2009-1-4"]["enunciado"], "B2009-1-4 tiene un valor absoluto en el integrando")
# 3.3 Singularidad: f = 1/x² > 0 salvo en 0 (no definida); −1/x es primitiva pero con salto en 0
V.ok((-1 / x).subs(x, 1) - (-1 / x).subs(x, -1) == -2 and sp.diff(-1 / x, x) == 1 / x**2
     and sp.limit(1 / x**2, x, 0) == sp.oo and sp.integrate(1 / x**2, (x, sp.Rational(1, 10000), 1)) > 9998,
     "1/x² > 0 y [−1/x]₋₁¹ = −2 (negativo); f → ∞ en 0 y ∫ₑ¹ dx/x² crece sin cota al hacer e → 0")

# =============================================================================================
# 4. Figura (figuras/herramienta.tex): curva u = 3.2 (v/4)^0.6 de (0, 0) a (4, 3.2)
# =============================================================================================
vv = sp.Symbol("vv", positive=True)
uu = sp.Symbol("uu", positive=True)
ucurva = sp.Rational(16, 5) * (vv / 4) ** sp.Rational(3, 5)
V.ok(ucurva.subs(vv, 4) == sp.Rational(16, 5) and sp.limit(ucurva, vv, 0) == 0 and sp.diff(ucurva, vv).subs(vv, 1) > 0,
     "figura: la curva dibujada es creciente y va de (0, 0) a (v(b), u(b)) = (4, 3.2)")
area_bajo = sp.integrate(ucurva, (vv, 0, 4))                                   # ∫ u dv
inversa = 4 * (uu / sp.Rational(16, 5)) ** sp.Rational(5, 3)                   # v como función de u
area_izq = sp.integrate(inversa, (uu, 0, sp.Rational(16, 5)))                  # ∫ v du
V.ok(sp.simplify(area_bajo + area_izq - 4 * sp.Rational(16, 5)) == 0 and area_izq > 0 and area_bajo > 0,
     "figura: ∫ u dv + ∫ v du = u(b)·v(b) (las dos regiones llenan el rectángulo de 4 × 3.2)")
V.ok(all(0 <= float(ucurva.subs(vv, k / 10)) <= 3.7 for k in range(1, 41)) and 4 <= 4.4 and 3.2 <= 3.7,
     "figura: la curva, el extremo (4, 3.2) y los rótulos caben en la ventana v ∈ [0, 4.4], u ∈ [0, 3.7]")
# posición de los rótulos de las regiones: (2.9, 1.2) bajo la curva y (1.0, 2.65) por encima de ella
V.ok(float(ucurva.subs(vv, 2.9)) > 1.2 and float(ucurva.subs(vv, 1.0)) < 2.65 and float(ucurva.subs(vv, 1.6)) < 2.5,
     "figura: «∫ u dv» está bajo la curva y «∫ v du» sobre ella")

V.fin()
