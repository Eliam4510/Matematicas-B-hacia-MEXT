"""Verificación de R15 · MEXT 2026 · Sección 1 · Pregunta 1 (R2026-1-1), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. el ángulo θ deducido del enunciado (única solución de cos θ = 2/3 en (π, 2π)) y la clave consensuada de
     contenido/reconstrucciones/reconstrucciones.csv (V.clave), con cada casilla calculada a partir de ese θ;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (signo del seno en el intervalo,
     cuadrante, casillas);
  3. la Discusión (generalización con sus hipótesis y contraejemplos, signo de cos(θ/2), métodos), la Trampa,
     «Lo que te llevas» con un contraejemplo por hipótesis y las citas a otros problemas, contra su enunciado,
     su solución y su clave oficial;
  4. la práctica gemela (dato e intervalo leídos de practica.tex): misma estructura (coseno positivo en (π, 2π), 1 − cos²θ sin raíz exacta), respuesta
     única y limpia, su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2026-1-1/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
th, = V.simbolos("theta")
c = sp.Symbol("c", real=True)
PI = sp.pi
R = sp.Rational
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
INTERVALO = sp.Interval.open(PI, 2 * PI)


def angulo(cos_dado, intervalo=INTERVALO):
    """Las soluciones de cos θ = cos_dado en el intervalo, como conjunto finito."""
    return sp.solveset(sp.cos(th) - cos_dado, th, intervalo)


def unico(conj):
    lista = list(conj)
    return lista[0] if len(lista) == 1 else None


def signo_en(expr, intervalo):
    """Signo constante de una función continua en un intervalo abierto: sus ceros en el cierre son solo los
    extremos y se evalúa en el punto medio. Devuelve +1, −1 o None si cambia de signo o no se puede decidir."""
    ceros = sp.solveset(expr, th, sp.Interval(intervalo.start, intervalo.end))
    if ceros != sp.S.EmptySet and (not isinstance(ceros, sp.FiniteSet)
                                   or not set(ceros) <= {intervalo.start, intervalo.end}):
        return None
    medio = expr.subs(th, (intervalo.start + intervalo.end) / 2)
    return 1 if medio > 0 else (-1 if medio < 0 else None)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
C0 = R(2, 3)                                       # dato: cos θ = 2/3
sol = angulo(C0)
T0 = unico(sol)
V.ok(T0 is not None and sp.simplify(T0 - (2 * PI - sp.acos(C0))) == 0,
     "cos θ = 2/3 tiene una única solución en (π, 2π): θ = 2π − arccos(2/3), el valor declarado en solucion.tex")
# Reducción de grado, en general y en el caso
V.ok(sp.simplify(sp.cos(th / 2)**2 - (1 + sp.cos(th)) / 2) == 0,
     "reducción de grado con el ángulo θ/2: cos²(θ/2) = (1 + cos θ)/2 para todo θ real",
     en=("solucion", "{\\cos^2\\dfrac{\\theta}{2}}{= \\dfrac{1 + \\cos\\theta}{2}}"))
c1 = (1 + sp.cos(T0)) / 2
V.ok(c1 == R(5, 6) and abs(sp.N(sp.cos(T0 / 2)**2 - c1, 40)) < 1e-35,
     "casilla ①: cos²(θ/2) = (1 + 2/3)/2 = 5/6, comprobado también con el θ del enunciado",
     en=("solucion", "Casilla \\cnum{1}: $5/6$"))
T_ext = sp.acos(C0)                                 # θ' = arccos(2/3) ∈ (0, π), el otro ángulo con coseno 2/3
V.ok(T_ext in sp.Interval.open(0, PI) and T_ext != T0
     and abs(sp.N(sp.cos(T_ext / 2)**2 - c1, 40)) < 1e-35,
     "la casilla ① no usa el intervalo: en el ángulo arccos(2/3) ∈ (0, π), cos²(θ'/2) evaluado directamente "
     "también vale 5/6",
     en=("solucion", "Casilla \\cnum{1}: $5/6$"))
# Signo del seno en el intervalo
s_sin = signo_en(sp.sin(th), INTERVALO)
V.ok(s_sin == -1, "sin θ < 0 en todo (π, 2π): sus ceros en [π, 2π] son solo π y 2π, y sin(3π/2) = −1",
     en=("solucion", "$\\pi < \\theta < 2\\pi$, de donde $\\sin\\theta < 0$"))
V.ok(sp.sin(T0)**2 == 1 - C0**2 == R(5, 9) and sp.sin(T0) == -sp.sqrt(R(5, 9)) == -sp.sqrt(5) / 3,
     "sin²θ = 1 − 4/9 = 5/9 y, con sin θ < 0, sin θ = −√(5/9) = −√5/3",
     en=("solucion", "\\sin\\theta = -\\sqrt{\\dfrac{5}{9}} = -\\dfrac{\\sqrt{5}}{3}"))
V.ok(C0 > 0 and sp.sin(T0) < 0 and T0 in sp.Interval.open(3 * PI / 2, 2 * PI)
     and signo_en(sp.cos(th), sp.Interval.open(3 * PI / 2, 2 * PI)) == 1
     and signo_en(sp.cos(th), sp.Interval.open(PI, 3 * PI / 2)) == -1,
     "cos θ > 0 y sin θ < 0: θ en el IV cuadrante (3π/2, 2π); en (π, 3π/2) el coseno sería negativo",
     en=("solucion", "$\\theta$ está en el IV cuadrante: "))
c2 = sp.sin(T0) / sp.cos(T0)
V.ok(sp.cos(T0) != 0 and c2 == -sp.sqrt(5) / 2 and sp.simplify(sp.tan(T0) - c2) == 0 and c2 < 0,
     "casilla ②: tan θ = (−√5/3)/(2/3) = −√5/2, negativa",
     en=("solucion", "Casilla \\cnum{2}: $-\\sqrt{5}/2$"))
V.clave([c1, c2])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: c = cos θ, π < θ < 2π, c ≠ 0
dcos = sp.diff(sp.cos(th), th)
V.ok(signo_en(dcos, INTERVALO) == 1 and sp.cos(PI) == -1 and sp.cos(2 * PI) == 1,
     "generalización: en (π, 2π) la derivada −sin θ es positiva, así que el coseno crece estrictamente de −1 a 1: "
     "−1 < c < 1 y cada c da un único θ del intervalo")
Tc = 2 * PI - sp.acos(c)                           # el único ángulo de (π, 2π) con coseno c, para −1 < c < 1
ejemplos_c = [R(-9, 10), R(-1, 3), R(1, 5), R(2, 3), R(19, 20)]
V.ok(sp.cos(Tc) == c and all(unico(angulo(cv)) is not None
                             and sp.simplify(unico(angulo(cv)) - Tc.subs(c, cv)) == 0 for cv in ejemplos_c),
     "generalización: para −1 < c < 1, θ = 2π − arccos c es la solución de cos θ = c en (π, 2π) "
     "(comprobado con c = −9/10, −1/3, 1/5, 2/3, 19/20)")
u = sp.Symbol("u", real=True)
V.ok(sp.simplify(sp.cos(u / 2)**2 - (1 + sp.cos(u)) / 2) == 0 and sp.cos(Tc) == c
     and sp.sin(Tc) == -sp.sqrt(1 - c**2) and sp.simplify(sp.tan(Tc) + sp.sqrt(1 - c**2) / c) == 0,
     "generalización: cos²(θ/2) = (1 + c)/2, sin θ = −√(1 − c²) y tan θ = −√(1 − c²)/c",
     en=[("solucion", "\\cos^2\\dfrac{\\theta}{2} = \\dfrac{1 + c}{2}"),
         ("solucion", "\\sin\\theta = -\\sqrt{1 - c^2}, \\qquad")])
zona = sp.solve_univariate_inequality(1 - c**2 > 0, c, relational=False)
tan_c = -sp.sqrt(1 - c**2) / c
D_c = sp.Interval.open(-1, 1)


def donde(desig):
    """Los c de (−1, 1) que cumplen la desigualdad, resuelta en general (no con ejemplos)."""
    return sp.solve_univariate_inequality(desig, c, relational=False, domain=D_c)


V.ok(zona == D_c
     and donde(tan_c < 0) == sp.Interval.open(0, 1) and donde(tan_c > 0) == sp.Interval.open(-1, 0)
     and donde(Tc > 3 * PI / 2) == sp.Interval.open(0, 1) and donde(Tc < 3 * PI / 2) == sp.Interval.open(-1, 0)
     and donde(Tc > PI) == D_c and donde(Tc < 2 * PI) == D_c
     and all(sp.sign(tan_c.subs(c, cv)) == -sp.sign(cv) for cv in ejemplos_c),
     "generalización: √(1 − c²) > 0 exactamente en (−1, 1); resuelto para todo c de (−1, 1): θ = 2π − arccos c "
     "está en (3π/2, 2π) exactamente si 0 < c < 1 y en (π, 3π/2) exactamente si −1 < c < 0, y tan θ < 0 "
     "exactamente si c > 0 (tan θ > 0 si c < 0)",
     en=("solucion", "Con $c > 0$, como aquí"))
# Hipótesis c ≠ 0: θ = 3π/2, coseno nulo, tangente sin definir
V.ok(unico(angulo(0)) == 3 * PI / 2 and sp.cos(3 * PI / 2) == 0 and sp.tan(3 * PI / 2) is sp.zoo,
     "hipótesis c ≠ 0: con c = 0 el ángulo es 3π/2 y tan θ no está definida")
# Sin el intervalo: el ángulo de (0, π)
Tc2 = sp.acos(c)
V.ok(sp.cos(Tc2) == c and sp.sin(Tc2) == sp.sqrt(1 - c**2) and signo_en(sp.sin(th), sp.Interval.open(0, PI)) == 1
     and all(unico(angulo(cv, sp.Interval.open(0, PI))) == sp.acos(cv) for cv in ejemplos_c)
     and sp.simplify((1 + sp.cos(Tc2)) / 2 - (1 + sp.cos(Tc)) / 2) == 0
     and sp.simplify(sp.tan(Tc2) + sp.tan(Tc)) == 0,
     "generalización: sin el intervalo, θ' = arccos c ∈ (0, π) cumple cos θ' = c con sin θ' = √(1 − c²) > 0; "
     "con θ', ① no cambia y ② cambia de signo",
     en=("solucion", "$\\theta' = \\arccos c \\in (0, \\pi)$, con $\\cos\\theta' = c$ y $\\sin\\theta' = \\sqrt{1 - c^2} > 0$"))
V.ok(sp.tan(sp.acos(C0)) == sp.sqrt(5) / 2 == -c2,
     "contraejemplo de la hipótesis «π < θ < 2π»: con θ = arccos(2/3) ∈ (0, π) la tangente es +√5/2")

# 2.2 La matemática detrás: signo de cos(θ/2)
V.ok(sp.simplify(sp.cos(th) - (2 * sp.cos(th / 2)**2 - 1)) == 0,
     "cos θ = 2cos²(θ/2) − 1: ángulo doble aplicado a θ/2")
V.ok(bool(3 * PI / 4 < T0 / 2) and bool(T0 / 2 < PI) and signo_en(sp.cos(th), sp.Interval.open(3 * PI / 4, PI)) == -1,
     "de 3π/2 < θ < 2π se sigue 3π/4 < θ/2 < π, donde el coseno es negativo",
     en=("solucion", "se sigue $\\dfrac{3\\pi}{4} < \\dfrac{\\theta}{2} < \\pi$"))
V.ok(abs(sp.N(sp.cos(T0 / 2) + sp.sqrt(c1), 40)) < 1e-35 and sp.sqrt(c1) == sp.sqrt(30) / 6,
     "cos(θ/2) = −√(5/6) = −√30/6: raíz negativa de la casilla ①",
     en=("solucion", "\\cos\\dfrac{\\theta}{2} = -\\sqrt{\\dfrac{5}{6}} = -\\dfrac{\\sqrt{30}}{6}"))
# Citas
e15 = OFICIALES["B2015-1-2"]
s15 = (RAIZ / "contenido" / "oficiales" / "B2015-1-2" / "solucion.tex").read_text(encoding="utf-8")
V.ok("\\sqrt{\\dfrac{1}{2} + \\dfrac{1}{2\\sqrt{2}}}" in e15["enunciado"]
     and "\\sin \\theta = -\\sqrt{\\dfrac{1}{2} - \\dfrac{1}{2\\sqrt{2}}}" in e15["enunciado"]
     and "2\\theta =" in e15["enunciado"] and e15["clave"].strip() == "\\dfrac{15}{4}"
     and "\\cos 2\\theta}{= 2\\cos^2\\theta - 1}" in s15 and "IV cuadrante" in s15,
     "cita B2015-1-2: da coseno y seno con radicales anidados, pide 2θ; su solución eleva al cuadrado "
     "(cos 2θ = 2cos²θ − 1) y fija el cuadrante por los signos (clave oficial 15/4)")
e12 = OFICIALES["B2012-1-4"]
s12 = (RAIZ / "contenido" / "oficiales" / "B2012-1-4" / "solucion.tex").read_text(encoding="utf-8")
V.ok("\\cos 2x + 3\\cos x - 1 = 0" in e12["enunciado"] and e12["clave"].strip() == "\\dfrac{\\pi}{3}"
     and "2\\cos^2 x + 3\\cos x - 2 = 0" in s12,
     "cita B2012-1-4: la ecuación cos 2x + 3cos x − 1 = 0 pasa a la cuadrática 2cos²x + 3cos x − 2 = 0 "
     "(clave oficial π/3)")

# 2.3 Métodos
cat, hip = sp.fraction(C0)                          # cateto contiguo e hipotenusa del triángulo de referencia
V.ok(sp.sqrt(hip**2 - cat**2) == sp.sqrt(5) and sp.Abs(c2) == sp.sqrt(hip**2 - cat**2) / cat
     and (cat, hip) == (2, 3) and sp.Abs(sp.cos(T0)) == C0,
     "método directo: triángulo de cateto contiguo 2 e hipotenusa 3, cateto opuesto √5, |tan θ| = √5/2",
     en=("solucion", "cateto opuesto mide $\\sqrt{5}$, pues $3^2 - 2^2 = 5$"))
V.ok(c2 < 0 and c2 == -sp.sqrt(hip**2 - cat**2) / cat and (1 + C0) / 2 == c1,
     "método directo: en el IV cuadrante la tangente es −√5/2, y ① = (1 + 2/3)/2 = 5/6",
     en=("solucion", "IV cuadrante, tangente negativa"))
V.ok(sp.simplify(1 + sp.tan(th)**2 - 1 / sp.cos(th)**2) == 0
     and sp.tan(T0)**2 == 1 / C0**2 - 1 == R(5, 4),
     "método general: 1 + tan²θ = 1/cos²θ, de donde tan²θ = 9/4 − 1 = 5/4",
     en=("solucion", "\\tan^2\\theta = \\dfrac{1}{\\cos^2\\theta} - 1"))
V.ok(sp.sin(T0) < 0 < sp.cos(T0) and sp.tan(T0) < 0 and sp.tan(T0) == -sp.sqrt(R(5, 4)),
     "método general: sin θ < 0 < cos θ, luego tan θ = −√(5/4) = −√5/2",
     en=("solucion", "$\\sin\\theta < 0 < \\cos\\theta$, de donde"))

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
V.ok(sp.sqrt(1 - R(4, 9)) == sp.sqrt(5) / 3 and sp.sqrt(5) / 3 * R(3, 2) == sp.sqrt(5) / 2 == -c2
     and sp.sqrt(sp.sin(th)**2) == sp.Abs(sp.sin(th)),
     "Trampa: la raíz positiva da √5/3 y tan θ = √5/2, el opuesto de la clave; √(sin²θ) = |sin θ|")
# Regla 1, en general, y su hipótesis: el signo de cos(θ/2) y de sin(θ/2) depende de dónde está θ/2
V.ok(sp.simplify(sp.sin(th / 2)**2 - (1 - sp.cos(th)) / 2) == 0,
     "regla 1: sin²(θ/2) = (1 − cos θ)/2 para todo θ real")
ta, tb = sp.acos(C0), 2 * PI - sp.acos(C0)
V.ok(sp.cos(ta) == sp.cos(tb) and sp.cos(ta / 2) > 0 and sp.cos(tb / 2) < 0
     and sp.sin(ta / 2) > 0 and sp.sin(-ta / 2) < 0 and sp.cos(-ta) == sp.cos(ta),
     "regla 1, hipótesis: arccos(2/3) y 2π − arccos(2/3) tienen el mismo coseno y cos(θ/2) de signos opuestos; "
     "arccos(2/3) y −arccos(2/3), sin(θ/2) de signos opuestos")
# Regla 1, en general: para cos θ = c ≠ −1, los ángulos arccos c y 2π − arccos c tienen el mismo coseno y
# cos(θ/2) no nulo de signos opuestos; para c ≠ 1, arccos c y −arccos c, sin(θ/2) no nulo de signos opuestos
Ta_c = sp.acos(c)
V.ok(sp.simplify(sp.cos(Ta_c / 2)**2 - (1 + c) / 2) == 0
     and sp.simplify(sp.cos(2 * PI - Ta_c) - c) == 0
     and sp.simplify(sp.cos((2 * PI - Ta_c) / 2) + sp.cos(Ta_c / 2)) == 0
     and sp.solve_univariate_inequality(sp.cos(Ta_c / 2) > 0, c, relational=False, domain=sp.Interval.Lopen(-1, 1))
     == sp.Interval.Lopen(-1, 1)
     and sp.simplify(sp.sin(Ta_c / 2)**2 - (1 - c) / 2) == 0
     and sp.simplify(sp.cos(-Ta_c) - c) == 0
     and sp.simplify(sp.sin(-Ta_c / 2) + sp.sin(Ta_c / 2)) == 0
     and sp.solve_univariate_inequality(sp.sin(Ta_c / 2) > 0, c, relational=False, domain=sp.Interval.Ropen(-1, 1))
     == sp.Interval.Ropen(-1, 1),
     "regla 1, en general: con cos θ = c ≠ −1, arccos c y 2π − arccos c comparten coseno y cos(θ/2) tiene signos "
     "opuestos, ambos no nulos; con c ≠ 1, arccos c y −arccos c comparten coseno y sin(θ/2) tiene signos opuestos, "
     "ambos no nulos")
# Regla 1, frontera: cos θ = −1 anula cos(θ/2) y cos θ = 1 anula sin(θ/2), en cualquier ángulo
V.ok(all(sp.cos(t) == -1 and sp.cos(t / 2) == 0 for t in (PI, 3 * PI, -PI))
     and all(sp.cos(t) == 1 and sp.sin(t / 2) == 0 for t in (0, 2 * PI, 4 * PI, -2 * PI))
     and sp.simplify(sp.cos(th / 2)**2 - (1 + sp.cos(th)) / 2) == 0
     and sp.solve(sp.Eq((1 + c) / 2, 0), c) == [-1] and sp.solve(sp.Eq((1 - c) / 2, 0), c) == [1],
     "regla 1, frontera: cos²(θ/2) = (1 + cos θ)/2 y sin²(θ/2) = (1 − cos θ)/2 solo se anulan con cos θ = −1 y "
     "cos θ = 1; en π, 3π y −π, cos(θ/2) = 0; en 0, 2π, 4π y −2π, sin(θ/2) = 0")
# Regla 2, en general: √(1 − cos²θ) = |sin θ| y sin θ < 0 en (π, 2π)
V.ok(sp.simplify(1 - sp.cos(th)**2 - sp.sin(th)**2) == 0 and sp.sqrt(sp.sin(th)**2) == sp.Abs(sp.sin(th))
     and s_sin == -1,
     "regla 2: 1 − cos²θ = sin²θ, √(sin²θ) = |sin θ| y sin θ < 0 en (π, 2π): sin θ = −√(1 − cos²θ)")
V.ok(sp.sin(ta) > 0 and sp.sin(ta) == sp.sqrt(1 - C0**2),
     "regla 2, contraejemplo de la hipótesis «π < θ < 2π»: en arccos(2/3) ∈ (0, π) el seno es +√(1 − cos²θ)")
# Regla 2, en general: tan θ · cos θ = sin θ < 0 en (π, 2π) salvo en 3π/2 (único cero del coseno), así que
# tan θ y cos θ tienen signos contrarios; se comprueba además en cada subintervalo donde el coseno no se anula.
III, IV = sp.Interval.open(PI, 3 * PI / 2), sp.Interval.open(3 * PI / 2, 2 * PI)
V.ok(sp.simplify(sp.tan(th) * sp.cos(th) - sp.sin(th)) == 0 and s_sin == -1
     and sp.solveset(sp.cos(th), th, sp.Interval(PI, 2 * PI)) == sp.FiniteSet(3 * PI / 2)
     and signo_en(sp.cos(th), III) == -1 and signo_en(sp.tan(th), III) == 1
     and signo_en(sp.cos(th), IV) == 1 and signo_en(sp.tan(th), IV) == -1,
     "regla 2, en general: tan θ · cos θ = sin θ < 0 en (π, 2π) y el coseno solo se anula en 3π/2; en (π, 3π/2) "
     "cos θ < 0 < tan θ y en (3π/2, 2π) tan θ < 0 < cos θ: signos contrarios donde cos θ ≠ 0")
t3 = PI + sp.acos(R(1, 3))
V.ok(sp.cos(t3) == R(-1, 3) and t3 in INTERVALO and sp.tan(t3) > 0 and sp.cos(3 * PI / 2) == 0,
     "regla 2: con cos θ = −1/3 en (π, 2π) la tangente es positiva (signo contrario); con cos θ = 0 (θ = 3π/2) "
     "no hay tangente")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
m_dato = re.search(r"Given \$\\cos\\theta = (.+?)\$", PRACTICA)
m_int = re.search(r"For \$(.+?) < \\theta < (.+?)\$", PRACTICA)
G0 = L.a_sympy(m_dato.group(1), {}) if m_dato else None          # dato de la gemela, leído de practica.tex
INT_G = sp.Interval.open(L.a_sympy(m_int.group(1), {}), L.a_sympy(m_int.group(2), {})) if m_int else None
V.ok(G0 is not None and INT_G == INTERVALO and G0.is_rational and G0 > 0,
     "gemela: practica.tex da cos θ racional y positivo con el mismo intervalo (π, 2π) que el problema")
TG = unico(angulo(G0, INT_G))
V.ok(TG is not None and sp.simplify(TG - (2 * PI - sp.acos(G0))) == 0
     and TG in sp.Interval.open(3 * PI / 2, 2 * PI),
     f"gemela: cos θ = {G0} tiene una única solución en (π, 2π), 2π − arccos({G0}), en el IV cuadrante "
     "(misma propiedad que el problema)",
     en=("respuestas", "IV cuadrante, $\\dfrac{3\\pi}{2} < \\theta < 2\\pi$"))
g1 = (1 + sp.cos(TG)) / 2
V.ok(g1 == R(7, 10) and abs(sp.N(sp.cos(TG / 2)**2 - g1, 40)) < 1e-35,
     f"gemela, casilla ①: cos²(θ/2) = (1 + {G0})/2 = {g1}, comprobado también con el θ del enunciado",
     en=("respuestas", "\\left(1 + \\dfrac{2}{5}\\right) = \\dfrac{7}{10}"))
V.ok(sp.sin(TG)**2 == 1 - G0**2 == R(21, 25) and sp.sqrt(sp.sin(TG)**2).is_irrational
     and sp.sqrt(sp.sin(T0)**2).is_irrational and sp.sin(TG) == -sp.sqrt(21) / 5,
     f"gemela: sin²θ = 1 − {G0**2} = {1 - G0**2} (sin raíz exacta, como 5/9) y sin θ = −√21/5",
     en=("respuestas", "de donde $\\sin\\theta < 0$ y $\\sin\\theta = -\\dfrac{\\sqrt{21}}{5}$"))
g2 = sp.sin(TG) / sp.cos(TG)
V.ok(g2 == -sp.sqrt(21) / 2 and sp.simplify(sp.tan(TG) - g2) == 0,
     f"gemela, casilla ②: tan θ = (−√21/5)/({G0}) = −√21/2",
     en=("respuestas", "-\\dfrac{\\sqrt{21}}{5} \\cdot \\dfrac{5}{2} = -\\dfrac{\\sqrt{21}}{2}"))
RESPUESTAS = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
V.ok((1 - G0) / 2 == R(3, 10) and sp.simplify(sp.sin(th / 2)**2 - (1 - sp.cos(th)) / 2) == 0 and R(3, 10) != g1
     and "\\SiSeObtuvo{\\cnum{1} igual a $3/10$}" in RESPUESTAS,
     f"gemela, «Si se obtuvo 3/10»: (1 − cos θ)/2 = {(1 - G0) / 2} es sin²(θ/2), no cos²(θ/2)")
V.ok(sp.sqrt(1 - G0**2) / G0 == sp.sqrt(21) / 2 == -g2
     and "\\SiSeObtuvo{\\cnum{2} igual a $\\sqrt{21}/2$}" in RESPUESTAS,
     "gemela, «Si se obtuvo √21/2»: es la tangente con la raíz positiva del seno, el opuesto de la respuesta")
V.ok((g1, g2) != (c1, c2), "gemela: respuesta distinta de la del problema")
V.clave_ajena([g1, g2])

V.fin()
