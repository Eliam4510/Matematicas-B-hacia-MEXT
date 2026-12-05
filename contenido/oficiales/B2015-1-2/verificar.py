"""Verificación de MEXT 2015 · Sección 1 · Pregunta 2 (B2015-1-2).

Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
alpha, r, theta = V.simbolos("alpha r theta")

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
cost = sp.sqrt(sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)))
sint = -sp.sqrt(sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2)))
V.ok(sp.simplify(cost**2 + sint**2 - 1) == 0, "datos: cos²θ + sin²θ = 1")

theta_val = sp.Rational(15, 8) * sp.pi
V.ok(sp.simplify(sp.cos(theta_val) - cost) == 0 and sp.simplify(sp.sin(theta_val) - sint) == 0,
     "θ = 15π/8 satisface los valores exactos de cos θ y sin θ")
V.ok(3 * sp.pi / 2 < theta_val < 2 * sp.pi, "θ está en el IV cuadrante: 3π/2 < θ < 2π",
     en=("solucion", "Como $\\cos\\theta > 0$ y $\\sin\\theta < 0$ en $0 \\le \\theta < 2\\pi$"))
V.ok(3 * sp.pi < 2 * theta_val < 4 * sp.pi, "3π < 2θ < 4π",
     en=("solucion", "Multiplicando por $2$: \\M{3\\pi < 2\\theta < 4\\pi}"))

cos2t = sp.simplify(2 * cost**2 - 1)
sin2t = sp.simplify(2 * sint * cost)
V.igual(cos2t, 1 / sp.sqrt(2), "cos 2θ = 2cos²θ − 1 = 1/√2")
V.igual(sin2t, -1 / sp.sqrt(2), "sin 2θ = 2sin θ cos θ = −1/√2")
V.confirmar("solucion", "cos2t", cos2t)
V.confirmar("solucion", "sin2t", sin2t)
V.confirmar("solucion", "theta", theta_val)
V.ok(sp.simplify(sp.cos(2 * theta_val) - cos2t) == 0 and sp.simplify(sp.sin(2 * theta_val) - sin2t) == 0,
     "2θ = 15π/4 es el único ángulo en (3π, 4π) con cos 2θ = 1/√2 y sin 2θ = −1/√2",
     en=("solucion", "En $(3\\pi, 4\\pi)$"))

V.clave([sp.Rational(15, 4)])
V.ok(float(V.fila["puntos"]) == 10, "la única casilla vale los 10 puntos")

# Figura (figuras/solucion.tex)
V.ok(abs(float(sp.cos(theta_val)) - 0.92388) < 1e-4 and abs(float(sp.sin(theta_val)) - (-0.38268)) < 1e-4,
     "figura: coordenadas (cos(15π/8), sin(15π/8)) ≈ (0.92388, −0.38268)")

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
V.ok(sp.simplify(2 * ((1 + sp.cos(alpha)) / 2) - 1 - sp.cos(alpha)) == 0,
     "generalización: 2·(1 + cos α)/2 − 1 = cos α")
V.ok(sp.simplify(sp.cos(sp.pi / 8) - cost) == 0 and sp.simplify(sp.sin(sp.pi / 8) + sint) == 0,
     "método directo: cos(π/8) y sin(π/8)", en=("solucion", "ángulo mitad de"))
V.ok(sp.cos(sp.Rational(7, 8) * sp.pi) < 0 and sp.sin(sp.Rational(7, 8) * sp.pi) > 0,
     "trampa: si 2θ = 7π/4 entonces θ = 7π/8 está en el II cuadrante (cos θ < 0, sin θ > 0)")

# =============================================================================================
# 3. Prácticas (practica.tex) y respuestas (respuestas.tex)
# =============================================================================================
# Gemela: III cuadrante, θ = 11π/8, 2θ = 11π/4
cg = -sp.sqrt(sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2)))
sg = -sp.sqrt(sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)))
tg_val = sp.Rational(11, 4) * sp.pi
V.ok(sp.simplify(sp.cos(tg_val / 2) - cg) == 0 and sp.simplify(sp.sin(tg_val / 2) - sg) == 0,
     "gemela: θ = 11π/8 cumple los valores de cos θ y sin θ")
V.ok(sp.pi < tg_val / 2 < 3 * sp.pi / 2 and 2 * sp.pi < tg_val < 3 * sp.pi,
     "gemela: π < θ < 3π/2 y 2π < 2θ < 3π",
     en=[("respuestas", "Como $\\cos\\theta < 0$"), ("respuestas", "Multiplicando por $2$: \\M{2\\pi < 2\\theta < 3\\pi}")])
V.confirmar("respuestas", "cos2t", sp.simplify(2 * cg**2 - 1))
V.confirmar("respuestas", "sin2t", sp.simplify(2 * sg * cg))
V.confirmar("respuestas", "theta", tg_val / 2)
V.ok(sp.Rational(11, 4) != sp.Rational(15, 4), "gemela: respuesta 11/4 distinta del oficial 15/4",
     en=("respuestas", "En $(2\\pi, 3\\pi)$"))
V.ok(sp.cos(sp.Rational(3, 8) * sp.pi) > 0 and sp.sin(sp.Rational(3, 8) * sp.pi) > 0,
     "gemela, «Si se obtuvo 3/4»: θ = 3π/8 cae en el I cuadrante")

# Variación: sin 2θ = -4/5, 3π/2 < 2θ < 2π, π/2 < θ < π
tv_var = sp.pi - sp.atan(sp.Rational(1, 2))
V.ok(sp.simplify(sp.sin(2 * tv_var) + sp.Rational(4, 5)) == 0
     and sp.simplify(sp.cos(2 * tv_var) - sp.Rational(3, 5)) == 0
     and sp.simplify(sp.cos(tv_var) + 2 / sp.sqrt(5)) == 0
     and sp.simplify(sp.sin(tv_var) - 1 / sp.sqrt(5)) == 0,
     "variación: θ = π − atan(1/2) cumple sin 2θ = −4/5, cos 2θ = 3/5, cos θ = −2/√5, sin θ = 1/√5")
V.ok(sp.simplify((1 + sp.Rational(3, 5)) / 2 - sp.Rational(4, 5)) == 0
     and sp.simplify((1 - sp.Rational(3, 5)) / 2 - sp.Rational(1, 5)) == 0,
     "variación: cos²θ = 4/5 y sin²θ = 1/5")
# La cota de θ es esencial: los dos θ de [0, 2π) con sin 2θ = −4/5 y cos 2θ > 0 que cumplen
# los datos son θ0 (II cuadrante) y θ0 + π (IV); solo θ0 cumple π/2 < θ < π.
cand = [tv_var, tv_var + sp.pi]
V.ok(all(sp.simplify(sp.sin(2 * t) + sp.Rational(4, 5)) == 0 and sp.cos(2 * t) > 0 for t in cand)
     and [t for t in cand if sp.pi / 2 < t < sp.pi] == [tv_var]
     and sp.pi < 2 * tv_var < 2 * sp.pi,
     "variación: sin 2θ = −4/5 y cos 2θ > 0 admiten θ0 y θ0 + π; la cota π/2 < θ < π deja solo θ0 (2θ0 en el IV cuadrante)")
# «Si se obtuvo»: el θ del IV cuadrante (hereda el cuadrante de 2θ) cumple los datos de 2θ pero no la cota
tw = sp.pi + tv_var
V.ok(sp.simplify(sp.cos(tw) - 2 / sp.sqrt(5)) == 0 and sp.simplify(sp.sin(tw) + 1 / sp.sqrt(5)) == 0
     and 3 * sp.pi / 2 < tw < 2 * sp.pi
     and sp.simplify(sp.sin(2 * tw) + sp.Rational(4, 5)) == 0 and sp.cos(2 * tw) > 0
     and not (sp.pi / 2 < tw < sp.pi),
     "variación, «Si se obtuvo»: cos θ = 2/√5, sin θ = −1/√5 (IV cuadrante) cumplen sin 2θ = −4/5 y cos 2θ > 0 pero no π/2 < θ < π",
     )
V.ok(sp.simplify(2 * (1 / sp.sqrt(5)) * (-2 / sp.sqrt(5)) - (-sp.Rational(4, 5))) == 0,
     "variación: comprobación 2 sin θ cos θ = −4/5",
     en=("respuestas", "Como $\\dfrac{\\pi}{2} < \\theta < \\pi$"))

# Transferencia: cos θ = -3/5 en II cuadrante, Q(cos 2θ, sin 2θ)
tv_tr = sp.acos(-sp.Rational(3, 5))
V.ok(sp.simplify(sp.sin(tv_tr) - sp.Rational(4, 5)) == 0
     and sp.simplify(sp.cos(2 * tv_tr) + sp.Rational(7, 25)) == 0
     and sp.simplify(sp.sin(2 * tv_tr) + sp.Rational(24, 25)) == 0,
     "transferencia: sin θ = 4/5, cos 2θ = −7/25, sin 2θ = −24/25")
V.ok((-sp.Rational(7, 25))**2 + (-sp.Rational(24, 25))**2 == 1,
     "transferencia: Q(−7/25, −24/25) está en la circunferencia unitaria y en el III cuadrante",
     en=("respuestas", "Como $\\cos 2\\theta < 0$ y $\\sin 2\\theta < 0$"))
# «Si se obtuvo» (7/25, −24/25): fórmula invertida 1 − 2cos²θ = sin²θ − cos²θ = +7/25
ct, st = -sp.Rational(3, 5), sp.Rational(4, 5)
V.ok(1 - 2 * ct**2 == sp.Rational(7, 25) and st**2 - ct**2 == sp.Rational(7, 25)
     and 2 * ct**2 - 1 == -sp.Rational(7, 25)
     and -sp.Rational(3, 5) > -sp.sqrt(2) / 2
     and sp.pi / 2 < tv_tr < 3 * sp.pi / 4 and sp.pi < 2 * tv_tr < 3 * sp.pi / 2,
     "transferencia, «Si se obtuvo»: 1 − 2cos²θ = 7/25 (fórmula invertida), con −3/5 > cos(3π/4), π/2 < θ < 3π/4, π < 2θ < 3π/2")

# ---------------------------------------------------------------------------------------------
# Vía corta (monotonía del coseno), generalización, método general y citas
# ---------------------------------------------------------------------------------------------
uu = V.simbolos("uu")[0]
dom_3_4 = sp.Interval.open(3 * sp.pi, 4 * sp.pi)
# En (3π, 4π) el coseno es estrictamente creciente de −1 a 1: su derivada −sin u es positiva y
# cos 3π = −1, cos 4π = 1; por tanto cos 2θ = 1/√2 tiene una única solución, 4π − π/4 = 15π/4
V.ok(sp.solveset(sp.sin(uu), uu, dom_3_4) == sp.EmptySet
     and sp.sin(sp.Rational(7, 2) * sp.pi) == -1            # sin < 0 en (3π, 4π): −sin > 0
     and sp.cos(3 * sp.pi) == -1 and sp.cos(4 * sp.pi) == 1
     and sp.solveset(sp.cos(uu) - 1 / sp.sqrt(2), uu, dom_3_4) == sp.FiniteSet(sp.Rational(15, 4) * sp.pi)
     and 4 * sp.pi - sp.pi / 4 == sp.Rational(15, 4) * sp.pi
     and sp.cos(sp.pi / 4) == 1 / sp.sqrt(2),
     "vía corta: en (3π, 4π) el coseno es estrictamente creciente de −1 a 1; cos 2θ = 1/√2 ⇒ 2θ = 4π − π/4 = 15π/4",
     en=("solucion", "el coseno es estrictamente creciente"))
V.ok(sp.sin(sp.Rational(15, 4) * sp.pi) == -1 / sp.sqrt(2) and sp.simplify(2 * sint * cost) < 0 and sint < 0 < cost,
     "comprobación del signo: sin 2θ = 2 sin θ cos θ < 0 y sin(15π/4) = −1/√2",
     en=("solucion", r"Comprobación: $\sin 2\theta = 2\sin\theta\cos\theta < 0$"))
# Estrategia: ½ ± c/2 = (1 ± c)/2 con c = 1/√2 = cos(π/4)
c_ = V.simbolos("c_")[0]
V.ok(sp.simplify(sp.Rational(1, 2) + c_ / 2 - (1 + c_) / 2) == 0 and sp.simplify(sp.Rational(1, 2) - c_ / 2 - (1 - c_) / 2) == 0
     and sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)) == (1 + 1 / sp.sqrt(2)) / 2 and sp.cos(sp.pi / 4) == 1 / sp.sqrt(2),
     "Estrategia: ½ ± 1/(2√2) = (1 ± c)/2 con c = 1/√2 = cos(π/4)")
# Generalización: cada cuadrante de θ lleva 2θ a (kπ, (k+1)π), donde el coseno es estrictamente monótono
V.ok(all(sp.solveset(sp.sin(uu), uu, sp.Interval.open(k_ * sp.pi, (k_ + 1) * sp.pi)) == sp.EmptySet for k_ in range(4))
     and all(sp.Interval.open(j_ * sp.pi / 2, (j_ + 1) * sp.pi / 2).start * 2 == j_ * sp.pi
             and sp.Interval.open(j_ * sp.pi / 2, (j_ + 1) * sp.pi / 2).end * 2 == (j_ + 1) * sp.pi for j_ in range(4)),
     "generalización: el cuadrante j de θ (jπ/2, (j+1)π/2) lleva 2θ a (jπ, (j+1)π), donde sin u ≠ 0 y el coseno es estrictamente monótono")
# Método directo: reducción de grado de π/8 y ángulo de referencia
V.ok(sp.simplify(sp.cos(sp.pi / 8)**2 - (1 + sp.cos(sp.pi / 4)) / 2) == 0
     and sp.simplify(sp.cos(sp.pi / 8)**2 - cost**2) == 0 and sp.simplify(sp.sin(sp.pi / 8)**2 - sint**2) == 0
     and sp.cos(sp.pi / 8) > 0 and sp.sin(sp.pi / 8) > 0 and 0 < sp.pi / 8 < sp.pi / 2,
     "método directo: cos²(π/8) = (1 + cos π/4)/2 = ½ + 1/(2√2), sin²(π/8) = ½ − 1/(2√2); |cos θ| = cos π/8, |sin θ| = sin π/8",
     en=[("solucion", r"\cos^2\dfrac{\pi}{8} = \dfrac{1 + \cos\frac{\pi}{4}}{2}"),
         ("solucion", r"\lvert\cos\theta\rvert = \cos\dfrac{\pi}{8}")])
# Método general: radicando ½ ± r ⇒ cos 2θ = ±2r, sin 2θ = ±2√(¼ − r²)
r_ = V.simbolos("r_")[0]
V.ok(sp.simplify(2 * (sp.Rational(1, 2) + r_) - 1 - 2 * r_) == 0
     and sp.simplify(2 * (sp.Rational(1, 2) - r_) - 1 + 2 * r_) == 0
     and sp.simplify((sp.Rational(1, 2) + r_) * (sp.Rational(1, 2) - r_) - (sp.Rational(1, 4) - r_**2)) == 0
     and sp.simplify(2 * sp.sqrt(sp.Rational(1, 4) - (1 / (2 * sp.sqrt(2)))**2) - 1 / sp.sqrt(2)) == 0,
     "método general: radicando ½ ± r da cos 2θ = ±2r y sin 2θ = ±2√(¼ − r²); con r = 1/(2√2), 2√(1/4 − 1/8) = 1/√2")
V.ok(sp.simplify(2 * sint * cost - sin2t) == 0 and sp.simplify(2 * cost**2 - 1 - cos2t) == 0
     and sp.sin(sp.Rational(7, 4) * sp.pi) == -1 / sp.sqrt(2) and sp.cos(sp.Rational(7, 4) * sp.pi) == 1 / sp.sqrt(2)
     and 2 * sp.pi + sp.Rational(7, 4) * sp.pi == sp.Rational(15, 4) * sp.pi
     and sp.pi < theta_val < 2 * sp.pi and sint < 0
     and 2 * sp.pi < sp.Rational(15, 4) * sp.pi < 4 * sp.pi
     and sp.solveset(sp.cos(uu) - 1 / sp.sqrt(2), uu, sp.Interval.open(2 * sp.pi, 4 * sp.pi))
         == sp.FiniteSet(sp.Rational(9, 4) * sp.pi, sp.Rational(15, 4) * sp.pi)
     and sp.sin(sp.Rational(9, 4) * sp.pi) > 0,
     "método general: el par (1/√2, −1/√2) da 7π/4; sin θ < 0 ⇒ π < θ < 2π ⇒ 2θ ∈ (2π, 4π), una vuelta, y 2π + 7π/4 = 15π/4 (cos 2θ solo dejaría también 9π/4)",
     en=("solucion", r"(IV cuadrante, $\dfrac{7\pi}{4}$)"))

# Citas de «La matemática detrás» contra datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2024-1-3: de x a 2x
V.ok(r"-\dfrac{\pi}{2} \le x \le \dfrac{\pi}{2}" in r_csv["B2024-1-3"]["enunciado"].replace("\\leq", "\\le")
     and r"-\dfrac{\pi}{12}" in r_csv["B2024-1-3"]["clave"],
     "cita B2024-1-3: el intervalo de x pasa al de 2x (clave −π/12, −5π/12)")
# B2018-1-4: u = 3x en [5π/6, 2π]; máx 1/2, mín −1
V.ok(r"\sin 3x" in r_csv["B2018-1-4"]["enunciado"]
     and sp.Rational(5, 18) * sp.pi * 3 == 5 * sp.pi / 6 and sp.Rational(2, 3) * sp.pi * 3 == 2 * sp.pi
     and sp.sin(5 * sp.pi / 6) == sp.Rational(1, 2) and sp.sin(3 * sp.pi / 2) == -1
     and r"\dfrac{1}{2}" in r_csv["B2018-1-4"]["clave"],
     "cita B2018-1-4: u = 3x recorre [5π/6, 2π]; máximo 1/2, mínimo −1")
# B2020-1-5: tan(π/12) = 2 − √3
V.ok(r"(2 - \sqrt{3})x" in r_csv["B2020-1-5"]["enunciado"] and r"\dfrac{\pi}{6}" in r_csv["B2020-1-5"]["clave"]
     and sp.simplify(sp.tan(sp.pi / 12) - (2 - sp.sqrt(3))) == 0,
     "cita B2020-1-5: tan(π/12) = 2 − √3 (el ángulo entre las rectas es π/6)")
# B2019-1-2: la bisectriz de AOB (cos φ = 3/5, sin φ = 4/5, no notable) tiene pendiente tan(φ/2) = sin φ/(1 + cos φ)
V.ok("angle bisector" in r_csv["B2019-1-2"]["enunciado"] and r"\dfrac{1}{2}" in r_csv["B2019-1-2"]["clave"]
     and sp.simplify((sp.Rational(4, 5)) / (1 + sp.Rational(3, 5)) - sp.Rational(1, 2)) == 0
     and abs(sp.N(sp.tan(sp.atan(sp.Rational(4, 3)) / 2) - sp.Rational(1, 2), 30)) < 1e-25,
     "cita B2019-1-2: la bisectriz tiene pendiente tan(φ/2) = sin φ/(1 + cos φ) = 1/2, con tan φ = 4/3 (ángulo no notable)")
phi_ = V.simbolos("phi_")[0]
V.ok(sp.simplify(sp.expand_trig(sp.tan(phi_) - sp.sin(2 * phi_) / (1 + sp.cos(2 * phi_)))) == 0
     and sp.Rational(1, 2) * sp.pi / 6 == sp.pi / 12,
     "fórmula del ángulo mitad tan(φ/2) = sin φ/(1 + cos φ); π/12 es la mitad del ángulo notable π/6 (B2020-1-5)")

# Transferencia, inciso (2): R(cos θ/2, sin θ/2) con cos θ = −3/5, θ en el II cuadrante
th_r = sp.acos(-sp.Rational(3, 5))
V.ok(sp.pi / 4 < th_r / 2 < sp.pi / 2
     and abs(sp.N(sp.cos(th_r / 2)**2 - sp.Rational(1, 5), 30)) < 1e-25 and abs(sp.N(sp.sin(th_r / 2)**2 - sp.Rational(4, 5), 30)) < 1e-25
     and abs(sp.N(sp.cos(th_r / 2) - 1 / sp.sqrt(5), 30)) < 1e-25 and abs(sp.N(sp.sin(th_r / 2) - 2 / sp.sqrt(5), 30)) < 1e-25
     and (1 + (-sp.Rational(3, 5))) / 2 == sp.Rational(1, 5) and (1 - (-sp.Rational(3, 5))) / 2 == sp.Rational(4, 5)
     and 2 * (2 / sp.sqrt(5)) * (1 / sp.sqrt(5)) == sp.Rational(4, 5),
     "transferencia (2): θ/2 ∈ (π/4, π/2), cos²(θ/2) = 1/5, sin²(θ/2) = 4/5, R(1/√5, 2/√5) y 2 sin(θ/2) cos(θ/2) = sin θ",
     en=[("respuestas", r"Como $\frac{\pi}{2} < \theta < \pi$, resulta $\frac{\pi}{4}"),
         ("respuestas", r"\cos^2\dfrac{\theta}{2} = \dfrac{1 + \cos\theta}{2}"),
         ("respuestas", r"\M{\mathrm{R}"),
         ("respuestas", r"Comprobación: $2\sin\dfrac{\theta}{2}")])
# «Si se obtuvo» de R: con cos(θ/2) < 0 se violaría θ/2 ∈ (π/4, π/2)
V.ok(not (sp.pi / 4 < th_r / 2 < sp.pi / 2 and -1 / sp.sqrt(5) > 0) and sp.cos(th_r / 2) > 0,
     "transferencia (2), «Si se obtuvo»: cos(θ/2) = −1/√5 < 0 es imposible en el I cuadrante")

# Comprobar que ninguna práctica repite la clave de algún oficial TRI.*
oficiales_tri = {
    sp.sqrt(2), sp.sqrt(2) / 4, sp.Integer(2), sp.pi / 3, sp.Rational(40, 9),
    sp.Rational(15, 4), sp.pi / 6, sp.Rational(1, 6), sp.Rational(11, 6),
    -sp.pi / 12, -5 * sp.pi / 12, sp.Integer(-1), sp.Rational(1, 2), sp.Integer(6),
    sp.sqrt(3), sp.sqrt(3) / 2,
}
V.ok(sp.Rational(11, 4) not in oficiales_tri
     and {-2 / sp.sqrt(5), 1 / sp.sqrt(5), 2 / sp.sqrt(5), -sp.Rational(7, 25), -sp.Rational(24, 25)}.isdisjoint(oficiales_tri),
     "ninguna práctica repite la respuesta de un oficial de trigonometría")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e intención (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

r3 = sp.sqrt(3)
r5 = sp.sqrt(5)
trig = lambda e: sp.simplify(sp.expand_trig(e))  # noqa: E731
cz = lambda e: abs(sp.N(e, 40)) < sp.Float(10)**-30  # noqa: E731  (cero numérico con 40 cifras)

# La gemela conserva la propiedad de los números del oficial (ESTANDAR §4.5): radicandos (1 ± cos φ)/2 con φ notable,
# signos que fijan el cuadrante y 2θ mayor que 2π, sin reducir
V.ok(sp.Rational(1, 2) + 1 / (2 * sp.sqrt(2)) == (1 + sp.cos(sp.pi / 4)) / 2
     and sp.Rational(1, 2) - 1 / (2 * sp.sqrt(2)) == (1 - sp.cos(sp.pi / 4)) / 2
     and sp.cos(sp.pi / 4) == 1 / sp.sqrt(2)
     and sp.pi < tg_val / 2 < 3 * sp.pi / 2 and tg_val > 2 * sp.pi,
     "gemela: conserva la propiedad del oficial, radicandos (1 ± cos φ)/2 con φ = π/4 notable, θ en el III cuadrante y 2θ = 11π/4 > 2π sin reducir")

# ---------------------------------------------------------------------------------------------
# Combinada: tan θ + 1/tan θ = 3 con π/4 < θ < π/2 (TRI.DOBLE con ALG.SIM)
# ---------------------------------------------------------------------------------------------
a_c = (3 + r5) / 2
th_c = sp.atan(a_c)
xx = V.simbolos("xx")[0]
tt = sp.Symbol("tt")
V.ok(sp.simplify(a_c + 1 / a_c - 3) == 0 and sp.simplify(a_c * (3 - r5) / 2 - 1) == 0 and a_c > 1
     and sp.pi / 4 < th_c < sp.pi / 2 and sp.solve(sp.Eq(tt + 1 / tt, 3), tt) == [(3 - r5) / 2, (3 + r5) / 2],
     "combinada: tan θ = (3 + √5)/2 > 1 es la única raíz con θ > π/4 (la otra, (3 − √5)/2, es su inverso y da θ < π/4)")
V.ok(sp.simplify(sp.tan(xx) + 1 / sp.tan(xx) - 1 / (sp.sin(xx) * sp.cos(xx))) == 0
     and sp.simplify(sp.sin(xx) / sp.cos(xx) + sp.cos(xx) / sp.sin(xx) - (sp.sin(xx)**2 + sp.cos(xx)**2) / (sp.sin(xx) * sp.cos(xx))) == 0,
     "combinada: tan θ + 1/tan θ = (sin² θ + cos² θ)/(sin θ cos θ) = 1/(sin θ cos θ)")
V.ok(sp.simplify(1 / (sp.sin(xx) * sp.cos(xx)) - 2 / sp.sin(2 * xx)) == 0
     and sp.solve(sp.Eq(2 / tt, 3), tt) == [sp.Rational(2, 3)]
     and sp.simplify(1 / (sp.sin(th_c) * sp.cos(th_c)) - 3) == 0 and trig(sp.sin(2 * th_c)) == sp.Rational(2, 3),
     "combinada: 1/(sin θ cos θ) = 2/sin 2θ = 3 ⇔ sin 2θ = 2/3",
     en=("respuestas:combinada", r"\dfrac{1}{\sin\theta\cos\theta} = \dfrac{2}{\sin 2\theta} = 3"))
V.ok(2 * (sp.pi / 4) == sp.pi / 2 and 2 * (sp.pi / 2) == sp.pi
     and sp.solveset(sp.cos(uu) < 0, uu, sp.Interval.open(sp.pi / 2, sp.pi)) == sp.Interval.open(sp.pi / 2, sp.pi)
     and sp.pi / 2 < 2 * th_c < sp.pi and sp.cos(2 * th_c) < 0,
     "combinada: π/4 < θ < π/2 ⇒ π/2 < 2θ < π (II cuadrante) y cos 2θ < 0",
     en=("respuestas:combinada", r"De $\dfrac{\pi}{4} < \theta < \dfrac{\pi}{2}$ resulta"))
cos2c = trig(sp.cos(2 * th_c))
V.ok(-sp.sqrt(1 - sp.Rational(4, 9)) == -r5 / 3 and cos2c == -r5 / 3
     and sp.simplify(sp.sin(2 * th_c)**2 + cos2c**2 - 1) == 0,
     "combinada: cos 2θ = −√(1 − (2/3)²) = −√5/3, con signo negativo (sin² + cos² = 1)",
     en=("respuestas:combinada", r"\cos 2\theta = -\sqrt{1 - \sin^2 2\theta}"))
V.confirmar("respuestas:combinada", "sin2t", trig(sp.sin(2 * th_c)))
V.confirmar("respuestas:combinada", "cos2t", cos2c)
a_s = V.simbolos("a_s")[0]
V.ok(sp.expand((a_s - 1 / a_s)**2 - ((a_s + 1 / a_s)**2 - 4)) == 0 and 3**2 - 4 == 5
     and sp.simplify((a_c - 1 / a_c)**2 - 5) == 0,
     "combinada: d² = s² − 4 = 9 − 4 = 5 (s² − d² = 4, con a = tan θ)",
     en=("respuestas:combinada", r"(2) Con $a = \tan\theta$"))
V.ok(sp.tan(sp.pi / 4) == 1 and sp.diff(sp.tan(xx), xx) == 1 + sp.tan(xx)**2 and a_c > 1 > 1 / a_c
     and sp.simplify(a_c - 1 / a_c - r5) == 0 and r5 > 0,
     "combinada: θ > π/4 ⇒ a = tan θ > 1 > 1/a ⇒ d = a − 1/a = +√5",
     en=("respuestas:combinada", r"Como $\theta > \dfrac{\pi}{4}$, resulta $a > 1$"))
V.ok(sp.expand((a_s - 1 / a_s)**3 + 3 * (a_s - 1 / a_s) - (a_s**3 - 1 / a_s**3)) == 0
     and sp.expand(r5**3 + 3 * r5) == 8 * r5 and 5 * r5 + 3 * r5 == 8 * r5
     and sp.simplify(a_c**3 - 1 / a_c**3 - 8 * r5) == 0,
     "combinada: a³ − 1/a³ = d³ + 3d = 5√5 + 3√5 = 8√5",
     en=("respuestas:combinada", r"a^3 - \dfrac{1}{a^3} = d^3 + 3d"))
V.confirmar("respuestas:combinada", "dif3", sp.simplify(sp.tan(th_c)**3 - 1 / sp.tan(th_c)**3))
V.ok(sp.solve(sp.Eq(tt**2 - 3 * tt + 1, 0), tt) == [(3 - r5) / 2, (3 + r5) / 2]
     and sp.expand(a_c**3) == 9 + 4 * r5 and sp.expand(((3 - r5) / 2)**3) == 9 - 4 * r5
     and sp.simplify(1 / a_c - (3 - r5) / 2) == 0 and (9 + 4 * r5) - (9 - 4 * r5) == 8 * r5,
     "combinada, comprobación: a = (3 + √5)/2, a³ = 9 + 4√5, 1/a³ = 9 − 4√5 y a³ − 1/a³ = 8√5",
     en=("respuestas:combinada", r"Comprobación: $a^2 - 3a + 1 = 0$"))
# «Si se obtuvo»: con tan θ + 1/tan θ = 3 hay dos θ en (0, π/2), θ0 y π/2 − θ0, con el mismo sin 2θ; solo uno cumple θ > π/4
th_otro = sp.atan((3 - r5) / 2)
V.ok(cz(th_c + th_otro - sp.pi / 2) and th_otro < sp.pi / 4 and trig(sp.sin(2 * th_otro)) == sp.Rational(2, 3)
     and trig(sp.cos(2 * th_otro)) == r5 / 3 and sp.simplify(sp.tan(th_otro)**3 - 1 / sp.tan(th_otro)**3 + 8 * r5) == 0,
     "combinada, «Si se obtuvo»: el otro θ de (0, π/2) es π/2 − θ0 < π/4, con el mismo sin 2θ = 2/3, pero cos 2θ = +√5/3 y a³ − 1/a³ = −8√5")
V.ok(all(not clave_de_algun_oficial(v) for v in (sp.Rational(2, 3), -r5 / 3, 8 * r5)),
     "combinada: sus respuestas 2/3, −√5/3 y 8√5 no son la clave de ningún oficial")

# ---------------------------------------------------------------------------------------------
# Números con intención: radicandos (1 ± c)/2 con c = cos φ notable
# ---------------------------------------------------------------------------------------------
ca = sp.sqrt(sp.Rational(1, 2) - r3 / 4)       # |cos θ|
sa = sp.sqrt(sp.Rational(1, 2) + r3 / 4)       # |sin θ|
notables = {sp.nsimplify(sp.cos(k * sp.pi / 6)) for k in range(12)} | {sp.nsimplify(sp.cos(k * sp.pi / 4)) for k in range(8)}
V.ok(sp.Rational(1, 2) - r3 / 4 == (1 - sp.cos(sp.pi / 6)) / 2 and sp.Rational(1, 2) + r3 / 4 == (1 + sp.cos(sp.pi / 6)) / 2
     and sp.cos(sp.pi / 6) == r3 / 2 and sp.cos(sp.pi / 6) in notables
     and sp.Rational(1, 2) + 1 / (2 * r3) == (1 + 1 / r3) / 2 and sp.Rational(1, 2) - 1 / (2 * r3) == (1 - 1 / r3) / 2
     and 1 / r3 not in notables and all(abs(float(1 / r3) - float(v)) > 0.01 for v in notables),
     "intención: propiedad y contraejemplo; (1 ± √3/2)/2 con √3/2 = cos π/6 notable, y (1 ± 1/√3)/2 con 1/√3 ≈ 0.577 fuera de los cosenos de múltiplos de π/6 y π/4")
V.ok(sp.simplify(ca**2 + sa**2 - 1) == 0 and sp.simplify((sp.Rational(1, 2) + 1 / (2 * r3)) + (sp.Rational(1, 2) - 1 / (2 * r3)) - 1) == 0,
     "intención: los datos de (1) y de (2) cumplen cos² θ + sin² θ = 1")
V.ok(sp.simplify(2 * (sp.Rational(1, 2) - r3 / 4) - 1 + r3 / 2) == 0,
     "intención (1): cos 2θ = 2cos²θ − 1 = 2(1/2 − √3/4) − 1 = −√3/2",
     en=("respuestas:intencion", r"2\cos^2\theta - 1 = 2\left(\dfrac{1}{2} - \dfrac{\sqrt{3}}{4}\right) - 1"))
V.ok(sp.expand((sp.Rational(1, 2) - r3 / 4) * (sp.Rational(1, 2) + r3 / 4)) == sp.Rational(1, 16)
     and sp.sqrt(sp.Rational(1, 4) - sp.Rational(3, 16)) == sp.Rational(1, 4) and 2 * sp.Rational(1, 4) == sp.Rational(1, 2)
     and sp.simplify(2 * ca * sa - sp.Rational(1, 2)) == 0,
     "intención (1): |sin 2θ| = 2√((1/2 − √3/4)(1/2 + √3/4)) = 2√(1/4 − 3/16) = 2·(1/4) = 1/2",
     en=[("respuestas:intencion", r"\Ini{\lvert\sin 2\theta\rvert}{= 2\sqrt"), ("respuestas:intencion", r"\Sig{= 2\sqrt{\dfrac{1}{4} - \dfrac{3}{16}}")])
V.ok(sp.cos(5 * sp.pi / 6) == -r3 / 2 and sp.cos(7 * sp.pi / 6) == -r3 / 2 and sp.sin(5 * sp.pi / 6) == sp.Rational(1, 2)
     and sp.sin(7 * sp.pi / 6) == -sp.Rational(1, 2) and sp.pi - sp.pi / 6 == 5 * sp.pi / 6 and sp.pi + sp.pi / 6 == 7 * sp.pi / 6,
     "intención (1): cos 2θ = −√3/2 y |sin 2θ| = 1/2: referencia π/6, 2θ ≡ 5π/6 (sin > 0) o 7π/6 (sin < 0)",
     en=("respuestas:intencion", r"Con $\cos 2\theta = -\frac{\sqrt{3}}{2}$ y $\lvert\sin 2\theta\rvert"))
# Los cuatro θ de [0, 2π) con |cos θ| = ca y |sin θ| = sa: uno por cuadrante (el par (cos θ, sin θ) fija θ en [0, 2π))
cuadr = [  # (θ, signo de cos, signo de sin, k del cuadrante, signo de sin 2θ)
    (5 * sp.pi / 12, 1, 1, 0, 1), (7 * sp.pi / 12, -1, 1, 1, -1),
    (17 * sp.pi / 12, -1, -1, 2, 1), (19 * sp.pi / 12, 1, -1, 3, -1)]
for tt_, scs, sss, kk, ss2 in cuadr:
    V.ok(sp.simplify(sp.cos(tt_) - scs * ca) == 0 and sp.simplify(sp.sin(tt_) - sss * sa) == 0 and 0 <= tt_ < 2 * sp.pi
         and kk * sp.pi / 2 < tt_ < (kk + 1) * sp.pi / 2
         and kk * sp.pi < 2 * tt_ < (kk + 1) * sp.pi and sp.sign(sp.sin(2 * tt_)) == ss2
         and sp.simplify(sp.cos(2 * tt_) + r3 / 2) == 0,
         f"intención (1): cuadrante {kk + 1}, θ = {tt_} da cos θ = {scs}·|cos|, sin θ = {sss}·|sin|, 2θ ∈ ({kk}π, {kk + 1}π), signo de sin 2θ = {ss2}")
V.ok(2 * cuadr[0][0] == 5 * sp.pi / 6 and 2 * cuadr[1][0] == 7 * sp.pi / 6 and 2 * cuadr[2][0] == 17 * sp.pi / 6
     and 2 * cuadr[3][0] == 19 * sp.pi / 6 and 2 * sp.pi + 5 * sp.pi / 6 == 17 * sp.pi / 6 and 2 * sp.pi + 7 * sp.pi / 6 == 19 * sp.pi / 6,
     "intención (1): 2θ = 5π/6, 7π/6, 17π/6, 19π/6 (los dos últimos, una vuelta más que los dos primeros)",
     en=[("respuestas:intencion", r"I cuadrante: $0 < 2\theta < \pi$"), ("respuestas:intencion", r"II cuadrante: $\pi < 2\theta < 2\pi$"),
         ("respuestas:intencion", r"III cuadrante: $2\pi < 2\theta < 3\pi$"), ("respuestas:intencion", r"IV cuadrante: $3\pi < 2\theta < 4\pi$")])
c19 = sp.cos(19 * sp.pi / 6)
V.ok(c19 == -r3 / 2 and sp.simplify((1 + c19) / 2 - ca**2) == 0 and sp.simplify((1 - c19) / 2 - sa**2) == 0
     and (1 + c19) / 2 == sp.Rational(1, 2) - r3 / 4 and (1 - c19) / 2 == sp.Rational(1, 2) + r3 / 4
     and sp.sin(19 * sp.pi / 6) == -sp.Rational(1, 2) and 3 * sp.pi < 19 * sp.pi / 6 < 4 * sp.pi
     and 3 * sp.pi / 2 < 19 * sp.pi / 12 < 2 * sp.pi,
     "intención (1), comprobación sin mostrar θ: 2θ = 19π/6 da cos²θ = (1 + cos 2θ)/2 = 1/2 − √3/4 y sin²θ = 1/2 + √3/4; "
     "3π < 2θ < 4π deja θ en (3π/2, 2π) y sin 2θ = −1/2 < 0",
     en=("respuestas:intencion", r"Comprobación en el IV cuadrante: $2\theta = \frac{19\pi}{6}$ da"))
# Párrafo de la propiedad: el ángulo de referencia de 2θ es φ, es decir, 2θ ≡ ±φ o π ± φ (mód 2π), según el cuadrante
def ref_es(a_, phi_):
    r_ = sp.Mod(a_, 2 * sp.pi)
    return r_ in {phi_, 2 * sp.pi - phi_, sp.pi - phi_, sp.pi + phi_}
V.ok(all(ref_es(2 * t_[0], sp.pi / 6) for t_ in cuadr) and ref_es(15 * sp.pi / 4, sp.pi / 4)
     and 19 * sp.pi / 6 == sp.pi + sp.pi / 6 + 2 * sp.pi and 15 * sp.pi / 4 == 4 * sp.pi - sp.pi / 4
     and sp.Mod(19 * sp.pi / 6, 2 * sp.pi) not in {sp.pi / 6, 5 * sp.pi / 6},
     "propiedad: 2θ tiene ángulo de referencia φ (±φ o π ± φ más vueltas) en los cuatro cuadrantes de (1) (φ = π/6) y en el oficial "
     "(15π/4 = 4π − π/4); «φ o π − φ» no basta (19π/6 ≡ 7π/6)",
     en=None)  # prosa tras la Cuenta: no tiene renglón donde anclar
V.ok(all(not clave_de_algun_oficial(sp.Rational(n_, 6)) for n_ in (5, 7, 17, 19)) and not clave_de_algun_oficial(r3 / 3)
     and not clave_de_algun_oficial(-sp.sqrt(6) / 3),
     "intención: ninguna de sus respuestas es la clave de un oficial")
# (2): II cuadrante, 2θ en el IV cuadrante, cos 2θ = 1/√3 no notable
a2 = sp.sqrt(sp.Rational(1, 2) + 1 / (2 * r3))   # |cos θ|
b2 = sp.sqrt(sp.Rational(1, 2) - 1 / (2 * r3))   # sin θ
th2 = sp.pi - sp.acos(a2)
V.ok(sp.simplify(sp.cos(th2) + a2) == 0 and sp.simplify(sp.sin(th2) - b2) == 0 and sp.pi / 2 < th2 < sp.pi,
     "intención (2): θ = π − arccos √(1/2 + 1/(2√3)) cumple cos θ < 0 y sin θ > 0 (II cuadrante)")
V.ok(sp.simplify(2 * (sp.Rational(1, 2) + 1 / (2 * r3)) - 1 - 1 / r3) == 0 and trig(sp.cos(2 * th2)) == r3 / 3,
     "intención (2): cos 2θ = 2cos²θ − 1 = 1/√3",
     en=("respuestas:intencion", r"2\cos^2\theta - 1 = 2\left(\dfrac{1}{2} + \dfrac{1}{2\sqrt{3}}\right) - 1"))
V.ok(sp.expand((sp.Rational(1, 2) + 1 / (2 * r3)) * (sp.Rational(1, 2) - 1 / (2 * r3))) == sp.Rational(1, 6)
     and sp.Rational(1, 4) - sp.Rational(1, 12) == sp.Rational(1, 6) and sp.simplify(2 * sp.sqrt(sp.Rational(1, 6)) - sp.sqrt(6) / 3) == 0
     and sp.simplify(2 * b2 * (-a2) + sp.sqrt(6) / 3) == 0 and trig(sp.sin(2 * th2)) == -sp.sqrt(6) / 3,
     "intención (2): sin 2θ = 2 sin θ cos θ = −2√(1/4 − 1/12) = −2√(1/6) = −√6/3 (sin θ > 0 > cos θ)",
     en=[("respuestas:intencion", r"\Ini{\sin 2\theta}{= 2\sin\theta\cos\theta = -2\sqrt{\dfrac{1}{4} - \dfrac{1}{12}}"), ("respuestas:intencion", r"\Sig{= -2\sqrt{\dfrac{1}{6}}")])
V.ok(r3 / 3 > 0 and -sp.sqrt(6) / 3 < 0 and sp.pi < 2 * th2 < 2 * sp.pi and 3 * sp.pi / 2 < 2 * th2
     and cz(2 * th2 - (2 * sp.pi - sp.acos(1 / r3))) and 0 < sp.acos(1 / r3) < sp.pi / 2
     and abs(float(2 * th2) - 5.33) < 0.005 and abs(float(sp.acos(1 / r3)) - 0.955) < 0.0005,
     "intención (2): cos 2θ > 0, sin 2θ < 0 y π < 2θ < 2π: 2θ = 2π − arccos(1/√3) ≈ 5.33, con arccos(1/√3) ≈ 0.955 en (0, π/2)",
     en=("respuestas:intencion", r"Con $\cos 2\theta > 0$ y $\sin 2\theta < 0$"))
V.ok(1 / r3 not in notables and abs(float(1 / r3) - 0.577) < 0.001 and all(abs(float(1 / r3) - float(v)) > 0.01 for v in notables)
     and sp.simplify(sp.cos(2 * th2) - 1 / r3) == 0,
     "intención (2): cos 2θ = 1/√3 ≈ 0.577 no es el coseno de ningún múltiplo de π/6 ni de π/4 (2θ no es notable)",
     en=("respuestas:intencion", r"$\frac{1}{\sqrt{3}} \approx 0.577$ no es ninguno de"))
V.ok(sp.sin(sp.pi / 4)**2 == sp.Rational(1, 2) and sp.cos(sp.pi / 4) == 1 / sp.sqrt(2) and sp.cos(sp.pi / 6) == r3 / 2,
     "intención: en el problema c = 1/√2 = cos π/4 y en (1) c = √3/2 = cos π/6",
     en=None)

V.fin()
