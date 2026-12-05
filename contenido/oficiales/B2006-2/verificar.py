"""Verificación de MEXT 2006 · Sección 2 (B2006-2).

2006 no tiene clave oficial: la clave del CSV es verificación propia y la resolución ciega es obligatoria.
Comprueba la solución (ángulos centrales, senos iguales, ángulo doble, áreas), la generalización 1 : k : k,
el teorema de senos iguales, el triángulo auxiliar, la Trampa, las coordenadas de las dos figuras,
las citas a otros problemas y las tres prácticas.

Uso:  python contenido/oficiales/B2006-2/verificar.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
R = sp.Rational
pi, sqrt, sin, cos = sp.pi, sp.sqrt, sp.sin, sp.cos

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
# Configuración resuelta: cos β = 1/4, β = γ, α = π − 2β
beta = sp.acos(R(1, 4))
gamma = beta
alpha = pi - 2 * beta
sa, sb, sg = [sp.simplify(sp.sin(t)) for t in (alpha, beta, gamma)]

V.ok(sp.simplify(alpha + beta + gamma - pi) == 0 and all(0 < float(t) < math.pi for t in (alpha, beta, gamma)),
     "(1): la configuración resuelta cumple α + β + γ = π con los tres ángulos en (0, π)",
     en=("solucion", "\\alpha + \\beta + \\gamma = \\angle\\mathrm{AOD} = \\pi"))
V.exento("solucion", "\\sin\\alpha : \\sin\\beta = 1 : 2,\\qquad \\sin\\beta = \\sin\\gamma",
         "enuncia lo ya establecido en el renglón anterior: la razón de senos 1 : 2 : 2")
# Áreas de los triángulos con dos lados iguales al radio: (1/2) R² sin θ (se comprueba con el producto vectorial)
def _area_dos_radios(theta_, radio=1):
    """Área del triángulo O, P0 = (r, 0), P1 = r(cos θ, sin θ) por el producto vectorial."""
    P0 = sp.Matrix([radio, 0])
    P1 = radio * sp.Matrix([sp.cos(theta_), sp.sin(theta_)])
    return R(1, 2) * abs(P0[0] * P1[1] - P0[1] * P1[0])


V.ok(all(sp.simplify(_area_dos_radios(t) - R(1, 2) * sp.sin(t)) == 0 for t in (pi / 6, pi / 3, 2 * pi / 3, 5 * pi / 6)),
     "(1): el área del triángulo con dos lados 1 y ángulo θ es (1/2) sin θ (producto vectorial)",
     en=("solucion", "S_{\\mathrm{OAB}} = \\dfrac{1}{2}\\sin\\alpha"))
V.ok(sp.simplify(sa / sb - R(1, 2)) == 0 and sp.simplify(sg / sb - 1) == 0,
     "(1): sin α : sin β : sin γ = 1 : 2 : 2 en la configuración resuelta (razón de áreas dada)",
     en=("solucion", "\\sin\\alpha : \\sin\\beta : \\sin\\gamma = S_{\\mathrm{OAB}}"))

# (2) Unicidad por el sistema: sin β = sin γ, α + β + γ = π, sin α = (1/2) sin β
b_ = sp.Symbol("b_", real=True)
# caso γ = β: α = π − 2β, sin α = sin 2β = 2 sin β cos β
cb = sp.Symbol("cb", real=True)
sol_cb = sp.solve(sp.Eq(2 * cb, R(1, 2)), cb)
V.ok(sol_cb == [R(1, 4)], "(2): 2 sin β cos β = (1/2) sin β con sin β > 0 da cos β = 1/4",
     en=("solucion", "2\\sin\\beta\\cos\\beta = \\dfrac{1}{2}\\sin\\beta"))
# el caso suplementario γ = π − β da α = 0
b_s = sp.Symbol("b_s", positive=True)
V.ok(sp.simplify(pi - b_s - (pi - b_s)) == 0 and sp.simplify(sp.sin(b_s) - sp.sin(pi - b_s)) == 0,
     "(2): si γ = π − β (mismo seno que β), de α + β + γ = π sale α = π − β − (π − β) = 0",
     en=("solucion", "Si fuera $\\gamma = \\pi - \\beta$"))
V.ok(sp.sin(b_).subs(b_, R(1, 3) * pi) == sp.sin(b_).subs(b_, R(2, 3) * pi),
     "(2): dos senos iguales: β y π − β (ejemplo π/3 y 2π/3)",
     en=("solucion", "o bien $\\gamma = \\beta$, o bien $\\gamma = \\pi - \\beta$"))
V.ok(sp.simplify(sp.sin(alpha) - sp.sin(2 * beta)) == 0
     and all(sp.simplify(sp.sin(pi - 2 * t) - sp.sin(2 * t)) == 0 for t in (pi / 5, pi / 3, 0.3)),
     "(2): sin α = sin(π − 2β) = sin 2β = 2 sin β cos β",
     en=[("solucion", "\\Ini{\\sin\\alpha}{= \\sin(\\pi - 2\\beta)}"),
         ("solucion", "\\Sig{= \\sin 2\\beta = 2\\sin\\beta\\cos\\beta}")])
V.ok(sp.simplify(cos(beta) - R(1, 4)) == 0 and beta < pi / 2 and sp.simplify(sb - sqrt(15) / 4) == 0,
     "(2): cos β = 1/4 > 0 (β < π/2) y sin β = √(1 − 1/16) = √15/4",
     en=[("solucion", "se divide entre $\\sin\\beta$"),
         ("solucion", "\\Ini{\\sin\\beta}{= \\sqrt{1 - \\cos^2\\beta}}"),
         ("solucion", "\\Sig{= \\sqrt{1 - \\dfrac{1}{16}} = \\dfrac{\\sqrt{15}}{4}}")])
V.ok(sp.simplify(sa - sqrt(15) / 8) == 0 and sp.simplify(sg - sqrt(15) / 4) == 0 and sp.simplify(sa - sb / 2) == 0,
     "(2): sin α = (1/2) sin β = √15/8 y sin γ = sin β = √15/4",
     en=("solucion", "\\sin\\gamma = \\sin\\beta = \\dfrac{\\sqrt{15}}{4}"))
V.exento("solucion", "$\\mathrm{O}$ está en $\\mathrm{AD}$, y $\\mathrm{B}$ y $\\mathrm{C}$",
         "descomposición del cuadrilátero en tres triángulos (la fórmula (1/2)(sin α + sin β + sin γ) se comprueba con las coordenadas de la figura)")
S = R(1, 2) * (sa + sb + sg)
V.ok(sp.simplify(S - 5 * sqrt(15) / 16) == 0
     and sp.simplify(R(1, 2) * (sqrt(15) / 8 + sqrt(15) / 4 + sqrt(15) / 4) - R(1, 2) * 5 * sqrt(15) / 8) == 0
     and R(1, 8) + R(1, 4) + R(1, 4) == R(5, 8),
     "(2): S = (1/2)(√15/8 + √15/4 + √15/4) = (1/2)·5√15/8 = 5√15/16",
     en=[("solucion", "\\Ini{S}{= \\dfrac{1}{2}\\left(\\dfrac{\\sqrt{15}}{8}"),
         ("solucion", "\\Sig{= \\dfrac{1}{2} \\cdot \\dfrac{5\\sqrt{15}}{8}")])
V.ok(float(beta) < math.pi / 2 and float(alpha) > 0
     and sp.simplify(sa / sb - R(1, 2)) == 0 and sp.simplify(sp.sqrt(15) / 8 / (sp.sqrt(15) / 4) - R(1, 2)) == 0,
     "(2): comprobación: β < π/2, α = π − 2β > 0 y sin α : sin β = 1 : 2 (la configuración existe y cumple el enunciado)",
     en=("solucion", "Comprobación: $\\cos\\beta = \\dfrac{1}{4} > 0$"))

# Respuesta: casillas (1) razón de senos y (2) área
V.clave(["1:2", S])

# Enunciado fiel: el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \Inciso
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    txt = txt.replace("\\[", "$").replace("\\]", "$").replace("\\mathrm", "")
    txt = re.sub(r"\\phantom\{000\}", "", txt)
    txt = re.sub(r"[\s{}$]+", "", txt)
    return txt


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso, sin casillas ni \\mathrm)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 2 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 2,
     "enunciado y traducción: 2 casillas ① y ② en el orden de la clave")

# =============================================================================================
# 2. Figura de la solución (figuras/solucion.tex)
# =============================================================================================
fig = (Path(__file__).parent / "figuras" / "solucion.tex").read_text(encoding="utf-8")
pts = {"A": (-1, 0), "B": (-R(7, 8), sqrt(15) / 8), "C": (R(1, 4), sqrt(15) / 4), "D": (1, 0), "O": (0, 0)}
for nombre, (px, py) in pts.items():
    V.ok(sp.simplify(px**2 + py**2 - 1) == 0 or nombre == "O", f"figura solucion: {nombre} está en la circunferencia de radio 1")
V.ok(sp.simplify(-pts["B"][0] - cos(alpha)) == 0 and sp.simplify(pts["B"][1] - sin(alpha)) == 0,
     "figura solucion: B = (−cos α, sin α), es decir, ∠AOB = α")
V.ok(sp.simplify(pts["C"][0] - cos(beta)) == 0 and sp.simplify(pts["C"][1] - sin(beta)) == 0,
     "figura solucion: C = (cos β, sin β), es decir, ∠COD = γ = β")


def _tri_area(P, Q):
    return R(1, 2) * abs(P[0] * Q[1] - P[1] * Q[0])


aOAB, aOBC, aOCD = _tri_area(pts["A"], pts["B"]), _tri_area(pts["B"], pts["C"]), _tri_area(pts["C"], pts["D"])
V.ok(sp.simplify(aOBC / aOAB - 2) == 0 and sp.simplify(aOCD / aOAB - 2) == 0,
     "figura solucion: las áreas de OAB, OBC, OCD (producto vectorial) están en la razón 1 : 2 : 2")
cuad = [pts["A"], pts["B"], pts["C"], pts["D"]]
shoelace = R(1, 2) * abs(sum(cuad[i][0] * cuad[(i + 1) % 4][1] - cuad[(i + 1) % 4][0] * cuad[i][1] for i in range(4)))
V.ok(sp.simplify(shoelace - S) == 0 and sp.simplify(aOAB + aOBC + aOCD - S) == 0,
     "figura solucion: el área del cuadrilátero ABCD sombreado (fórmula del lazo) es 5√15/16 = suma de los tres triángulos")
deg = lambda t: float(sp.N(t * 180 / pi))
V.ok(abs(deg(alpha) - 28.955) < 1e-3 and abs(deg(beta) - 75.522) < 1e-3 and abs(deg(pi - alpha) - 151.045) < 1e-3
     and abs(deg(alpha) - 29) < 0.5 and abs(deg(beta) - 75.5) < 0.1,
     "figura solucion: α ≈ 28.955° ≈ 29°, β = γ ≈ 75.522° ≈ 75.5° (pie y arcos de la figura)")
for nom, val in (("B", pts["B"]), ("C", pts["C"])):
    xs, ys = [float(v) for v in val]
    V.ok(f"({xs:.6f},{ys:.6f})".replace("-", "-") in re.sub(r"\s", "", fig).replace("(-0.875,0.484123)", "(-0.875000,0.484123)")
         .replace("(0.25,0.968246)", "(0.250000,0.968246)"),
         f"figura solucion: las coordenadas dibujadas de {nom} son las exactas ({xs:.6f}, {ys:.6f})")
V.ok(all(abs(float(v)) <= 1 for p in pts.values() for v in p) and 2 * 16 + 2 * 3 <= 41.9,
     "figura solucion: todo cae en la ventana (diámetro 32 mm más rótulos ≤ 41.9 mm)")

# Figura auxiliar (figuras/auxiliar.tex): triángulo de lados 1, 2, 2
U, W, Z = (0, 0), (1, 0), (R(1, 2), sqrt(15) / 2)
dist = lambda P, Q: sqrt((P[0] - Q[0])**2 + (P[1] - Q[1])**2)
V.ok(sp.simplify(dist(U, W) - 1) == 0 and sp.simplify(dist(U, Z) - 2) == 0 and sp.simplify(dist(W, Z) - 2) == 0,
     "figura auxiliar: el triángulo dibujado tiene lados 1, 2, 2")
ang_Z = sp.acos(sp.simplify((2**2 + 2**2 - 1**2) / R(2 * 2 * 2)))
ang_U = sp.acos(R(1, 4))
V.ok(abs(float(ang_Z - alpha)) < 1e-12 and abs(float(ang_U - beta)) < 1e-12 and abs(float(ang_Z + 2 * ang_U - pi)) < 1e-12
     and abs(deg(ang_Z) - 28.955) < 1e-3 and abs(deg(pi - ang_U) - 104.478) < 1e-3,
     "figura auxiliar: ángulos α (en Z, opuesto al lado 1), β y γ (en U y W) con α + β + γ = π; arcos de 28.955° y 75.522°")
V.ok(abs(float(Z[1]) - 1.936492) < 1e-6 and 13 * 1 <= 87.9 and abs(13 * float(Z[1]) - 25.2) < 0.1,
     "figura auxiliar: altura √15/2 ≈ 1.936492 (a 13 mm por unidad: ancho 13 mm ≤ 87.9 mm, alto ≈ 25 mm)")

# =============================================================================================
# 3. Discusión
# =============================================================================================
k = sp.Symbol("k", positive=True)
cbk = 1 / (2 * k)
sbk = sp.sqrt(1 - cbk**2)
V.ok(sp.simplify(sbk - sp.sqrt(4 * k**2 - 1) / (2 * k)) == 0
     and sp.solve(sp.Eq(2 * sp.Symbol("c") * 1, 1 / k), sp.Symbol("c")) == [1 / (2 * k)],
     "generalización: 2 sin β cos β = (1/k) sin β ⇒ cos β = 1/(2k) y sin β = √(4k² − 1)/(2k)",
     en=[("solucion", "2\\sin\\beta\\cos\\beta = \\dfrac{1}{k}\\sin\\beta"),
         ("solucion", "\\Ini{\\sin\\beta}{= \\sqrt{1 - \\dfrac{1}{4k^2}}")])
Sk = R(1, 2) * sbk * (1 / k + 2)
V.ok(sp.simplify(Sk - (2 * k + 1) * sp.sqrt(4 * k**2 - 1) / (4 * k**2)) == 0
     and sp.simplify(R(1, 2) * sbk * (1 / k + 1 + 1) - Sk) == 0,
     "generalización: S = (1/2) sin β (1/k + 2) = (2k + 1)√(4k² − 1)/(4k²)",
     en=[("solucion", "\\Ini{S}{= \\dfrac{1}{2}\\sin\\beta\\left(\\dfrac{1}{k} + 1 + 1\\right)}"),
         ("solucion", "\\Sig{= \\dfrac{(2k + 1)\\sqrt{4k^2 - 1}}{4k^2}}")])
V.ok(sp.simplify(Sk.subs(k, 2) - 5 * sqrt(15) / 16) == 0 and sp.simplify(Sk.subs(k, 1) - 3 * sqrt(3) / 4) == 0
     and sp.acos(cbk.subs(k, 1)) == pi / 3
     and sp.simplify(3 * _area_dos_radios(pi / 3) - 3 * sqrt(3) / 4) == 0      # tres triángulos equiláteros de lado 1
     and sp.limit(cbk, k, R(1, 2), "+") == 1 and cbk.subs(k, R(1, 4)) > 1,
     "generalización: k = 2 recupera 5√15/16; k = 1 da 3 triángulos equiláteros de lado 1 (medio hexágono, 3√3/4); existe solo si k > 1/2")
# Si el radio es R, las áreas se multiplican por R²: (1/2) R² sin θ
V.ok(sp.simplify(R(1, 2) * 3**2 * sp.sin(pi / 6) - 9 * R(1, 2) * sp.sin(pi / 6)) == 0,
     "generalización: con radio R el área es (1/2) R² sin θ (ejemplo R = 3, θ = π/6)")

# Senos iguales: suma a producto y ceros
s_, t_ = sp.symbols("s_ t_", real=True)
V.ok(sp.simplify(sp.sin(s_) - sp.sin(t_) - 2 * sp.cos((s_ + t_) / 2) * sp.sin((s_ - t_) / 2)) == 0,
     "senos iguales: sin s − sin t = 2 cos((s + t)/2) sin((s − t)/2)",
     en=("solucion", "\\sin s - \\sin t = 2\\cos\\dfrac{s + t}{2}\\,\\sin\\dfrac{s - t}{2} = 0"))
# Barrido numérico: en (0, π)² sin s = sin t solo si s = t o s + t = π
ok_barrido = True
N_ = 60
for i in range(1, N_):
    for j in range(1, N_):
        s0, t0 = i * math.pi / N_, j * math.pi / N_
        if abs(math.sin(s0) - math.sin(t0)) < 1e-12:
            ok_barrido &= (abs(s0 - t0) < 1e-12 or abs(s0 + t0 - math.pi) < 1e-12)
V.ok(ok_barrido and all(abs((s0 - t0) / 2) < math.pi / 2 for s0, t0 in ((0.1, 3.0), (3.1, 0.05))),
     "senos iguales (barrido): en (0, π) sin s = sin t solo para s = t o s + t = π; |s − t|/2 < π/2 y (s + t)/2 ∈ (0, π)",
     en=[("solucion", "Como $\\left\\lvert\\dfrac{s - t}{2}\\right\\rvert < \\dfrac{\\pi}{2}$"),
         ("solucion", "Como $\\dfrac{s + t}{2} \\in (0, \\pi)$")])
V.exento("solucion", "Un factor se anula", "producto nulo: enuncia los dos casos de la fórmula anterior")
V.ok(sp.simplify(pi - b_s - (pi - b_s)) == 0,
     "senos iguales: con γ = π − β, α = π − β − γ = 0 (la unicidad completa se comprueba más abajo con el barrido de las cuatro ramas del seno)",
     en=("solucion", "Aquí, con $s = \\beta$ y $t = \\gamma$"))

# Triángulo auxiliar: ley de cosenos y ley de senos
a_, b_l, c_l = 1, 2, 2
V.ok(sp.simplify((a_**2 + c_l**2 - b_l**2) / R(2 * a_ * c_l) - R(1, 4)) == 0,
     "método directo: ley de cosenos en el triángulo de lados 1, 2, 2: cos β = (1 + 4 − 4)/(2·1·2) = 1/4",
     en=("solucion", "\\cos\\beta = \\dfrac{1^2 + 2^2 - 2^2}{2 \\cdot 1 \\cdot 2} = \\dfrac{1}{4}"))
# ley de senos: sin α : sin β : sin γ = 1 : 2 : 2 con los ángulos del triángulo de lados 1, 2, 2
ang_a = sp.acos(R(2**2 + 2**2 - 1, 2 * 2 * 2))
ang_b = sp.acos(R(1**2 + 2**2 - 2**2, 2 * 1 * 2))
ang_g = sp.acos(R(1**2 + 2**2 - 2**2, 2 * 1 * 2))
V.ok(abs(float(ang_a + ang_b + ang_g - pi)) < 1e-12
     and abs(float(sp.sin(ang_a) / sp.sin(ang_b)) - 0.5) < 1e-12
     and abs(float(sp.sin(ang_g) / sp.sin(ang_b)) - 1) < 1e-12
     and abs(float(sp.sin(ang_b) - sqrt(15) / 4)) < 1e-12,
     "método directo: los ángulos de ese triángulo suman π y sus senos están en la razón 1 : 2 : 2, con sin β = √15/4",
     en=("solucion", "\\sin\\beta = \\dfrac{\\sqrt{15}}{4},\\qquad \\sin\\alpha = \\dfrac{1}{2}\\sin\\beta,\\qquad \\sin\\gamma = \\sin\\beta"))
V.ok(sp.simplify(R(1, 2) * sb * (R(1, 2) + 1 + 1) - R(5, 4) * sb) == 0 and sp.simplify(R(5, 4) * sb - 5 * sqrt(15) / 16) == 0,
     "método directo: S = (1/2) sin β (1/2 + 1 + 1) = (5/4) sin β = 5√15/16",
     en=("solucion", "S = \\dfrac{1}{2}\\left(\\dfrac{1}{2} + 1 + 1\\right)\\sin\\beta"))
# Razón 2 : 3 : 4 (desigualdad triangular): cos α = (3² + 4² − 2²)/(2·3·4) = 7/8
V.ok(R(3**2 + 4**2 - 2**2, 2 * 3 * 4) == R(7, 8) and 2 < 3 + 4 and 3 < 2 + 4 and 4 < 2 + 3,
     "método general: razón 2 : 3 : 4 cumple la desigualdad triangular y cos α = (9 + 16 − 4)/24 = 7/8")
# Existencia ⇔ desigualdad triangular, en el caso 1 : m : 1 (m < 2) y 1 : k : k (k > 1/2)
m_ = sp.Symbol("m_", positive=True)
V.ok(all((1 / (2 * kk) < 1) == (1 < 2 * kk) for kk in (R(1, 4), R(1, 2), R(3, 4), 1, 2))
     and sp.solve(sp.Eq(m_ / 2, 1), m_) == [2]
     and all((mm / 2 < 1) == (mm < 1 + 1) for mm in (R(1, 2), 1, R(3, 2), 2, 3)),
     "existencia ⇔ desigualdad triangular: 1 : k : k exige cos β = 1/(2k) < 1, es decir 1 < 2k, y 1 : m : 1 exige cos α = m/2 < 1, es decir m < 2")

# Remisiones al corpus (Discusión): comparten la idea y sus claves salen de ella
PROBS = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2023-1-2: área de BOC = (1/2) R² sin θ con θ = 2(π − A) (R = 3, A = 11π/12): clave 9/4
V.ok(sp.simplify(R(1, 2) * 3**2 * sp.sin(2 * (pi - R(11, 12) * pi)) - R(9, 4)) == 0
     and PROBS["B2023-1-2"]["clave"].replace(" ", "") == "\\dfrac{9}{4}",
     "cita B2023-1-2: el área de BOC es (1/2)R² sin θ con el ángulo central θ = 2(π − A) obtenido del inscrito (clave oficial)")
# B2008-2 (3): cuadrilátero inscrito ABCD = ABC + ACD, cada área con (1/2) ab sin: clave 27√3/4
AC = sqrt(5**2 + 4**2 - 2 * 5 * 4 * R(1, 2))
R_ = AC / (2 * sp.sin(pi / 3))
S_ABC = R(1, 2) * 5 * 4 * sp.sin(pi / 3)
d_O = sqrt(R_**2 - (AC / 2)**2)
S_ACD_max = R(1, 2) * AC * (R_ - d_O)
V.ok(sp.simplify(AC - sqrt(21)) == 0 and sp.simplify(R_ - sqrt(7)) == 0
     and sp.simplify(S_ABC + S_ACD_max - 27 * sqrt(3) / 4) == 0
     and PROBS["B2008-2"]["clave"].replace(" ", "").endswith("\\dfrac{27\\sqrt{3}}{4}"),
     "cita B2008-2: el cuadrilátero inscrito ABCD se parte en ABC y ACD, cada uno con (1/2)ab sin (clave oficial)")
# B2009-3: razón de áreas de triángulos con un vértice común → razón de longitudes: AQ : QC = 2 : 3 (clave oficial)
Ax, Ay, Bx, By, Cx, Cy = sp.symbols("Ax Ay Bx By Cx Cy", real=True)
A_, B_, C_ = sp.Matrix([Ax, Ay]), sp.Matrix([Bx, By]), sp.Matrix([Cx, Cy])
P_ = (3 * A_ + 5 * B_ + 2 * C_) / 10
Q_ = (3 * A_ + 2 * C_) / 5       # BP corta a AC en Q: Q = (3A + 2C)/5, AQ : QC = 2 : 3
area = lambda X, Y, Z_: R(1, 2) * (X[0] * (Y[1] - Z_[1]) + Y[0] * (Z_[1] - X[1]) + Z_[0] * (X[1] - Y[1]))
razon_ok = sp.simplify(area(P_, A_, B_) * 3 - area(P_, B_, C_) * 2) == 0 and sp.simplify(area(P_, B_, C_) * 5 - area(P_, C_, A_) * 3) == 0
colineal = sp.simplify((Q_ - B_)[0] * (P_ - B_)[1] - (Q_ - B_)[1] * (P_ - B_)[0]) == 0
AQQC = sp.simplify((Q_ - A_)[0] / (C_ - Q_)[0])
V.ok(razon_ok and colineal and sp.simplify(AQQC - R(2, 3)) == 0 and PROBS["B2009-3"]["clave"].replace(" ", "").startswith("2:3"),
     "cita B2009-3: con P = (3A + 5B + 2C)/10 las áreas PAB : PBC : PCA = 2 : 3 : 5 y AQ : QC = [PAB] : [PBC] = 2 : 3 (clave oficial)")

# =============================================================================================
# 4. Trampa
# =============================================================================================
al_m, be_m = pi / 5, 2 * pi / 5
S_mal = R(1, 2) * (sp.sin(al_m) + 2 * sp.sin(be_m))
V.ok(sp.simplify(al_m + 2 * be_m - pi) == 0
     and abs(float(S_mal) - 1.245) < 1e-3 and abs(float(5 * sqrt(15) / 16) - 1.210) < 1e-3
     and abs(float(sp.sin(al_m) / sp.sin(be_m)) - 0.618) < 1e-3
     and abs(float(sp.sin(al_m)) - 0.588) < 1e-3 and abs(float(sp.sin(be_m)) - 0.951) < 1e-3
     and abs(float(sp.sin(al_m) / sp.sin(be_m)) - 0.5) > 0.1,
     "Trampa: con α = π/5, β = γ = 2π/5 el área sale ≈ 1.245 (≠ 5√15/16 ≈ 1.210) y sin α : sin β ≈ 0.62 ≠ 1/2",
     en=[("solucion", "\\approx 1.245"), ("solucion", "\\approx 0.588")])
angulo_erroneo = pi / 5
V.ok(abs(deg(angulo_erroneo) - 36) < 1e-9
     and sp.simplify(sp.sin(angulo_erroneo) / sp.sin(2 * angulo_erroneo) - 1 / (2 * sp.cos(angulo_erroneo))) == 0
     and 0 < sp.cos(angulo_erroneo) < 1
     and sp.simplify(sp.sin(alpha) / sp.sin(beta) - R(1, 2)) == 0,
     "Trampa (Comprobación): 1/(2 cos 36°) > 1/2, y los valores correctos dan exactamente 1 : 2",
     en=("solucion", "36^\\circ"))

# =============================================================================================
# 5. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
claves_todas = {re.sub(r"\s+", "", c.strip()) for r_ in PROBS.values() for c in r_["clave"].split(" | ")}
def _dif(clave_tex):
    return re.sub(r"\s+", "", clave_tex) not in claves_todas


# --- Gemela: R = 2, razón 1 : 3 : 3
Rg = 2
be_g = sp.acos(R(1, 6))
al_g = pi - 2 * be_g
sa_g, sb_g = sp.simplify(sp.sin(al_g)), sp.simplify(sp.sin(be_g))
Sg = R(1, 2) * Rg**2 * (sa_g + 2 * sb_g)
V.exento("respuestas", "Con $R = 2$, $\\frac{1}{2}R^2 = 2$", "áreas ½R² sin θ con R = 2 (el factor se verifica en la fila siguiente)")
V.ok(sp.simplify(sa_g / sb_g - R(1, 3)) == 0 and sp.simplify(Sg - 7 * sqrt(35) / 9) == 0 and _dif("\\dfrac{7\\sqrt{35}}{9}"),
     "gemela: sin α : sin β = 1 : 3 y S = 7√35/9 (distinta de toda clave oficial)",
     en=[("respuestas", "\\sin\\alpha : \\sin\\beta : \\sin\\gamma = 1 : 3 : 3"),
         ("respuestas", "\\Sig{= 2\\left(\\dfrac{\\sqrt{35}}{18}")])
V.ok(sp.solve(sp.Eq(2 * cb, R(1, 3)), cb) == [R(1, 6)] and al_g > 0 and be_g < pi / 2,
     "gemela: 2 sin β cos β = (1/3) sin β ⇒ cos β = 1/6, β < π/2 y α = π − 2β > 0",
     en=[("respuestas", "2\\sin\\beta\\cos\\beta = \\dfrac{1}{3}\\sin\\beta"),
         ("respuestas", "$\\sin\\beta = \\sin\\gamma$ y $\\beta + \\gamma = \\pi$ daría $\\alpha = 0$")])
V.ok(sp.simplify(sb_g - sqrt(35) / 6) == 0 and sp.simplify(sa_g - sqrt(35) / 18) == 0,
     "gemela: sin β = √35/6 y sin α = √35/18",
     en=[("respuestas", "\\Ini{\\sin\\beta}{= \\sqrt{1 - \\dfrac{1}{36}}"),
         ("respuestas", "\\Ini{\\sin\\alpha}{= \\dfrac{1}{3}\\sin\\beta")])
V.ok(R(1, 18) + R(1, 6) + R(1, 6) == R(7, 18) and sp.simplify(2 * R(7, 18) * sqrt(35) - 7 * sqrt(35) / 9) == 0,
     "gemela: 1/18 + 1/6 + 1/6 = 7/18 y 2·(7√35/18) = 7√35/9",
     en=("respuestas", "\\Ini{S}{= \\dfrac{1}{2}R^2(\\sin\\alpha + \\sin\\beta + \\sin\\gamma)}"))
# El área para radio 1 con la misma razón (error de omitir R²)
V.ok(sp.simplify(R(1, 2) * (sa_g + 2 * sb_g) - 7 * sqrt(35) / 36) == 0 and sp.simplify(Sg / (7 * sqrt(35) / 36) - 4) == 0,
     "gemela (Si se obtuvo): sin el factor R² = 4 el área sería 7√35/36",
     en=None)

# Verificación geométrica independiente de la gemela con coordenadas (R = 2)
bg, ag = float(be_g), float(al_g)
Bg = (-Rg * math.cos(ag), Rg * math.sin(ag))
Cg = (Rg * math.cos(bg), Rg * math.sin(bg))
Ag_, Dg_ = (-Rg, 0.0), (Rg, 0.0)
tri = lambda P, Q: 0.5 * abs(P[0] * Q[1] - P[1] * Q[0])
a1, a2, a3 = tri(Ag_, Bg), tri(Bg, Cg), tri(Cg, Dg_)
cuad_g = [Ag_, Bg, Cg, Dg_]
lazo_g = 0.5 * abs(sum(cuad_g[i][0] * cuad_g[(i + 1) % 4][1] - cuad_g[(i + 1) % 4][0] * cuad_g[i][1] for i in range(4)))
V.ok(abs(a2 / a1 - 3) < 1e-9 and abs(a3 / a1 - 3) < 1e-9 and abs(lazo_g - float(Sg)) < 1e-9
     and abs(float(Sg) - 4.6014) < 1e-3,
     "gemela (coordenadas, R = 2): las áreas de OAB, OBC, OCD están en la razón 1 : 3 : 3 y el área del cuadrilátero es 7√35/9 ≈ 4.601")


# Unicidad de la configuración (barrido): para razón a : b : b, la única solución con α + β + γ = π, α,β,γ > 0 es cos β = a/(2b)...
def configuraciones(razon, suma=math.pi, N=20000):
    """Todas las ternas (x, y, z) en (0, π)³ con x + y + z = suma y sin x : sin y : sin z = razón.

    Para cada x se despejan y, z entre las dos ramas del seno (asin y π − asin) y se buscan los ceros
    de x + y + z − suma por bisección."""
    a1_, b1_, c1_ = razon

    def h(x, ramas):
        t1, t2 = b1_ / a1_ * math.sin(x), c1_ / a1_ * math.sin(x)
        if t1 > 1 or t2 > 1:
            return None
        y = math.asin(t1) if ramas[0] == 0 else math.pi - math.asin(t1)
        z = math.asin(t2) if ramas[1] == 0 else math.pi - math.asin(t2)
        return x + y + z - suma, y, z

    halladas = []
    for ramas in ((0, 0), (0, 1), (1, 0), (1, 1)):
        previo = None
        for i in range(1, N):
            x = i * math.pi / N
            r_ = h(x, ramas)
            if r_ is None:
                previo = None
                continue
            if previo is not None and previo[1] * r_[0] <= 0:
                lo, hi = previo[0], x
                for _ in range(80):
                    mid = (lo + hi) / 2
                    if h(lo, ramas)[0] * h(mid, ramas)[0] <= 0:
                        hi = mid
                    else:
                        lo = mid
                x0 = (lo + hi) / 2
                r0 = h(x0, ramas)
                if r0 is not None and abs(r0[0]) < 1e-9 and not any(abs(x0 - t[0]) < 1e-6 and abs(r0[1] - t[1]) < 1e-6 for t in halladas):
                    halladas.append((x0, r0[1], r0[2]))
            previo = (x, r_[0])
    return halladas


def una_solucion(razon, esperado, suma=math.pi):
    hs = configuraciones(razon, suma)
    ex, ey, ez = [float(t) for t in esperado]
    return len(hs) == 1 and all(abs(a - b) < 1e-9 for a, b in zip(hs[0], (ex, ey, ez)))


V.ok(una_solucion((1, 2, 2), (alpha, beta, gamma)),
     "unicidad (barrido) del oficial: la única terna con α + β + γ = π y senos 1 : 2 : 2 es la hallada")
V.ok(una_solucion((1, 3, 3), (al_g, be_g, be_g)),
     "unicidad (barrido) de la gemela: la única terna con senos 1 : 3 : 3 es la hallada")

# --- Variación: razón 3 : 4 : 3 y existencia de 1 : m : 1
al_v = sp.acos(R(2, 3))
be_v = pi - 2 * al_v
sa_v, sb_v = sp.simplify(sp.sin(al_v)), sp.simplify(sp.sin(be_v))
Sv = R(1, 2) * (2 * sa_v + sb_v)
V.ok(sp.simplify(sb_v / sa_v - R(4, 3)) == 0 and sp.simplify(sa_v - sqrt(5) / 3) == 0 and sp.simplify(sb_v - 4 * sqrt(5) / 9) == 0
     and sp.simplify(Sv - 5 * sqrt(5) / 9) == 0 and _dif("\\dfrac{5\\sqrt{5}}{9}"),
     "variación: cos α = 2/3, sin α = √5/3, sin β = 4√5/9 y S = 5√5/9 (distinta de toda clave oficial)",
     en=[("respuestas", "2\\sin\\alpha\\cos\\alpha = \\dfrac{4}{3}\\sin\\alpha"),
         ("respuestas", "\\sin\\alpha = \\sqrt{1 - \\dfrac{4}{9}}"),
         ("respuestas", "\\Ini{S}{= \\dfrac{1}{2}(2\\sin\\alpha + \\sin\\beta)"),
         ("respuestas", "\\Sig{= \\dfrac{1}{2} \\cdot \\dfrac{10\\sqrt{5}}{9}")])
V.exento("respuestas", "\\sin\\alpha : \\sin\\beta : \\sin\\gamma = 3 : 4 : 3", "razón de senos igual a la razón de áreas dada (R = 1)")
V.ok(R(2, 3) > 0 and sp.simplify(pi - 2 * al_v) == be_v and float(be_v) > 0,
     "variación: sin α = sin γ y α + γ = π daría β = 0; luego γ = α y β = π − 2α > 0",
     en=("respuestas", "$\\sin\\alpha = \\sin\\gamma$ y $\\alpha + \\gamma = \\pi$ daría $\\beta = 0$"))
V.ok(R(6, 9) + R(4, 9) == R(10, 9),
     "variación: 6/9 + 4/9 = 10/9", en=None)
V.ok(una_solucion((3, 4, 3), (al_v, be_v, al_v)),
     "unicidad (barrido) de la variación: la única terna con senos 3 : 4 : 3 es α = γ = arccos(2/3), β = π − 2α")
# 1 : m : 1 existe si y solo si 0 < m < 2: barrido de m
ms_ok = True
for m_val in (0.2, 0.5, 1.0, 1.5, 1.9):
    al_m_ = math.acos(m_val / 2)
    be_m_ = math.pi - 2 * al_m_
    ms_ok &= be_m_ > 0 and abs(math.sin(be_m_) - m_val * math.sin(al_m_)) < 1e-12
for m_val in (2.0, 2.5, 3.0):
    ms_ok &= (m_val / 2 >= 1)       # cos α = m/2 ≥ 1: no hay α > 0
V.ok(ms_ok and sp.simplify(sp.sin(be_v) - sp.Rational(4, 3) * sp.sin(al_v)) == 0
     and sp.limit(sp.acos(sp.Symbol("mm", positive=True) / 2), sp.Symbol("mm", positive=True), 2, "-") == 0,
     "variación: 1 : m : 1 existe para 0 < m < 2 (cos α = m/2) y no para m ≥ 2 (m = 2 daría α = 0)",
     en=[("respuestas", "\\cos\\alpha = \\dfrac{m}{2}"),
         ("respuestas", "\\alpha \\in \\left(0, \\dfrac{\\pi}{2}\\right)"),
         ("respuestas", "Recíprocamente, si $0 < m < 2$")])
V.ok(sp.acos(R(2, 2)) == 0, "variación (Si se obtuvo): con m = 2, cos α = 1 y α = γ = 0 (triángulos degenerados)")

# --- Transferencia: triángulo inscrito, O interior, R = 4, razón 3 : 4 : 4
y_t = sp.acos(-R(3, 8))
x_t = 2 * pi - 2 * y_t
z_t = y_t
sy_t, sx_t = sp.simplify(sp.sin(y_t)), sp.simplify(sp.sin(x_t))
S_t = R(1, 2) * 4**2 * (sx_t + 2 * sy_t)
V.ok(sp.simplify(x_t + 2 * y_t - 2 * pi) == 0 and all(0 < float(t) < math.pi for t in (x_t, y_t, z_t))
     and sp.simplify(sx_t / sy_t - R(3, 4)) == 0 and sp.simplify(sy_t - sqrt(55) / 8) == 0 and sp.simplify(sx_t - 3 * sqrt(55) / 32) == 0
     and sp.simplify(S_t - 11 * sqrt(55) / 4) == 0 and _dif("\\dfrac{11\\sqrt{55}}{4}") and _dif("-\\dfrac{3}{8}"),
     "transferencia: cos y = −3/8, ángulos x = 2π − 2y y y = z en (0, π) con suma 2π, sin y = √55/8, sin x = 3√55/32 y S = 11√55/4",
     en=[("respuestas", "x + y + z = 2\\pi"),
         ("respuestas", "\\cos\\angle\\mathrm{AOB} = \\cos z = \\cos y = -\\dfrac{3}{8}"),
         ("respuestas", "\\Ini{\\sin y}{= \\sqrt{1 - \\dfrac{9}{64}}"),
         ("respuestas", "\\Ini{\\sin x}{= \\dfrac{3}{4}\\sin y"),
         ("respuestas", "\\Ini{S}{= \\dfrac{1}{2}R^2(\\sin x + \\sin y + \\sin z)}"),
         ("respuestas", "\\Sig{= 8\\left(\\dfrac{3\\sqrt{55}}{32}")])
V.ok(sp.simplify(sp.Rational(1, 2) * 4**2 - 8) == 0 and sp.simplify(sx_t / sy_t - R(3, 4)) == 0
     and sp.simplify(sp.sin(z_t) - sy_t) == 0,
     "transferencia: ½R² = 8 y las áreas 8 sin x, 8 sin y, 8 sin z están en la razón 3 : 4 : 4 (sin y = sin z)",
     en=[("respuestas", "S_{\\mathrm{OBC}} = 8\\sin x"),
         ("respuestas", "\\sin x : \\sin y : \\sin z = 3 : 4 : 4")])
V.exento("respuestas", "Sean $x = \\angle\\mathrm{BOC}$", "definición de los ángulos centrales; la suma 2π se verifica en el renglón de las cuentas finales")
V.exento("respuestas", "Si fuera $y + z = \\pi$", "descarte del caso suplementario: x = π pondría a O sobre BC")
V.ok(sp.simplify(sp.sin(2 * pi - 2 * y_t) + sp.sin(2 * y_t)) == 0 and sp.simplify(-2 * R(-3, 8) - R(3, 4)) == 0,
     "transferencia: sin(2π − 2y) = −sin 2y y −2 cos y = 3/4 con cos y = −3/8",
     en=[("respuestas", "\\sin x = \\sin(2\\pi - 2y) = -\\sin 2y"),
         ("respuestas", "-2\\cos y = \\dfrac{3}{4}")])
V.ok(R(3, 32) + R(4, 32) + R(4, 32) == R(11, 32) and sp.simplify(8 * R(11, 32) * sqrt(55) - 11 * sqrt(55) / 4) == 0,
     "transferencia: 3/32 + 4/32 + 4/32 = 11/32 y 8·11√55/32 = 11√55/4",
     en=("respuestas", "\\Sig{= 8 \\cdot \\dfrac{11\\sqrt{55}}{32}"))
V.ok(all(sp.simplify(sp.sin(2 * pi - t) + sp.sin(t)) == 0 for t in (pi / 3, 0.7, 2.0))
     and sp.simplify(_area_dos_radios(pi / 3, 4) - 8 * sp.sin(pi / 3)) == 0,
     "transferencia: sin(2π − t) = −sin t, y con R = 4 el área de un triángulo con ángulo central θ es 8 sin θ")
# Coordenadas independientes de la transferencia (triángulo inscrito de radio 4, O interior)
ang_BOC, ang_COA, ang_AOB = float(x_t), float(y_t), float(z_t)
# A en ángulo 0; B a ang_AOB; C a ang_AOB + ang_BOC
A4 = (4.0, 0.0)
B4 = (4 * math.cos(ang_AOB), 4 * math.sin(ang_AOB))
C4 = (4 * math.cos(ang_AOB + ang_BOC), 4 * math.sin(ang_AOB + ang_BOC))
tri4 = lambda P, Q: 0.5 * abs(P[0] * Q[1] - P[1] * Q[0])
aBOC, aCOA, aAOB = tri4(B4, C4), tri4(C4, A4), tri4(A4, B4)
lazo4 = 0.5 * abs((A4[0] * (B4[1] - C4[1]) + B4[0] * (C4[1] - A4[1]) + C4[0] * (A4[1] - B4[1])))
interior = all(0 < t < math.pi for t in (ang_BOC, ang_COA, ang_AOB))
V.ok(abs(aBOC / aAOB - 0.75) < 1e-9 and abs(aCOA / aAOB - 1) < 1e-9 and abs(lazo4 - float(S_t)) < 1e-9 and interior
     and abs(float(S_t) - 20.3945) < 1e-3 and float(S_t) < 3 * math.sqrt(3) / 4 * 16,
     "transferencia (coordenadas, R = 4): áreas OBC : OCA : OAB = 3 : 4 : 4, O interior, área ≈ 20.39 < 20.78 (equilátero) y = 11√55/4")
# Unicidad con suma 2π: la única terna (x, y, z) ∈ (0, π)³ con senos 3 : 4 : 4 y x + y + z = 2π es la hallada
V.ok(una_solucion((3, 4, 4), (x_t, y_t, z_t), suma=2 * math.pi),
     "unicidad (barrido) de la transferencia: con x + y + z = 2π y x, y, z ∈ (0, π) la única terna con senos 3 : 4 : 4 es la hallada")
# Si se obtuvo cos y = 3/8: con x + y + z = π (suma del oficial) la misma ecuación daría cos y = +3/8, pero x = π − 2y y y < π/2: el área es la misma
y_mal = sp.acos(R(3, 8))
V.ok(sp.simplify(sp.sin(y_mal) - sy_t) == 0 and float(y_mal) < math.pi / 2 and float(2 * pi - 2 * y_mal) > math.pi
     and sp.simplify(-2 * R(3, 8) - R(3, 4)) != 0,
     "transferencia (Si se obtuvo): cos y = 3/8 da el mismo sin y (mismo área), pero y < π/2 y entonces x = 2π − 2y > π, imposible con O interior",
     en=("respuestas", "\\cos\\angle\\mathrm{AOB} = \\frac{3}{8}"))

# =============================================================================================
# 6. Práctica adicional d (combinada): GEO.POLINS con TRI.MAXMIN. AD diámetro, R = 1, BC = √2
# =============================================================================================
import latexsym as _L  # noqa: E402


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OFICIALES = {i_: [_num_clave(c_) for c_ in f_["clave"].split(" | ")] for i_, f_ in PROBS.items()}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores, en el mismo orden) es `respuesta`."""
    return [ident for ident, clave in CLAVES_OFICIALES.items()
            if len(clave) == len(respuesta)
            and all(c_ is not None and not (c_ - sp.sympify(r_)).free_symbols and sp.simplify(c_ - sp.sympify(r_)) == 0
                    for c_, r_ in zip(clave, respuesta))]


