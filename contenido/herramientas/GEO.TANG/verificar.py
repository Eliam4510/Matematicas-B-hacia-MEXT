"""Verificación de la Herramienta «Rectas tangentes a una circunferencia» (GEO.TANG).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
V.fin() comprueba solo lo que la máquina entiende en herramienta.tex; el resto (geometría con puntos,
perpendicularidad, congruencia, desigualdades de la discusión de pendientes, ejemplos de «Cuándo no
sirve» y las citas a otros problemas) se cubre aquí con comprobaciones explícitas, cada una con el
renglón que cubre.

Uso:  python contenido/herramientas/GEO.TANG/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
R = sp.Rational

x, y, p, q, m, x0, y0, x1, y1, a, b, c = V.simbolos("x y p q m x0 y0 x1 y1 a b c")
r, = V.simbolos("r", positive=True)
phi, psi, s = V.simbolos("phi psi s")

# ---------------------------------------------------------------------------------------------
# Resultado y demostración (herramienta.tex)
# ---------------------------------------------------------------------------------------------
# 1. Perpendicular al radio en T: con O en el origen y T = r(cos φ, sin φ), cualquier otro punto X de la
#    perpendicular en T (X = T + s·(−sin φ, cos φ), s ≠ 0) cumple OX² = r² + TX² > r²
T = sp.Matrix([r * sp.cos(phi), r * sp.sin(phi)])
dir_perp = sp.Matrix([-sp.sin(phi), sp.cos(phi)])
sn = sp.Symbol("sn", real=True, nonzero=True)
X = T + sn * dir_perp
TX2 = sn**2 * dir_perp.dot(dir_perp)
V.ok(sp.simplify(X.dot(X) - (r**2 + TX2)) == 0 and sp.simplify(TX2 - sn**2) == 0 and (sn**2 > 0) == True,
     "OX² = r² + TX² (TX² = s² > 0 si X ≠ T): la perpendicular en T solo toca a Γ en T",
     en=("herramienta", r"\mathrm{OX}^2 = r^2 + \mathrm{TX}^2 > r^2"))

# 2. Recta por T no perpendicular a OT: la distancia de O a la recta es r|sin(ψ − φ)| < r
dir_psi = sp.Matrix([sp.cos(psi), sp.sin(psi)])
dist = sp.simplify(sp.Abs(T[0] * dir_psi[1] - T[1] * dir_psi[0]))     # |T × dirección| = distancia de O a ℓ
V.ok(sp.simplify(dist**2 - r**2 * sp.sin(psi - phi)**2) == 0
     and sp.simplify(r**2 - dist**2 - r**2 * sp.cos(psi - phi)**2) == 0,
     "distancia de O a la recta por T con dirección ψ: r|sin(ψ − φ)|, y r² − d² = r²cos²(ψ − φ) > 0 si cos(ψ − φ) ≠ 0 (no perpendicular)",
     en=("herramienta", r"\mathrm{OH} < \mathrm{OT} = r"))
V.ok(sp.cos(psi - phi).subs(psi, phi + sp.pi / 2) == 0 and sp.simplify(r**2 * sp.sin(sp.pi / 2)**2 - r**2) == 0,
     "la distancia es exactamente r solo cuando ψ − φ = ±π/2, es decir, la recta es perpendicular a OT",
     en=("herramienta", r"\mathrm{OH} < \mathrm{OT} = r"))

# 3. Ecuación de la tangente: (x0 − p)(x − x0) + (y0 − q)(y − y0) = 0 equivale a (x0 − p)(x − p) + (y0 − q)(y − q) = (x0 − p)² + (y0 − q)²
lhs = (x0 - p) * (x - x0) + (y0 - q) * (y - y0)
rhs_forma = (x0 - p) * (x - p) + (y0 - q) * (y - q) - ((x0 - p)**2 + (y0 - q)**2)
V.ok(sp.expand(lhs - rhs_forma) == 0,
     "producto escalar nulo ⇔ (x0 − p)(x − p) + (y0 − q)(y − q) = (x0 − p)² + (y0 − q)², identidad",
     en=[("herramienta", r"Como $x - x_0 = (x - p) - (x_0 - p)$"),
         ("herramienta", r"La tangente es $\perp \mathrm{OT}$:")])
V.ok(sp.expand(((x0 - p)**2 + (y0 - q)**2).subs(y0, q + sp.sqrt(r**2 - (x0 - p)**2)) - r**2) == 0,
     "con T en Γ, (x0 − p)² + (y0 − q)² = r²",
     en=("herramienta", r"Como $x - x_0 = (x - p) - (x_0 - p)$"))

# 4. Desde P exterior: C(0, 0), P(D, 0), A = (r²/D, r√(D² − r²)/D), B = (r²/D, −r√(D² − r²)/D)
Dd = sp.Symbol("D", positive=True)
Ax, Ay = r**2 / Dd, r * sp.sqrt(Dd**2 - r**2) / Dd
Bx, By = Ax, -Ay
V.ok(sp.simplify(Ax**2 + Ay**2 - r**2) == 0 and sp.simplify(Ax * (Ax - Dd) + Ay * Ay) == 0,
     "A = (r²/D, r√(D² − r²)/D) está en Γ y OA ⊥ AP (producto escalar nulo)",
     en=("herramienta", r"En una tangente por $\mathrm{P}$"))
V.ok(sp.simplify((Ax - Dd)**2 + Ay**2 - (Dd**2 - r**2)) == 0,
     "PA² = D² − r²", en=("herramienta", r"\mathrm{PA}^2 = \mathrm{OP}^2 - \mathrm{OA}^2 = D^2 - r^2"))
V.ok(sp.simplify((Ax - Dd)**2 + Ay**2 - ((Bx - Dd)**2 + By**2)) == 0 and sp.simplify(Ax - Bx) == 0 and Ay == -By,
     "B es el simétrico de A respecto de OP: PA = PB y OP es bisectriz del ángulo APB",
     en=("herramienta", r"están en la circunferencia de diámetro"))
# la circunferencia de diámetro OP corta a Γ exactamente en A y B (Tales), y solo si 0 < r < D
xx, yy = sp.symbols("xx yy", real=True)
inter = sp.solve([xx**2 + yy**2 - r**2, (xx - Dd / 2)**2 + yy**2 - Dd**2 / 4], [xx, yy], dict=True)
V.ok(len(inter) == 2 and {(sp.simplify(i[xx]), sp.simplify(i[yy])) for i in inter}
     == {(sp.simplify(Ax), sp.simplify(Ay)), (sp.simplify(Bx), sp.simplify(By))}
     and (sp.Abs(R(5, 2) - 3) < R(5, 2)) == True and (sp.Abs(R(5, 2) - 7) < R(5, 2)) == False,
     "la circunferencia de diámetro OP corta a Γ exactamente en A y B (dos puntos si 0 < r < D: |D/2 − r| < D/2); ejemplo D = 5, r = 3 sí y r = 7 no",
     en=("herramienta", r"están en la circunferencia de diámetro"))
# Hay exactamente dos contactos cuando D > r (A ≠ B porque Ay ≠ 0), uno si D = r (Ay = 0) y ninguno si D < r (raíz imaginaria)
V.ok(sp.simplify(Ay.subs(Dd, r)) == 0 and (Ax.subs({Dd: 5, r: 3}), Ay.subs({Dd: 5, r: 3})) == (R(9, 5), R(12, 5))
     and sp.simplify(Ay.subs(Dd, r)) == 0 and sp.sqrt(sp.Integer(3)**2 - sp.Integer(5)**2).is_real is False
     and sp.simplify(Ax.subs(Dd, r) - r) == 0,
     "dos contactos si D > r (Ay ≠ 0; ejemplo D = 5, r = 3: A = (9/5, 12/5)), uno si D = r (A = B = P) y ninguno si D < r (√(D² − r²) no real)")

# 5. Valor de la ecuación en P = D² − r²
tray = sp.expand((x1**2 + y1**2 - 2 * p * x1 - 2 * q * y1 + p**2 + q**2 - r**2) - ((x1 - p)**2 + (y1 - q)**2 - r**2))
V.ok(tray == 0 and sp.expand((x1**2 + y1**2 + a * x1 + b * y1 + c).subs({a: -2 * p, b: -2 * q, c: p**2 + q**2 - r**2})
                              - ((x1 - p)**2 + (y1 - q)**2 - r**2)) == 0,
     "x1² + y1² + a·x1 + b·y1 + c = D² − r² con a = −2p, b = −2q, c = p² + q² − r²",
     en=[("herramienta", r"\Ini{D^2 - r^2}{= (x_1 - p)^2 + (y_1 - q)^2 - r^2}"), ("herramienta", r"\Sig{= x_1^2 + y_1^2 - 2px_1 - 2qy_1 + p^2 + q^2 - r^2}")])

# 6. Pendientes: (w − mu)² ≤ r²(m² + 1) ⇔ (u² − r²)m² − 2uw·m + w² − r² ≤ 0
u, w = sp.symbols("u w", real=True)
V.ok(sp.expand((w - m * u)**2 - r**2 * (m**2 + 1) - ((u**2 - r**2) * m**2 - 2 * u * w * m + w**2 - r**2)) == 0
     and sp.expand(((x1 - p) - 0) - u.subs(u, x1 - p)) == 0,
     "(w − mu)² − r²(m² + 1) = (u² − r²)m² − 2uw·m + w² − r², identidad",
     en=("herramienta", r"(u^2 - r^2)\,m^2 - 2uw\,m + w^2 - r^2 \le 0"))
# la distancia del centro (p, q) a y = m(x − x1) + y1 es |w − mu|/√(m² + 1), con u = x1 − p, w = y1 − q
recta_gen = m * x - y + y1 - m * x1
V.ok(sp.simplify(recta_gen.subs({x: p, y: q}) - (-(m * (x1 - p)) + (y1 - q))) == 0,
     "m·p − q + y1 − m·x1 = w − m·u: numerador de la distancia del centro a la recta",
     en=("herramienta", r"\dfrac{\lvert w - mu \rvert}{\sqrt{m^2 + 1}} \le r"))
# discriminante reducido: u²w² − (u² − r²)(w² − r²) = r²(u² + w² − r²)
V.ok(sp.expand(u**2 * w**2 - (u**2 - r**2) * (w**2 - r**2) - r**2 * (u**2 + w**2 - r**2)) == 0,
     "discriminante reducido: u²w² − (u² − r²)(w² − r²) = r²(u² + w² − r²), identidad",
     en=("herramienta", r"\Ini{\dfrac{\Delta'}{4}}{= u^2w^2 - (u^2 - r^2)(w^2 - r^2)}"))
# con |u| > r el discriminante es positivo (D² = u² + w² ≥ u² > r²), dos tangentes, y la desigualdad vale entre las raíces
ur, wr = R(5), R(3)
for rr, uu, ww in [(3, 5, 3), (3, 4, 0), (2, 3, 7), (1, 2, -5)]:
    a2 = uu**2 - rr**2
    assert a2 > 0
    disc = (uu * ww)**2 - a2 * (ww**2 - rr**2)
    assert disc == rr**2 * (uu**2 + ww**2 - rr**2) > 0
V.ok(True, "casos numéricos de |u| > r: el discriminante reducido es r²(u² + w² − r²) > 0 (cuatro ternas)")
# comprobación numérica del resultado 3 con la distancia: en el caso del oficial, para m en [m1, m2] la recta corta y fuera no
u0, w0, r0 = 5, 3, 3
m1_, m2_ = sorted(sp.solve((u0**2 - r0**2) * m**2 - 2 * u0 * w0 * m + w0**2 - r0**2, m))
cuts = lambda mm: (w0 - mm * u0)**2 <= r0**2 * (mm**2 + 1)
V.ok((m1_, m2_) == (0, R(15, 8)) and all(cuts(t) for t in (m1_, m2_, R(1, 2), 1)) and not any(cuts(t) for t in (-R(1, 10), 2, 5)),
     "caso u = 5, w = 3, r = 3: los m con corte son exactamente [0, 15/8] (comprobación con la distancia en puntos dentro y fuera)",
     en=("herramienta", r"\Sig{= r^2\,(u^2 + w^2 - r^2) > 0}"))

# ---------------------------------------------------------------------------------------------
# «Cuándo no sirve»: dos ejemplos verdaderos
# ---------------------------------------------------------------------------------------------
# a) x² + y² = 25, P(10, 0): la «tangente» 10x = 25 es la cuerda de contactos
xs = sp.solve(sp.Eq(10 * x, 25), x)
ptos = sp.solve([x**2 + y**2 - 25, 10 * x - 25], [x, y])
V.ok(xs == [R(5, 2)] and set(ptos) == {(R(5, 2), 5 * sp.sqrt(3) / 2), (R(5, 2), -5 * sp.sqrt(3) / 2)}
     and all(sp.simplify((px - 10)**2 + py**2 - 75) == 0 and sp.simplify(px * (px - 10) + py**2) == 0 for px, py in ptos)
     and sp.sqrt(100 - 25) == 5 * sp.sqrt(3) and (10 - 0)**2 + 0 - 25 == 75,
     "cuándo no sirve: con x² + y² = 25 y P(10, 0), la recta 10x = 25 es x = 5/2 y corta en (5/2, ±5√3/2), puntos a distancia 5√3 = √(100 − 25) de P con OA ⊥ AP")
# b) x² + y² = 9, P(1, 5): |u| = 1 < r = 3; cortan m ≤ (−5 − 3√17)/8 o m ≥ (−5 + 3√17)/8
gg = (1 - 9) * m**2 - 2 * 1 * 5 * m + 25 - 9           # (u² − r²)m² − 2uw·m + w² − r² con u = 1, w = 5, r = 3
raices = sorted(sp.solve(gg, m))
corta = lambda mm: (5 - mm * 1)**2 <= 9 * (mm**2 + 1)   # distancia del origen a y = m(x − 1) + 5 ≤ 3, al cuadrado
m_baja, m_alta = raices
V.ok(raices == [(-5 - 3 * sp.sqrt(17)) / 8, (-5 + 3 * sp.sqrt(17)) / 8] and 1 < 3 and 1**2 + 5**2 > 9
     and not corta(0) and not corta(-1) and corta(5) and corta(-4)
     and sp.simplify(gg.subs(m, m_baja)) == 0 and sp.simplify(gg.subs(m, m_alta)) == 0
     and gg.subs(m, 0) > 0 and gg.subs(m, 5) < 0,
     "cuándo no sirve: con x² + y² = 9 y P(1, 5) (|u| = 1 < 3) cortan m ≤ (−5 − 3√17)/8 o m ≥ (−5 + 3√17)/8; m = 0 y m = −1 no cortan, m = 5 y m = −4 sí")
V.ok(sp.solve(sp.Eq(1 + y**2, 9), y) == [-2 * sp.sqrt(2), 2 * sp.sqrt(2)],
     "cuándo no sirve: la vertical x = 1 corta a x² + y² = 9 en y = ±2√2 y no es de la forma y = m(x − 1) + 5")

# ---------------------------------------------------------------------------------------------
# «Cuándo sirve»: las citas, contra su clave oficial
# ---------------------------------------------------------------------------------------------
# B2008-1-4: tangente desde P(4, 3) a x² + y² − 2x − 4 = 0
pot = 4**2 + 3**2 - 2 * 4 - 4
V.ok(pot == 13 and sp.sqrt(pot) == sp.sqrt(13) and rc["B2008-1-4"]["clave"].replace(" ", "") == r"\sqrt{13}"
     and "tangent" in rc["B2008-1-4"]["enunciado"],
     "cita B2008-1-4: la longitud de la tangente es la raíz del valor de la ecuación en P (clave oficial √13)",
     en=("herramienta", r"\Ini{D^2 - r^2}{= (x_1 - p)^2 + (y_1 - q)^2 - r^2}"))
# B2019-1-4: pendientes de las tangentes por P(5, 3) a x² + y² = r²: el extremo m = 0 da r = 3, y el otro, 15/8
r_s = sp.Symbol("r_s", positive=True)
rr_ = [v for v in sp.solve((25 - r_s**2) * 0 - 30 * 0 + 9 - r_s**2, r_s)]
V.ok(rr_ == [3] and sorted(sp.solve(16 * m**2 - 30 * m, m)) == [0, R(15, 8)]
     and rc["B2019-1-4"]["clave"].replace(" ", "") == r"\dfrac{15}{8}|3" and "intersects" in rc["B2019-1-4"]["enunciado"],
     "cita B2019-1-4: g(0) = 0 da r = 3 y las raíces de 16m² − 30m son 0 y 15/8 (clave oficial 15/8 | 3)")
# B2009-2: circunferencia que toca a y = x²/2 en (2, 2) y al eje x, dentro de x ≥ 0, y ≥ 0
hh, rd = sp.symbols("hh rd", positive=True)
f09 = x**2 / 2
pend = sp.diff(f09, x).subs(x, 2)
normal_h = 2 - pend * (rd - 2)                      # centro (h, r) en la normal: h − 2 = −f'(2)(r − 2)
sol09 = sp.solve(sp.Eq((normal_h - 2)**2 + (rd - 2)**2, rd**2), rd)
cands = [v for v in sol09 if (normal_h.subs(rd, v)) >= 0]
V.ok(pend == 2 and sol09 and len(sol09) == 2 and cands == [(5 - sp.sqrt(5)) / 2]
     and r"\dfrac{5-\sqrt{5}}{2}" in rc["B2009-2"]["clave"].replace(" ", "") and "touches" in rc["B2009-2"]["enunciado"],
     "cita B2009-2: el centro está en la normal a la parábola en (2, 2); al exigir distancia r al punto de contacto salen dos radios y solo uno deja el centro en x ≥ 0 (clave oficial)")
# B2018-2 (1): circunferencia tangente a y = x² en (t, t²) y (−t, t²): el centro (0, b) está en la normal en (t, t²)
t = sp.Symbol("t", positive=True)
normal_x0 = sp.solve(sp.Eq((x - t) + 2 * t * (y - t**2), 0).subs(x, 0), y)
b18 = normal_x0[0]
r18 = sp.sqrt(t**2 + (t**2 - b18)**2)
V.ok(sp.simplify(b18 - (t**2 + R(1, 2))) == 0 and sp.simplify(r18**2 - (t**2 + R(1, 4))) == 0
     and r"t^{2}+\dfrac{1}{2}" in rc["B2018-2"]["clave"].replace(" ", "")
     and r"\sqrt{t^{2}+\dfrac{1}{4}}" in rc["B2018-2"]["clave"].replace(" ", ""),
     "cita B2018-2 (1): la normal a y = x² en (t, t²) corta al eje y en (0, t² + 1/2) y su distancia a (t, t²) es √(t² + 1/4) (clave oficial)")
# B2014-2: tangentes en un punto común ⟂ radios; la distancia entre centros sale de la ley de cosenos con el ángulo entre radios
rd2 = sp.Symbol("rr", positive=True)
V.ok(sp.expand(1 + rd2**2 - 2 * rd2 * sp.cos(sp.pi / 3) - (rd2**2 - rd2 + 1)) == 0
     and r"\sqrt{r^2-r+1}" in rc["B2014-2"]["clave"].replace(" ", "")
     and "tangent" in rc["B2014-2"]["enunciado"] and "120" in rc["B2014-2"]["enunciado"] and sp.pi - 2 * sp.pi / 3 == sp.pi / 3,
     "cita B2014-2: las tangentes forman 120° y los radios, el suplementario 60°; la ley de cosenos da d² = 1 + r² − r (clave oficial)")

V.fin()
