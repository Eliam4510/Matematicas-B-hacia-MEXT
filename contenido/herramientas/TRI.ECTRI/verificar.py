"""Verificación de la Herramienta «Ecuaciones e inecuaciones trigonométricas» (TRI.ECTRI).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
c, theta, theta0 = V.simbolos("c theta theta_0")

# Renglones de la demostración
V.ok(sp.simplify(sp.cos(theta)**2 + sp.sin(theta)**2 - 1) == 0,
     "identidad fundamental cos²θ + sin²θ = 1 en la circunferencia unitaria",
     en=("herramienta", "Por definición en la circunferencia unitaria"))
V.ok(sp.simplify(c**2 + (sp.sqrt(1 - c**2))**2 - 1) == 0
     and sp.simplify(c**2 + (-sp.sqrt(1 - c**2))**2 - 1) == 0,
     "intersección de X = c con X² + Y² = 1: Y = ±√(1 − c²) para −1 < c < 1",
     en=("herramienta", "Si $-1 < c < 1$, la recta $X = c$ corta"))
V.ok(sp.simplify(sp.cos(2 * sp.pi - theta0) - sp.cos(theta0)) == 0,
     "simetría respecto del eje X: cos(2π − θ₀) = cos θ₀",
     en=("herramienta", "Estos puntos corresponden en $[0, 2\\pi)$"))
V.ok(all(sp.cos(ang) < sp.Rational(1, 2) for ang in [sp.pi / 2, sp.pi, 3 * sp.pi / 2])
     and sp.cos(sp.pi / 3) == sp.Rational(1, 2)
     and sp.cos(5 * sp.pi / 3) == sp.Rational(1, 2),
     "para cos θ < c (ej. c = 1/2), el arco θ₀ < θ < 2π − θ₀ tiene X < c",
     en=("herramienta", "Para $\\cos\\theta < c$"))
V.ok(all(sp.cos(ang) > sp.Rational(1, 2) for ang in [0, sp.pi / 6, 11 * sp.pi / 6])
     and sp.cos(sp.pi) < sp.Rational(1, 2),
     "para cos θ > c (ej. c = 1/2), el arco solución cruza θ = 0: [0, θ₀) ∪ (2π − θ₀, 2π)",
     en=("herramienta", "para $\\cos\\theta > c$ es el arco que cruza $\\theta = 0$"))
t1 = sp.asin(sp.Rational(1, 2))
V.ok(t1 == sp.pi / 6 and sp.simplify(sp.sin(sp.pi - theta) - sp.sin(theta)) == 0
     and sp.sin(sp.pi / 2) > sp.Rational(1, 2) and sp.sin(3 * sp.pi / 2) < sp.Rational(1, 2)
     and sp.cos(5 * sp.pi / 6) != sp.cos(sp.pi / 6),
     "sin θ = c: cortes θ₁ y π − θ₁ (simetría respecto del eje Y); arco superior para sin θ > c",
     en=("herramienta", "Para $\\sin\\theta = c$ con $-1 < c < 1$"))
# |c| > 1 y |c| = 1 (circunferencia unitaria, intervalo [0, 2π)): casos exactos con desigualdades estrictas y no estrictas
D = sp.Interval.Ropen(0, 2 * sp.pi)
punto0, puntoPi = sp.FiniteSet(0), sp.FiniteSet(sp.pi)
V.ok(sp.solveset(sp.cos(theta) < 2, theta, D) == D and sp.solveset(sp.cos(theta) > 2, theta, D) == sp.EmptySet
     and sp.solveset(sp.cos(theta) > -2, theta, D) == D and sp.solveset(sp.cos(theta) < -2, theta, D) == sp.EmptySet
     and sp.solveset(sp.sin(theta) <= 3, theta, D) == D and sp.solveset(sp.sin(theta) >= 3, theta, D) == sp.EmptySet
     and sp.solveset(sp.Eq(sp.cos(theta), 2), theta, D) == sp.EmptySet,
     "|c| > 1: la recta no corta la circunferencia y la desigualdad se cumple en todo el intervalo o en ninguno de sus puntos",
     en=("herramienta", "no corta la circunferencia y la desigualdad"))
V.ok(sp.solveset(sp.cos(theta) < 1, theta, D) == D - punto0          # c = 1, estricta: todo salvo el punto de tangencia
     and sp.solveset(sp.cos(theta) >= 1, theta, D) == punto0           # c = 1, no estricta: solo ese punto
     and sp.solveset(sp.cos(theta) > 1, theta, D) == sp.EmptySet
     and sp.solveset(sp.cos(theta) > -1, theta, D) == D - puntoPi      # c = −1, estricta: todo salvo el punto de tangencia
     and sp.solveset(sp.cos(theta) <= -1, theta, D) == puntoPi         # c = −1, no estricta: solo ese punto
     and sp.solveset(sp.cos(theta) < -1, theta, D) == sp.EmptySet
     and sp.solveset(sp.cos(theta) <= 1, theta, D) == D
     and sp.solveset(sp.Eq(sp.cos(theta), 1), theta, D) == punto0      # la igualdad se cumple solo en el punto de tangencia
     and sp.solveset(sp.Eq(sp.sin(theta), 1), theta, D) == sp.FiniteSet(sp.pi / 2),
     "|c| = 1: tangente; la igualdad se cumple solo en el punto de tangencia y las desigualdades dan vacío, todo, solo ese punto o todo salvo él",
     en=("herramienta", "es tangente y la igualdad se cumple solo en el punto de tangencia"))
V.ok(sp.simplify(sp.tan(theta + sp.pi) - sp.tan(theta)) == 0
     and sp.cos(theta + sp.pi) == -sp.cos(theta) and sp.sin(theta + sp.pi) == -sp.sin(theta),
     "tan(θ + π) = tan θ y P(θ + π) = −P(θ): dos puntos opuestos, periodo π",
     en=("herramienta", "Para $\\tan\\theta = c$"))
# Contraejemplo del semiplano: θ = 5π/4 (X < 0) cumple tan θ = 1 < 2 pero NO Y < 2X.
a = 5 * sp.pi / 4
V.ok(sp.tan(a) < 2 and not (sp.sin(a) < 2 * sp.cos(a)) and sp.sin(a) > 2 * sp.cos(a),
     "tan θ < c no equivale a Y < cX cuando X < 0 (θ = 5π/4, c = 2)",
     en=("herramienta", "Para $\\tan\\theta < c$ no vale el semiplano"))
V.ok(sp.simplify(sp.diff(sp.tan(theta), theta) - (1 + sp.tan(theta)**2)) == 0
     and sp.atan(2) < sp.pi / 2 and sp.tan(sp.Rational(1, 2)) < 2,
     "tan es creciente en (−π/2, π/2) (derivada 1 + tan² > 0): tan θ < c ⇔ −π/2 < θ < θ₂ (θ₂ ∈ (−π/2, π/2), tan θ₂ = c)",
     en=("herramienta", "Por eso se usa la monotonía"))

# Figura genérica (figuras/herramienta.tex): c = 1/2, θ₀ = π/3, 2π − θ₀ = 5π/3
c_fig = sp.Rational(1, 2)
t0 = sp.acos(c_fig)
V.ok(t0 == sp.pi / 3 and 2 * sp.pi - t0 == 5 * sp.pi / 3
     and sp.cos(t0) == c_fig and sp.sin(t0) == sp.sqrt(3) / 2 and sp.sin(5 * sp.pi / 3) == -sp.sqrt(3) / 2,
     "figura: c = 1/2 da θ₀ = π/3 (60°) y 2π − θ₀ = 5π/3 (300°), con Y = ±√3/2")

V.fin()