V.ok(len(CLAVES_OFICIALES) == 125 and all(all(c_ is not None for c_ in CLAVES_OFICIALES[i_]) for i_ in ("B2008-2", "B2018-1-6", "B2013-1-4")),
     "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")

# ---- La gemela conserva la propiedad del oficial: razón 1 : k : k con AD diámetro y cos β = 1/(2k) racional
kg_ = sp.Integer(3)
V.ok(sp.cos(be_g) == sp.Rational(1, 2 * kg_) and sp.cos(be_g) == sp.Rational(1, 6) and sp.cos(beta) == sp.Rational(1, 4)
     and sp.simplify(sp.sin(al_g) - sp.sin(be_g) / kg_) == 0 and sp.simplify(al_g + 2 * be_g - pi) == 0,
     "gemela: conserva la propiedad del oficial (AD diámetro y razón 1 : k : k con las dos últimas iguales): k = 3, β = γ, α = π − 2β y cos β = 1/(2k) = 1/6, racional como el 1/4 del oficial")

# ---- d (combinada)
a_c = sp.Symbol("a_c", positive=True)
pic = sp.pi


def punto_ang(t):
    """Punto de la circunferencia unitaria de centro O(0, 0) con ángulo polar t."""
    return (sp.cos(t), sp.sin(t))


