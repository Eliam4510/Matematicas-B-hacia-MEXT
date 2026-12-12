"""Verificación de R21 · MEXT 2027 · Sección 1 · Pregunta 1 (R2027-1-1), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv (V.clave), con los valores
     deducidos del dato: se resuelve el sistema c + s = 1/√3, c² + s² = 1 (c = cos θ, s = sin θ), y se
     comprueba que todas sus soluciones dan el mismo producto y los mismos valores de las dos casillas
     (no hace falta el cuadrante) y que son reales (θ existe);
  2. las comprobaciones de los renglones que la máquina no resuelve sola (θ libre, «±», «⇔»);
  3. la Discusión (generalización en función de la suma, con un contraejemplo de cada hipótesis; cotas;
     método general por Vieta), la Trampa, «Lo que te llevas» y las citas a otros problemas, contra su clave;
  4. la práctica gemela: misma estructura (suma de cuadrado racional, |suma| ≤ √2, suma² ≠ 1, θ no notable,
     razones irracionales), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor impresos.

Uso:  python contenido/reconstrucciones/R2027-1-1/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
th, c, s, u, y, w = V.simbolos("theta c s u y w")
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
SEN, COS = sp.sin(th), sp.cos(th)
# El dato de cada enunciado se lee del texto impreso: la columna «enunciado» de reconstrucciones.csv (el problema)
# y practica.tex (la gemela).
ENUNCIADO = V.fila["enunciado"].replace("\\(", "$").replace("\\)", "$")
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")


def dato_de(tex):
    """Valor s del enunciado «\\cos\\theta + \\sin\\theta = s» (con s en LaTeX), en SymPy."""
    m = re.search(r"\\cos\\theta \+ \\sin\\theta = (.+?)\$", tex)
    return L.a_sympy(m.group(1), {}) if m else None


def soluciones(suma):
    """Pares (cos θ, sin θ) que cumplen cos θ + sin θ = suma y cos²θ + sin²θ = 1 (todas las soluciones)."""
    return sp.solve([c + s - suma, c**2 + s**2 - 1], [c, s], dict=True)


def casillas(suma):
    """Producto c·s, sin 2θ = 2cs y 1/s² + 1/c² en cada solución; devuelve el conjunto de ternas distintas."""
    return {(sp.nsimplify(sp.simplify(d[c] * d[s])), sp.nsimplify(sp.simplify(2 * d[c] * d[s])),
             sp.nsimplify(sp.simplify(1 / d[s]**2 + 1 / d[c]**2))) for d in soluciones(suma)}


def valores_pm(tex):
    """Los dos números que denota una expresión «a ± b» en LaTeX (se lee cada signo por separado)."""
    return {sp.nsimplify(sp.simplify(L.a_sympy(tex.replace(r"\pm", sg), {}))) for sg in ("+", "-")}


def nula(expr):
    """expr es idénticamente nula como función de θ (se desarrollan las razones de ángulos compuestos)."""
    return sp.simplify(sp.expand_trig(expr)) == 0


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
dato = dato_de(ENUNCIADO)
V.ok(sp.simplify(dato - 1 / sp.sqrt(3)) == 0 and dato**2 == sp.Rational(1, 3),
     "el dato leído del enunciado es cos θ + sin θ = 1/√3, de cuadrado 1/3")
sols = soluciones(dato)
V.ok(len(sols) == 2 and all(d[c].is_real and d[s].is_real and abs(d[c]) <= 1 and abs(d[s]) <= 1 for d in sols),
     "el sistema cos θ + sin θ = 1/√3, cos²θ + sin²θ = 1 tiene dos soluciones reales (c, s) en [−1, 1]²: existe θ")
V.ok(nula((COS + SEN)**2 - (COS**2 + 2 * SEN * COS + SEN**2))
     and nula(COS**2 + 2 * SEN * COS + SEN**2 - (1 + 2 * SEN * COS)),
     "(cos θ + sin θ)² = cos²θ + 2 sin θ cos θ + sin²θ = 1 + 2 sin θ cos θ para todo θ")
terna = casillas(dato)
V.ok(len(terna) == 1, "todas las soluciones del sistema dan el mismo producto, el mismo sin 2θ y la misma suma "
     "1/sin²θ + 1/cos²θ: las casillas no dependen del cuadrante")
prod, sin2, suma2 = next(iter(terna))
V.ok(all(sp.simplify(1 + 2 * d[c] * d[s] - dato**2) == 0 for d in sols) and dato**2 == sp.Rational(1, 3),
     "en cada solución, 1 + 2 sin θ cos θ = (1/√3)² = 1/3",
     en=("solucion", "1 + 2\\sin\\theta\\cos\\theta = \\left(\\dfrac{1}{\\sqrt{3}}\\right)^2 = \\dfrac{1}{3}"))
V.ok(2 * prod == dato**2 - 1 == sp.Rational(1, 3) - 1 == sp.Rational(-2, 3) and prod == sp.Rational(-1, 3),
     "2 sin θ cos θ = 1/3 − 1 = −2/3, de donde sin θ cos θ = −1/3",
     en=[("solucion", "2\\sin\\theta\\cos\\theta = \\dfrac{1}{3} - 1 = -\\dfrac{2}{3}"),
         ("solucion", "\\M{\\sin\\theta\\cos\\theta = -\\dfrac{1}{3}}")])
V.ok(nula(sp.sin(2 * th) - 2 * SEN * COS) and sin2 == 2 * prod == sp.Rational(-2, 3),
     "sin 2θ = 2 sin θ cos θ = −2/3 (ángulo doble, identidad para todo θ)",
     en=("solucion", "\\sin 2\\theta = 2\\sin\\theta\\cos\\theta = -\\dfrac{2}{3}"))
V.ok(prod != 0 and all(d[c] != 0 and d[s] != 0 for d in sols),
     "sin θ cos θ = −1/3 ≠ 0: ni sin θ ni cos θ se anulan y 1/sin²θ + 1/cos²θ está definida")
V.ok(sp.simplify(1 / SEN**2 + 1 / COS**2 - (COS**2 + SEN**2) / (SEN**2 * COS**2)) == 0
     and sp.simplify((COS**2 + SEN**2) / (SEN**2 * COS**2) - 1 / (SEN * COS)**2) == 0,
     "1/sin²θ + 1/cos²θ = (cos²θ + sin²θ)/(sin²θ cos²θ) = 1/(sin θ cos θ)²")
V.ok(prod**2 == sp.Rational(1, 9) and 1 / prod**2 == 9 == suma2,
     "1/(sin θ cos θ)² = 1/(1/9) = 9, igual al valor calculado en cada solución del sistema",
     en=("solucion", "\\Sig{= \\dfrac{1}{1/9} = 9}"))
# Existencia: cos θ + sin θ = √2 sin(θ + π/4) recorre [−√2, √2]: para cada y de ese intervalo, θ = asin(y/√2) − π/4
V.ok(nula(COS + SEN - sp.sqrt(2) * sp.sin(th + sp.pi / 4))
     and sp.simplify(sp.sqrt(2) * sp.sin(sp.asin(y / sp.sqrt(2)))) == y
     and sp.sqrt(2) * sp.sin(sp.pi / 4 + sp.pi / 4) == sp.sqrt(2) and sp.sqrt(2) * sp.sin(-sp.pi / 2) == -sp.sqrt(2)
     and sp.expand((c + s)**2 + (c - s)**2 - 2 * (c**2 + s**2)) == 0,
     "cos θ + sin θ = √2 sin(θ + π/4): alcanza cada y ∈ [−√2, √2] en θ = asin(y/√2) − π/4, y no sale de ese intervalo "
     "porque (cos θ + sin θ)² + (cos θ − sin θ)² = 2 (cos²θ + sin²θ) = 2",
     en=("solucion", "\\M{\\cos\\theta + \\sin\\theta = \\sqrt{2}\\sin\\left(\\theta + \\dfrac{\\pi}{4}\\right)}"))
t0 = sp.asin(1 / sp.sqrt(6)) - sp.pi / 4
V.ok(dato < sp.sqrt(2) and sp.simplify(dato / sp.sqrt(2) - 1 / sp.sqrt(6)) == 0
     and sp.simplify(sp.expand_trig(sp.cos(t0) + sp.sin(t0)) - dato) == 0,
     "1/√3 < √2 y θ = asin(1/√6) − π/4 cumple cos θ + sin θ = 1/√3 (sin(θ + π/4) = 1/√6)",
     en=("solucion", "existe $\\theta$ real con $\\sin\\left(\\theta + \\dfrac{\\pi}{4}\\right) = \\dfrac{1}{\\sqrt{6}}$"))
V.clave([sin2, suma2])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: con c + s = σ y c² + s² = 1, 2cs = σ² − 1 (sin resolver nada)
sg = sp.Symbol("sigma", real=True)
# Parametrización racional de la circunferencia (todos sus puntos salvo (−1, 0), donde sin θ = 0)
tp = sp.Symbol("tp", real=True)
CP, SP = (1 - tp**2) / (1 + tp**2), 2 * tp / (1 + tp**2)
V.ok(sp.simplify(CP**2 + SP**2 - 1) == 0
     and sp.simplify(2 * CP * SP - ((CP + SP)**2 - 1)) == 0
     and sp.expand((c + s)**2 - 1 - 2 * c * s - (c**2 + s**2 - 1)) == 0,
     "generalización: con cos θ + sin θ = s y cos²θ + sin²θ = 1, 2 sin θ cos θ = s² − 1 (sin θ cos θ = (s² − 1)/2, "
     "sin 2θ = s² − 1)", en=("solucion", "\\sin\\theta\\cos\\theta = \\dfrac{s^2 - 1}{2}, \\qquad \\sin 2\\theta = s^2 - 1"))
Pg = (sg**2 - 1) / 2
V.ok(sp.simplify(1 / SP**2 + 1 / CP**2 - 4 / ((CP + SP)**2 - 1)**2) == 0
     and sp.simplify(1 / Pg**2 - 4 / (sg**2 - 1)**2) == 0,
     "generalización: si s² ≠ 1, 1/sin²θ + 1/cos²θ = 1/(sin θ cos θ)² = 4/(s² − 1)²",
     en=("solucion", "\\dfrac{1}{\\sin^2\\theta} + \\dfrac{1}{\\cos^2\\theta} = \\dfrac{4}{(s^2 - 1)^2}"))
V.ok((sg**2 - 1).subs(sg, dato) == sin2 and (4 / (sg**2 - 1)**2).subs(sg, dato) == suma2 == 9,
     "generalización con s² = 1/3: sin 2θ = −2/3 y 4/(−2/3)² = 9, como en la Solución",
     en=("solucion", "Aquí $s^2 = \\dfrac{1}{3}$"))
# Hipótesis |s| ≤ √2: s = 2 da sin 2θ = 3 > 1 y el sistema no tiene soluciones reales
sol2 = soluciones(2)
V.ok((sg**2 - 1).subs(sg, 2) == 3 and sol2 == [],
     "contraejemplo de la hipótesis |s| ≤ √2: con s = 2 la fórmula da sin 2θ = 3 > 1 y ningún θ real cumple "
     "cos θ + sin θ = 2")
# Hipótesis s² ≠ 1: s = 1 obliga a (c, s) = (1, 0) o (0, 1), es decir θ = 0 o π/2 salvo vueltas, y la expresión no existe
sol1 = soluciones(1)
V.ok({(d[c], d[s]) for d in sol1} == {(1, 0), (0, 1)}
     and (sp.cos(0), sp.sin(0)) == (1, 0) and (sp.cos(sp.pi / 2), sp.sin(sp.pi / 2)) == (0, 1)
     and (1 / sp.sin(0)**2) == sp.zoo and (1 / sp.cos(sp.pi / 2)**2) == sp.zoo,
     "contraejemplo de la hipótesis s² ≠ 1: con s = 1, (cos θ, sin θ) = (1, 0) o (0, 1), θ = 0 o π/2 salvo vueltas, "
     "y 1/sin²θ o 1/cos²θ no está definida")
# Recíproco de la existencia: |cos θ + sin θ| ≤ √2 para todo θ, pues (c + s)² + (c − s)² = 2
V.ok(sp.expand((c + s)**2 + (c - s)**2 - 2 * (c**2 + s**2)) == 0,
     "(cos θ + sin θ)² + (cos θ − sin θ)² = 2: |cos θ + sin θ| ≤ √2 para todo θ (existe θ si y solo si |s| ≤ √2)")

# 2.2 La matemática detrás: 1/sin² + 1/cos² = 4/sin² 2θ ≥ 4
V.ok(sp.simplify(1 / SP**2 + 1 / CP**2 - 4 / (2 * SP * CP)**2) == 0
     and nula(sp.sin(2 * th) - 2 * SEN * COS),
     "1/sin²θ + 1/cos²θ = 4/sin²2θ en todo punto de la circunferencia con sin θ cos θ ≠ 0 (parametrización racional)")
wp = sp.Symbol("wp", positive=True)
V.ok(sp.solve_univariate_inequality(4 / wp >= 4, wp, relational=False) == sp.Interval.Lopen(0, 1),
     "con 0 < sin²2θ ≤ 1: 4/sin²2θ ≥ 4 (4/w ≥ 4 ⇔ 0 < w ≤ 1)",
     en=("solucion", "\\dfrac{4}{\\sin^2 2\\theta} \\ge 4"))
V.ok(abs(sin2) <= 1 and suma2 >= 4, "las cotas se cumplen aquí: |sin 2θ| = 2/3 ≤ 1 y 9 ≥ 4")
e14 = OFICIALES["B2014-1-1"]
# Coeficientes a, b y término independiente de «a x² − b x + k = 0» leídos del enunciado del oficial
enun14 = e14["enunciado"].replace("\\(", "$").replace("\\)", "$")
m14 = re.search(r"equation \$([^$]*?)x\^2 - ([^$]*?)x \+ k = 0\$", enun14)
a14, b14 = (L.a_sympy(m14.group(1), {}), L.a_sympy(m14.group(2), {})) if m14 else (None, None)
s14 = b14 / a14                                     # suma de las raíces (−(−b)/a)
p14 = (s14**2 - 1) / 2                              # s² = 1 + 2p
k14 = a14 * p14                                     # producto de las raíces = k/a
V.ok(m14 is not None and "\\sin\\theta" in e14["enunciado"] and "\\cos\\theta" in e14["enunciado"]
     and sp.simplify(k14 - L.a_sympy(e14["clave"].strip(), {})) == 0,
     "cita B2014-1-1: raíces sin θ y cos θ de √2x² − √3x + k = 0; la suma sale de los coeficientes (√3/√2) y "
     "s² = 1 + 2p con p = k/√2 fija k = √2/4, su clave oficial")
e09 = OFICIALES["B2009-1-5"]
V.ok("\\dfrac{1}{1 - \\sin \\theta} + \\dfrac{1}{1 + \\sin \\theta}" in e09["enunciado"]
     and sp.simplify((1 - SEN) * (1 + SEN) - COS**2) == 0
     and sp.simplify(1 / (1 - SEN) + 1 / (1 + SEN) - 2 / COS**2) == 0,
     "cita B2009-1-5: su enunciado suma 1/(1 − sin θ) + 1/(1 + sin θ), denominadores conjugados cuyo producto es "
     "cos²θ: la suma es 2/cos²θ")

# 2.3 Método directo
V.ok(nula((COS + SEN)**2 - (1 + sp.sin(2 * th))) and dato**2 - 1 == sp.Rational(1, 3) - 1 == sin2,
     "método directo: sin 2θ = (cos θ + sin θ)² − 1 = 1/3 − 1 = −2/3",
     en=("solucion", "\\sin 2\\theta = (\\cos\\theta + \\sin\\theta)^2 - 1"))
V.ok(sp.simplify(4 / sin2**2 - suma2) == 0 and sin2**2 == sp.Rational(4, 9),
     "método directo: 4/sin²2θ = 4/(4/9) = 9", en=("solucion", "= \\dfrac{4}{4/9} = 9"))

# 2.4 Método general: cos θ y sin θ son las raíces de u² − (suma)u + producto = 0
ec_u = u**2 - dato * u + prod
r_u = set(sp.solve(ec_u, u))
V.ok(ec_u == u**2 - u / sp.sqrt(3) - sp.Rational(1, 3)
     and {sp.nsimplify(sp.radsimp(r)) for r in r_u} == {sp.nsimplify(sp.radsimp(r)) for r in valores_pm(r"\dfrac{1 \pm \sqrt{5}}{2\sqrt{3}}")}
     and sp.discriminant(ec_u, u) == sp.Rational(5, 3) == sp.Rational(1, 3) + sp.Rational(4, 3),
     "método general: u² − u/√3 − 1/3 = 0 (suma 1/√3, producto −1/3) ⇔ u = (1 ± √5)/(2√3); discriminante 1/3 + 4/3 = 5/3",
     en=("solucion", "u^2 - \\dfrac{1}{\\sqrt{3}}\\,u - \\dfrac{1}{3} = 0 \\iff"))
V.ok(all(sp.simplify(((1 + sg_ * sp.sqrt(5)) / (2 * sp.sqrt(3)))**2 - (6 + sg_ * 2 * sp.sqrt(5)) / 12) == 0
         and sp.simplify((6 + sg_ * 2 * sp.sqrt(5)) / 12 - (3 + sg_ * sp.sqrt(5)) / 6) == 0 for sg_ in (1, -1)),
     "método general: ((1 ± √5)/(2√3))² = (6 ± 2√5)/12 = (3 ± √5)/6, con el mismo signo",
     en=("solucion", "\\left(\\dfrac{1 \\pm \\sqrt{5}}{2\\sqrt{3}}\\right)^2"))
V.ok(sp.simplify(6 / (3 + sp.sqrt(5)) + 6 / (3 - sp.sqrt(5)) - suma2) == 0,
     "método general: 6/(3 + √5) + 6/(3 − √5) = 36/4 = 9, el valor de la casilla ②")
pares = {(sp.nsimplify(sp.radsimp(d[c])), sp.nsimplify(sp.radsimp(d[s]))) for d in sols}
rr = sorted({sp.nsimplify(sp.radsimp(r)) for r in r_u}, key=lambda z: float(z))
V.ok(pares == {(rr[0], rr[1]), (rr[1], rr[0])} and rr[0] < 0 < rr[1]
     and {(sp.sign(a), sp.sign(b)) for a, b in pares} == {(-1, 1), (1, -1)},
     "método general: una raíz es positiva y la otra negativa, y las dos asignaciones (cos θ, sin θ) son soluciones: "
     "θ en el II cuadrante (cos < 0 < sin) o en el IV (sin < 0 < cos)")

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
V.ok(1 / sin2**2 == sp.Rational(9, 4) != suma2 and sp.Rational(9, 4) < 4 and 4 / sin2**2 == suma2,
     "Trampa: tomar sin θ cos θ = sin 2θ da 1/sin²2θ = 9/4, que es menor que 4 (imposible); lo correcto es 4/sin²2θ = 9")
# Regla 1: existencia si y solo si |s| ≤ √2 (ida: identidad (c + s)² + (c − s)² = 2; vuelta: θ = asin(s/√2) − π/4)
V.ok(all(soluciones(v) and all(d[c].is_real for d in soluciones(v))
         for v in (sp.sqrt(2), -sp.sqrt(2), 0, sp.Rational(7, 5)))
     and all(soluciones(v) == [] for v in (sp.Rational(3, 2), -2)),
     "regla 1: hay (cos θ, sin θ) real para s = ±√2, 0, 7/5 y no lo hay para s = 3/2 ni s = −2 (|s| > √2)")
# Regla 2: hipótesis sin θ cos θ ≠ 0 (contraejemplo θ = π: sin π = 0 y 1/sin²π no existe)
V.ok(sp.sin(sp.pi) == 0 and 1 / sp.sin(sp.pi)**2 == sp.zoo and sp.sin(2 * sp.pi) == 0,
     "regla 2, hipótesis sin θ cos θ ≠ 0: con θ = π, sin θ = 0 y ni 1/sin²θ ni 4/sin²2θ existen")
V.ok(sp.simplify((1 / sp.sin(sp.pi / 4)**2 + 1 / sp.cos(sp.pi / 4)**2) - 4) == 0
     and sp.simplify((1 / sp.sin(sp.pi / 6)**2 + 1 / sp.cos(sp.pi / 6)**2) - 4 / sp.sin(sp.pi / 3)**2) == 0,
     "regla 2, ejemplos: θ = π/4 da el mínimo 4 (sin²2θ = 1); θ = π/6 da 4 + 4/3 = 4/sin²(π/3)")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
dg = dato_de(PRACTICA)                              # dato leído de practica.tex
V.ok(sp.simplify(dg - 1 / sp.sqrt(6)) == 0,
     "el dato leído del enunciado de la gemela es cos θ + sin θ = 1/√6")
sols_g = soluciones(dg)
terna_g = casillas(dg)
V.ok(len(sols_g) == 2 and all(d[c].is_real for d in sols_g) and len(terna_g) == 1,
     "gemela: el sistema tiene dos soluciones reales y las dos dan los mismos valores: respuesta única")
prod_g, sin2_g, suma2_g = next(iter(terna_g))
# Misma propiedad que el problema: cuadrado de la suma racional, |suma| ≤ √2, suma² ≠ 1, razones irracionales y θ no notable
notables = {0, sp.Rational(1, 2), sp.sqrt(2) / 2, sp.sqrt(3) / 2, 1}
V.ok(all((v**2).is_rational and abs(v) <= sp.sqrt(2) and v**2 != 1
         and all(not sp.nsimplify(d[c]).is_rational for d in soluciones(v))
         and sp.simplify(abs(v) / sp.sqrt(2)) not in notables for v in (dato, dg)),
     "gemela y problema: cuadrado de la suma racional (1/6 y 1/3), |suma| ≤ √2, suma² ≠ 1, cos θ y sin θ irracionales "
     "y sin(θ + π/4) no es el seno de un ángulo notable")
V.ok(nula((COS + SEN)**2 - (1 + 2 * SEN * COS)), "gemela: (cos θ + sin θ)² = 1 + 2 sin θ cos θ",
     en=("respuestas", "\\Ini{(\\cos\\theta + \\sin\\theta)^2}{= 1 + 2\\sin\\theta\\cos\\theta}"))
V.ok(all(sp.simplify(1 + 2 * d[c] * d[s] - dg**2) == 0 for d in sols_g) and dg**2 == sp.Rational(1, 6),
     "gemela: 1 + 2 sin θ cos θ = (1/√6)² = 1/6",
     en=("respuestas", "1 + 2\\sin\\theta\\cos\\theta = \\left(\\dfrac{1}{\\sqrt{6}}\\right)^2"))
V.ok(sin2_g == dg**2 - 1 == sp.Rational(1, 6) - 1 == sp.Rational(-5, 6),
     "gemela: sin 2θ = 2 sin θ cos θ = 1/6 − 1 = −5/6",
     en=("respuestas", "\\sin 2\\theta = 2\\sin\\theta\\cos\\theta = \\dfrac{1}{6} - 1"))
V.ok(prod_g == sp.Rational(-5, 12) and prod_g != 0, "gemela: sin θ cos θ = −5/12 ≠ 0",
     en=("respuestas", "\\sin\\theta\\cos\\theta = -\\dfrac{5}{12} \\neq 0"))
V.ok(sp.simplify((COS**2 + SEN**2) / (SEN**2 * COS**2) - 1 / (SEN * COS)**2) == 0
     and sp.simplify(1 / SEN**2 + 1 / COS**2 - (COS**2 + SEN**2) / (SEN**2 * COS**2)) == 0,
     "gemela: 1/sin²θ + 1/cos²θ = (cos²θ + sin²θ)/(sin²θ cos²θ) = 1/(sin θ cos θ)²",
     en=("respuestas", "\\Ini{\\dfrac{1}{\\sin^2\\theta} + \\dfrac{1}{\\cos^2\\theta}}"))
V.ok(prod_g**2 == sp.Rational(25, 144) and 1 / prod_g**2 == suma2_g == sp.Rational(144, 25),
     "gemela: 1/(25/144) = 144/25, igual al valor en cada solución del sistema",
     en=("respuestas", "\\Sig{= \\dfrac{1}{25/144} = \\dfrac{144}{25}}"))
V.ok(dg < sp.sqrt(2) and nula(COS + SEN - sp.sqrt(2) * sp.sin(th + sp.pi / 4)),
     "gemela: 1/√6 < √2 y cos θ + sin θ = √2 sin(θ + π/4): existe θ",
     en=("respuestas", "Existe $\\theta$: $\\dfrac{1}{\\sqrt{6}} < \\sqrt{2}$"))
V.ok(1 / sin2_g**2 == sp.Rational(36, 25) and sp.Rational(36, 25) < 4 and 4 / sin2_g**2 == suma2_g,
     "gemela, «Si se obtuvo 36/25»: es 1/sin²2θ (falta el factor 4) y 36/25 < 4 es imposible")
V.ok((sin2_g, suma2_g) != (sin2, suma2), "gemela: respuesta distinta de la del problema")
V.clave_ajena([sin2_g, suma2_g])

V.fin()
