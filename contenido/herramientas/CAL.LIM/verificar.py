"""Verificación de la Herramienta «Límites e indeterminaciones» (CAL.LIM).

Comprueba simbólicamente cada paso de la demostración (teorema del factor,
cancelación para t ≠ a, límite por continuidad cuando Q1(a) ≠ 0), la lectura
como recíproco de una derivada 1/f'(a), P'(a)/Q'(a), el caso con conjugado, el uso con parámetros
(límite finito y Q(a) = 0 ⇒ P(a) = 0), las multiplicidades m, n, el contraejemplo P(a) ≠ 0 y
las citas a los límites en el infinito de MEXT 2018 · 3 y MEXT 2016 · 3.

Uso:  python contenido/herramientas/CAL.LIM/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
t, a, c0, c1, c2, d0, d1, d2, k, x = V.simbolos("t a c0 c1 c2 d0 d1 d2 k x")

# Polinomios genéricos P(t) = (t - a)*P1(t), Q(t) = (t - a)*Q1(t)
P1 = c0 + c1 * (t - a) + c2 * (t - a)**2
Q1 = d0 + d1 * (t - a) + d2 * (t - a)**2
P = sp.expand((t - a) * P1)
Q = sp.expand((t - a) * Q1)

V.ok(P.subs(t, a) == 0 and Q.subs(t, a) == 0 and sp.rem(P, t - a, t) == 0 and sp.rem(Q, t - a, t) == 0,
     "teorema del factor: P(a) = Q(a) = 0 ⇔ (t − a) divide a P(t) y Q(t)",
     en=("herramienta", "P(t) = (t - a)\\,P_1(t),\\qquad Q(t) = (t - a)\\,Q_1(t)"))

coc = sp.cancel(P / Q)
V.igual(coc, P1 / Q1, "para t ≠ a con Q(t) ≠ 0, P(t)/Q(t) = P1(t)/Q1(t)",
        en=("herramienta", "\\dfrac{P(t)}{Q(t)} = \\dfrac{(t - a)\\,P_1(t)}{(t - a)\\,Q_1(t)}"))

# Límite con d0 ≠ 0 (suponemos d0 positivo para garantizar Q1(a) ≠ 0 simbólicamente)
d0p = sp.Symbol("d0p", positive=True)
Qp = sp.expand((t - a) * (d0p + d1 * (t - a) + d2 * (t - a)**2))
lim_P_Q = sp.limit(P / Qp, t, a)
lim_P1_Q1 = sp.limit(P1 / (d0p + d1 * (t - a) + d2 * (t - a)**2), t, a)
V.ok(sp.simplify(lim_P_Q - lim_P1_Q1) == 0 and sp.simplify(lim_P1_Q1 - c0 / d0p) == 0,
     "límite: lim_{t→a} P(t)/Q(t) = lim_{t→a} P1(t)/Q1(t) = P1(a)/Q1(a) cuando Q1(a) ≠ 0",
     en=[("herramienta", "\\lim_{t \\to a} \\dfrac{P(t)}{Q(t)} = \\lim_{t \\to a} \\dfrac{P_1(t)}{Q_1(t)}"),
         ("herramienta", "\\lim_{t \\to a} \\dfrac{P_1(t)}{Q_1(t)} = \\dfrac{P_1(a)}{Q_1(a)}")])

# Caso de raíz común doble (repetición de la factorización)
P_dob = (t - 2)**2 * (t + 5)
Q_dob = (t - 2)**2 * (t + 1)
V.ok(sp.limit(P_dob / Q_dob, t, 2) == sp.Rational(7, 3),
     "factorización repetida cuando Q1(a) = P1(a) = 0: (t − 2)²(t + 5)/((t − 2)²(t + 1)) → 7/3")

# Relación con la derivada: lim (t - a)/(f(t) - f(a)) = 1/f'(a)
f = d0p * (t - a) + d1 * (t - a)**2 + d2 * (t - a)**3
V.igual(sp.limit((t - a) / (f - f.subs(t, a)), t, a), 1 / sp.diff(f, t).subs(t, a),
        "cuándo sirve: lim_{t→a} (t − a)/(f(t) − f(a)) = 1/f'(a) si f'(a) ≠ 0")

# Conjugado con radical
c_pos = sp.Symbol("c_pos", positive=True)
rad = (sp.sqrt(t + c_pos**2 - a) - c_pos) / (t - a)
V.igual(sp.limit(rad, t, a), 1 / (2 * c_pos),
        "cuándo sirve: conjugado en (√(t + c² − a) − c)/(t − a) produce factor (t − a) y límite 1/(2c)")

# Cuándo no sirve: P(a) ≠ 0, Q(a) = 0 diverge; límites notables trascendentes
V.ok(sp.limit((t + 1) / (t - 2), t, 2, "+") == sp.oo and sp.limit((t + 1) / (t - 2), t, 2, "-") == -sp.oo,
     "cuándo no sirve: si P(a) ≠ 0 y Q(a) = 0 el cociente diverge (±∞)")
V.ok(sp.limit(sp.sin(x) / x, x, 0) == 1 and sp.limit((sp.exp(x) - 1) / x, x, 0) == 1,
     "cuándo no sirve: sin(x)/x → 1 y (e^x − 1)/x → 1 requieren límites notables o derivada")

# ---------------------------------------------------------------------------------------------
# Multiplicidades, P'(a)/Q'(a), conjugado, parámetros, infinito
# ---------------------------------------------------------------------------------------------
# Multiplicidades: P = (t - a)^m P*, Q = (t - a)^n Q*, con P*(a) ≠ 0 y Q*(a) ≠ 0
a0 = sp.Integer(2)
Ps = 3 + (t - a0)           # P*(2) = 3
Qs = 5 + 2 * (t - a0)       # Q*(2) = 5
ok_mult = True
for m in range(1, 4):
    for n in range(1, 4):
        cociente = (t - a0)**m * Ps / ((t - a0)**n * Qs)
        izq, der = sp.limit(cociente, t, a0, "-"), sp.limit(cociente, t, a0, "+")
        if m == n:
            ok_mult &= (izq == der == sp.Rational(3, 5))
        elif m > n:
            ok_mult &= (izq == der == 0)
        else:
            ok_mult &= (sp.Abs(izq) == sp.oo and sp.Abs(der) == sp.oo)
V.ok(ok_mult, "resultado y demostración, caso general: tras cancelar la menor potencia común de (t − a), "
     "P*(a)/Q*(a) si m = n, 0 si m > n y sin límite finito si m < n (m, n = 1..3)",
     en=("herramienta", "se cancela la menor potencia común de $(t - a)$"))
# La cancelación de la menor potencia común deja exactamente las tres formas citadas
V.ok(sp.cancel((t - a0)**3 * Ps / ((t - a0)**3 * Qs)) == sp.cancel(Ps / Qs)
     and sp.cancel((t - a0)**3 * Ps / ((t - a0)**1 * Qs)) == sp.cancel((t - a0)**2 * Ps / Qs)
     and sp.cancel((t - a0)**1 * Ps / ((t - a0)**3 * Qs)) == sp.cancel(Ps / ((t - a0)**2 * Qs))
     and Ps.subs(t, a0) != 0,
     "demostración, caso general: m = n deja P*/Q*; m > n deja (t − a)^(m − n) P*/Q*; m < n deja P*/((t − a)^(n − m) Q*)")

# Derivada: P1(a) = P'(a), Q1(a) = Q'(a); si Q'(a) ≠ 0, límite = P'(a)/Q'(a)
V.ok(sp.simplify(sp.diff(P, t).subs(t, a) - P1.subs(t, a)) == 0
     and sp.simplify(sp.diff(Q, t).subs(t, a) - Q1.subs(t, a)) == 0,
     "cuándo sirve: al derivar P = (t − a)P1 resulta P1(a) = P'(a), y lo mismo con Q")
V.ok(sp.simplify(lim_P1_Q1 - (sp.diff(P, t) / sp.diff(Qp, t)).subs(t, a)) == 0,
     "cuándo sirve: si Q'(a) ≠ 0, lim P/Q = P'(a)/Q'(a)")

# Conjugado: (√(t + k) − c)(√(t + k) + c) = t + k − c² = t − a con a = c² − k; el otro factor → 2c
a_conj = c_pos**2 - k
V.ok(sp.expand((sp.sqrt(t + k) - c_pos) * (sp.sqrt(t + k) + c_pos)) == t + k - c_pos**2
     and sp.simplify((t + k - c_pos**2) - (t - a_conj)) == 0
     and sp.limit(sp.sqrt(t + k) + c_pos, t, a_conj) == 2 * c_pos,
     "cuándo sirve: (√(t + k) − c)(√(t + k) + c) = t − a con a = c² − k, y √(t + k) + c → 2c")

# Parámetros: límite finito y Q(a) = 0 ⇒ P(a) = 0 (contrarrecíproco: P(a) ≠ 0 ⇒ diverge)
p0 = sp.Symbol("p0", positive=True)
P_par = p0 + (t - a) * (c0 + c1 * (t - a))        # P(a) = p0 ≠ 0
Q_par = (t - a) * (d0p + d1 * (t - a))            # Q(a) = 0
V.ok(sp.limit(P_par / Q_par, t, a, "+") in (sp.oo, -sp.oo) and sp.limit(P_par / Q_par, t, a, "-") in (sp.oo, -sp.oo)
     and sp.limit(sp.cancel(P_par / Q_par) * Q_par, t, a) == p0,
     "cuándo sirve: Q(a) = 0 y P(a) ≠ 0 ⇒ el cociente diverge; un límite finito L daría P = (P/Q)·Q → L·0 = 0 ≠ P(a)")
# Ejemplo de la Variación del oficial: (x² + αx + β)/(x − 3) con límite finito ⇒ β = −3α − 9
al, be = V.simbolos("al be")
V.ok(sp.solve(sp.Eq((t**2 + al * t + be).subs(t, 3), 0), be) == [-3 * al - 9],
     "cuándo sirve: con Q = t − 3, límite finito ⇒ P(3) = 0 ⇒ β = −3α − 9 (primera ecuación para los parámetros)")

# Límites en el infinito (citas): enunciados y claves del corpus
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
n_ = sp.Symbol("n", positive=True)
b_, x_ = V.simbolos("b_ x_")
V.ok("(4) Calculate the limit" in filas["B2018-3"]["enunciado"] and r"\lim_{x \to \infty}" in filas["B2018-3"]["enunciado"]
     and sp.limit(sp.atan(x), x, sp.oo) == sp.pi / 2
     and filas["B2018-3"]["clave"].split("|")[-1].strip() == r"\dfrac{1}{2}\pi",
     "cita B2018-3: el inciso (4) pide un límite con x → ∞ (de una función integral; arctan x → π/2, clave oficial)")
V.ok("(4) Calculate the limit" in filas["B2016-3"]["enunciado"] and r"\lim_{n \to \infty}" in filas["B2016-3"]["enunciado"]
     and sp.simplify(sp.limit(sp.Rational(1, 2)**n_ * x_ + (sp.Rational(1, 2)**n_ - 1) * b_ / (sp.Rational(1, 2) - 1), n_, sp.oo)
                     + b_ / (sp.Rational(1, 2) - 1)) == 0
     and filas["B2016-3"]["clave"].split("|")[-1].strip() == r"-\dfrac{b}{a - 1}",
     "cita B2016-3: el inciso (4) pide un límite con n → ∞ (aⁿ → 0 si |a| < 1; para a = 1/2 resulta −b/(a − 1), clave oficial)")

V.fin()