# Coordenadas: A(−1, 0), D(1, 0); B a α de A; C a β = π/2 de B (recorrido por la semicircunferencia superior)
A_c, D_c = (sp.Integer(-1), sp.Integer(0)), (sp.Integer(1), sp.Integer(0))
beta_c = sp.asin(sp.sqrt(2) / 2) * 2
V.ok(sp.simplify(beta_c - pic / 2) == 0 and sp.simplify(2 * sp.sin(beta_c / 2) - sp.sqrt(2)) == 0
     and 0 < float(beta_c / 2) < math.pi / 2,
     "combinada (1): BC = 2 sin(β/2) = √2 con β/2 ∈ (0, π/2) da β/2 = π/4 y β = π/2",
     en=[("respuestas:combinada", r"{= 2\sin\dfrac{\beta}{2} = \sqrt{2}}"),
         ("respuestas:combinada", r"\M{\sin\dfrac{\beta}{2} = \dfrac{\sqrt{2}}{2} \implies")])
V.ok(sp.simplify(sp.sin(beta_c / 2) * 2 - sp.sqrt(2)) == 0 and sp.simplify(sp.sin(beta_c)) == 1,
     "combinada (1): sin β = sin(π/2) = 1", en=("respuestas:combinada", r"\M{\sin\beta = 1,\qquad \sin\gamma"))
