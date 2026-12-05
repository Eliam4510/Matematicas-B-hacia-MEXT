"""Verificación de la Herramienta «Ángulo entre dos rectas» (TRI.ANGREC).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
alpha, beta, theta, phi, m, m1, m2 = V.simbolos("alpha beta theta phi m m_1 m_2")

# Renglones de definición, paralelismo y casos especiales de herramienta.tex
V.exento("herramienta", "Sean $\\alpha, \\beta \\in [0, \\pi)$",
         "definición de los ángulos de inclinación y pendientes")
V.ok(sp.tan(0) == 0 and sp.simplify((m1 - m1) / (1 + m1 * m1)) == 0,
     "caso paralelo (α = β): m₁ = m₂, θ = 0 y tan 0 = 0 = |(m₁ − m₂)/(1 + m₁m₂)|",
     en=("herramienta", "El ángulo agudo (o nulo)"))
# θ es |α − β| o π − |α − β|, el menor que π/2 (θ = 0 si α = β); entonces tan θ = |tan(α − β)|.
# Se contrasta en los pares de inclinaciones múltiplos de π/24 con α ≠ β + π/2 (m₁m₂ ≠ −1), incluidos los α = β.
_pares = [(a_, b_) for a_ in [sp.Rational(k, 24) * sp.pi for k in range(0, 24) if k != 12]
          for b_ in [sp.Rational(k, 24) * sp.pi for k in range(0, 24) if k != 12]
          if sp.Abs(a_ - b_) != sp.pi / 2]
_ok_theta = True
for a_, b_ in _pares:
    d_ = sp.Abs(a_ - b_)
    th_ = d_ if d_ < sp.pi / 2 else sp.pi - d_
    _ok_theta = _ok_theta and th_ < sp.pi / 2 and sp.simplify(sp.tan(th_) - sp.Abs(sp.tan(a_ - b_))) == 0
V.ok(sp.simplify(sp.tan(sp.pi - phi) + sp.tan(phi)) == 0 and _ok_theta and len(_pares) == 529 - 22
     and any(a_ == b_ for a_, b_ in _pares) and any(sp.Abs(a_ - b_) > sp.pi / 2 for a_, b_ in _pares),
     "θ = |α − β| o π − |α − β| (el menor que π/2; θ = 0 si α = β) y tan θ = |tan(α − β)|, comprobado en los 507 pares de inclinaciones múltiplos de π/24 con m₁m₂ ≠ −1",
     en=("herramienta", "El ángulo agudo (o nulo)"))
V.ok(sp.simplify(sp.tan(alpha - beta) - (sp.tan(alpha) - sp.tan(beta)) / (1 + sp.tan(alpha) * sp.tan(beta))) == 0,
     "identidad tan(α − β) = (tan α − tan β)/(1 + tan α tan β)",
     en=("herramienta", "\\M{\\tan(\\alpha - \\beta)"))
V.ok(sp.simplify(sp.Abs(sp.tan(alpha - beta)) - sp.Abs((sp.tan(alpha) - sp.tan(beta)) / (1 + sp.tan(alpha) * sp.tan(beta)))) == 0,
     "tan θ = |(m₁ − m₂)/(1 + m₁m₂)| para θ ∈ [0, π/2)",
     en=("herramienta", "Tomando valor absoluto"))
V.ok(sp.simplify(sp.cos(alpha - beta) - sp.cos(alpha) * sp.cos(beta) * (1 + sp.tan(alpha) * sp.tan(beta))) == 0
     and sp.simplify(sp.cos(alpha - beta) - (sp.cos(alpha) * sp.cos(beta) + sp.sin(alpha) * sp.sin(beta))) == 0,
     "cos(α − β) = cos α cos β + sin α sin β = cos α cos β (1 + tan α tan β)",
     en=("herramienta", "\\Sig{= \\cos\\alpha\\cos\\beta \\cdot (1 + \\tan\\alpha\\tan\\beta)}"))
# Equivalencia m₁m₂ = −1 ⇔ |α − β| = π/2 (α, β ∈ [0, π), ≠ π/2): cos α cos β ≠ 0 y cos(α − β) = 0 ⇔ |α − β| = π/2.
barrido = [sp.Rational(k, 24) * sp.pi for k in range(0, 24) if k != 12]
pares = [(a_, b_) for a_ in barrido for b_ in barrido]
V.ok(all((sp.simplify(sp.tan(a_) * sp.tan(b_) + 1) == 0) == (sp.Abs(a_ - b_) == sp.pi / 2) for a_, b_ in pares)
     and any(sp.Abs(a_ - b_) == sp.pi / 2 for a_, b_ in pares)
     and all(sp.cos(a_) * sp.cos(b_) != 0 for a_, b_ in pares),
     "equivalencia m₁m₂ = −1 ⇔ |α − β| = π/2, comprobada en los 529 pares de inclinaciones múltiplos de π/24 (sin π/2)",
     en=("herramienta", "Así, $m_1 m_2 = -1 \\iff"))
V.ok(sp.simplify(sp.tan(sp.pi / 2 - beta) - 1 / sp.tan(beta)) == 0,
     "si l₁ es vertical (α = π/2), tan(π/2 − β) = cot β = 1/m (m ≠ 0); si m = 0, θ = π/2",
     en=("herramienta", "Si $\\ell_1$ es vertical"))

# Figura genérica (figuras/herramienta.tex): P(2, 0.9), l_2 por (0.2, 0), l_1 por (1.4, 0)
m2_fig = sp.Rational(9, 10) / (2 - sp.Rational(1, 5))
m1_fig = sp.Rational(9, 10) / (2 - sp.Rational(7, 5))
tan_fig = sp.Abs((m1_fig - m2_fig) / (1 + m1_fig * m2_fig))
V.ok(m2_fig == sp.Rational(1, 2) and m1_fig == sp.Rational(3, 2) and tan_fig == sp.Rational(4, 7),
     "figura: l₂ (pendiente 1/2) y l₁ (pendiente 3/2) se cortan en (2, 0.9) formando ángulo θ con tan θ = 4/7")
V.ok(abs(float(sp.deg(sp.atan(m2_fig))) - 26.565) < 0.01
     and abs(float(sp.deg(sp.atan(m1_fig))) - 56.310) < 0.01,
     "figura: los arcos dibujados (26.565° y 56.310°) corresponden exactamente a atan(1/2) y atan(3/2)")

# =============================================================================================
# Señales de «Cuándo sirve» y límites de «Cuándo no sirve»
# =============================================================================================
filas = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")

# Pendientes que se reconocen de inmediato: las de los ángulos notables (±1, ±√3, ±1/√3) y las de sumas y restas de ellos,
# p. ej. tan(π/4 ∓ π/6): son tangentes de ángulos distintos de los notables de la lista y salen de la tangente de la suma.
_lista = {sp.Integer(1), sp.Integer(-1), sp.sqrt(3), -sp.sqrt(3), 1 / sp.sqrt(3), -1 / sp.sqrt(3)}
_t_menos = sp.simplify(sp.tan(sp.pi / 4 - sp.pi / 6))
_t_mas = sp.simplify(sp.tan(sp.pi / 4 + sp.pi / 6))
V.ok(sp.simplify(_t_menos - sp.tan(sp.pi / 12)) == 0 and sp.simplify(_t_mas - sp.tan(5 * sp.pi / 12)) == 0
     and all(sp.simplify(_t_menos - v_) != 0 and sp.simplify(_t_mas - v_) != 0 for v_ in _lista)
     and sp.simplify(sp.tan(sp.pi / 4 - sp.pi / 6) - (sp.tan(sp.pi / 4) - sp.tan(sp.pi / 6)) / (1 + sp.tan(sp.pi / 4) * sp.tan(sp.pi / 6))) == 0
     and sp.simplify(sp.tan(sp.pi / 4 + sp.pi / 6) - (sp.tan(sp.pi / 4) + sp.tan(sp.pi / 6)) / (1 - sp.tan(sp.pi / 4) * sp.tan(sp.pi / 6))) == 0,
     "tan(π/4 ∓ π/6) es la tangente de π/12 y 5π/12, ángulos que no están en la lista ±1, ±√3, ±1/√3, y se obtiene con la tangente de la diferencia y de la suma")


# Pendientes opuestas: tan θ = |2m₁/(1 − m₁²)| = |tan 2α|; el ángulo agudo es 2α si 2α ≤ π/2 y π − 2α si no.
# Se contrasta con el ángulo agudo calculado desde los vectores directores (1, m₁) y (1, −m₁).
def agudo_entre(ma, mb):
    ua, ub = sp.Matrix([1, ma]), sp.Matrix([1, mb])
    return sp.acos(sp.Abs(ua.dot(ub)) / (ua.norm() * ub.norm()))


ok_sim = True
n_sim = 0
for kk in list(range(1, 6)) + list(range(7, 12)):      # α = kπ/24 con k ≠ 6 (m₁ = 1) y α < π/2; k = 0 se excluye (m₁ = 0)
    al = kk * sp.pi / 24
    m_ = sp.tan(al)
    regla = 2 * al if 2 * al < sp.pi / 2 else sp.pi - 2 * al
    simetrica = abs(float(sp.Abs(2 * m_ / (1 - m_**2)) - sp.Abs(sp.tan(2 * al)))) < 1e-9
    ok_sim = ok_sim and simetrica and abs(float(agudo_entre(m_, -m_) - regla)) < 1e-9 and (2 * al < sp.pi / 2) == (kk < 6)
    n_sim += 1
for kk in range(13, 24):                               # α > π/4: se usa la pendiente m₁ = tan α > 1
    al = kk * sp.pi / 48
    m_ = sp.tan(al)
    regla = 2 * al if 2 * al < sp.pi / 2 else sp.pi - 2 * al
    simetrica = abs(float(sp.Abs(2 * m_ / (1 - m_**2)) - sp.Abs(sp.tan(2 * al)))) < 1e-9
    ok_sim = ok_sim and simetrica and abs(float(agudo_entre(m_, -m_) - regla)) < 1e-9 and 2 * al > sp.pi / 2
    n_sim += 1
# 2α = π/2 (m₁ = 1): las rectas y = ±x son perpendiculares (1 + m₁m₂ = 0) y no cae en ninguna de las dos ramas
ok_perp = sp.simplify(agudo_entre(sp.Integer(1), sp.Integer(-1)) - sp.pi / 2) == 0 and 1 + 1 * (-1) == 0
V.ok(ok_sim and ok_perp and n_sim == 21,
     "pendientes opuestas ±m₁ (m₁ = tan α > 0, 21 inclinaciones con α < π/2, m₁ ≠ 1): tan θ = |2m₁/(1 − m₁²)| = |tan 2α|, θ = 2α si 2α < π/2 y θ = π − 2α si 2α > π/2; con 2α = π/2 (m₁ = 1) son perpendiculares")

# Recta de pendiente m que forma el ángulo θ con la de pendiente m₁: dos ramas, una puede no tener solución
m_s, m1_s, t_s = V.simbolos("m_s m1_s t_s")
rama_mas = sp.solve(sp.Eq(m_s - m1_s, t_s * (1 + m_s * m1_s)), m_s)
rama_menos = sp.solve(sp.Eq(m_s - m1_s, -t_s * (1 + m_s * m1_s)), m_s)
V.ok(len(rama_mas) == 1 and len(rama_menos) == 1
     and sp.simplify(rama_mas[0] - (m1_s + t_s) / (1 - t_s * m1_s)) == 0
     and sp.simplify(rama_menos[0] - (m1_s - t_s) / (1 + t_s * m1_s)) == 0
     and sp.solve(sp.Eq(m_s - 1, 1 * (1 + m_s * 1)), m_s) == []          # m₁ tan θ = 1: la rama «+» no tiene solución
     and sp.solve(sp.Eq(m_s - 1, -1 * (1 + m_s * 1)), m_s) == [0]        # la otra da m = 0
     and sp.solve(sp.Eq(m_s + 1, -1 * (1 + m_s * (-1))), m_s) == [],     # m₁ tan θ = −1 (m₁ = −1, tan θ = 1): la rama «−» no tiene solución
     "ramas m − m₁ = ±tan θ (1 + m m₁): m = (m₁ ± t)/(1 ∓ t m₁); si m₁ tan θ = ±1 una rama no tiene solución (m₁ = 1, θ = π/4: solo m = 0)")
# Con m₁ = 1 y θ = π/4 las dos rectas pedidas son y = 0 (m = 0) y x = 0 (vertical): ambas forman 45° con y = x
V.ok(sp.acos(sp.Abs(sp.Matrix([1, 1]).dot(sp.Matrix([1, 0]))) / (sp.sqrt(2) * 1)) == sp.pi / 4
     and sp.acos(sp.Abs(sp.Matrix([1, 1]).dot(sp.Matrix([0, 1]))) / (sp.sqrt(2) * 1)) == sp.pi / 4,
     "ejemplo: con y = x y θ = π/4, las rectas y = 0 (m = 0) y x = 0 (vertical) forman 45° con y = x")

# Casos extremos: numerador nulo si m₁ = m₂ (paralelas); denominador nulo si m₁m₂ = −1 (perpendiculares)
V.ok(sp.simplify((m1 - m1) / (1 + m1 * m1)) == 0 and 1 + 3 * sp.Rational(-1, 3) == 0
     and sp.acos(sp.Abs(sp.Matrix([1, 3]).dot(sp.Matrix([3, -1]))) / (sp.sqrt(10) * sp.sqrt(10))) == sp.pi / 2,
     "numerador m₁ − m₂ = 0 si m₁ = m₂ (paralelas); denominador 1 + m₁m₂ = 0 si m₁ = 3 y m₂ = −1/3 (perpendiculares, 90°)")

# Remisiones citadas en «Cuándo sirve» y «Cuándo no sirve», contra su clave oficial (datos/problemas.csv)
# MEXT 2006 · Sección 3: tangentes a y = 2x³; l₁ en P(p, 2p³) tiene pendiente 6p²; l₂, la otra tangente por P, tiene 3p²/2
pp_ = sp.symbols("pp_", positive=True)
qr = sp.symbols("qr", real=True)
raices_q = sp.solve(sp.Eq(2 * pp_**3 - 2 * qr**3, 6 * qr**2 * (pp_ - qr)), qr)
pend2 = [sp.simplify(6 * s**2) for s in raices_q if sp.simplify(s - pp_) != 0]
tan_06 = sp.simplify((6 * pp_**2 - sp.Rational(3, 2) * pp_**2) / (1 + 6 * pp_**2 * sp.Rational(3, 2) * pp_**2))
V.ok(pend2 == [sp.Rational(3, 2) * pp_**2]
     and sp.simplify(tan_06 - 9 * pp_**2 / (2 * (9 * pp_**4 + 1))) == 0
     and r"\dfrac{3}{2}p^2" in filas["B2006-3"]["respuesta_oficial"]
     and r"\dfrac{9p^2}{2(9p^4 + 1)}" in filas["B2006-3"]["respuesta_oficial"]
     and r"\dfrac{3}{4}" in filas["B2006-3"]["respuesta_oficial"],
     "cita: MEXT 2006 · Sección 3, tangentes a y = 2x³ con pendientes 6p² y 3p²/2: tan θ = 9p²/(2(9p⁴ + 1)) (clave) en función de un parámetro")
# MEXT 2017 · Sección 2 (2): l ⟂ tangente en (b, b²) ⇒ pendiente de l = a + b = −1/(2b) ⇒ a = −b − 1/(2b)
a_, b_ = V.simbolos("a_ b_")
V.ok(sp.solve(sp.Eq((a_ + b_) * 2 * b_, -1), a_) == [-b_ - 1 / (2 * b_)]
     and r"-b - \dfrac{1}{2b}" in filas["B2017-2"]["respuesta_oficial"],
     "cita: MEXT 2017 · Sección 2 (2), l perpendicular a la tangente en (b, b²): (a + b)·2b = −1, a = −b − 1/(2b) (clave)")
# MEXT 2010 · Problema 7: ℓ: y = (2/e)x y m perpendicular a ℓ con pendiente −e/2: producto −1
V.ok(sp.simplify((2 / sp.E) * (-sp.E / 2) + 1) == 0
     and "B = 2" in filas["B2010-7"]["respuesta_oficial"] and "C = 2" in filas["B2010-7"]["respuesta_oficial"]
     and r"y = - \dfrac{e}{\boxed{\text{C}}} x" in filas["B2010-7"]["enunciado"],
     "cita: MEXT 2010 · Problema 7, ℓ: y = (2/e)x y la perpendicular m con pendiente −e/2: (2/e)(−e/2) = −1 (clave B = 2, C = 2)")
# MEXT 2010 · Problema 5: ∠APB = π − (α + β), con tan α = 2/(1 − t), tan β = 1/(1 + t); tan θ = (t + 3)/(t² + 1)
tt = sp.symbols("tt", real=True)
tan_ab = sp.simplify((2 / (1 - tt) + 1 / (1 + tt)) / (1 - 2 / ((1 - tt) * (1 + tt))))
u_, v_ = sp.Matrix([1, 2]), sp.Matrix([-1, 1])           # P(0, 0), A(1, 2), B(−1, 1)
ang = sp.acos(u_.dot(v_) / (u_.norm() * v_.norm()))
V.ok(sp.simplify(-tan_ab - (tt + 3) / (tt**2 + 1)) == 0
     and abs(float(ang - (sp.pi - (sp.atan(2) + sp.atan(1))))) < 1e-12
     and r"\dfrac{t+3}{t^2+1}" in filas["B2010-5"]["respuesta_oficial"],
     "cita: MEXT 2010 · Problema 5, ∠APB = π − (α + β) (comprobado en P(0, 0): 71.57°) y tan θ = −tan(α + β) = (t + 3)/(t² + 1) (clave)")
# Un ángulo entre semirrectas puede ser obtuso y la fórmula con valor absoluto da su suplemento.
# Contraejemplo: semirrectas de inclinación 0 y 3π/4 (direcciones (1, 0) y (−1, 1)): el ángulo entre ellas es 3π/4 (obtuso, u·v < 0);
# la fórmula con valor absoluto da π/4; tan(α − β) = +1 es la tangente del suplemento agudo y la del ángulo obtuso es tan(β − α) = −1.
# Por eso la regla se enuncia con el producto escalar sin valor absoluto, cuyo signo no depende de qué inclinación se llame α.
u0, v0 = sp.Matrix([1, 0]), sp.Matrix([-1, 1])
fi0 = sp.acos(u0.dot(v0) / (u0.norm() * v0.norm()))
th0 = sp.atan(sp.Abs(sp.Integer(0 - (-1)) / (1 + 0 * (-1))))
V.ok(fi0 == 3 * sp.pi / 4 and u0.dot(v0) < 0 and th0 == sp.pi / 4 and th0 == sp.pi - fi0
     and sp.simplify(sp.tan(0 - 3 * sp.pi / 4) - 1) == 0 and sp.simplify(sp.tan(3 * sp.pi / 4 - 0) + 1) == 0
     and sp.tan(th0) == sp.tan(0 - 3 * sp.pi / 4) and sp.tan(fi0) == sp.tan(3 * sp.pi / 4 - 0),
     "semirrectas de inclinación 0 y 3π/4: ángulo 3π/4 (u·v < 0); la fórmula con valor absoluto da π/4 (suplemento); tan(α − β) = 1 es la tangente del suplemento y la del obtuso es tan(β − α) = −1")
# Regla del producto escalar: φ = arccos(u·v/‖u‖‖v‖) ∈ [0, π] y obtuso ⇔ u·v < 0; con (1, m₁) y (1, m₂), u·v = 1 + m₁m₂.
# Entonces θ = φ si 1 + m₁m₂ ≥ 0 y θ = π − φ si 1 + m₁m₂ < 0 (θ es el ángulo entre rectas de la fórmula).
_pend = [sp.Rational(k, 2) for k in range(-6, 7)]
_ok_esc = True
_hay_obt = _hay_ag = False
for ma in _pend:
    for mb in _pend:
        uu, vv = sp.Matrix([1, ma]), sp.Matrix([1, mb])
        fi = sp.acos(uu.dot(vv) / (uu.norm() * vv.norm()))
        obtuso = fi > sp.pi / 2
        _hay_obt = _hay_obt or obtuso
        _hay_ag = _hay_ag or (not obtuso)
        if ma * mb == -1:
            continue
        th = sp.atan(sp.Abs((ma - mb) / (1 + ma * mb)))
        _ok_esc = (_ok_esc and uu.dot(vv) == 1 + ma * mb and obtuso == (1 + ma * mb < 0)
                   and abs(float((th if not obtuso else sp.pi - th) - fi)) < 1e-12)
V.ok(_ok_esc and _hay_obt and _hay_ag,
     "semirrectas con direcciones (1, m₁) y (1, m₂): el ángulo φ = arccos(u·v/‖u‖‖v‖) es obtuso ⇔ u·v = 1 + m₁m₂ < 0, y entonces la fórmula con valor absoluto da π − φ (m₁, m₂ múltiplos de 1/2 en [−3, 3])")

for frag in ("B2006-3", "B2017-2", "B2010-7", "B2010-5"):
    V.ok(frag in texto, f"el texto remite a {frag}")


V.fin()
