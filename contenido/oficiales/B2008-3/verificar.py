"""Verificación de MEXT 2008 · Sección 3 (B2008-3).

Comprueba: F(x) desarrollada y F′(x); el crítico único y la convexidad; la regla de Leibniz (en este
integrando y en otros cuatro, con sus hipótesis); la separación de F(x + h) − F(x) y sus dos límites; el
método directo y el ejemplo H(x) = ∫₀ˣ x e^{−t²} dt; la Trampa y su comprobación; las coordenadas de
figuras/solucion.tex; las citas a otros problemas; y las cuatro prácticas (a, b, c y la combinada) con sus soluciones.

Uso:  python contenido/oficiales/B2008-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t, h, a, c = V.simbolos("x t h a c")
R = sp.Rational
RAIZ = Path(__file__).resolve().parents[3]
filas = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


def integral_F(lim_inf, kernel):
    """F(x) = ∫_{lim_inf}^{x} kernel(x, t) dt, con x en el integrando."""
    return sp.integrate(kernel, (t, lim_inf, x))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
k = 3 * t**3 - x**2 * t
F = integral_F(1, k)
A = sp.integrate(3 * t**3, (t, 1, x))
B = sp.integrate(t, (t, 1, x))
V.ok(sp.expand(F - (A - x**2 * B)) == 0, "(1): F(x) = A(x) − x²B(x) con A = ∫₁ˣ 3t³dt y B = ∫₁ˣ t dt",
     en=("solucion", "= A(x) - x^2\\,B(x)"))
V.ok(sp.diff(A, x) == 3 * x**3 and sp.diff(B, x) == x and sp.simplify(B - (x**2 - 1) / 2) == 0,
     "(1): A′ = 3x³, B′ = x y B = (x² − 1)/2")
dF = sp.diff(F, x)
V.ok(sp.expand(dF - (x**3 + x)) == 0, "(1): F′(x) = x³ + x (derivada del desarrollo de F)")
# derivada por la regla del producto, tal como se escribe en la Solución
prod = sp.diff(A, x) - 2 * x * B - x**2 * sp.diff(B, x)
V.ok(sp.expand(prod - dF) == 0 and sp.expand(prod - (3 * x**3 - (x**3 - x) - x**3)) == 0,
     "(1): A′ − 2xB − x²B′ = 3x³ − (x³ − x) − x³ = x³ + x")
# La clave oficial
V.clave([dF, R(-3, 4)])

# (2) crítico único, signo y mínimo global en ℝ
V.ok(sp.solve(dF, x) == [0] and sp.factor(dF) == x * (x**2 + 1)
     and sp.solveset(x**2 + 1 <= 0, x, domain=sp.S.Reals) == sp.S.EmptySet
     and dF.subs(x, -1) < 0 and dF.subs(x, 0) == 0 and dF.subs(x, 1) > 0,
     "(2): F′ = x(x² + 1), x² + 1 > 0 siempre; F′ < 0 en x < 0, F′(0) = 0, F′ > 0 en x > 0",
     en=("solucion", "$x^2 + 1 > 0$ para todo $x$"))
V.ok(sp.expand(sp.diff(A - x**2 * B, x) - dF) == 0 and sp.Poly(sp.expand(F), x).degree() == 4,
     "(2): F = A − x²B es derivable en ℝ (de hecho, un polinomio)",
     en=("solucion", "es derivable en $\\mathbb{R}$, y $F'$ solo se anula"))
Fmin = sp.minimum(sp.expand(F), x, sp.S.Reals)
V.ok(Fmin == R(-3, 4) and F.subs(x, 0) == R(-3, 4) and sp.limit(F, x, sp.oo) == sp.oo and sp.limit(F, x, -sp.oo) == sp.oo,
     "(2): el mínimo global de F en ℝ es −3/4, en x = 0 (F → ∞ en ambos extremos)")
F0 = sp.integrate(k.subs(x, 0), (t, 1, 0))
V.ok(F0 == R(-3, 4) and sp.integrate(3 * t**3, (t, 1, 0)) == R(-3, 4) and k.subs(x, 0) == 3 * t**3,
     "(2): F(0) = ∫₁⁰ (3t³ − 0²t) dt = ∫₁⁰ 3t³ dt = −3/4 (se calcula de la definición)",
     en=("solucion", "\\Ini{F(0)}{= \\int_1^0"))
# Comprobación de la Solución: F(1) = 0 y ∫₀¹ F′ = F(1) − F(0)
V.ok(sp.integrate(k.subs(x, 1), (t, 1, 1)) == 0 and F.subs(x, 1) == 0
     and sp.integrate(dF, (x, 0, 1)) == R(3, 4) == F.subs(x, 1) - F.subs(x, 0),
     "Comprobación: F(1) = 0 y ∫₀¹ (x³ + x) dx = 1/4 + 1/2 = 3/4 = F(1) − F(0)",
     en=("solucion", "Comprobación: $F(1) = \\int_1^1"))

# Figura de la solución: F(x) = x⁴/4 + x²/2 − 3/4, ventana x ∈ [−1.7, 1.7], y ∈ [−1.5, 3]
Fexp = sp.expand(F)
V.ok(sp.expand(Fexp - (x**4 / 4 + x**2 / 2 - R(3, 4))) == 0, "figura: la curva dibujada es F(x) = x⁴/4 + x²/2 − 3/4")
V.ok(Fexp.subs(x, 1) == 0 and Fexp.subs(x, -1) == 0 and sp.simplify(Fexp.subs(x, 0)) == R(-3, 4)
     and -1.5 < float(Fexp.subs(x, 1.7)) < 3 and -1.5 < float(Fexp.subs(x, -1.7)) < 3
     and sp.solve(sp.diff(Fexp, x), x) == [0],
     "figura: (±1, 0) y (0, −3/4) dentro de la ventana; F(±1.7) ≈ 2.78 < 3; único punto crítico en (0, −3/4)")
# El rótulo «y = F(x)» (centrado en (0, 2.3), ancho ≈ 1.7 u) cae dentro de la curva: F(0.85) < 2.05
V.ok(sp.nsolve(Fexp - 2, x, 1.5) > 1.3 and float(Fexp.subs(x, R(12, 10))) < 1.75,
     "figura: el rótulo F(x) en (0.14, 2) (ancho ≈ 1 u) queda dentro de la curva, que llega a y = 2 en x ≈ 1.55")
# rótulos de x = ±1 fuera de la curva: a la izquierda/derecha de los ceros, por debajo del eje, donde la curva ya está en y > −0.1
V.ok(float(Fexp.subs(x, R(106, 100))) > 0.1 and float(Fexp.subs(x, -R(106, 100))) > 0.1,
     "figura: en x = ±1.06 la curva ya queda sobre el eje x, de modo que los rótulos 1 y −1 (bajo el eje) no la tocan")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Regla de Leibniz y su aplicación a este integrando
kx = sp.diff(k, x)
V.ok(sp.expand(kx + 2 * x * t) == 0, "Leibniz: ∂k/∂x = −2xt",
     en=("solucion", "\\dfrac{\\partial k}{\\partial x}(x, t) = -2xt"))
V.ok(sp.expand(k.subs(t, x)) == 2 * x**3 and sp.integrate(kx, (t, 1, x)) == sp.expand(-x**3 + x)
     and sp.expand(k.subs(t, x) + sp.integrate(kx, (t, 1, x)) - dF) == 0,
     "Leibniz: k(x, x) = 2x³, ∫₁ˣ (−2xt) dt = −x³ + x y la suma es F′ = x³ + x",
     en=("solucion", "\\Ini{k(x, x)}{= 3x^3 - x^2 \\cdot x = 2x^3}"))
V.ok(sp.expand(sp.diff(A, x) - x**2 * sp.diff(B, x) - k.subs(t, x)) == 0
     and sp.expand(-2 * x * B - sp.integrate(kx, (t, 1, x))) == 0,
     "Leibniz = regla del producto: A′ − x²B′ = k(x, x) y −2xB = ∫ ∂k/∂x dt")

# La regla de Leibniz contra cuatro integrandos más y el caso separable g(t) + φ(x)q(t)
def leibniz_ok(kern, a0):
    Fk = sp.Integral(kern, (t, a0, x))
    izq = sp.diff(Fk, x).doit()
    der = kern.subs(t, x) + sp.Integral(sp.diff(kern, x), (t, a0, x)).doit()
    return sp.simplify(izq - der) == 0


nucleos = [(sp.exp(x * t), 0), (sp.sin(x * t), 1), (t**2 + x**2 * t**3, -1), ((x - t) * sp.cos(t), 0)]
V.ok(all(leibniz_ok(kern, a0) for kern, a0 in nucleos),
     "Leibniz: F′ = k(x, x) + ∫ ∂k/∂x dt para e^{xt}, sin(xt), t² + x²t³ y (x − t)cos t")
perfil = 1 + t**2
integral_lineal = sp.integrate((x - t) * perfil, (t, 0, x))
integral_cuadratica = sp.integrate((x - t)**2 * perfil, (t, 0, x))
perfil_x = perfil.subs(t, x)
V.ok(sp.simplify(sp.diff(integral_lineal, x, 2) - perfil_x) == 0
     and sp.simplify(sp.diff(integral_cuadratica, x, 2) - perfil_x) != 0
     and sp.simplify(sp.diff(integral_cuadratica, x, 3) - 2 * perfil_x) == 0,
     "transferencia: dos derivadas recuperan f con el factor x − t. Con (x − t)² se necesitan tres y dividir entre 2")
g_, q_, ph_ = sp.Function("g"), sp.Function("q"), sp.Function("phi")
G_ = sp.Integral(g_(t) + ph_(x) * q_(t), (t, a, x))
izq = sp.diff(G_, x).doit()
der = (g_(x) + ph_(x) * q_(x)) + sp.Integral(sp.diff(ph_(x), x) * q_(t), (t, a, x))
V.ok(sp.simplify(izq.doit() - der.doit()) == 0 or sp.expand(izq - der).doit() == 0,
     "Regla 1 de «Lo que te llevas»: para k = g(t) + φ(x)q(t), F′ = k(x, x) + ∫ φ′(x)q(t) dt (= derivar el producto)")
# Sin la hipótesis de continuidad de la derivada parcial la regla puede fallar (ejemplo estándar)
# k(x, t) = x³/t²·e^{−x²/t} integrado de 0 a 1 no se usa: basta señalar que la herramienta pide k y ∂k/∂x continuas.

# 2.2 De dónde sale el segundo sumando (paso a paso)
Fh = F.subs(x, x + h)
primero = sp.integrate(3 * t**3 - (x + h)**2 * t, (t, x, x + h))
segundo = sp.integrate(x**2 * t - (x + h)**2 * t, (t, 1, x))
V.ok(sp.expand(Fh - F - primero - segundo) == 0,
     "separación: F(x + h) − F(x) = ∫ₓ^{x+h}(3t³ − (x + h)²t)dt + ∫₁ˣ(x²t − (x + h)²t)dt",
     en=("solucion", "F(x + h) - F(x) &= \\int_x^{x+h} k(x + h, t)"))
V.ok(sp.expand(F.subs(x, x + h) - sp.integrate(k.subs(x, x + h), (t, 1, x + h))) == 0
     and sp.expand(sp.integrate(k.subs(x, x + h), (t, 1, x)) + sp.integrate(k.subs(x, x + h), (t, x, x + h))
                   - sp.integrate(k.subs(x, x + h), (t, 1, x + h))) == 0
     and sp.expand((k.subs(x, x + h) - k) + (2 * x * h + h**2) * t) == 0,
     "separación: F(x + h) = ∫₁ˣ k(x + h, t)dt + ∫ₓ^{x+h} k(x + h, t)dt y r(t) = k(x + h, t) − k(x, t) = −(2xh + h²)t",
     en=[("solucion", "\\Sig{= \\int_1^x k(x + h, t)\\,dt"), ("solucion", "\\Ini{r(t)}{= k(x + h, t)")])
lim1 = sp.limit(primero / h, h, 0)
lim2_antes = sp.simplify(segundo / h)
V.ok(sp.simplify(lim1 - 2 * x**3) == 0,
     "separación: lím (1/h) ∫ₓ^{x+h}(3t³ − (x + h)²t)dt = 3x³ − x²·x = 2x³",
     en=("solucion", "\\lim_{h \\to 0}\\dfrac{1}{h}\\int_x^{x+h}"))
V.ok(sp.simplify(lim2_antes + (2 * x + h) * (x**2 - 1) / 2) == 0,
     "separación: (1/h) ∫₁ˣ(x²t − (x + h)²t)dt = −(2x + h)(x² − 1)/2")
V.ok(sp.limit(lim2_antes, h, 0) == sp.expand(-x**3 + x) and sp.expand(-x * (x**2 - 1) - (-x**3 + x)) == 0,
     "separación: el límite del segundo sumando es −x(x² − 1) = −x³ + x",
     en=("solucion", "\\to -x^3 + x"))
V.ok(sp.limit((Fh - F) / h, h, 0) == dF and sp.expand(lim1 + sp.limit(lim2_antes, h, 0) - dF) == 0,
     "separación: F′(x) = lím (F(x + h) − F(x))/h = 2x³ + (−x³ + x) = x³ + x",
     en=[("solucion", "\\Ini{F'(x)}{= \\lim_{h \\to 0}"), ("solucion", "\\Sig{= 2x^3 + (-x^3 + x) = x^3 + x}")])

# 2.3 Convexidad
V.ok(sp.diff(F, x, 2) == 3 * x**2 + 1 and sp.solveset(3 * x**2 + 1 <= 0, x, domain=sp.S.Reals) == sp.S.EmptySet,
     "convexidad: F″(x) = 3x² + 1 > 0 en ℝ")

# 2.4 Método directo
prim = 3 * t**4 / 4 - x**2 * t**2 / 2
V.ok(sp.diff(prim, t) == k and sp.expand((prim.subs(t, x) - prim.subs(t, 1)) - F) == 0,
     "método directo: 3t⁴/4 − x²t²/2 es primitiva de 3t³ − x²t en t y evaluada de 1 a x da F(x)")
V.ok(sp.expand(sp.Rational(3, 4) * x**4 - x**4 / 2 - (R(3, 4) - x**2 / 2) - (x**4 / 4 + x**2 / 2 - R(3, 4))) == 0
     and (R(1, 4) + R(1, 2) - R(3, 4)) == 0,
     "método directo: (3x⁴/4 − x⁴/2) − (3/4 − x²/2) = x⁴/4 + x²/2 − 3/4 y F(1) = 1/4 + 1/2 − 3/4 = 0",
     en=[("solucion", "Comprobación: $F(1) = \\frac{1}{4}"),
         ("solucion", "\\Sig{= \\left(\\dfrac{3x^4}{4} - \\dfrac{x^4}{2}\\right)")])

# 2.5 Método general: x e^{-t²}
Hx = x * sp.integrate(sp.exp(-t**2), (t, 0, x))
dH = sp.diff(Hx, x)
V.ok(sp.simplify(dH - (sp.integrate(sp.exp(-t**2), (t, 0, x)) + x * sp.exp(-x**2))) == 0,
     "método general: H(x) = ∫₀ˣ x e^{−t²} dt tiene H′ = ∫₀ˣ e^{−t²} dt + x e^{−x²}; la primitiva de e^{−t²} usa erf (no elemental)")
V.ok(sp.integrate(sp.exp(-t**2), t).has(sp.erf), "método general: ∫ e^{−t²} dt se expresa con erf, no con funciones elementales")

# 2.6 Problemas con la misma idea (solo la idea; contrastados con su clave y su enunciado)
e13, e18 = filas["B2013-2"]["enunciado"], filas["B2018-3"]["enunciado"]
V.ok(r"\int_a^x f(t)dt" in e13 and "x^3 - 2x^2 + x - a" in e13 and filas["B2013-2"]["clave"].split(" | ")[0] == "2",
     "cita B2013-2: F(x) = ∫ₐˣ f(t)dt = x³ − 2x² + x − a, con integrando f(t) sin x (se da la expresión de la integral)")
V.ok(r"\int_{0}^{x} \dfrac{1}{1 + t^{2}}" in e18 and r"g(x) = f\!\left(\dfrac{1}{x}\right)" in e18
     and filas["B2018-3"]["clave"].split(" | ")[0] == r"\dfrac{1}{1+x^{2}}",
     "cita B2018-3: f(x) = ∫₀ˣ 1/(1 + t²) dt, integrando sin x, y g(x) = f(1/x) (límite compuesto, regla de la cadena)")
V.ok(len(set(re.findall(r"\\VerProblema\{(B[\d-]+)\}", (V.carpeta / "solucion.tex").read_text(encoding="utf-8")))) == 2,
     "citas: la Solución remite solo a B2013-2 y B2018-3")
cal = (RAIZ / "contenido" / "herramientas")
V.ok(r"\VerProblema{B2008-3}" in (cal / "CAL.EXTR" / "herramienta.tex").read_text(encoding="utf-8")
     and r"\int_0^x (x - t)\,dt" in (cal / "CAL.TFC" / "herramienta.tex").read_text(encoding="utf-8")
     and "Leibniz" in (cal / "CAL.TFC" / "herramienta.tex").read_text(encoding="utf-8"),
     "coherencia: CAL.EXTR remite al problema por su único crítico. CAL.TFC da un ejemplo con x dentro del integrando y la regla de Leibniz")

# =============================================================================================
# 3. Trampa
# =============================================================================================
k_xx = k.subs(t, x)
F_mal = sp.integrate(2 * x**3, x)
cte = -F_mal.subs(x, 1)
F_mal = F_mal + cte
V.ok(k_xx == 2 * x**3 and sp.solve(2 * x**3, x) == [0] and F_mal == x**4 / 2 - R(1, 2) and F_mal.subs(x, 0) == R(-1, 2),
     "Trampa: evaluar en t = x da 2x³; con F(1) = 0 resulta F = x⁴/2 − 1/2 y un «mínimo» −1/2 en x = 0")
V.ok(sp.expand(sp.diff(Fexp, x) - 2 * x**3 - (-x**3 + x)) == 0 and sp.simplify(sp.integrate(kx, (t, 1, x)) - (-x**3 + x)) == 0,
     "Trampa: lo omitido es el segundo sumando −x³ + x")
V.ok(sp.solve(2 * x**3, x) == [0] and sp.solve(dF, x) == [0] and (2 * x**3).subs(x, -1) < 0 < (2 * x**3).subs(x, 1)
     and dF.subs(x, -1) < 0 < dF.subs(x, 1),
     "Trampa: 2x³ y x³ + x tienen el mismo cero (x = 0) y el mismo signo (el de x)")
V.ok(sp.integrate(2 * x**3, (x, 0, 1)) == R(1, 2) and sp.integrate(dF, (x, 0, 1)) == R(3, 4)
     and F.subs(x, 1) == 0 and F.subs(x, 0) == R(-3, 4) and R(1, 2) != R(3, 4),
     "Trampa, comprobación: F(1) − F(0) = 3/4 = ∫₀¹ (x³ + x) dx, y la candidata 2x³ da ∫₀¹ 2x³ dx = 1/2")
V.ok(F_mal.subs(x, 0) != F.subs(x, 0), "Trampa: el mínimo falso −1/2 contradice F(0) = −3/4 de la definición")

# =============================================================================================
# 4. «Lo que te llevas» (hipótesis y contraejemplos de las reglas)
# =============================================================================================
# Regla 2: sin «F′ solo se anula en c» (o sin cambio de signo) el mínimo global puede no estar en c
f_c = x**3 - 3 * x
V.ok(sp.solve(sp.diff(f_c, x), x) == [-1, 1] and f_c.subs(x, 1) == -2 and f_c.subs(x, -3) == -18 < f_c.subs(x, 1),
     "regla 2, contraejemplo sin «F′ solo se anula en c»: x³ − 3x cambia de − a + en 1 pero f(1) = −2 no es el mínimo global en (−3, 3), donde f(−3) = −18")
V.ok(sp.diff(x**3, x).subs(x, 0) == 0 and sp.diff(x**3, x).subs(x, -1) > 0 < sp.diff(x**3, x).subs(x, 1),
     "regla 2, contraejemplo sin cambio de signo: x³ tiene un único cero de la derivada, en 0, y no es extremo")
# Regla 3: Barrow exige F′ continua; ejemplo de derivada discontinua (no aplicable a F de esta clase)
V.ok(sp.integrate(sp.diff(x**3 - 3 * x, x), (x, 0, 2)) == (x**3 - 3 * x).subs(x, 2) - (x**3 - 3 * x).subs(x, 0),
     "regla 3: ∫_c^b F′ = F(b) − F(c) en un caso con F′ continua (x³ − 3x)")

# =============================================================================================
# 5. Enunciado fiel
# =============================================================================================
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$").replace("\\,", "")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 2 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 2,
     "enunciado y traducción: 2 casillas ① y ② en el orden de la clave")

# =============================================================================================
# 6. Prácticas y sus soluciones
# =============================================================================================
claves_citadas = {i: filas[i]["clave"] for i in ("B2008-3", "B2013-2", "B2018-3")}
# --- Gemela: F(x) = ∫₂ˣ (4t³ − x²t) dt  (mismo esqueleto; límite inferior a ≠ 0 y t³ con coeficiente m = 4 > 2)
Fg = integral_F(2, 4 * t**3 - x**2 * t)
Ag, Bg = sp.integrate(4 * t**3, (t, 2, x)), sp.integrate(t, (t, 2, x))
dFg = sp.diff(Fg, x)
V.ok(sp.expand(Fg - (Ag - x**2 * Bg)) == 0 and sp.simplify(Bg - (x**2 - 4) / 2) == 0
     and sp.expand(Ag.diff(x) - 2 * x * Bg - x**2 * Bg.diff(x) - dFg) == 0,
     "gemela: F = A − x²B, B = (x² − 4)/2 y A′ − 2xB − x²B′ = F′")
V.ok(sp.expand(dFg - (2 * x**3 + 4 * x)) == 0 and sp.factor(dFg) == 2 * x * (x**2 + 2)
     and sp.solve(dFg, x) == [0] and sp.solveset(x**2 + 2 <= 0, x, domain=sp.S.Reals) == sp.S.EmptySet,
     "gemela: F′ = 2x³ + 4x = 2x(x² + 2), único cero x = 0 y x² + 2 > 0",
     en=("respuestas", "F'(x) = 2x\\,(x^2 + 2)"))
V.ok(sp.minimum(sp.expand(Fg), x, sp.S.Reals) == -16 and Fg.subs(x, 0) == -16 == sp.integrate(4 * t**3, (t, 2, 0))
     and sp.integrate(4 * t**3, t) == t**4,
     "gemela: F(0) = ∫₂⁰ 4t³ dt = [t⁴]₂⁰ = −16, el mínimo global",
     en=("respuestas", "\\Ini{F(0)}{= \\int_2^0 4t^3"))
V.ok(Fg.subs(x, 2) == 0 and sp.integrate(dFg, (x, 0, 2)) == 16 == Fg.subs(x, 2) - Fg.subs(x, 0),
     "gemela, comprobación: F(2) = 0 y ∫₀² (2x³ + 4x) dx = 8 + 8 = 16 = F(2) − F(0)",
     en=("respuestas", "Comprobación: $F(2) = \\int_2^2 (4t^3 - 4t)\\,dt = 0$"))
V.ok(sp.expand(4 * x**3 - x**2 * x) == 3 * x**3 and sp.expand(-2 * x * Bg) == sp.expand(-x**3 + 4 * x)
     and sp.expand(3 * x**3 + (-x**3 + 4 * x) - dFg) == 0,
     "gemela, «Si se obtuvo 3x³»: es el integrando en t = x; falta −2xB = −x³ + 4x")
V.ok(dFg != dF and sp.minimum(sp.expand(Fg), x, sp.S.Reals) != R(-3, 4),
     "gemela: la respuesta (2x³ + 4x, −16) no coincide con la del oficial (x³ + x, −3/4)")

# --- Variación: F(x) = ∫ₐˣ (3t³ − x²t) dt, a > 0; mínimo −12
Fv = integral_F(a, k)
Av, Bv = sp.integrate(3 * t**3, (t, a, x)), sp.integrate(t, (t, a, x))
dFv = sp.diff(Fv, x)
V.ok(sp.expand(Fv - (Av - x**2 * Bv)) == 0 and sp.simplify(Bv - (x**2 - a**2) / 2) == 0
     and sp.expand(Av.diff(x) - 2 * x * Bv - x**2 * Bv.diff(x) - dFv) == 0 and sp.expand(dFv - (x**3 + a**2 * x)) == 0,
     "variación: F = A − x²B, B = (x² − a²)/2 y F′ = x³ + a²x",
     en=("respuestas", "$F(x) = A(x) - x^2\\,B(x)$, con"))
ap = sp.Symbol("ap", positive=True)
dFv_p = dFv.subs(a, ap)
V.ok(sp.factor(dFv_p) == x * (x**2 + ap**2) and sp.solve(dFv_p, x) == [0]
     and sp.solveset(x**2 + ap**2 <= 0, x, domain=sp.S.Reals) == sp.S.EmptySet,
     "variación: con a > 0, F′ = x(x² + a²) solo se anula en x = 0 y x² + a² > 0",
     en=("respuestas", "x\\,(x^2 + a^2)$: con $a > 0$"))
V.ok(sp.simplify(Fv.subs(x, 0) + 3 * a**4 / 4) == 0 and sp.integrate(3 * t**3, (t, a, 0)) == -3 * a**4 / 4,
     "variación: F(0) = ∫ₐ⁰ 3t³ dt = −3a⁴/4 (por ser crítico único, es el mínimo global)")
V.ok(sorted(sp.solve(sp.Eq(-3 * a**4 / 4, -12), a)) == [-2, 2]
     and [r for r in sp.solve(sp.Eq(-3 * a**4 / 4, -12), a) if r > 0] == [2]
     and sp.factor(a**4 - 16) == (a - 2) * (a + 2) * (a**2 + 4),
     "variación: −3a⁴/4 = −12 ⇔ a⁴ = 16, a² = 4 y, con a > 0, a = 2 (única solución)",
     en=[("respuestas", "a^4 - 16 = (a^2 - 4)(a^2 + 4)"), ("respuestas", "-\\frac{3a^4}{4} = -12 \\iff a^4 = 16")])
Fv2 = sp.expand(Fv.subs(a, 2))
V.ok(sp.expand(Fv2 - (x**4 / 4 + 2 * x**2 - 12)) == 0 and Fv2.subs(x, 2) == 0 and sp.minimum(Fv2, x, sp.S.Reals) == -12,
     "variación, comprobación con a = 2: F = x⁴/4 + 2x² − 12, F(2) = 0 y mínimo −12",
     en=("respuestas", "x^4}{4} + 2x^2 - 12"))
V.ok(sp.expand(dFv.subs(a, 2) - dF) != 0 and dFv.subs(a, 1) == dF,
     "variación: con a = 1 se recupera el oficial (F′ = x³ + x); la respuesta pedida, a = 2, es distinta")

# --- Transferencia: ∫₀ˣ (x − t) f(t) dt = x⁴ − 2x³
P = x**4 - 2 * x**3
f_sol = sp.diff(P, x, 2)
fl = sp.Lambda(x, 12 * x**2 - 12 * x)
V.confirmar("respuestas", "f", fl)
V.ok(sp.expand(f_sol - (12 * x**2 - 12 * x)) == 0 and sp.diff(P, x) == 4 * x**3 - 6 * x**2,
     "transferencia: P = x⁴ − 2x³, P′ = 4x³ − 6x², P″ = 12x² − 12x")
V.ok(P.subs(x, 0) == 0 and sp.diff(P, x).subs(x, 0) == 0,
     "transferencia: compatibilidad G(0) = 0 y G′(0) = 0 (la ecuación admite solución)")
V.ok(sp.expand(sp.integrate((x - t) * (12 * t**2 - 12 * t), (t, 0, x)) - P) == 0,
     "transferencia: f = 12t² − 12t satisface ∫₀ˣ (x − t) f(t) dt = x⁴ − 2x³",
     en=("respuestas", "Comprobación: $\\int_0^x (x - t)(12t^2 - 12t)"))
V.ok(sp.integrate(12 * t**2 - 12 * t, (t, 0, 2)) == 8 == (4 * x**3 - 6 * x**2).subs(x, 2) == 4 * 2**3 - 6 * 2**2,
     "transferencia: ∫₀² f = 8 = P′(2) = 4·2³ − 6·2²",
     en=("respuestas", "\\int_0^2 f(t)\\,dt = 4 \\cdot 2^3"))
# Unicidad: la ecuación para f continua equivale a G(x) = P(x); derivando dos veces solo queda f = P″
fg = sp.Function("f")
Gx = x * sp.Integral(fg(t), (t, 0, x)) - sp.Integral(t * fg(t), (t, 0, x))
V.ok(sp.simplify(sp.diff(Gx, x).doit() - sp.Integral(fg(t), (t, 0, x))) == 0 and sp.diff(sp.Integral(fg(t), (t, 0, x)), x).doit() == fg(x),
     "transferencia: (x∫₀ˣ f − ∫₀ˣ t f)′ = ∫₀ˣ f y (∫₀ˣ f)′ = f(x); la solución continua es única",
     en=[("respuestas", "\\int_0^x f(t)\\,dt + x\\,f(x) - x\\,f(x)"), ("respuestas", "\\M{f(x) = 12x^2 - 12x}")])
V.ok(sp.expand(sp.integrate((x - t) * (12 * t**2 - 12 * t), (t, 0, x))) == sp.expand(P)
     and [r for r in sp.solve(12 * x**2 - 12 * x - 0, x)] == [0, 1],
     "transferencia: f(0) = f(1) = 0 y f es continua (polinomio)")
V.ok(sp.expand(4 * x**3 - 6 * x**2) != sp.expand(12 * x**2 - 12 * x),
     "transferencia, «Si se obtuvo f = 4x³ − 6x²»: es ∫₀ˣ f, no f")
# Ninguna respuesta de práctica coincide con la clave de un oficial citado
V.ok(not any(s in "".join(claves_citadas.values()).replace(" ", "")
             for s in ("2x^3+4x", "-16", "12x^2-12x", "x^3+a^2x")),
     "las respuestas de las prácticas no coinciden con las claves de B2008-3, B2013-2 y B2018-3")

# --- Combinada (CAL.TFC + CAL.INTABS): F(x) = ∫₀³ |t − x| dt, con x dentro del integrando
CB = "respuestas:combinada"


def F_abs(xv):
    """F(x) = ∫₀³ |t − x| dt para un x numérico, calculada por SymPy con el valor absoluto (sin fórmulas por tramos)."""
    return sp.integrate(sp.Abs(t - xv), (t, 0, 3))


F_izq, F_cen, F_der = R(9, 2) - 3 * x, x**2 - 3 * x + R(9, 2), 3 * x - R(9, 2)
V.ok(all(F_abs(xv) == F_izq.subs(x, xv) and min(tv - xv for tv in (0, R(3, 2), 3)) >= 0 for xv in (R(-7), R(-3, 2), R(-1, 10), 0))
     and sp.expand(sp.integrate(t - x, (t, 0, 3)) - F_izq) == 0 and F_abs(1) != F_izq.subs(x, 1),
     "combinada (1): si x ≤ 0, t − x ≥ 0 en [0, 3] y F(x) = ∫₀³ (t − x) dt = 9/2 − 3x (contra ∫|t − x| de SymPy en cuatro valores); en x = 1 esa fórmula ya no vale",
     en=(CB, r"(1) Si $x \le 0$, entonces"))
V.ok(all(F_abs(xv) == F_der.subs(x, xv) and max(tv - xv for tv in (0, R(3, 2), 3)) <= 0 for xv in (3, R(7, 2), 5, 11))
     and sp.expand(sp.integrate(x - t, (t, 0, 3)) - F_der) == 0 and F_abs(1) != F_der.subs(x, 1),
     "combinada (1): si x ≥ 3, t − x ≤ 0 en [0, 3] y F(x) = ∫₀³ (x − t) dt = 3x − 9/2 (contra ∫|t − x| de SymPy en cuatro valores); en x = 1 esa fórmula ya no vale",
     en=(CB, r"Si $x \ge 3$, entonces"))
V.ok(all(F_abs(xv) == sp.integrate(xv - t, (t, 0, xv)) + sp.integrate(t - xv, (t, xv, 3)) == F_cen.subs(x, xv) for xv in (0, R(1, 3), R(3, 2), R(5, 2), 3))
     and all(sp.solve_univariate_inequality(t - xv < 0, t, relational=False).intersect(sp.Interval(0, 3)) == sp.Interval.Ropen(0, xv) for xv in (R(1, 3), R(3, 2), R(5, 2))),
     "combinada (1): si 0 ≤ x ≤ 3, ∫₀³ |t − x| dt = ∫₀ˣ (x − t) dt + ∫ₓ³ (t − x) dt (cinco valores de x, con el valor absoluto de SymPy)",
     en=(CB, r"Si $0 \le x \le 3$, el signo de $t - x$ cambia"))
V.ok(sp.expand(sp.integrate(x - t, (t, 0, x)) - x**2 / 2) == 0 and sp.expand(x * x - x**2 / 2 - x**2 / 2) == 0
     and sp.integrate(x * t - t**2 / 2, t) == x * t**2 / 2 - t**3 / 6 and sp.diff(x * t - t**2 / 2, t) == x - t,
     "combinada (1): ∫₀ˣ (x − t) dt = [xt − t²/2]₀ˣ = x² − x²/2 = x²/2 (la primitiva en t deriva en x − t)",
     en=(CB, r"\Ini{\int_0^x (x - t)\,dt}"))
V.ok(sp.expand(sp.integrate(t - x, (t, x, 3)) - (3 - x)**2 / 2) == 0 and sp.diff(t**2 / 2 - x * t, t) == t - x
     and sp.expand((R(9, 2) - 3 * x) - (-x**2 / 2) - (3 - x)**2 / 2) == 0
     and (t**2 / 2 - x * t).subs(t, 3) == R(9, 2) - 3 * x and (t**2 / 2 - x * t).subs(t, x) == -x**2 / 2,
     "combinada (1): ∫ₓ³ (t − x) dt = [t²/2 − xt]ₓ³ = (9/2 − 3x) − (−x²/2) = (3 − x)²/2",
     en=(CB, r"\Ini{\int_x^3 (t - x)\,dt}"))
V.ok(sp.expand(x**2 / 2 + (3 - x)**2 / 2 - F_cen) == 0 and all(F_abs(xv) == F_cen.subs(x, xv) for xv in (0, R(1, 4), R(3, 2), R(11, 4), 3)),
     "combinada (1): x²/2 + (3 − x)²/2 = x² − 3x + 9/2 = F(x) en [0, 3] (contra ∫|t − x| de SymPy)",
     en=(CB, r"\M{F(x) = \dfrac{x^2}{2} + \dfrac{(3 - x)^2}{2} = x^2 - 3x + \dfrac{9}{2}}"))
V.ok(F_izq.subs(x, 0) == F_cen.subs(x, 0) == F_abs(0) == R(9, 2) and F_cen.subs(x, 3) == F_der.subs(x, 3) == F_abs(3) == R(9, 2)
     and 9 - 9 + R(9, 2) == R(9, 2) and 3 * 3 - R(9, 2) == R(9, 2),
     "combinada (1), comprobación: las tres expresiones valen 9/2 en x = 0 y en x = 3 (F es continua)",
     en=(CB, r"Comprobación en los empalmes"))
V.ok(sp.diff(F_izq, x) == -3 and sp.diff(F_der, x) == 3 and (F_abs(R(-19, 10)) - F_abs(R(-21, 10))) / R(2, 10) == -3
     and (F_abs(R(51, 10)) - F_abs(R(49, 10))) / R(2, 10) == 3,
     "combinada (2): F′ = −3 si x < 0 y F′ = 3 si x > 3 (derivadas de las dos rectas; y cocientes centrados exactos de ∫|t − x| en x = −2 y x = 5)",
     en=(CB, r"(2) Si $x < 0$"))
V.ok(sp.diff(F_cen, x) == 2 * x - 3 and (F_abs(R(11, 10)) - F_abs(R(9, 10))) / R(2, 10) == -1 == (2 * 1 - 3)
     and (F_abs(R(21, 10)) - F_abs(R(19, 10))) / R(2, 10) == 1 == (2 * 2 - 3),
     "combinada (2): F′ = 2x − 3 si 0 < x < 3 (cocientes centrados exactos de ∫|t − x| en x = 1 y x = 2)",
     en=(CB, r"Si $0 < x < 3$, \M{F'(x) = 2x - 3}"))
V.ok(sp.expand(x * sp.integrate(1, (t, 0, x)) - sp.integrate(t, (t, 0, x)) + sp.integrate(t, (t, x, 3)) - x * sp.integrate(1, (t, x, 3)) - F_cen) == 0
     and sp.expand(sp.integrate(x - t, (t, 0, x)) + sp.integrate(t - x, (t, x, 3)) - F_cen) == 0,
     "combinada (2): F(x) = x∫₀ˣ dt − ∫₀ˣ t dt + ∫ₓ³ t dt − x∫ₓ³ dt = x² − 3x + 9/2 (se saca la x de cada integral)",
     en=(CB, r"Con el teorema fundamental, para $0 \le x \le 3$"))
dterm = [sp.diff(x * sp.Integral(1, (t, 0, x)), x).doit(), sp.diff(-sp.Integral(t, (t, 0, x)), x).doit(),
         sp.diff(sp.Integral(t, (t, x, 3)), x).doit(), sp.diff(-x * sp.Integral(1, (t, x, 3)), x).doit()]
V.ok(sp.expand(dterm[0] - (x + x)) == 0 and sp.expand(dterm[1] + x) == 0 and sp.expand(dterm[2] + x) == 0
     and sp.expand(dterm[3].doit() + ((3 - x) - x)) == 0 and sp.expand(sum(dterm).doit() - (2 * x - 3)) == 0
     and sp.expand((x + x) - x - x - ((3 - x) - x) - (2 * x - 3)) == 0,
     "combinada (2): derivando con el teorema fundamental y la regla del producto, (x + x) − x − x − ((3 − x) − x) = 2x − 3 (cada sumando derivado por SymPy)",
     en=(CB, r"\Ini{F'(x)}{= (x + x) - x - x"))
V.ok(sp.diff(F_izq, x).subs(x, 0) == -3 and sp.diff(F_cen, x).subs(x, 0) == -3 and sp.diff(F_cen, x).subs(x, 3) == 3 and sp.diff(F_der, x).subs(x, 3) == 3
     and all(abs((F_abs(s_ * R(1, 1000)) - F_abs(0)) / (s_ * R(1, 1000)) + 3) < R(1, 100) for s_ in (-1, 1))
     and all(abs((F_abs(3 + s_ * R(1, 1000)) - F_abs(3)) / (s_ * R(1, 1000)) - 3) < R(1, 100) for s_ in (-1, 1)),
     "combinada (2): en x = 0 las dos derivadas laterales valen −3 y en x = 3 valen 3 (por las fórmulas y por los cocientes de ∫|t − x| con incremento ±1/1000): F es derivable en ambos puntos",
     en=(CB, r"En $x = 0$ la derivada izquierda es"))
V.ok(sp.solve(sp.Eq(sp.diff(F_cen, x), 0), x) == [R(3, 2)] and sp.diff(F_izq, x) < 0 and sp.diff(F_der, x) > 0
     and sp.solve_univariate_inequality(2 * x - 3 < 0, x, relational=False) == sp.Interval.open(-sp.oo, R(3, 2))
     and sp.solve_univariate_inequality(2 * x - 3 > 0, x, relational=False) == sp.Interval.open(R(3, 2), sp.oo),
     "combinada (3): F′ = −3 < 0 si x < 0, F′ = 2x − 3 es negativa en (0, 3/2) y positiva en (3/2, 3), y F′ = 3 > 0 si x > 3",
     en=(CB, r"(3) $F'(x) = -3 < 0$ si $x < 0$"))
grilla = [R(k, 8) for k in range(-40, 81)]
V.ok(F_abs(R(3, 2)) == R(9, 4) == F_cen.subs(x, R(3, 2)) and all(F_abs(gv) >= R(9, 4) for gv in grilla) and all(F_abs(gv) > R(9, 4) for gv in grilla if gv != R(3, 2))
     and sp.minimum(F_cen, x, sp.Interval(0, 3)) == R(9, 4) and F_izq.subs(x, 0) > R(9, 4) and F_der.subs(x, 3) > R(9, 4),
     "combinada (3): F(3/2) = 9/4 es el mínimo global (∫|t − x| de SymPy en 121 valores de x entre −5 y 10; el mínimo del tramo central es 9/4 y los otros tramos valen al menos 9/2)",
     en=(CB, r"Luego $F$ decrece hasta"))
V.ok(sp.expand(x**2 + (3 - x)**2 - R(9, 2) - 2 * (x - R(3, 2))**2) == 0 and sp.expand((x**2 + (3 - x)**2) / 2 - F_cen) == 0
     and R(9, 8) + R(9, 8) == R(9, 4),
     "combinada (3), comprobación: x² + (3 − x)² − 9/2 = 2(x − 3/2)² ≥ 0 y F(3/2) = 9/8 + 9/8 = 9/4",
     en=(CB, r"Comprobación: $F(x) = \dfrac{x^2 + (3 - x)^2}{2}$"))
V.ok(F_abs(4) == sp.integrate(4 - t, (t, 0, 3)) == R(15, 2) and F_cen.subs(x, 4) == R(17, 2) and F_abs(4) != F_cen.subs(x, 4),
     "combinada, «Si se obtuvo F(x) = x² − 3x + 9/2 para todo x»: en x = 4 da 17/2 y F(4) = ∫₀³ (4 − t) dt = 15/2")
V.ok(F_cen.subs(x, 0) == R(9, 2) and F_cen.subs(x, R(3, 2)) == R(9, 4) and F_cen.subs(x, 0) != F_cen.subs(x, R(3, 2)) and sp.diff(F_cen, x) != 0,
     "combinada, «Si se obtuvo F′(x) = 0»: F(0) = 9/2 ≠ F(3/2) = 9/4, de modo que F no es constante")
V.ok(F_abs(R(3, 2)) == R(9, 4) and all(sp.N(F_abs(R(3, 2) + s_)) > sp.N(R(9, 4)) for s_ in (R(-1, 10), R(1, 10))),
     "combinada: la respuesta (mínimo 9/4 en x = 3/2) no coincide con la de este oficial (F′ = x³ + x, mínimo −3/4)")
# Ninguna clave de oficial de 2 casillas coincide con (mínimo, x) = (9/4, 3/2) ni con (3/2, 9/4)
import latexsym as L  # noqa: E402


def _num(cadena):
    try:
        return float(sp.N(L.a_sympy(cadena, {})))
    except Exception:
        return None


coinciden = [fid for fid, fila in filas.items()
             if len(fila["clave"].split(" | ")) == 2
             and any(all(vv is not None and abs(vv - ww) < 1e-9 for vv, ww in zip([_num(c.strip()) for c in fila["clave"].split(" | ")], par))
                     for par in ((9 / 4, 3 / 2), (3 / 2, 9 / 4)))]
V.ok(not coinciden, "combinada: (9/4, 3/2) no es la clave de ningún oficial de 2 casillas" + (f" (coincide con {coinciden})" if coinciden else ""))

V.fin()