V.ok(sp.simplify(pic - pic / 2 - (pic / 2)) == 0 and sp.simplify(pic - (a_c + pic / 2 + (pic / 2 - a_c))) == 0,
     "combinada (1): α + β + γ = π con β = π/2 da α + γ = π/2 (γ = π/2 − α) y 0 < α < π/2",
     en=("respuestas:combinada", r"\M{\alpha + \beta + \gamma = \pi \implies"))
V.ok(sp.simplify(sp.sin(pic / 2 - a_c) - sp.cos(a_c)) == 0,
     "combinada (1): sin γ = sin(π/2 − α) = cos α", en=("respuestas:combinada", r"\sin\left(\dfrac{\pi}{2} - \alpha\right) = \cos\alpha"))
# El área por las coordenadas (fórmula del cordón con A, B, C, D) coincide con (1/2)(1 + sin α + cos α)
Bc = lambda a_: (-sp.cos(a_), sp.sin(a_))                          # noqa: E731
Cc = lambda a_: (-sp.cos(a_ + pic / 2), sp.sin(a_ + pic / 2))      # noqa: E731
cuerda = lambda P, Q: sp.simplify(sp.sqrt((P[0] - Q[0])**2 + (P[1] - Q[1])**2))  # noqa: E731
shoe = lambda pts: sp.Rational(1, 2) * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                                             for i in range(len(pts)))  # noqa: E731
S_coord = lambda a_: sp.simplify(-shoe([A_c, Bc(a_), Cc(a_), D_c]))   # noqa: E731  (orientación horaria)
Sc = sp.Rational(1, 2) * (1 + sp.sin(a_c) + sp.cos(a_c))
V.ok(sp.simplify(S_coord(a_c) - Sc) == 0 and all(sp.simplify(cuerda(Bc(t), Cc(t)) - sp.sqrt(2)) == 0 for t in (pic / 6, pic / 4, pic / 3)),
     "combinada (1): con coordenadas A(−1, 0), B(−cos α, sin α), C(sin α, cos α), D(1, 0): BC = √2 y el área del cuadrilátero es (1/2)(1 + sin α + cos α)",
     en=[("respuestas:combinada", r"\Ini{S}{= \dfrac{1}{2}(\sin\alpha + \sin\beta + \sin\gamma)}"),
         ("respuestas:combinada", r"\Sig{= \dfrac{1}{2}\,(1 + \sin\alpha + \cos\alpha)}")])
