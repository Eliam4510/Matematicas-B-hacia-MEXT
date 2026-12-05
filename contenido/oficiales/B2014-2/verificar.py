"""Verificación de MEXT 2014 · Sección 2 (B2014-2).

Comprueba, con un modelo en coordenadas (P en el origen, radios O1P y O2P con el ángulo φ entre ellos),
la traducción del dato angular (ψ = 180° − φ), la distancia entre centros d(r), su mínimo global en r > 0,
el triángulo rectángulo del mínimo, el área de la lente (por integración, independiente de la fórmula de
los dos segmentos), la generalización a un ángulo cualquiera, el método directo, las coordenadas de las
dos figuras, las citas a otros problemas, la Trampa y las tres prácticas con sus soluciones.

Uso:  python contenido/oficiales/B2014-2/verificar.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
r, psi_s = V.simbolos("r psi")
x_, = V.simbolos("x")
rp = sp.Symbol("rp", positive=True)
CARPETA = Path(__file__).resolve().parent
SOL = (CARPETA / "solucion.tex").read_text(encoding="utf-8")
PI = sp.pi


# ---------------------------------------------------------------------------------------------
# Modelo en coordenadas: P = (0, 0), u1 = (1, 0), u2 = (cos φ, sin φ); O1 = R1·u1, O2 = R2·u2.
# ---------------------------------------------------------------------------------------------
def u2_de(phi):
    return sp.Matrix([sp.cos(phi), sp.sin(phi)])


U1 = sp.Matrix([1, 0])


def dist2(R1, R2, phi):
    """|O1O2|² medido en coordenadas (independiente de la ley de cosenos)."""
    return sp.simplify(((R1 * U1 - R2 * u2_de(phi)).T * (R1 * U1 - R2 * u2_de(phi)))[0])


def angulo(a, b):
    return sp.simplify(sp.acos(sp.simplify((a.T * b)[0] / (a.norm() * b.norm()))))


def cuñas(phi):
    """Ángulos (lente, exterior, otros dos) de las dos tangentes en P, con u1 y u2 como normales interiores.

    Lente: {x·u1 > 0, x·u2 > 0}; exterior: {x·u1 < 0, x·u2 < 0}. Cada una está limitada por dos rayos
    perpendiculares a u1 y u2; su ángulo es el que forman esos rayos."""
    u2 = u2_de(phi)
    p1, p2 = sp.Matrix([0, 1]), sp.Matrix([-sp.sin(phi), sp.cos(phi)])     # perpendiculares a u1 y a u2
    # rayos de la lente: perpendiculares a u1 y a u2 que cumplen x·u2 > 0 y x·u1 > 0
    l1 = p1 if sp.simplify((p1.T * u2)[0]) > 0 else -p1
    l2 = p2 if sp.simplify((p2.T * U1)[0]) > 0 else -p2
    lente = angulo(l1, l2)
    exterior = angulo(-l1, -l2)
    otro1 = angulo(l1, -l2)
    return lente, exterior, otro1


def semi_integral(R, c, a, b):
    """∫_a^b 2·√(R² − (x − c)²) dx por la primitiva exacta (x − c)√(R² − (x − c)²) + R² arcsen((x − c)/R)."""
    R, c, a, b = (sp.sympify(v_) for v_ in (R, c, a, b))
    F = lambda t: (t - c) * sp.sqrt(R**2 - (t - c)**2) + R**2 * sp.asin(sp.simplify((t - c) / R))  # noqa: E731
    return sp.simplify(F(b) - F(a))


# la primitiva es correcta: F′(x) = 2√(R² − (x − c)²)
_Rs, _cs = sp.symbols("Rs cs", positive=True)
_F = (x_ - _cs) * sp.sqrt(_Rs**2 - (x_ - _cs)**2) + _Rs**2 * sp.asin((x_ - _cs) / _Rs)
V.ok(sp.simplify(sp.diff(_F, x_) - 2 * sp.sqrt(_Rs**2 - (x_ - _cs)**2)) == 0,
     "primitiva de 2√(R² − (x − c)²): (x − c)√(R² − (x − c)²) + R² arcsen((x − c)/R) (se usa en todas las áreas por integración)")


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
phi0 = PI / 3
# --- (1) traducir el dato angular ---------------------------------------------------------
Q_model = lambda P: sp.Matrix([P[0], -P[1]])  # noqa: E731
d2_model = dist2(1, r, phi0)
d_model = sp.sqrt(sp.expand(d2_model))
V.confirmar("solucion", "d", d_model)

# R1: radios, el otro punto común es el simétrico de P respecto de O1O2 y el dato vale en él
n2 = lambda v: sp.simplify((v.T * v)[0])  # noqa: E731
O1m, O2m = 1 * U1, rp * u2_de(phi0)
ok_dist = (n2(O1m) == 1 and sp.simplify(n2(O2m) - rp**2) == 0 and sp.simplify(n2(O1m - O2m) - (rp**2 - rp + 1)) == 0)
# simétrico de P (origen) respecto de la recta O1O2: Q = 2·(pie de P sobre O1O2) − P
t_pie = sp.simplify(((-O1m).T * (O2m - O1m))[0] / n2(O2m - O1m))
Qm = sp.simplify(2 * (O1m + t_pie * (O2m - O1m)))
a_q, b_q = O1m - Qm, O2m - Qm
ok_Q = (sp.simplify(n2(Qm - O1m) - 1) == 0 and sp.simplify(n2(Qm - O2m) - rp**2) == 0
        and sp.simplify((a_q.T * b_q)[0]**2 - sp.Rational(1, 4) * n2(a_q) * n2(b_q)) == 0
        and all((a_q.T * b_q)[0].subs(rp, v) > 0 for v in (sp.Rational(1, 2), 1, 3)))
V.ok(ok_dist and ok_Q,
     "(1): en el modelo, O1P = 1, O2P = r, O1O2 = √(r² − r + 1); el simétrico Q de P respecto de O1O2 está en ambas circunferencias y ve los centros bajo 60°",
     en=("solucion", "Sean $\\mathrm{O}_1$ y $\\mathrm{O}_2$ los centros"))

# R2: cada disco queda en el semiplano de su tangente que contiene al centro; cuñas
xx, yy, R_ = sp.symbols("xx yy R_", real=True)
u_gen = sp.Matrix([sp.cos(sp.Symbol("w", real=True)), sp.sin(sp.Symbol("w", real=True))])
X = sp.Matrix([xx, yy])
alg = sp.simplify(((X - R_ * u_gen).T * (X - R_ * u_gen))[0] - R_**2 - ((X.T * X)[0] - 2 * R_ * (X.T * u_gen)[0]))
# |X − R u|² − R² = |X|² − 2R X·u ≤ 0  ⇒  X·u ≥ |X|²/(2R) ≥ 0
import itertools  # noqa: E402


def muestreo(R1, R2, phi, paso=0.05):
    """Puntos de una malla fina en cada disco (flotantes), con sus pertenencias."""
    u2f = (math.cos(float(phi)), math.sin(float(phi)))
    O1f, O2f = (float(R1), 0.0), (float(R2) * u2f[0], float(R2) * u2f[1])
    pts = []
    n = int(2.5 / paso)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p_ = (i * paso, j * paso)
            en1 = (p_[0] - O1f[0])**2 + (p_[1] - O1f[1])**2 <= float(R1)**2
            en2 = (p_[0] - O2f[0])**2 + (p_[1] - O2f[1])**2 <= float(R2)**2
            pts.append((p_, en1, en2, p_[0] * 1.0 + 0.0, p_[0] * u2f[0] + p_[1] * u2f[1]))
    return pts


mal = 0
for (R1v, R2v, phiv) in [(1, sp.Rational(4, 5), phi0), (1, sp.Rational(1, 2), phi0), (1, 2, phi0), (2, sp.sqrt(2), PI / 4)]:
    for p_, en1, en2, s1, s2 in muestreo(R1v, R2v, phiv):
        if en1 and s1 < -1e-12:
            mal += 1                       # un punto del disco C fuera de su semiplano
        if en2 and s2 < -1e-12:
            mal += 1
        if en1 and en2 and (s1 < -1e-12 or s2 < -1e-12):
            mal += 1                       # la lente fuera de la cuña de la lente
        if (s1 < -1e-12 and s2 < -1e-12) and (en1 or en2):
            mal += 1                       # la cuña exterior contiene puntos de algún disco
lente0, ext0, otro0 = cuñas(phi0)
V.ok(alg == 0 and mal == 0 and lente0 == ext0 == 2 * PI / 3 and otro0 == PI / 3,
     "(1): |X − Ru|² − R² = |X|² − 2R·X·u (cada disco queda en X·u ≥ 0); sobre mallas finas ningún punto de un disco cae en la cuña exterior "
     "y la lente queda en la cuña opuesta; con φ = 60° la cuña de la lente y la exterior miden 120° y las otras dos, 60°",
     en=("solucion", "Cada disco queda en el semiplano"))

# R3: ψ = 180° − φ
V.ok(all(cuñas(f_)[0] == PI - f_ == cuñas(f_)[1] for f_ in (PI / 6, PI / 4, PI / 3, PI / 2, 2 * PI / 3))
     and sp.solve(sp.Eq(sp.Rational(2, 3) * PI, PI - sp.Symbol("phi_")), sp.Symbol("phi_")) == [PI / 3],
     "(1): para φ = 30°, 45°, 60°, 90°, 120° la cuña de la lente y la exterior miden 180° − φ; 120° = 180° − φ ⇔ φ = 60°",
     en=("solucion", "Las tangentes son perpendiculares a"))

# R4 (automático con d declarado) y dominio
V.ok(sp.simplify(d2_model - (1 + r**2 - 2 * r * sp.cos(phi0))) == 0,
     "(1): |O1O2|² medido en coordenadas = 1 + r² − 2r·cos 60° = r² − r + 1")
dom1 = sp.expand(d2_model - (1 - r)**2)
dom2 = sp.expand((1 + r)**2 - d2_model)
V.ok(sp.simplify(dom1 - r) == 0 and sp.simplify(dom2 - 3 * r) == 0
     and all(abs(1 - v) < sp.sqrt(d2_model.subs(r, v)) < 1 + v for v in (sp.Rational(1, 10), sp.Rational(1, 2), 1, 3, 40)),
     "(1): d² − (1 − r)² = r y (1 + r)² − d² = 3r: para todo r > 0, |1 − r| < d < 1 + r (circunferencias secantes)",
     en=("solucion", "Para todo $r > 0$ ese triángulo existe"))
V.ok(sp.simplify(d2_model - ((r - sp.Rational(1, 2))**2 + sp.Rational(3, 4))) == 0
     and all(d2_model.subs(r, v) > 0 for v in (-3, 0, sp.Rational(1, 3), 5)),
     "(1): r² − r + 1 = (r − 1/2)² + 3/4 > 0 para todo r real: la raíz positiva existe",
     en=("solucion", "Como $d > 0$"))

# --- (2) mínimo -----------------------------------------------------------------------------
crit = sp.solve(sp.diff(d2_model, r), r)
d2_min = d2_model.subs(r, crit[0])
V.ok(crit == [sp.Rational(1, 2)] and crit[0] > 0 and sp.diff(d2_model, r, 2) == 2 and d2_min == sp.Rational(3, 4)
     and all(d2_model.subs(r, v) >= sp.Rational(3, 4) for v in (sp.Rational(1, 100), sp.Rational(1, 3), 1, 7))
     and sp.solve(sp.Eq((r - sp.Rational(1, 2))**2, 0), r) == [sp.Rational(1, 2)],
     "(2): d² = (r − 1/2)² + 3/4 ≥ 3/4 con igualdad solo en r = 1/2 > 0 (derivada cero, segunda derivada 2 > 0)",
     en=("solucion", "El cuadrado es $\\ge 0$ y se anula solo en"))
V.confirmar("solucion", "d_min", sp.sqrt(d2_min))
V.ok(sp.sqrt(sp.Rational(3, 4)) == sp.sqrt(3) / 2 and sp.sqrt(sp.Rational(1, 4)) < sp.sqrt(sp.Rational(3, 4))
     and all(sp.sqrt(a_) < sp.sqrt(b_) for a_, b_ in [(1, 2), (sp.Rational(3, 4), 1)]),
     "(2): √ crece en [0, ∞) y √(3/4) = √3/2",
     en=("solucion", "Como $d = \\sqrt{d^2}$ crece con $d^2$"))

# --- (3) la lente para r = 1/2 -----------------------------------------------------------------
d0 = sp.sqrt(3) / 2
r0 = sp.Rational(1, 2)
O1c, O2c = sp.Point(0, 0), sp.Point(d0, 0)
Pc = sp.solve([x_**2 + yy**2 - 1, (x_ - d0)**2 + yy**2 - r0**2], [x_, yy], dict=True)
puntos = sorted([(s_[x_], s_[yy]) for s_ in Pc], key=lambda t: t[1], reverse=True)
Pp, Qq = puntos[0], puntos[1]
V.ok(len(puntos) == 2 and Pp == (d0, sp.Rational(1, 2)) and Qq == (d0, -sp.Rational(1, 2)),
     "(3): los puntos comunes de x² + y² = 1 y (x − √3/2)² + y² = 1/4 son (√3/2, ±1/2)")
# triángulo rectángulo en O2
lados = (1, r0, d0)
cos_b1 = sp.simplify((1 + d0**2 - r0**2) / (2 * 1 * d0))
cos_b2 = sp.simplify((r0**2 + d0**2 - 1) / (2 * r0 * d0))
V.ok(r0**2 + d0**2 == 1 and cos_b1 == sp.sqrt(3) / 2 and cos_b2 == 0
     and sp.acos(cos_b1) == PI / 6 and sp.acos(cos_b2) == PI / 2
     and sp.asin(r0 / 1) == PI / 6 and PI / 6 + PI / 2 + PI / 3 == PI,
     "(3): (1/2)² + (√3/2)² = 1², β₁ = arcsen(1/2) = 30°, β₂ = 90° y 30° + 90° + 60° = 180°",
     en=("solucion", "En ese triángulo rectángulo"))
V.confirmar("solucion", "beta_1", sp.acos(cos_b1))
V.confirmar("solucion", "beta_2", sp.acos(cos_b2))
# PQ ⟂ O1O2, O2P ⟂ O1O2, O2 punto medio de PQ
V.ok(sp.Matrix([Pp[0] - Qq[0], Pp[1] - Qq[1]]).dot(sp.Matrix([d0, 0])) == 0
     and sp.Matrix([Pp[0] - d0, Pp[1]]).dot(sp.Matrix([d0, 0])) == 0
     and ((Pp[0] + Qq[0]) / 2, (Pp[1] + Qq[1]) / 2) == (d0, 0)
     and sp.sqrt((Pp[0] - Qq[0])**2 + (Pp[1] - Qq[1])**2) == 2 * r0,
     "(3): PQ ⟂ O1O2 y O2P ⟂ O1O2; O2 = (√3/2, 0) es el punto medio de PQ y PQ = 2r = 1: diámetro de C_r",
     en=("solucion", "son perpendiculares a $\\mathrm{O}_1\\mathrm{O}_2$ y pasan por"))
# ángulos centrales de los dos segmentos
ang_O1 = angulo(sp.Matrix(Pp) - sp.Matrix([0, 0]), sp.Matrix(Qq) - sp.Matrix([0, 0]))
ang_O2 = angulo(sp.Matrix(Pp) - sp.Matrix([d0, 0]), sp.Matrix(Qq) - sp.Matrix([d0, 0]))
A1, A2 = (1, 0), (d0 - r0, 0)       # puntos de C y de C_r sobre la recta de los centros
V.ok(ang_O1 == PI / 3 and ang_O2 == PI
     and (A1[0] - d0)**2 < r0**2 and A2[0]**2 < 1             # A1 dentro de C_r y A2 dentro de C: arcos de la lente
     and A1[0] > d0 > A2[0],                                  # A1 y A2 a lados opuestos de la cuerda x = √3/2
     "(3): ∠PO1Q = 2β₁ = 60° y ∠PO2Q = 2β₂ = 180°; los arcos de la lente están centrados en (1, 0) y (√3/2 − 1/2, 0), a lados opuestos de PQ",
     en=("solucion", "La cuerda $\\mathrm{PQ}$ parte la lente"))
# área del segmento de C (R = 1, θ = π/3) por integración
seg_C = semi_integral(1, 0, d0, 1)
semi = semi_integral(r0, d0, d0 - r0, d0)
V.ok(sp.simplify(seg_C - (PI / 6 - sp.sqrt(3) / 4)) == 0
     and sp.simplify(sp.Rational(1, 2) * 1 * (PI / 3 - sp.sin(PI / 3)) - seg_C) == 0,
     "(3): el segmento de C a la derecha de x = √3/2 mide ∫ 2√(1 − x²) dx = π/6 − √3/4 = ½(π/3 − sen π/3)",
     en=("solucion", "Segmento de $C$ (radio $1$"))
V.ok(sp.simplify(semi - PI / 8) == 0 and sp.simplify(sp.Rational(1, 2) * PI * r0**2 - PI / 8) == 0,
     "(3): el semidisco de C_r (x ∈ [(√3 − 1)/2, √3/2]) mide ∫ 2√(1/4 − (x − √3/2)²) dx = π/8 = ½·π·(1/2)²")
S_lente = sp.simplify(seg_C + semi)
V.confirmar("solucion", "S", S_lente)
V.ok(sp.simplify(S_lente - (7 * PI / 24 - sp.sqrt(3) / 4)) == 0 and PI / 6 + PI / 8 == 7 * PI / 24,
     "(3): lente = segmento de C + semidisco de C_r = 7π/24 − √3/4 (integración directa)")

V.clave([d_model, crit[0], S_lente])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Generalización: d² = r² + 2r cos ψ + 1 = (r + cos ψ)² + sen² ψ
d2_gen = sp.simplify(dist2(1, r, PI - psi_s))
V.ok(sp.simplify(d2_gen - (r**2 + 2 * r * sp.cos(psi_s) + 1)) == 0
     and sp.simplify((r + sp.cos(psi_s))**2 + sp.sin(psi_s)**2 - (r**2 + 2 * r * sp.cos(psi_s) + 1)) == 0
     and sp.simplify(sp.cos(PI - psi_s) + sp.cos(psi_s)) == 0,
     "Generalización: |O1O2|² medido con φ = π − ψ es 1 + r² − 2r cos(π − ψ) = r² + 2r cos ψ + 1 = (r + cos ψ)² + sen² ψ",
     en=("solucion", "\\Ini{d^2}{= 1 + r^2 - 2r\\cos(\\pi - \\psi)}"))
ok_min = True
for ps in (2 * PI / 3, 3 * PI / 4, 5 * PI / 6):
    d2 = (rp + sp.cos(ps))**2 + sp.sin(ps)**2
    cr = [c for c in sp.solve(sp.diff(d2, rp), rp)]
    ok_min &= (cr == [-sp.cos(ps)] and -sp.cos(ps) > 0 and sp.simplify(d2.subs(rp, cr[0]) - sp.sin(ps)**2) == 0
               and sp.diff(d2, rp, 2) == 2)
V.ok(ok_min and (-sp.cos(2 * PI / 3), sp.sin(2 * PI / 3)) == (sp.Rational(1, 2), sp.sqrt(3) / 2),
     "Generalización: para ψ obtuso el mínimo de d está en r = −cos ψ > 0 y vale sen ψ; con ψ = 120°, r = 1/2 y d = √3/2",
     en=("solucion", "Si $\\psi > \\dfrac{\\pi}{2}$, el mínimo de $d$"))
ok_sin_min = True
for ps in (PI / 6, PI / 3, PI / 2):
    d2 = rp**2 + 2 * rp * sp.cos(ps) + 1
    ok_sin_min &= (sp.simplify(d2 - 1 - rp * (rp + 2 * sp.cos(ps))) == 0 and sp.diff(d2, rp).subs(rp, sp.Rational(1, 100)) > 0
                   and all(d2.subs(rp, v) > 1 for v in (sp.Rational(1, 100), sp.Rational(1, 2), 3)))
V.ok(ok_sin_min,
     "Generalización: con ψ ≤ 90° (30°, 60°, 90°), d² = 1 + r(r + 2 cos ψ) > 1 y su derivada es positiva para r > 0: no hay mínimo",
     en=("solucion", "Si $\\psi \\le \\dfrac{\\pi}{2}$"))

# La matemática detrás: ortogonalidad y lectura geométrica del mínimo
R1_, R2_, phi_ = sp.symbols("R1_ R2_ phi_", positive=True)
V.ok(sp.simplify(dist2(R1_, R2_, PI / 2) - (R1_**2 + R2_**2)) == 0
     and sp.simplify(sp.cos(PI / 2)) == 0 and cuñas(PI / 2)[0] == cuñas(PI / 2)[2] == PI / 2,
     "matemática detrás: φ = ψ = 90° ⇔ cos φ = 0 ⇔ d² = R₁² + R₂² (con φ = 90° las cuatro cuñas miden 90°)")
V.ok(cuñas(PI / 3)[0] == cuñas(PI / 3)[1] == 2 * PI / 3 and cuñas(PI / 3)[2] == PI / 3
     and ang_O1 + 0 == PI / 3,
     "matemática detrás: con φ = 60°, la lente y la cuña exterior miden 120° y las otras dos, 60° = φ")
# mínimo geométrico: distancia de O1 a la recta de O2, pie sobre la semirrecta si φ < 90°
u2_ = u2_de(PI / 3)
pie = sp.simplify((U1.T * u2_)[0])
dist_recta = sp.simplify(sp.Abs(U1[0] * u2_[1] - U1[1] * u2_[0]))
V.ok(pie == sp.Rational(1, 2) and dist_recta == sp.sqrt(3) / 2
     and all(sp.sqrt(d2_model.subs(r, v)) >= dist_recta for v in (sp.Rational(1, 10), sp.Rational(1, 2), 1, 4))
     and sp.simplify(d2_model.subs(r, pie) - dist_recta**2) == 0
     and (U1.T * sp.Matrix([-sp.sin(PI / 2 + PI / 3 - PI / 2), 0]))[0] <= 0
     and sp.cos(2 * PI / 3) < 0,                              # con φ ≥ 90° el pie queda fuera de la semirrecta (cos φ ≤ 0)
     "método directo: O2 recorre la semirrecta a 60° de PO1; O1 dista sen 60° = √3/2 de su recta, el pie está a cos 60° = 1/2 de P y d ≥ √3/2",
     en=[("solucion", "$\\mathrm{O}_2$ está en la semirrecta de origen"),
         ("solucion", "$d = \\mathrm{O}_1\\mathrm{O}_2 \\ge")])

# Método general: fórmula de la lente con cos β
R1v, R2v, dv = 1, r0, d0
cb1 = sp.simplify((R1v**2 + dv**2 - R2v**2) / (2 * R1v * dv))
cb2 = sp.simplify((R2v**2 + dv**2 - R1v**2) / (2 * R2v * dv))
b1, b2 = sp.acos(cb1), sp.acos(cb2)
S_formula = R1v**2 * (b1 - sp.sin(b1) * sp.cos(b1)) + R2v**2 * (b2 - sp.sin(b2) * sp.cos(b2))
V.ok(cb1 == sp.sqrt(3) / 2 and cb2 == 0 and b1 == PI / 6 and b2 == PI / 2,
     "método general: cos β₁ = (1 + 3/4 − 1/4)/√3 = √3/2 y cos β₂ = (1/4 + 3/4 − 1)/(√3/2) = 0",
     en=("solucion", "\\cos\\beta_1 = \\dfrac{R_1^2 + d^2 - R_2^2}{2R_1d}"))
V.ok(sp.simplify(S_formula - S_lente) == 0,
     "método general: R₁²(β₁ − sen β₁ cos β₁) + R₂²(β₂ − sen β₂ cos β₂) = área de la lente (integración directa)",
     en=("solucion", "\\Ini[Lente:]{S}{= R_1^2(\\beta_1 - \\sin\\beta_1\\cos\\beta_1)"))
V.ok(sp.simplify(PI / 6 - sp.Rational(1, 2) * sp.sqrt(3) / 2 + sp.Rational(1, 4) * PI / 2 - S_lente) == 0,
     "método general: π/6 − (1/2)(√3/2) + (1/4)(π/2) = 7π/24 − √3/4",
     en=("solucion", "\\Sig{= \\dfrac{\\pi}{6} - \\dfrac{1}{2}\\cdot\\dfrac{\\sqrt{3}}{2}"))
V.confirmar("solucion", "beta_1", b1)
V.confirmar("solucion", "beta_2", b2)
V.confirmar("solucion", "S", S_formula)

# Remisiones al corpus (solo la idea, comprobada contra la clave oficial)
PROBS = {r_["id"]: r_ for r_ in comun.leer_csv(CARPETA.parents[2] / "datos" / "problemas.csv")}
# B2009-2: centro en la normal x + 2y = 6 por P(2, 2) y a distancia k del eje x: k = (5 − √5)/2
k_ = sp.Symbol("k_", positive=True)
cen = (6 - 2 * k_, k_)
sol_k = sp.solve(sp.Eq((cen[0] - 2)**2 + (cen[1] - 2)**2, k_**2), k_)
V.ok((5 - sp.sqrt(5)) / 2 in [sp.simplify(s_) for s_ in sol_k]
     and PROBS["B2009-2"]["clave"].replace(" ", "") == r"\dfrac{5-\sqrt{5}}{2}",
     "cita B2009-2: el centro está en la normal x + 2y = 6 en el punto de contacto (2, 2) y CP = k da (5 − √5)/2 (clave oficial)")
# B2008-2 (1): ley de cosenos con dos lados y el ángulo comprendido
V.ok(sp.sqrt(5**2 + 4**2 - 2 * 5 * 4 * sp.cos(PI / 3)) == sp.sqrt(21)
     and PROBS["B2008-2"]["clave"].split(" | ")[0].strip() == r"\sqrt{21}"
     and "AB = 5" in PROBS["B2008-2"]["enunciado"] and "BC = 4" in PROBS["B2008-2"]["enunciado"],
     "cita B2008-2 (1): AC² = 5² + 4² − 2·5·4·cos 60° = 21, AC = √21 (clave oficial)")
# B2023-1-2: área ½R² sen θ con dos radios y su ángulo
V.ok(sp.Rational(1, 2) * 3**2 * sp.sin(PI / 6) == sp.Rational(9, 4)
     and PROBS["B2023-1-2"]["clave"].strip() == r"\dfrac{9}{4}",
     "cita B2023-1-2: área de BOC = ½R² sen θ = ½·9·sen(π/6) = 9/4 (clave oficial)")
# B2006-2: áreas de triángulos de dos radios y el ángulo central, ½ sen α : ½ sen β : ½ sen γ = 1 : 2 : 2
c_b = sp.Rational(1, 4)
s_b = sp.sqrt(1 - c_b**2)
s_a = sp.sin(PI - 2 * sp.acos(c_b))
V.ok(sp.simplify(s_a / s_b - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.Rational(1, 2) * (s_a + s_b + s_b) - 5 * sp.sqrt(15) / 16) == 0
     and PROBS["B2006-2"]["clave"].replace(" ", "").endswith(r"\dfrac{5\sqrt{15}}{16}")
     and "OAB" in PROBS["B2006-2"]["enunciado"].replace(" ", ""),
     "cita B2006-2: triángulos de dos radios y su ángulo, áreas ½ sen α : ½ sen β : ½ sen γ = 1 : 2 : 2 y cuadrilátero de área 5√15/16 (clave oficial)")

# Reglas de «Lo que te llevas»
# Regla 1: ψ = 180° − φ y d² = R1² + R2² − 2R1R2 cos φ; los otros dos ángulos miden φ
V.ok(all(sp.simplify(dist2(R1_, R2_, f_) - (R1_**2 + R2_**2 - 2 * R1_ * R2_ * sp.cos(f_))) == 0
         and cuñas(f_)[0] == cuñas(f_)[1] == PI - f_ and cuñas(f_)[2] == f_ for f_ in (PI / 6, PI / 4, PI / 3, 2 * PI / 3, 5 * PI / 6)),
     "regla 1: para φ = 30°, 45°, 60°, 120°, 150° la lente y la cuña exterior miden 180° − φ, las otras dos miden φ y d² = R₁² + R₂² − 2R₁R₂ cos φ")
# Regla 2: mínimo respecto de R2 solo si φ < 90°: R2 = R1 cos φ, d = R1 sen φ, ángulo recto en O2
ok2 = True
for f_ in (PI / 6, PI / 4, PI / 3, 2 * PI / 5):
    d2 = dist2(R1_, rp, f_)
    cr = sp.solve(sp.diff(d2, rp), rp)
    O2c = rp * u2_de(f_)
    ok2 &= (cr == [sp.simplify(R1_ * sp.cos(f_))] and sp.simplify(sp.sqrt(d2.subs(rp, cr[0])) - R1_ * sp.sin(f_)) == 0
            and sp.simplify(((U1 * R1_ - O2c).T * (-O2c))[0].subs(rp, cr[0])) == 0)    # O2O1 ⟂ O2P
ok2b = all(sp.diff(dist2(1, rp, f_), rp).subs(rp, sp.Rational(1, 10)) > 0 and dist2(1, rp, f_).subs(rp, sp.Rational(1, 3)) > 1
           for f_ in (PI / 2, 3 * PI / 5, 2 * PI / 3, 5 * PI / 6))
V.ok(ok2 and ok2b,
     "regla 2: con φ < 90°, d tiene mínimo en R₂ = R₁ cos φ, vale R₁ sen φ y O2O1 ⟂ O2P; con φ ≥ 90° d² > R₁² crece con R₂ y no hay mínimo")
# Regla 3: segmento R²(β − sen β cos β) = ½R²(2β − sen 2β); β = π/2 da un semidisco
bb, RR = sp.symbols("bb RR", positive=True)
V.ok(sp.simplify(RR**2 * (bb - sp.sin(bb) * sp.cos(bb)) - sp.Rational(1, 2) * RR**2 * (2 * bb - sp.sin(2 * bb))) == 0
     and sp.simplify(RR**2 * (PI / 2 - sp.sin(PI / 2) * sp.cos(PI / 2)) - PI * RR**2 / 2) == 0
     and all(RR**2 * (b_ - sp.sin(b_) * sp.cos(b_)) > 0 for b_ in (sp.Rational(1, 10), 1, 2, 3) for RR in [1]),
     "regla 3: R²(β − sen β cos β) = ½R²(2β − sen 2β) > 0 en (0, π); con β = π/2 vale ½πR²")

# =============================================================================================
# 3. Trampa
# =============================================================================================
d2_falsa = 1 + r**2 - 2 * r * sp.cos(2 * PI / 3)
V.ok(sp.simplify(d2_falsa - (r**2 + r + 1)) == 0
     and sp.simplify(d2_falsa - ((r + sp.Rational(1, 2))**2 + sp.Rational(3, 4))) == 0
     and sp.diff(d2_falsa, r).subs(r, sp.Rational(1, 100)) > 0 and all(sp.diff(d2_falsa, r).subs(r, v) > 0 for v in (0, 1, 5)),
     "Trampa: con φ = 120°, d² = r² + r + 1 = (r + 1/2)² + 3/4, estrictamente creciente en r ≥ 0: no hay mínimo")
V.ok(d2_model.subs(r, 1) == 1 and d2_falsa.subs(r, 1) == 3 and sp.acos(sp.Rational(1, 2)) == PI / 3
     and sp.simplify(cuñas(PI / 3)[0] - 2 * PI / 3) == 0
     and cuñas(2 * PI / 3)[0] == PI / 3
     and sp.acos(sp.simplify((1 + 1 - 3) / sp.Integer(2))) == 2 * PI / 3,
     "Trampa: con r = 1, la fórmula correcta da d = 1 (equilátero, φ = 60°, ψ = 120°) y la errónea d = √3 (φ = 120°, ψ = 60°)")
V.ok(sp.cos(2 * PI / 3) == -sp.Rational(1, 2) and PI - 2 * PI / 3 == PI / 3,
     "Trampa: cos 120° = −1/2 (de ahí el término +r) y 180° − 120° = 60°")

# =============================================================================================
# 4. Prácticas y sus soluciones (respuestas.tex)
# =============================================================================================
# ---- Gemela: R1 = 4, ψ = 135° ---------------------------------------------------------------
phi_g = PI - sp.Rational(3, 4) * PI
d2_g = sp.expand(dist2(4, r, phi_g))
d_g = sp.sqrt(d2_g)
V.ok(phi_g == PI / 4 and cuñas(phi_g)[0] == cuñas(phi_g)[1] == 3 * PI / 4
     and sp.simplify(d2_g - (16 + r**2 - 8 * r * sp.cos(PI / 4))) == 0,
     "gemela: con ψ = 135° los radios forman φ = 45° (cuñas de lente y exterior de 135°) y d² = 16 + r² − 8r cos 45°",
     en=("respuestas", r"\varphi = 180^\circ - 135^\circ"))
V.ok(sp.simplify(d2_g - (r**2 - 4 * sp.sqrt(2) * r + 16)) == 0 and sp.simplify(d2_g - ((r - 2 * sp.sqrt(2))**2 + 8)) == 0,
     "gemela: d² = r² − 4√2·r + 16 = (r − 2√2)² + 8")
rg = sp.solve(sp.diff(d2_g, r), r)
dg_min = sp.sqrt(d2_g.subs(r, rg[0]))
V.ok(rg == [2 * sp.sqrt(2)] and rg[0] > 0 and dg_min == 2 * sp.sqrt(2) and sp.diff(d2_g, r, 2) == 2
     and all(d2_g.subs(r, v) >= 8 for v in (sp.Rational(1, 10), 1, 2, 5)),
     "gemela: el mínimo de d² = (r − 2√2)² + 8 está solo en r = 2√2 > 0 y vale 8 (d = 2√2)",
     en=("respuestas", "El cuadrado se anula solo en"))
Rg, rgv = 4, 2 * sp.sqrt(2)
dgv = dg_min
cb1g = sp.simplify((Rg**2 + dgv**2 - rgv**2) / (2 * Rg * dgv))
cb2g = sp.simplify((rgv**2 + dgv**2 - Rg**2) / (2 * rgv * dgv))
V.ok(rgv**2 + dgv**2 == 16 == 4**2
     and sp.acos(cb1g) == PI / 4 and sp.acos(cb2g) == PI / 2 and PI / 4 + PI / 2 + phi_g == PI,
     "gemela: lados 4, 2√2, 2√2 con (2√2)² + (2√2)² = 4²: β₁ = 45°, β₂ = 90° (45° + 90° + 45° = 180°)",
     en=("respuestas", r"Con $r = 2\sqrt{2}$ y $d = 2\sqrt{2}$, los lados"))
xg = sp.symbols("xg", real=True)
xP_g = sp.simplify((Rg**2 + dgv**2 - rgv**2) / (2 * dgv))
seg_g = semi_integral(Rg, 0, xP_g, Rg)
semi_g = semi_integral(rgv, dgv, dgv - rgv, dgv)
V.ok(xP_g == dgv and sp.simplify(seg_g - (4 * PI - 8)) == 0 and sp.simplify(sp.Rational(1, 2) * 16 * (PI / 2 - 1) - (4 * PI - 8)) == 0,
     "gemela: PQ pasa por O2 (x_P = d) y el segmento de C, ½·4²(π/2 − sen π/2), mide ∫ 2√(16 − x²) dx = 4π − 8",
     en=("respuestas", "Segmento de $C$, de ángulo central"))
V.ok(sp.simplify(semi_g - 4 * PI) == 0 and sp.simplify(sp.Rational(1, 2) * PI * rgv**2 - 4 * PI) == 0,
     "gemela: el semidisco de C_r mide ∫ 2√(8 − (x − 2√2)²) dx = ½π(2√2)² = 4π",
     en=("respuestas", "Semidisco de $C_r$"))
S_g = sp.simplify(seg_g + semi_g)
V.confirmar("respuestas", "S", S_g, msg="gemela: S = 8π − 8 por integración directa")
V.ok(sp.simplify(S_g - (8 * PI - 8)) == 0 and 4 * PI - 8 + 4 * PI == 8 * PI - 8 and 0 < S_g < PI * rgv**2,
     "gemela: lente = (4π − 8) + 4π = 8π − 8 ≈ 17.13 < 8π (disco de C_r)")
d2_mal_g = 16 + r**2 - 8 * r * sp.cos(3 * PI / 4)
V.ok(sp.simplify(d2_mal_g - (r**2 + 4 * sp.sqrt(2) * r + 16)) == 0 and all(sp.diff(d2_mal_g, r).subs(r, v) > 0 for v in (0, 1, 3))
     and S_g != 4 * PI and semi_g == 4 * PI,
     "gemela, «Si se obtuvo»: con φ = 135° sale d² = r² + 4√2·r + 16, creciente en r ≥ 0; 4π es solo el semidisco de C_r")

# ---- Variación: dos circunferencias de radio 1 con d = √3 ---------------------------------------
cos_phi_v = sp.Rational(1 + 1 - 3, 2)
phi_v = sp.acos(cos_phi_v)
V.ok(cos_phi_v == -sp.Rational(1, 2) and phi_v == 2 * PI / 3 and sp.simplify(dist2(1, 1, phi_v) - 3) == 0,
     "variación: cos φ = (1 + 1 − 3)/2 = −1/2, φ = 120° y con ese ángulo |O1O2|² = 3",
     en=("respuestas", "\\cos\\varphi = \\dfrac{1^2 + 1^2 - (\\sqrt{3})^2}{2 \\cdot 1 \\cdot 1}"))
psi_v = PI - phi_v
V.ok(cuñas(phi_v)[0] == psi_v == PI / 3 and psi_v * 180 / PI == 60,
     "variación: la cuña de la lente mide 180° − 120° = 60°",
     en=("respuestas", "Ángulo de la lente"))
Pv = sp.solve([x_**2 + yy**2 - 1, (x_ - sp.sqrt(3))**2 + yy**2 - 1], [x_, yy], dict=True)
Pv_pts = sorted([(s_[x_], s_[yy]) for s_ in Pv], key=lambda t: t[1])
PQ_v = sp.sqrt((Pv_pts[1][0] - Pv_pts[0][0])**2 + (Pv_pts[1][1] - Pv_pts[0][1])**2)
V.ok(len(Pv_pts) == 2 and Pv_pts[1] == (sp.sqrt(3) / 2, sp.Rational(1, 2)) and PQ_v == 1
     and sp.sqrt(1 - sp.Rational(3, 4)) == sp.Rational(1, 2),
     "variación: los puntos comunes de x² + y² = 1 y (x − √3)² + y² = 1 son (√3/2, ±1/2): M = (√3/2, 0), PM = 1/2 y PQ = 1",
     en=("respuestas", "Sea $\\mathrm{M}$ el punto medio"))
beta_v = sp.acos((sp.sqrt(3) / 2) / 1)
V.ok(beta_v == PI / 6 and 2 * beta_v == PI / 3,
     "variación: cos β = (√3/2)/1 ⇒ β = 30° y el ángulo central de cada segmento es 2β = π/3",
     en=("respuestas", "\\cos\\beta = \\dfrac{\\mathrm{O}_1\\mathrm{M}}{\\mathrm{O}_1\\mathrm{P}}"))
seg_v = semi_integral(1, 0, sp.sqrt(3) / 2, 1)
V.ok(sp.simplify(seg_v - (PI / 6 - sp.sqrt(3) / 4)) == 0
     and sp.simplify(sp.Rational(1, 2) * (PI / 3 - sp.sin(PI / 3)) - seg_v) == 0,
     "variación: cada segmento mide ∫ 2√(1 − x²) dx entre √3/2 y 1 = π/6 − √3/4 = ½(π/3 − sen π/3)",
     en=("respuestas", "Cada segmento circular tiene ángulo central"))
S_v = sp.simplify(2 * seg_v)
V.confirmar("respuestas", "S", S_v, msg="variación: S = π/3 − √3/2 (dos segmentos iguales, integración directa)")
V.ok(sp.simplify(S_v - (PI / 3 - sp.sqrt(3) / 2)) == 0 and 0 < S_v < PI,
     "variación: lente = 2(π/6 − √3/4) = π/3 − √3/2 ≈ 0.181, positiva y menor que el disco unidad")
V.ok(phi_v * 180 / PI == 120 and sp.Rational(1, 2) * 1**2 * (PI / 3) * 2 == PI / 3 and sp.simplify(S_v - PI / 3) != 0,
     "variación, «Si se obtuvo»: 120° es φ; π/3 es la suma de dos sectores de 60° (½·1²·π/3 cada uno) y no coincide con el área π/3 − √3/2")

# ---- Transferencia: C: x² + y² = 3, C_a de centro (a, 0) y radio 1 --------------------------------
a_s = sp.Symbol("a_s", positive=True)
xPt = (3 + a_s**2 - 1) / (2 * a_s)
yPt2 = 3 - xPt**2
perp = sp.simplify(xPt * (xPt - a_s) + yPt2)        # n1·n2 con n1 = P − O1, n2 = P − O2
a_sol = sp.solve(sp.Eq(perp, 0), a_s)
V.confirmar("respuestas", "a", a_sol[0])
V.ok(a_sol == [2] and sp.simplify(perp - (3 - a_s * xPt)) == 0,
     "transferencia: normales perpendiculares en el punto común ⇔ 3 − a·x_P = 0 ⇔ a² = 3 + 1, es decir, a = 2",
     en=("respuestas", "a^2 = (\\sqrt{3})^2 + 1^2 = 4"))
Pt = sp.solve([x_**2 + yy**2 - 3, (x_ - 2)**2 + yy**2 - 1], [x_, yy], dict=True)
Pt_pts = sorted([(s_[x_], s_[yy]) for s_ in Pt], key=lambda t: t[1])
V.ok(len(Pt_pts) == 2 and Pt_pts[1] == (sp.Rational(3, 2), sp.sqrt(3) / 2) and Pt_pts[0] == (sp.Rational(3, 2), -sp.sqrt(3) / 2)
     and sp.expand((x_**2 + yy**2 - 3) - ((x_ - 2)**2 + yy**2 - 1)) == 4 * x_ - 6 and sp.solve(3 - 4 * x_ + 4 - 1, x_) == [sp.Rational(3, 2)],
     "transferencia: la resta de las ecuaciones da 4x − 6 = 0, x = 3/2, y los puntos comunes son (3/2, ±√3/2)",
     en=("respuestas", "Sustituyendo $x^2 + y^2 = 3$ en"))
V.ok(sp.Rational(3, 2)**2 + sp.Rational(3, 4) == 3 and (sp.Rational(3, 2) - 2)**2 + sp.Rational(3, 4) == 1
     and 3 - sp.Rational(9, 4) == sp.Rational(3, 4) and sp.solve(sp.Eq(yy**2, sp.Rational(3, 4)), yy) == [-sp.sqrt(3) / 2, sp.sqrt(3) / 2],
     "transferencia: y² = 3 − 9/4 = 3/4, y = ±√3/2, y los dos puntos están también en C_a",
     en=("respuestas", "\\M{y^2 = 3 - \\dfrac{9}{4}"))
cbt1 = sp.simplify((3 + 4 - 1) / (2 * sp.sqrt(3) * 2))
cbt2 = sp.Rational(1 + 4 - 3, 2 * 1 * 2)
V.ok(cbt1 == sp.sqrt(3) / 2 and cbt2 == sp.Rational(1, 2) and sp.acos(cbt1) == PI / 6 and sp.acos(cbt2) == PI / 3,
     "transferencia: cos β₁ = 6/(4√3) = √3/2 (β₁ = 30°) y cos β₂ = 2/4 = 1/2 (β₂ = 60°)",
     en=("respuestas", "\\cos\\beta_1 = \\dfrac{3 + 4 - 1}{2\\sqrt{3} \\cdot 2}"))
seg_t1 = semi_integral(sp.sqrt(3), 0, sp.Rational(3, 2), sp.sqrt(3))
seg_t2 = semi_integral(1, 2, 1, sp.Rational(3, 2))
S_t = sp.simplify(seg_t1 + seg_t2)
V.confirmar("respuestas", "S", S_t, msg="transferencia: S = 5π/6 − √3 por integración directa")
V.ok(sp.simplify(3 * (PI / 6 - sp.Rational(1, 2) * sp.sqrt(3) / 2) + (PI / 3 - sp.sqrt(3) / 2 * sp.Rational(1, 2)) - S_t) == 0
     and sp.simplify(S_t - (5 * PI / 6 - sp.sqrt(3))) == 0,
     "transferencia: 3(π/6 − (1/2)(√3/2)) + (π/3 − (√3/2)(1/2)) = 5π/6 − √3 = lente (integración directa)",
     en=("respuestas", "\\Ini[Lente:]{S}{= 3\\left(\\dfrac{\\pi}{6}"))
union = 3 * PI + PI - S_t
V.ok(sp.simplify(union - (19 * PI / 6 + sp.sqrt(3))) == 0 and union > 3 * PI,
     "transferencia: área de la unión = 3π + π − S = 19π/6 + √3 ≈ 11.68 (mayor que el disco de C)")
V.ok(4 * PI > union and sp.simplify(4 * PI - union - S_t) == 0,
     "transferencia, «Si se obtuvo»: 4π es la suma de los dos discos y supera la unión en exactamente la lente (contada dos veces)")

# Ninguna casilla de las prácticas coincide con la clave completa de un oficial (comparación numérica de claves de un valor)
valores_practicas = {
    "gemela": [2 * sp.sqrt(2), 8 * PI - 8],
    "variacion": [sp.Integer(1), PI / 3 - sp.sqrt(3) / 2],
    "transferencia": [sp.Integer(2), 19 * PI / 6 + sp.sqrt(3)],
}
claves_un_valor = []
for id_, fila_ in PROBS.items():
    if id_ == "B2014-2":
        continue
    partes = [p_.strip() for p_ in fila_["clave"].split(" | ")]
    if len(partes) == 1:
        claves_un_valor.append((id_, partes[0]))
choques = []
for nombre, vals in valores_practicas.items():
    for v_ in vals:
        if v_ in (1, 2):
            continue        # enteros pequeños (ángulo no, longitud 1 y a = 2): no son una respuesta compuesta
        for id_, c_ in claves_un_valor:
            try:
                otro = L.a_sympy(c_, {})
            except Exception:
                otro = None
            if otro is not None and sp.simplify(otro - v_) == 0:
                choques.append((nombre, id_))
V.ok(not choques, "prácticas: ninguna respuesta compuesta coincide numéricamente con la clave de un solo valor de otro oficial")

# =============================================================================================
# 5. Figuras
# =============================================================================================
def numeros(archivo):
    return re.findall(r"-?\d+\.\d+", (CARPETA / "figuras" / archivo).read_text(encoding="utf-8"))


# figuras/solucion.tex: r = 4/5
rf = sp.Rational(4, 5)
df = sp.sqrt(rf**2 - rf + 1)
xPf = (1 + df**2 - rf**2) / (2 * df)
yPf = sp.sqrt(1 - xPf**2)
ang_t1 = sp.N(sp.atan2(xPf, -yPf) * 180 / PI, 10) % 360     # tangente a C: perpendicular a (xP, yP), hacia arriba y a la izquierda
V.ok(sp.simplify(df - sp.sqrt(21) / 5) == 0 and sp.simplify(xPf - sp.sqrt(21) / 7) == 0 and sp.simplify(yPf - 2 * sp.sqrt(7) / 7) == 0
     and abs(float(df) - 0.9165) < 6e-5 and abs(float(xPf) - 0.6547) < 6e-5 and abs(float(yPf) - 0.7559) < 6e-5,
     "figura solucion: con r = 4/5, d = √21/5 ≈ 0.9165 y P = (√21/7, 2√7/7) ≈ (0.6547, 0.7559) están en ambas circunferencias")
Pf = sp.Matrix([xPf, yPf])
O2f = sp.Matrix([df, 0])
n1, n2 = Pf, Pf - O2f
a_n1 = float(sp.N(sp.atan2(n1[1], n1[0]) * 180 / PI))
a_n2 = float(sp.N(sp.atan2(n2[1], n2[0]) * 180 / PI))
a_r1 = float(sp.N(sp.atan2(-yPf, -xPf) * 180 / PI))
a_r2 = float(sp.N(sp.atan2(-yPf, df - xPf) * 180 / PI))
V.ok(abs((a_n1 + 90) - 139.1066) < 1e-3 and abs((a_n2 - 90) - 19.1066) < 1e-3
     and abs(((a_n1 + 90) - (a_n2 - 90)) - 120) < 1e-3                      # los dos rayos de la cuña exterior forman 120°
     and abs(a_r1 - (-130.8934)) < 1e-3 and abs(a_r2 - (-70.8934)) < 1e-3 and abs((a_r2 - a_r1) - 60) < 1e-3,
     "figura solucion: rayos de las tangentes a 139.1066° y 19.1066° (cuña exterior de 120°) y radios a −130.8934° y −70.8934° (φ = 60°)")
txt_f1 = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
esperados_f1 = {"0.9165": float(df), "0.6547": float(xPf), "0.7559": float(yPf), "-0.7559": -float(yPf)}
V.ok(all(k_ in txt_f1 and abs(float(k_) - v_) < 6e-5 for k_, v_ in esperados_f1.items())
     and "start angle=19.1066, end angle=139.1066, radius=0.38" in txt_f1 and "start angle=-130.8934, end angle=-70.8934" in txt_f1
     and "radius=0.8" in txt_f1 and "radius=1]" in txt_f1,
     "figura solucion: el archivo usa las coordenadas verificadas (O₂, P, Q), los arcos de 120° y 60° y los radios 1 y 4/5")
# extremos de las tangentes y marcadores de ángulo recto
import math as _m  # noqa: E402
Pn = (float(xPf), float(yPf))


def pol(a, L, o=Pn):
    return (o[0] + L * _m.cos(_m.radians(a)), o[1] + L * _m.sin(_m.radians(a)))


puntos_f1 = [pol(139.1066, 0.85), pol(139.1066 + 180, 0.45), pol(19.1066, 0.85), pol(19.1066 + 180, 0.45)]
for (px, py) in puntos_f1:
    assert any(abs(float(a_) - px) < 6e-5 for a_ in re.findall(r"-?\d+\.\d+", txt_f1)) and any(abs(float(a_) - py) < 6e-5 for a_ in re.findall(r"-?\d+\.\d+", txt_f1)), (px, py)
V.ok(abs(_m.cos(_m.radians(139.1066 - (-130.8934)))) < 1e-6 and abs(_m.cos(_m.radians(19.1066 - (-70.8934)))) < 1e-6,
     "figura solucion: cada tangente dibujada es perpendicular a su radio en P (139.1066° frente a −130.8934° y 19.1066° frente a −70.8934°: 270° y 90° de diferencia)")
# pie de la figura: r = 4/5, ángulo exterior 120°, rosa = lente
V.ok(abs(float(df) + float(rf) - 1.7165) < 1e-3 and float(df) + float(rf) < 41.9 / 12 + 1 + 1e-9,
     "figura solucion: ancho total −1 … d + r = 1.7165 unidades · 12 mm = 32.6 mm ≤ 41.9 mm (lateral)")

# figuras/lente.tex: r = 1/2
txt_f2 = (CARPETA / "figuras" / "lente.tex").read_text(encoding="utf-8")
V.ok(all(t_ in txt_f2 for t_ in ("0.8660", "radius=0.5", "radius=1]")) and abs(float(d0) - 0.8660) < 6e-5
     and Pp == (d0, sp.Rational(1, 2)) and "(0.8660,0.5)" in txt_f2 and "(0.8660,-0.5)" in txt_f2
     and "start angle=0, end angle=30" in txt_f2 and "start angle=-150, end angle=-90" in txt_f2
     and sp.atan2(sp.Rational(1, 2), d0) == PI / 6 and angulo(sp.Matrix([0, 0]) - sp.Matrix(Pp), sp.Matrix([d0, 0]) - sp.Matrix(Pp)) == PI / 3
     and 2 * 30 <= 87.9,
     "figura lente: O₁(0, 0), O₂(√3/2, 0) ≈ (0.8660, 0), P(√3/2, 1/2), Q(√3/2, −1/2); ángulos de 30° en O₁ y 60° en P; ancho 60 mm ≤ 87.9 mm")
V.ok(abs(float(Pp[0]) - 0.8660) < 6e-5 and (0.8660 - 0.1, 0.1) == (0.766, 0.1) and "(0.7660,0)" in txt_f2 and "(0.7660,0.1)" in txt_f2 and "(0.8660,0.1)" in txt_f2,
     "figura lente: la marca de ángulo recto en O₂ tiene lado 0.1 sobre O₂O₁ (hacia O₁) y O₂P")

# =============================================================================================
# 6. Enunciado fiel (el CSV conserva las etiquetas (1)–(3) de los incisos)
# =============================================================================================
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (CARPETA / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 3 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 3,
     "enunciado y traducción: 3 casillas ①, ② y ③ en el orden de la clave")
V.ok(float(V.fila["puntos"]) == 25 and V.fila["casillas"].split(".")[0] == "3" and V.fila["dificultad"] == "5",
     "ficha: 25 puntos, 3 casillas y nivel 5 (datos de la clase)")


# =============================================================================================
# Extensión medida en la vista previa (ESTANDAR §8 y §14)
# =============================================================================================
def medir_previa(V):
    """Páginas de la Solución (de la Estrategia al final de «Lo que te llevas») y líneas de la
    Estrategia y de la Trampa, medidas con PyMuPDF. None si no hay vista previa al día."""
    carpeta = CARPETA
    pdf = carpeta.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [carpeta / "solucion.tex", carpeta / "enunciado.tex", *(carpeta / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en páginas: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    MM = 72 / 25.4
    ARRIBA, ABAJO = 24 * MM, 720 - 18 * MM
    CAJA = ABAJO - ARRIBA
    lineas = []
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip(),
                                       max((s["size"] for s in ln["spans"]), default=0)))

    def primera(texto, desde=(-1, 0)):
        return next((l for l in lineas if l[4] == texto and (l[0], l[1]) > desde), None)

    est = primera("Estrategia")
    sol = primera("Solución", (est[0], est[1]))
    tra = next(l for l in lineas if l[4].endswith("Trampa") and (l[0], l[1]) > (sol[0], sol[1]))
    lqt = primera("Lo que te llevas", (tra[0], tra[1]))
    pra = primera("Práctica", (lqt[0], lqt[1]))
    fin = max(l[2] for l in lineas if l[0] == lqt[0] and l[1] > lqt[1] and (pra is None or pra[0] != lqt[0] or l[1] < pra[1]))
    inicio = est[1] - 4
    paginas = (fin - inicio) / CAJA if est[0] == lqt[0] else \
        (ABAJO - inicio) / CAJA + (lqt[0] - est[0] - 1) + (fin - ARRIBA) / CAJA

    def renglones(desde, hasta, xmax, cuerpo_min=0):
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax
                    and l[5] >= cuerpo_min)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320, 9.5),
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


_m = medir_previa(V)
if _m:
    print(f"[MEDIDA] Solución de {_m['paginas']} páginas; Estrategia de {_m['estrategia']} líneas; Trampa de {_m['trampa']} líneas")
    V.ok(_m["paginas"] <= 4.5, f"extensión del largo (vista previa): Solución de {_m['paginas']} páginas (≤ 4.5; el tope orientativo es 3, exceso justificado en meta.json)")

# Combinada: intersección y diámetro de un círculo de radio R.
Rd, rd, dd = sp.symbols("Rd rd dd", positive=True)
xd, yd = sp.symbols("xd yd", real=True)
dd2 = Rd**2 + rd**2 - 2 * Rd * rd * sp.cos(sp.pi - 2 * sp.pi / 3)
V.ok(dd2 == Rd**2 + rd**2 - Rd * rd,
     "combinada: ángulo suplementario y ley de cosenos",
     en=("respuestas:combinada", r"\M{d^2 = R^2 + r^2 - Rr}"))
V.ok(sp.factor(dd2 - (Rd - rd)**2) == Rd * rd
     and sp.factor((Rd + rd)**2 - dd2) == 3 * Rd * rd,
     "combinada: las dos diferencias son positivas para cualquier radio positivo",
     en=("respuestas:combinada", r"(R - r)^2 < d^2"))
circ_1 = xd**2 + yd**2 - Rd**2
circ_2 = (xd - dd)**2 + yd**2 - rd**2
radical_d = sp.expand(circ_1 - circ_2)
V.ok(radical_d == 2 * dd * xd - Rd**2 - dd**2 + rd**2,
     "combinada: eje radical obtenido restando las ecuaciones",
     en=("respuestas:combinada", r"2dx = R^2"))
x0_d = sp.solve(radical_d, xd)[0]
centro_d = sp.factor(sp.together(x0_d).subs(dd**2, dd2))
V.ok(sp.simplify(centro_d - Rd * (2 * Rd - rd) / (2 * sp.sqrt(dd2))) == 0,
     "combinada: abscisa de los dos puntos de intersección",
     en=("respuestas:combinada", "La abscisa común"))
ordenada_d = sp.Symbol("ordenada_d", real=True)
V.ok(sp.expand(circ_1.subs({xd: centro_d, yd: ordenada_d}) - (ordenada_d**2 - (Rd**2 - centro_d**2))) == 0,
     "combinada: las ordenadas opuestas son las raíces de y² = R² − x₀²",
     en=("respuestas:combinada", r"2\sqrt{R^2 - x_0^2}"))
L2_d = sp.factor((4 * (Rd**2 - centro_d**2)).subs(dd**2, dd2))
V.ok(sp.expand(4 * dd2 - (2 * Rd - rd)**2) == 3 * rd**2
     and sp.simplify(L2_d - ((sp.sqrt(3) * Rd * rd / dd)**2).subs(dd**2, dd2)) == 0,
     "combinada: cuadrado de la longitud de la cuerda en función del radio",
     en=("respuestas:combinada", r"4d^2 - (2R - r)^2"))
brecha_d = sp.factor(4 * Rd**2 - L2_d)
V.ok(sp.simplify(brecha_d - Rd**2 * (2 * Rd - rd)**2 / dd2) == 0
     and sp.solve(centro_d, rd) == [2 * Rd] and sp.simplify(dd2.subs(rd, 2 * Rd)) == 3 * Rd**2,
     "combinada: la diferencia con el diámetro al cuadrado es no negativa y solo se anula en r = 2R",
     en=("respuestas:combinada", r"\mathrm{PQ} \le 2R"))
V.ok(sp.simplify(dd2.subs(rd, 2 * Rd) - 3 * Rd**2) == 0
     and sp.simplify((sp.sqrt(3) * Rd * (2 * Rd) / sp.sqrt(dd2.subs(rd, 2 * Rd))) - 2 * Rd) == 0
     and sp.simplify(L2_d.subs(rd, 2 * Rd) - (2 * Rd)**2) == 0,
     "combinada: con r = 2R, d = R√3 y PQ_máx = √3·R·2R/(R√3) = 2R: la cuerda es un diámetro de C₁",
     en=("respuestas:combinada", r"\mathrm{PQ}_{\max}"))
# Con R = 1 (como el oficial) el máximo se alcanza con r = 2 y vale 2; la respuesta general depende de R y no es la clave de un oficial.
V.ok(sp.solve(sp.diff((sp.sqrt(3) * rd / sp.sqrt(1 + rd**2 - rd)), rd), rd) == [2]
     and sp.simplify((sp.sqrt(3) * rd / sp.sqrt(1 + rd**2 - rd)).subs(rd, 2)) == 2
     and not clave_de_algun_oficial(sp.sqrt(3) * rd / sp.sqrt(1 + rd**2 - rd)),
     "combinada: con R = 1 (el radio del oficial) el máximo está en r = 2 y vale 2, de acuerdo con r = 2R; la respuesta general depende de R y no es la clave de ningún oficial")

primer_radio, segundo_radio = sp.symbols("primer_radio segundo_radio", positive=True)
separacion = sp.sqrt(primer_radio**2 + segundo_radio**2 - primer_radio * segundo_radio)
abscisa_combinada = (primer_radio**2 - segundo_radio**2 + separacion**2) / (2 * separacion)
cuerda_por_coordenadas = 4 * (primer_radio**2 - abscisa_combinada**2)
cuerda_por_angulos = 2 * primer_radio * segundo_radio * sp.sin(PI / 3) / separacion
V.ok(sp.simplify(cuerda_por_coordenadas - cuerda_por_angulos**2) == 0,
     "combinada: las fórmulas de la cuerda por coordenadas y mediante el ángulo entre los radios coinciden",
     en=("respuestas:combinada", "Comprobación: con $R_1 = R$"))

V.fin()