# Resultados para el máximo y el rango
uu = sp.Symbol("uu", real=True)
V.ok(sp.simplify(sp.sin(a_c) + sp.cos(a_c) - sp.sqrt(2) * sp.sin(a_c + pic / 4)) == 0
     and sp.simplify(sp.cos(pic / 4) - sp.sqrt(2) / 2) == 0 and sp.simplify(sp.sin(pic / 4) - sp.sqrt(2) / 2) == 0,
     "combinada (2): sin α + cos α = √2 (sin α cos π/4 + cos α sin π/4) = √2 sin(α + π/4)",
     en=[("respuestas:combinada", r"\Ini{\sin\alpha + \cos\alpha}{= \sqrt{2}\left(\sin\alpha\cos\dfrac{\pi}{4}"),
         ("respuestas:combinada", r"\Sig{= \sqrt{2}\sin\left(\alpha + \dfrac{\pi}{4}\right)}")])
V.ok(sp.simplify(Sc - sp.Rational(1, 2) * (1 + sp.sqrt(2) * sp.sin(a_c + pic / 4))) == 0,
     "combinada (2): con u = α + π/4, S = (1/2)(1 + √2 sin u)", en=("respuestas:combinada", r"\M{S = \dfrac{1}{2}\left(1 + \sqrt{2}\sin u\right)}"))
V.ok(sp.Interval.open(0, pic / 2).inf + pic / 4 == pic / 4 and sp.Interval.open(0, pic / 2).sup + pic / 4 == 3 * pic / 4
     and all(sp.Interval.open(pic / 4, 3 * pic / 4).contains(t_ + pic / 4) for t_ in (pic / 12, pic / 4, pic / 3, 5 * pic / 12)),
     "combinada (2): α ∈ (0, π/2) equivale a u ∈ (π/4, 3π/4)", en=("respuestas:combinada", r"\M{u \in \left(\dfrac{\pi}{4}, \dfrac{3\pi}{4}\right)}"))
# Extremos por la derivada (independiente de la síntesis armónica): S'(α) = (1/2)(cos α − sin α) se anula solo en π/4; S'' < 0
dS = sp.diff(Sc, a_c)
crit = [r_ for r_ in sp.solve(sp.Eq(sp.tan(a_c), 1), a_c) if 0 < float(r_) < math.pi / 2]
V.ok(sp.simplify(dS - sp.Rational(1, 2) * (sp.cos(a_c) - sp.sin(a_c))) == 0 and crit == [pic / 4]
     and sp.simplify(sp.diff(Sc, a_c, 2).subs(a_c, pic / 4)) < 0 and sp.simplify(Sc.subs(a_c, pic / 4) - (1 + sp.sqrt(2)) / 2) == 0,
     "combinada (2), control por la derivada: S'(α) = (1/2)(cos α − sin α) se anula en π/4, S''(π/4) < 0 y S(π/4) = (1 + √2)/2")
V.ok(sp.sin(pic / 2) == 1 and sp.Interval.open(pic / 4, 3 * pic / 4).contains(pic / 2)
     and sp.simplify(sp.sin(pic / 2 + pic / 5) - sp.sin(pic / 2 - pic / 5)) == 0,
     "combinada (2): u = π/2 está en el arco (π/4, 3π/4), donde sin u = 1, y el seno es simétrico respecto de π/2",
     en=("respuestas:combinada", r"En ese arco está $u = \dfrac{\pi}{2}$"))
Smax = (1 + sp.sqrt(2)) / 2
V.ok(sp.simplify(Sc.subs(a_c, pic / 4) - Smax) == 0 and sp.simplify((pic / 2 - pic / 4) - pic / 4) == 0,
     "combinada (2): S_max = (1/2)(1 + √2) en α = γ = π/4",
     en=[("respuestas:combinada", r"S_{\max}}{= \dfrac{1}{2}\left(1 + \sqrt{2}\right)"),
         ("respuestas:combinada", r"Entonces $\gamma = \dfrac{\pi}{2} - \dfrac{\pi}{4} = \dfrac{\pi}{4}$")])
# Razón de áreas con las coordenadas: OAB : OBC : OCD = 1 : √2 : 1 en α = π/4
tri_O = lambda P, Q: sp.simplify(sp.Rational(1, 2) * abs(P[0] * Q[1] - P[1] * Q[0]))  # noqa: E731
Bq, Cq = Bc(pic / 4), Cc(pic / 4)
aOAB, aOBC, aOCD = tri_O(A_c, Bq), tri_O(Bq, Cq), tri_O(Cq, D_c)
V.ok(sp.simplify(aOAB / aOCD - 1) == 0 and sp.simplify(aOBC / aOAB - sp.sqrt(2)) == 0 and sp.simplify(aOAB + aOBC + aOCD - Smax) == 0,
     "combinada (2): en α = π/4 las áreas de OAB, OBC y OCD (coordenadas) están en la razón 1 : √2 : 1 y suman (1 + √2)/2",
     en=("respuestas:combinada", r"áreas proporcionales a los senos; se multiplica por $\sqrt{2}$"))
V.excepcion("respuestas:combinada", r"\M{\sin\alpha : \sin\beta : \sin\gamma = \dfrac{\sqrt{2}}{2} : 1 : \dfrac{\sqrt{2}}{2} = 1 : \sqrt{2} : 1}",
            "cadena de razones a : b : c = d : e : f, no de números: la razón se comprueba con las coordenadas (renglón anterior)")
V.ok(sp.simplify(sp.sin(a_c) + sp.sin(pic / 2 - a_c) - 2 * sp.sin(pic / 4) * sp.cos((a_c - (pic / 2 - a_c)) / 2)) == 0
     and sp.simplify(2 * sp.sin(pic / 4) - sp.sqrt(2)) == 0 and sp.simplify(sp.cos((a_c - (pic / 2 - a_c)) / 2) - sp.cos(a_c - pic / 4)) == 0
     and sp.cos(0) == 1,
     "combinada (2), control: sin α + sin γ = 2 sin((α + γ)/2) cos((α − γ)/2) = √2 cos(α − π/4) ≤ √2, con igualdad si α = γ",
     en=[("respuestas:combinada", r"\Ini{\sin\alpha + \sin\gamma}{= 2\sin\dfrac{\alpha + \gamma}{2}"),
         ("respuestas:combinada", r"\Sig{= \sqrt{2}\cos\left(\alpha - \dfrac{\pi}{4}\right) \le \sqrt{2}}")])
# (3) Rango: función_range de sympy y límites en los extremos
rango = sp.calculus.util.function_range(Sc, a_c, sp.Interval.open(0, pic / 2))
V.ok(sp.simplify(Sc.subs(a_c, pic / 4) - Smax) == 0 and sp.limit(Sc, a_c, 0, "+") == 1 and sp.limit(Sc, a_c, pic / 2, "-") == 1
     and rango == sp.Interval.Lopen(1, Smax),
     "combinada (3): el rango de S(α) en α ∈ (0, π/2) es (1, (1 + √2)/2]: lím en 0⁺ y en (π/2)⁻ vale 1 (sin alcanzarse) y el máximo (1 + √2)/2 (SymPy)",
     en=("respuestas:combinada", r"$S$ es continua en $\alpha$"))
V.ok(sp.simplify(sp.sin(pic / 4) - sp.sin(3 * pic / 4)) == 0 and sp.simplify(sp.sin(pic / 4) - sp.sqrt(2) / 2) == 0
     and not bool(sp.Interval.open(0, pic / 2).contains(0)) and not bool(sp.Interval.open(0, pic / 2).contains(pic / 2)),
     "combinada (3): en los extremos del arco sin u = √2/2 y α = 0, α = π/2 no pertenecen al intervalo (B no coincide con A ni C con D)",
     en=("respuestas:combinada", r"En los extremos del arco, $\sin u = \dfrac{\sqrt{2}}{2}$"))
V.ok(sp.simplify(sp.sin(pic / 3) - sp.sin(2 * pic / 3)) == 0 and all(float(sp.sin(t_)) > math.sqrt(2) / 2 and float(sp.sin(t_)) <= 1
                                                                    for t_ in (pic / 4 + 0.001, pic / 3, pic / 2, 2 * pic / 3, 3 * pic / 4 - 0.001)),
     "combinada (3): sin u ∈ (√2/2, 1] para u ∈ (π/4, 3π/4) (comprobación en puntos del arco)",
     en=("respuestas:combinada", r"El seno sube de"))
V.ok(sp.solveset(sp.sqrt(2) / 2 < sp.sin(uu), uu, sp.Interval.open(pic / 4, 3 * pic / 4)) == sp.Interval.open(pic / 4, 3 * pic / 4)
     and sp.simplify(sp.sqrt(2) * sp.sqrt(2) / 2 - 1) == 0 and sp.simplify(1 + sp.sqrt(2) * sp.sqrt(2) / 2 - 2) == 0,
     "combinada (3): 2 < 1 + √2 sin u ≤ 1 + √2, pues √2·(√2/2) = 1",
     en=("respuestas:combinada", r"\M{2 < 1 + \sqrt{2}\sin u \le 1 + \sqrt{2}}"))
V.ok(sp.simplify(2 / sp.Integer(2) - 1) == 0 and sp.simplify((1 + sp.sqrt(2)) / 2 - Smax) == 0,
     "combinada (3): dividiendo entre 2, 1 < S ≤ (1 + √2)/2", en=("respuestas:combinada", r"\M{1 < S \le \dfrac{1 + \sqrt{2}}{2}}"))
# El valor 1: B → A deja el triángulo ACD de base AD = 2 y altura 1 (C = (0, 1))
Cl = Cc(sp.Integer(0))
V.ok(Cl == (0, 1) and tri_O(A_c, D_c) == 0 and sp.simplify(sp.Rational(1, 2) * 2 * 1 - 1) == 0
     and sp.simplify(abs(shoe([A_c, Cl, D_c])) - 1) == 0,
     "combinada (3): con B = A, C = (0, 1) y el triángulo ACD tiene área (1/2)·2·1 = 1",
     en=("respuestas:combinada", r"El valor $1$ es el límite cuando"))
# «Si se obtuvo»
V.ok(sp.limit(Sc, a_c, 0, "+") == 1 and not sp.Interval.open(0, pic / 2).contains(0)
     and all(float(Sc.subs(a_c, t_)) > 1 for t_ in (0.01, 0.5, 1.0, 1.5)),
     "combinada, «Si se obtuvo 1 ≤ S»: S(α) > 1 para todo α ∈ (0, π/2); el 1 solo es el límite en los extremos")
S_hex = 3 * sp.sqrt(3) / 4
V.ok(sp.simplify(sp.Rational(1, 2) * 3 * sp.sin(pic / 3) - S_hex) == 0 and sp.simplify(2 * sp.sin(pic / 6) - 1) == 0
     and sp.simplify(2 * sp.sin(pic / 6) - sp.sqrt(2)) != 0 and float(S_hex) > float(Smax)
     and sp.simplify(Sc.subs(a_c, pic / 3) - S_hex) != 0,
     "combinada, «Si se obtuvo 3√3/4»: con α = β = γ = π/3 el área es 3√3/4 pero BC = 2 sin(π/6) = 1 ≠ √2; con β = π/2 el área nunca pasa de (1 + √2)/2 < 3√3/4")
V.ok(claves_que_coinciden([Smax]) == [] and claves_que_coinciden([sp.Rational(1, 2) * (1 + sp.sqrt(2))]) == []
     and claves_que_coinciden([sp.pi / 2]) == [] and claves_que_coinciden([1, sp.sqrt(2), 1]) == [],
     "combinada: las respuestas ((1 + √2)/2, π/2 y la razón 1 : √2 : 1) no coinciden con la clave completa de ningún oficial")

V.fin()
