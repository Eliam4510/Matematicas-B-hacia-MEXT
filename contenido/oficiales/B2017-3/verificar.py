"""Verificación de MEXT 2017 · Sección 3 (B2017-3).

Comprueba: la sección por z = t (cuadrado de lado 2a, a = √(r² − t²)) leyendo los intervalos con SymPy;
el volumen por una integral triple en otro orden (independiente de la Solución) y por Monte Carlo con
semilla fija; la Discusión (cambio de escala, variante elíptica, esfera inscrita y Cavalieri, cota, regla
de Simpson y su contraejemplo); la Trampa; las hipótesis de «Lo que te llevas»; las coordenadas de las
dos figuras; las citas a otros problemas y las tres prácticas con sus respuestas.

Uso:  python contenido/oficiales/B2017-3/verificar.py
"""
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
r, t, a, b, x, y, z, w, u, p, q = V.simbolos("r t a b x y z w u p q")
rp = sp.Symbol("rho", positive=True)      # radio positivo para las integrales
xp = sp.Symbol("xi", positive=True)
R = sp.Rational
CARP = Path(__file__).parent


def intervalo(ineq, var):
    """Conjunto de soluciones de una desigualdad en una variable, calculado con SymPy."""
    return sp.solve_univariate_inequality(ineq, var, relational=False)


def monte_carlo(dentro, caja, n, semilla):
    """Volumen aproximado de la región {dentro(x, y, z)} dentro de una caja ((x0, x1), (y0, y1), (z0, z1))."""
    random.seed(semilla)
    k = 0
    for _ in range(n):
        if dentro(*(random.uniform(lo, hi) for lo, hi in caja)):
            k += 1
    vol_caja = 1.0
    for lo, hi in caja:
        vol_caja *= hi - lo
    return vol_caja * k / n


# =============================================================================================
# 0. Clave oficial y enunciado fiel
# =============================================================================================
S_t = 4 * (r**2 - t**2)
V_total = R(16, 3) * r**3
V.clave([S_t, V_total])

V.enunciado_difiere("el CSV conserva las etiquetas (1)-(2) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (CARP / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 2 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 2,
     "enunciado y traducción: 2 casillas ① y ② en el orden de la clave")

# =============================================================================================
# 1. Solución, inciso (1): sección por z = t
# =============================================================================================
a_ = sp.sqrt(r**2 - t**2)
V.confirmar("solucion", "a", a_)
V.ok(sp.expand((x**2 + t**2 - r**2) - (x**2 - (r**2 - t**2))) == 0
     and sp.expand((y**2 + t**2 - r**2) - (y**2 - (r**2 - t**2))) == 0
     and sp.expand(r**2 - t**2 - (r - t) * (r + t)) == 0
     and all(rr**2 - tt**2 >= 0 for rr in (1, 2, R(5, 2)) for tt in (-rr, -R(1, 2), 0, R(1, 3), rr)),
     "(1): con z = t, x² + z² ≤ r² es x² ≤ r² − t² (e igual en y); r² − t² = (r − t)(r + t) ≥ 0 si |t| ≤ r",
     en=("solucion", "se sustituye $z = t$; $r^2 - t^2 \\ge 0$"))

# u² ≤ a² ⇔ |u| ≤ a si a ≥ 0: factorización y una malla racional
_malla = [R(k, 10) for k in range(-30, 31)]
V.ok(sp.expand(u**2 - a**2 - (u - a) * (u + a)) == 0
     and all((uu**2 <= aa**2) == (abs(uu) <= aa) for aa in (0, R(4, 5), 1, R(5, 2)) for uu in _malla),
     "(1): u² ≤ a² ⇔ |u| ≤ a si a ≥ 0 (factorización (u − a)(u + a) y malla de valores)",
     en=("solucion", "$u^2 \\le a^2 \\iff \\lvert u \\rvert \\le a$"))

# La región {x² ≤ a², y² ≤ a²} es un cuadrado de lado 2a: intervalos calculados con SymPy en cinco pares (r, t)
_muestras = [(1, R(3, 5)), (1, 0), (2, R(6, 5)), (R(5, 2), -R(3, 2)), (3, 3)]
_ok_area = True
for rr, tt in _muestras:
    ix = intervalo(x**2 + tt**2 <= rr**2, x)
    iy = intervalo(y**2 + tt**2 <= rr**2, y)
    lado = sp.sqrt(rr**2 - tt**2)
    _ok_area &= (ix == sp.Interval(-lado, lado) and iy == ix and ix.measure * iy.measure == 4 * (rr**2 - tt**2))
V.ok(_ok_area,
     "(1): para cinco pares (r, t) la región es [−a, a] × [−a, a] y su área es 4(r² − t²)",
     en=("solucion", "La sección es $\\{(x, y)"))

# Independencia de las dos condiciones: en una malla (r = 1, t = 3/5), los puntos que cumplen ambas son el producto cartesiano
_g = [R(k, 20) for k in range(-24, 25)]
_cx = [xx for xx in _g if xx**2 + R(9, 25) <= 1]
_cy = [yy for yy in _g if yy**2 + R(9, 25) <= 1]
_ambas = [(xx, yy) for xx in _g for yy in _g if xx**2 + R(9, 25) <= 1 and yy**2 + R(9, 25) <= 1]
V.ok(len(_ambas) == len(_cx) * len(_cy) == 33 * 33 and min(_cx) == -R(4, 5) and max(_cx) == R(4, 5),
     "(1): en una malla (r = 1, t = 3/5) las dos condiciones son independientes: 33 × 33 puntos, entre −4/5 y 4/5",
     en=("solucion", "la condición sobre $x$ no depende de $y$"))

V.confirmar("solucion", "S", S_t)
V.ok(sp.simplify((2 * a_)**2 - 4 * a_**2) == 0 and sp.simplify(4 * a_**2 - S_t) == 0,
     "(1): S(t) = (2a)² = 4a² = 4(r² − t²)",
     en=("solucion", "S(t) = (2a)^2 = 4a^2"))
V.ok(S_t.subs(t, 0) == 4 * r**2 and S_t.subs(t, r) == 0 and S_t.subs(t, -r) == 0,
     "(1): S(0) = 4r² (cuadrado de lado 2r) y S(±r) = 0 (a = 0: un punto)",
     en=("solucion", "Comprobación en los extremos"))
# El cuadrado de lado 2r (t = 0) circunscribe a la circunferencia x² + y² = r²: sus vértices (±r, ±r) están fuera de ella,
# y los puntos medios de sus lados (±r, 0), (0, ±r) están en ella
V.ok(all(vx**2 + vy**2 == 2 for vx in (-1, 1) for vy in (-1, 1)) and all(px**2 + py**2 == 1 for px, py in ((1, 0), (-1, 0), (0, 1), (0, -1))),
     "(1): el cuadrado [−r, r]² de t = 0 circunscribe a x² + y² = r²: vértices a distancia² 2r², puntos medios de los lados sobre la circunferencia")

# =============================================================================================
# 2. Solución, inciso (2): volumen
# =============================================================================================
# Integral triple en otro orden (independiente de las secciones): para (x, y) fijos, |z| ≤ mín(√(ρ² − x²), √(ρ² − y²));
# por simetría, 16 veces la integral sobre 0 ≤ y ≤ x ≤ ρ de √(ρ² − x²)
yy_, xx_ = sp.symbols("yy xx", positive=True)
V_triple = sp.simplify(16 * sp.integrate(sp.integrate(sp.sqrt(rp**2 - xx_**2), (yy_, 0, xx_)), (xx_, 0, rp)))
V.confirmar("solucion", "V", V_triple.subs(rp, r),
            "(2): V = 16r³/3 por una integral triple en otro orden (altura mínima en z, sin secciones)")
V_por_S = sp.integrate(4 * (rp**2 - xp**2), (xp, -rp, rp))
V.ok(sp.simplify(V_por_S - V_triple) == 0 and sp.simplify(V_por_S - R(16, 3) * rp**3) == 0
     and sp.simplify(sp.integrate(4 * (rp**2 - xp**2), xp) - 4 * (rp**2 * xp - xp**3 / 3)) == 0,
     "(2): ∫ 4(ρ² − t²) dt entre −ρ y ρ, con primitiva 4(ρ² t − t³/3), coincide con la integral triple: 16ρ³/3",
     en=("solucion", "primitiva de $r^2 - t^2$ respecto de $t$"))
V.ok(sp.simplify(sp.integrate(S_t, (t, -r, r)) - V_total) == 0,
     "(2): V = ∫ S(t) dt entre −r y r",
     en=("solucion", "V = \\int_{-r}^{r} S(t)\\,dt"))
_F = 4 * (r**2 * t - t**3 / 3)
V.ok(sp.simplify(_F.subs(t, r) - _F.subs(t, -r) - V_total) == 0
     and sp.expand((r**3 - r**3 / 3) - (-r**3 + r**3 / 3) - R(4, 3) * r**3) == 0
     and sp.expand(2 * r**3 / 3 + 2 * r**3 / 3 - 4 * r**3 / 3) == 0
     and sp.simplify(4 * R(4, 3) * r**3 - V_total) == 0,
     "(2): evaluar la primitiva en r y en −r: (r³ − r³/3) − (−r³ + r³/3) = 4r³/3 y 4 · 4r³/3 = 16r³/3",
     en=[("solucion", "evaluar en $t = r$ y en $t = -r$"), ("solucion", "\\SigA{= 4 \\cdot \\dfrac{4r^3}{3}")])
V.ok(sp.simplify(8 * sp.integrate(rp**2 - xp**2, (xp, 0, rp)) - R(16, 3) * rp**3) == 0
     and sp.simplify(sp.integrate(rp**2 - xp**2, (xp, -rp, rp)) - 2 * sp.integrate(rp**2 - xp**2, (xp, 0, rp))) == 0
     and sp.expand((r**2 - t**2) - (r**2 - (-t)**2)) == 0
     and sp.expand(8 * (r**3 - r**3 / 3) - V_total) == 0,
     "(2): comprobación con el integrando par: ∫₋ᵣʳ = 2∫₀ʳ y 8∫₀ʳ (r² − t²) dt = 8(r³ − r³/3) = 16r³/3",
     en=("solucion", "el integrando es par"))
# Para |t| > r no hay puntos: x² + z² ≤ r² obliga a z² ≤ r² (malla con r = 1)
V.ok(all(not (xx**2 + zz**2 <= 1) for xx in (R(k, 10) for k in range(-10, 11)) for zz in (R(11, 10), -R(11, 10), R(3, 2)))
     and all(any(xx**2 + zz**2 <= 1 for xx in (R(k, 10) for k in range(-10, 11))) for zz in (-1, -R(9, 10), 0, R(9, 10), 1)),
     "(2): si |z| > r no hay puntos con x² + z² ≤ r²; para |z| ≤ r sí los hay (malla con r = 1)",
     en=("solucion", "Para $\\lvert t \\rvert > r$ no hay puntos"))

# Monte Carlo (r = 1, semilla fija): 8 · fracción dentro del cubo [−1, 1]³ ≈ 16/3
_vmc = monte_carlo(lambda X, Y, Z: X * X + Z * Z <= 1 and Y * Y + Z * Z <= 1, ((-1, 1),) * 3, 400000, 2017)
V.ok(abs(_vmc - 16 / 3) < 0.06, f"Monte Carlo (r = 1, 400000 puntos, semilla 2017): V ≈ {_vmc:.3f} frente a 16/3 ≈ 5.333")

# =============================================================================================
# 3. Discusión
# =============================================================================================
# Generalización: t = r·w
V.ok(sp.expand(S_t.subs(t, r * w) - 4 * r**2 * (1 - w**2)) == 0,
     "Discusión: con t = r w, S = 4r²(1 − w²)",
     en=("solucion", "S = 4(r^2 - t^2) = 4r^2(1 - w^2)"))
V.ok(sp.simplify(sp.integrate(S_t.subs(t, r * w) * r, (w, -1, 1)) - V_total) == 0
     and sp.diff(r * w, w) == r and (r * w).subs(w, 1) == r and (r * w).subs(w, -1) == -r,
     "Discusión: dt = r dw y t = ±r corresponde a w = ±1; ∫ 4r²(1 − w²) r dw entre −1 y 1 es 16r³/3",
     en=("solucion", "$dt = r\\,dw$"))
V.ok(sp.simplify(sp.integrate(4 * (1 - w**2), (w, -1, 1)) - R(16, 3)) == 0
     and sp.simplify(V_total.subs(r, 1) - R(16, 3)) == 0,
     "Discusión: ∫₋₁¹ 4(1 − w²) dw = 16/3, que es el volumen con r = 1",
     en=("solucion", "la integral es el volumen con $r = 1$"))

# Variante elíptica: x² + z² ≤ r², y² + 4z² ≤ 4r² ⇒ |y| ≤ 2a, sección [−a, a] × [−2a, 2a] de área 8(r² − t²), V = 32r³/3
_ok_el = True
for rr, tt in _muestras[:4]:
    ix = intervalo(x**2 + tt**2 <= rr**2, x)
    iy = intervalo(y**2 + 4 * tt**2 <= 4 * rr**2, y)
    lado = sp.sqrt(rr**2 - tt**2)
    _ok_el &= (iy == sp.Interval(-2 * lado, 2 * lado) and ix.measure * iy.measure == 8 * (rr**2 - tt**2))
V_el = sp.integrate(8 * (rp**2 - xp**2), (xp, -rp, rp))
_vel = monte_carlo(lambda X, Y, Z: X * X + Z * Z <= 1 and Y * Y + 4 * Z * Z <= 4, ((-1, 1), (-2, 2), (-1, 1)), 300000, 5)
V.ok(_ok_el and sp.simplify(V_el - R(32, 3) * rp**3) == 0 and sp.simplify(V_el - 2 * V_triple) == 0 and abs(_vel - 32 / 3) < 0.15,
     f"Discusión (variante elíptica): sección de lados 2a y 4a, área 8(r² − t²), V = 32r³/3 = el doble (Monte Carlo ≈ {_vel:.2f})")

# Esfera inscrita y Cavalieri
_puntos = [(xx, yy, zz) for xx in (-1, 0, R(1, 2)) for yy in (-1, 0, R(1, 3)) for zz in (-1, 0, R(1, 2))]
V.ok(sp.expand((x**2 + y**2 + z**2) - (x**2 + z**2) - y**2) == 0 and sp.expand((x**2 + y**2 + z**2) - (y**2 + z**2) - x**2) == 0
     and all(xx**2 + zz**2 <= xx**2 + yy**2 + zz**2 and yy**2 + zz**2 <= xx**2 + yy**2 + zz**2 for xx, yy, zz in _puntos)
     and all(xx**2 + yy**2 + zz**2 > 1 or (xx**2 + zz**2 <= 1 and yy**2 + zz**2 <= 1) for xx, yy, zz in _puntos),
     "Discusión: x² + z² ≤ x² + y² + z² y y² + z² ≤ x² + y² + z²: toda la esfera de radio r está dentro de B")
V.ok(sp.simplify(sp.pi * (r**2 - t**2) / S_t - sp.pi / 4) == 0
     and sp.expand((r**2 - t**2) - a_**2) == 0,
     "Discusión: la esfera con z = t es el disco x² + y² ≤ r² − t² = a², de área π(r² − t²), y su razón con S es π/4",
     en=[("solucion", "Esfera con $z = t$"), ("solucion", "razón constante, para")])
V_esf = sp.integrate(sp.pi * (rp**2 - xp**2), (xp, -rp, rp))
V.ok(sp.simplify(V_esf - R(4, 3) * sp.pi * rp**3) == 0,
     "Discusión: V_esfera = ∫ π(r² − t²) dt entre −r y r = 4πr³/3",
     en=("solucion", "volumen de la esfera de radio $r$"))
V.ok(sp.simplify(4 / sp.pi * R(4, 3) * sp.pi * r**3 - V_total) == 0 and sp.simplify(4 / sp.pi * V_esf - V_triple) == 0,
     "Discusión: V = (4/π) · V_esfera = (4/π) · (4π r³/3) = 16r³/3",
     en=("solucion", "Cavalieri: volúmenes en la misma razón"))
_esf = R(4, 3) * float(sp.pi)
V.ok(abs(_esf - 4.19) < 0.005 and abs(float(R(16, 3)) - 5.33) < 0.005 and _esf < float(R(16, 3)) < 8 and 2**3 == 8,
     "Discusión: 4π/3 ≈ 4.19 < 16/3 ≈ 5.33 < 8 = (2r)³/r³ (esfera, B y cubo circunscrito)")

# Regla de Simpson: exacta hasta grado 3, falla en grado 4
c0, c1, c2, c3 = sp.symbols("c0:4", real=True)
Sg = c0 + c1 * t + c2 * t**2 + c3 * t**3
mid = (p + q) / 2


def simpson(f, lo, hi):
    lo, hi = sp.sympify(lo), sp.sympify(hi)
    return (hi - lo) / 6 * (f.subs(t, lo) + 4 * f.subs(t, (lo + hi) / 2) + f.subs(t, hi))


V.ok(sp.simplify(simpson(Sg, p, q) - sp.integrate(Sg, (t, p, q))) == 0,
     "Simpson: exacta para todo polinomio de grado ≤ 3 (coeficientes, p y q genéricos)",
     en=("solucion", "exacta si $S$ es un polinomio de grado $\\le 3$"))
V.ok(sp.simplify(simpson(S_t, -r, r) - V_total) == 0
     and S_t.subs(t, r) == 0 and S_t.subs(t, -r) == 0 and S_t.subs(t, 0) == 4 * r**2
     and sp.simplify(2 * r / 6 * (0 + 4 * 4 * r**2 + 0) - V_total) == 0 and sp.simplify(r / 3 * 16 * r**2 - V_total) == 0,
     "Simpson: con p = −r, q = r, S(±r) = 0 y S(0) = 4r²: V = (2r/6)(4 · 4r²) = (r/3) 16r² = 16r³/3",
     en=("solucion", "$S(\\pm r) = 0$ y $S(0) = 4r^2$"))
V.ok(simpson(t**4, -1, 1) == R(2, 3) and sp.integrate(t**4, (t, -1, 1)) == R(2, 5) and R(2, 6) * (1 + 0 + 1) == R(2, 3)
     and simpson(t**4, -1, 1) != sp.integrate(t**4, (t, -1, 1)),
     "Simpson: falla en grado 4: t⁴ entre −1 y 1 da (2/6)(1 + 0 + 1) = 2/3 y la integral vale 2/5")

# =============================================================================================
# 4. Trampa y «Lo que te llevas»
# =============================================================================================
_disco = sp.pi * (r**2 - t**2)
V.ok(sp.simplify(sp.integrate(_disco, (t, -r, r)) - R(4, 3) * sp.pi * r**3) == 0
     and R(4, 3) * float(sp.pi) < 16 / 3,
     "Trampa: la integral del disco da 4πr³/3 ≈ 4.19r³, menor que el volumen correcto 16r³/3 ≈ 5.33r³")
_P = {x: r, y: r, z: 0}
V.ok(sp.simplify((x**2 + z**2 - r**2).subs(_P)) == 0 and sp.simplify((y**2 + z**2 - r**2).subs(_P)) == 0
     and sp.simplify((x**2 + y**2).subs(_P) - 2 * r**2) == 0 and all(2 * rr**2 > rr**2 for rr in (R(1, 2), 1, 3)),
     "Trampa: (r, r, 0) cumple con igualdad las dos desigualdades de B y x² + y² = 2r² > r² (fuera del disco)")
# Regla 1, hipótesis «define un intervalo»: x² ≥ 1 no es un intervalo; x² + y² ≤ 1 mezcla las variables y no es un producto
_sol_ge = sp.solve_univariate_inequality(x**2 >= 1, x, relational=False)
V.ok(not isinstance(_sol_ge, sp.Interval),
     "Regla 1, hipótesis «define un intervalo»: x² ≥ 1 es la unión de dos semirrectas, no un intervalo")
_cuad = [(xx, yy) for xx in _g for yy in _g if xx**2 + yy**2 <= 1]
_prod = [xx for xx in _g if xx**2 <= 1]
V.ok(len(_cuad) != len(_prod) * len(_prod) and (_g[0], _g[0]) not in _cuad,
     "Regla 1: x² + y² ≤ 1 mezcla las dos variables y en una malla no es un producto de intervalos (la esquina (−1.2, −1.2) queda fuera)")

# =============================================================================================
# 5. Figuras
# =============================================================================================
rf, tf = sp.Integer(1), R(3, 5)
af = sp.sqrt(rf**2 - tf**2)
V.ok(af == R(4, 5) and af**2 + tf**2 == rf**2 and (-af)**2 + tf**2 == rf**2 and tf < rf and 0.6 == float(tf),
     "figura solucion (lateral): con r = 1, t = 3/5, a = 4/5; los extremos (±4/5, 3/5) de la cuerda están en x² + z² = 1")
V.ok(S_t.subs({r: 1, t: R(3, 5)}) == R(64, 25) and float(R(64, 25)) == 2.56 and (2 * af)**2 == R(64, 25) and 2 * af == R(8, 5)
     and af == R(4, 5) == R(8, 10) and abs(float(af) - 0.8) < 1e-12,
     "figura secciones: lado 2a = 8/5 (vértices en ±0.8), S(3/5) = 64/25 = 2.56 y círculo inscrito de radio a = 0.8")
V.ok(S_t.subs({r: 1, t: 0}) == 4 and S_t.subs({r: 1, t: 1}) == 0 and S_t.subs({r: 1, t: -1}) == 0
     and all(0 <= S_t.subs({r: 1, t: tt}) <= 5.3 for tt in (-1, -R(1, 2), 0, R(1, 2), 1)),
     "figura secciones: la gráfica de S(t) = 4(1 − t²) pasa por (0, 4) y (±1, 0), y cabe en la ventana (0 a 5.3)")

# =============================================================================================
# 6. Citas a otros problemas
# =============================================================================================
PROBS = {r_["id"]: r_ for r_ in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2016-2: sólido definido por desigualdades (cilindro y 0 ≤ z ≤ y); su sección por x = t es otra figura (triángulo, área (r² − t²)/2)
_e16 = PROBS["B2016-2"]["enunciado"].replace(" ", "")
_sec16 = sp.integrate(y, (y, 0, sp.sqrt(rp**2 - xp**2)))          # área de {0 ≤ z ≤ y, 0 ≤ y ≤ √(ρ² − t²)} en el plano x = t
V.ok(r"x^{2}+y^{2}\le" in _e16 and r"0\lez\ley" in _e16 and PROBS["B2016-2"]["subtema_cod"] == "CAL.VOLSEC"
     and sp.simplify(_sec16 - (rp**2 - xp**2) / 2) == 0 and sp.simplify(_sec16 - 4 * (rp**2 - xp**2)) != 0
     and PROBS["B2016-2"]["clave"].split(" | ")[0].replace(" ", "") == r"\dfrac{1}{2}(r^{2}-t^{2})",
     "cita B2016-2: cilindro con 0 ≤ z ≤ y (desigualdades); su sección por x = t no es un cuadrado: el área no es 4(r² − t²) (clave oficial)")
# B2020-3 (3): sólido de revolución; secciones perpendiculares al eje de giro: discos de radio y, de área π y²
_e20 = PROBS["B2020-3"]["enunciado"].replace(" ", "")
_th = sp.Symbol("theta", real=True)
_V20 = sp.integrate(sp.pi * (1 - sp.cos(_th))**2 * (1 - sp.cos(_th)), (_th, 0, 2 * sp.pi))
V.ok("(3)Findthevolume" in _e20 and "rotation" in _e20 and "x\\)-axis" in _e20
     and sp.simplify(_V20 - 5 * sp.pi**2) == 0 and PROBS["B2020-3"]["clave"].split(" | ")[2].replace(" ", "") == r"5\pi^{2}",
     "cita B2020-3 (3): volumen por rotación alrededor del eje x como ∫ π y² dx con y = 1 − cos θ, dx = (1 − cos θ) dθ (clave oficial)")

# =============================================================================================
# 7. Prácticas: ninguna respuesta coincide con la clave de un oficial
# =============================================================================================
def _num(tok):
    tok = tok.replace(" ", "")
    m_ = re.fullmatch(r"(-?)\\dfrac\{(\d+)\}\{(\d+)\}", tok)
    if m_:
        return sp.Rational(int(m_[2]), int(m_[3])) * (-1 if m_[1] else 1)
    return sp.Rational(tok) if re.fullmatch(r"-?\d+(\.\d+)?", tok) else tok


_claves_txt = {i_: [c_.replace(" ", "").replace("{", "").replace("}", "").replace("\\,", "") for c_ in f_["clave"].split("|")]
               for i_, f_ in PROBS.items() if i_ != "B2017-3"}
_claves_num = {i_: [_num(c_.strip()) for c_ in f_["clave"].split("|")] for i_, f_ in PROBS.items() if i_ != "B2017-3"}


def repite_clave(valores_num, textos):
    """Oficiales con una casilla igual a alguna de las respuestas dadas (numéricas o texto, sin llaves ni espacios)."""
    hits = set()
    for i_, cl in _claves_num.items():
        if any(c in valores_num for c in cl if isinstance(c, sp.Basic)):
            hits.add(i_)
    for i_, cl in _claves_txt.items():
        if any(c in textos for c in cl):
            hits.add(i_)
    return sorted(hits)


# ---------------------------------------------------------------------------------------------
# 7.1 Gemela: x² + y² ≤ 9, x² + z² ≤ 9; plano x = t; el eje común es x
# ---------------------------------------------------------------------------------------------
S_gem = 4 * (9 - t**2)
V_gem = V_triple.subs(rp, 3)
a_gem = sp.sqrt(9 - t**2)
V.confirmar("respuestas:gemela", "a", a_gem)
V.confirmar("respuestas:gemela", "S", S_gem)
V.confirmar("respuestas:gemela", "V", V_gem)
_ok = True
for tt in (-3, -2, 0, R(3, 2), 2):
    iy = intervalo(y**2 + tt**2 <= 9, y)
    iz = intervalo(z**2 + tt**2 <= 9, z)
    lado = sp.sqrt(9 - tt**2)
    _ok &= (iy == sp.Interval(-lado, lado) and iz == iy and iy.measure * iz.measure == 4 * (9 - tt**2))
V.ok(_ok and all(9 - tt**2 >= 0 for tt in (-3, -2, 0, 2, 3)) and sp.expand((y**2 + t**2 - 9) - (y**2 - (9 - t**2))) == 0,
     "gemela: con x = t, las dos desigualdades son y² ≤ 9 − t² y z² ≤ 9 − t²: cuadrado [−a, a]² de área 4(9 − t²) (cinco valores de t, con SymPy)",
     en=[("respuestas:gemela", "se sustituye $x = t$"), ("respuestas:gemela", "las dos condiciones son independientes")])
V.ok(sp.expand((2 * a_gem)**2 - S_gem) == 0 and sp.expand(S_gem - (36 - 4 * t**2)) == 0,
     "gemela: S(t) = (2a)² = 4(9 − t²) = 36 − 4t²",
     en=("respuestas:gemela", "área del cuadrado"))
_Vg = sp.integrate(S_gem, (t, -3, 3))
_Fg = 4 * (9 * t - t**3 / 3)
V.ok(_Vg == 144 and _Fg.subs(t, 3) - _Fg.subs(t, -3) == 144 and 4 * ((27 - 9) - (-27 + 9)) == 4 * 36 == 144
     and sp.simplify(4 / sp.pi * R(4, 3) * sp.pi * 3**3) == 144,
     "gemela: ∫₋₃³ 4(9 − t²) dt = 4[9t − t³/3] = 4{(27 − 9) − (−27 + 9)} = 4 · 36 = 144; (4/π)(4/3)π · 27 = 144",
     en=("respuestas:gemela", "evaluar en $t = 3$ y en $t = -3$"))
_vmc_g = monte_carlo(lambda X, Y, Z: X * X + Y * Y <= 9 and X * X + Z * Z <= 9, ((-3, 3),) * 3, 400000, 11)
V.ok(abs(_vmc_g - 144) < 3,
     f"gemela: Monte Carlo del sólido x² + y² ≤ 9, x² + z² ≤ 9 (semilla 11): V ≈ {_vmc_g:.1f} frente a 144")
V.ok(sp.simplify(R(4, 3) * sp.pi * 27 - 36 * sp.pi) == 0 and 36 * float(sp.pi) < 144 and abs(36 * float(sp.pi) - 113.1) < 0.05,
     "gemela, «Si se obtuvo»: la esfera de radio 3 tiene volumen 36π ≈ 113.1 < 144",
     en=None)
V.ok(sp.integrate(sp.pi * (9 - t**2), (t, -3, 3)) == 36 * sp.pi and 36 * sp.pi != V_gem,
     "gemela, «Si se obtuvo» 36π: es la integral del disco de radio a, y no es el volumen del sólido")

# ---------------------------------------------------------------------------------------------
# 7.2 Variación: |x| + |z| ≤ r, |y| + |z| ≤ r (bipirámide de base cuadrada de lado 2r, altura r)
# ---------------------------------------------------------------------------------------------
S_var = 4 * (r - sp.Abs(t))**2
V_var = R(8, 3) * r**3
V.confirmar("respuestas:variacion", "b", r - sp.Abs(t))
V.confirmar("respuestas:variacion", "S", S_var)
V.confirmar("respuestas:variacion", "V", V_var, "variación: V = 8r³/3 (la integral por secciones y las dos pirámides se comprueban más abajo)")
_ok = True
for rr, tt in ((1, R(1, 2)), (1, -R(1, 2)), (2, R(3, 2)), (2, -R(3, 2)), (3, 0), (3, 3), (R(5, 2), -R(5, 2))):
    ix = sp.solve_univariate_inequality(sp.Abs(x) + abs(tt) <= rr, x, relational=False)
    iy = sp.solve_univariate_inequality(sp.Abs(y) + abs(tt) <= rr, y, relational=False)
    _ok &= (ix == sp.Interval(-(rr - abs(tt)), rr - abs(tt)) and iy == ix and ix.measure * iy.measure == 4 * (rr - abs(tt))**2)
V.ok(_ok and all(rr - abs(tt) >= 0 for rr, tt in ((1, 1), (2, -2), (3, 0))),
     "variación: con z = t, |x| ≤ r − |t| y |y| ≤ r − |t|: cuadrado de lado 2(r − |t|) y área 4(r − |t|)² (siete pares (r, t), con SymPy; r − |t| ≥ 0)",
     en=[("respuestas:variacion", "se sustituye $z = t$; $r - \\lvert t \\rvert \\ge 0$"), ("respuestas:variacion", "las dos condiciones son independientes")])
V.ok(sp.simplify((2 * (r - sp.Abs(t)))**2 - S_var) == 0,
     "variación: S(t) = (2b)² = 4(r − |t|)²",
     en=("respuestas:variacion", "área del cuadrado"))
_V_pos = 8 * sp.integrate((rp - xp)**2, (xp, 0, rp))
V.ok(sp.simplify(sp.integrate(4 * (rp + xp)**2, (xp, -rp, 0)) + sp.integrate(4 * (rp - xp)**2, (xp, 0, rp)) - R(8, 3) * rp**3) == 0
     and sp.simplify(_V_pos - R(8, 3) * rp**3) == 0
     and sp.simplify(S_var.subs(t, -R(1, 3)) - S_var.subs(t, R(1, 3))) == 0
     and sp.simplify(S_var.subs(t, sp.Symbol("s", positive=True)) - 4 * (r - sp.Symbol("s", positive=True))**2) == 0,
     "variación: S es par y para t ≥ 0 vale 4(r − t)²; V = 8∫₀ʳ (r − t)² dt = 8 r³/3",
     en=("respuestas:variacion", "$S$ es par en $t$"))
_Fv = -(r - t)**3 / 3
V.ok(sp.simplify(8 * (_Fv.subs(t, r) - _Fv.subs(t, 0)) - V_var) == 0 and sp.simplify(sp.diff(_Fv, t) - (r - t)**2) == 0
     and sp.simplify(8 * (0 + r**3 / 3) - V_var) == 0,
     "variación: primitiva −(r − t)³/3 de (r − t)²; 8(0 + r³/3) = 8r³/3",
     en=("respuestas:variacion", "primitiva de $(r - t)^2$ respecto de $t$"))
V.ok(sp.simplify(2 * R(1, 3) * (2 * r)**2 * r - V_var) == 0,
     "variación: dos pirámides de base cuadrada de lado 2r y altura r: 2 · (1/3)(2r)² r = 8r³/3",
     en=("respuestas:variacion", "dos pirámides de base cuadrada"))
# Las dos pirámides: D = {|x| + |z| ≤ r, |y| + |z| ≤ r} tiene vértices (±r, ±r, 0) y (0, 0, ±r); la base z = 0 es el cuadrado [−r, r]²
V.ok(all(abs(vx) + 0 <= 1 and abs(vy) + 0 <= 1 for vx in (-1, 1) for vy in (-1, 1)) and (0 + 1 <= 1 and 0 + 1 <= 1)
     and all(not (abs(vx) + abs(zz) <= 1 and abs(vy) + abs(zz) <= 1) for vx in (-1, 1) for vy in (-1, 1) for zz in (R(1, 10), -R(1, 10))),
     "variación: los vértices (±r, ±r, 0) y (0, 0, ±r) pertenecen a D, y por encima o por debajo de z = 0 los vértices de la base ya no (r = 1)")
_vmc_v = monte_carlo(lambda X, Y, Z: abs(X) + abs(Z) <= 1 and abs(Y) + abs(Z) <= 1, ((-1, 1),) * 3, 400000, 23)
V.ok(abs(_vmc_v - 8 / 3) < 0.04,
     f"variación: Monte Carlo (r = 1, semilla 23): V ≈ {_vmc_v:.3f} frente a 8/3 ≈ 2.667")
V.ok(sp.integrate(4 * (rp - xp)**2, (xp, 0, rp)) == R(4, 3) * rp**3 and sp.simplify(R(4, 3) * rp**3 - V_var.subs(r, rp)) != 0
     and sp.simplify(2 * R(4, 3) * rp**3 - V_var.subs(r, rp)) == 0,
     "variación, «Si se obtuvo» 4r³/3: es la integral entre 0 y r; el volumen es el doble")

# ---------------------------------------------------------------------------------------------
# 7.3 Transferencia: x² ≤ z, y² ≤ z, z ≤ 4
# ---------------------------------------------------------------------------------------------
S_tr = 4 * t
V_tr = sp.Integer(32)
V.confirmar("respuestas:transferencia", "a", sp.sqrt(t))
V.confirmar("respuestas:transferencia", "S", S_tr)
V.confirmar("respuestas:transferencia", "V", V_tr)
_ok = True
for tt in (0, R(1, 4), 1, R(9, 4), 4):
    ix = intervalo(x**2 <= tt, x)
    iy = intervalo(y**2 <= tt, y)
    _ok &= (ix == sp.Interval(-sp.sqrt(tt), sp.sqrt(tt)) and iy == ix and ix.measure * iy.measure == 4 * tt)
V.ok(_ok and all(intervalo(x**2 <= tt, x) in (sp.EmptySet,) for tt in (-1, -R(1, 4))),
     "transferencia: con z = t, x² ≤ t e y² ≤ t: cuadrado [−√t, √t]² de área 4t para t ≥ 0 (cinco valores) y sin puntos si t < 0",
     en=[("respuestas:transferencia", "se sustituye $z = t$; $t \\ge 0$"), ("respuestas:transferencia", "independientes: producto de intervalos")])
V.ok(sp.simplify((2 * sp.sqrt(t))**2 - 4 * t) == 0 and all((2 * sp.sqrt(tt))**2 == 4 * tt for tt in (0, 1, 4, 9)),
     "transferencia: S(t) = (2√t)² = 4t",
     en=("respuestas:transferencia", "área del cuadrado"))
# z va de 0 a 4: x² ≤ z ≤ 4 no deja puntos para z < 0 ni z > 4
V.ok(all(not (xx**2 <= zz) for xx in (R(k, 4) for k in range(-8, 9)) for zz in (-1, -R(1, 100)))
     and all(not (zz <= 4) for zz in (R(401, 100), 5, 9)) and all(any(xx**2 <= zz for xx in (R(k, 4) for k in range(-8, 9))) for zz in (0, 1, 4)),
     "transferencia: z < 0 no admite x² ≤ z, z > 4 contradice z ≤ 4, y 0 ≤ z ≤ 4 sí tiene puntos",
     en=("respuestas:transferencia", "$t$ va de $0$ a $4$"))
V.ok(sp.integrate(4 * t, (t, 0, 4)) == 32 and (2 * t**2).subs(t, 4) - (2 * t**2).subs(t, 0) == 32 == 2 * 16 - 0
     and sp.diff(2 * t**2, t) == 4 * t,
     "transferencia: ∫₀⁴ 4t dt = [2t²]₀⁴ = 2 · 16 − 0 = 32",
     en=("respuestas:transferencia", "evaluar en $t = 4$ y en $t = 0$"))
V.ok(S_tr.subs(t, 4) == 16 and R(1, 2) * 4 * 16 == 32 and sp.integrate(4 * t, (t, 0, 4)) == R(1, 2) * 4 * 16,
     "transferencia: S(4) = 16 y el área bajo la recta S = 4t entre 0 y 4 es el triángulo ½ · 4 · 16 = 32",
     en=("respuestas:transferencia", "$S = 4t$ es una recta"))
_vmc_t = monte_carlo(lambda X, Y, Z: X * X <= Z and Y * Y <= Z and Z <= 4, ((-2, 2), (-2, 2), (0, 4)), 400000, 31)
V.ok(abs(_vmc_t - 32) < 0.7,
     f"transferencia: Monte Carlo (semilla 31): V ≈ {_vmc_t:.2f} frente a 32")
V.ok(S_tr.subs(t, 4) * 4 == 64 and 64 != 32 and sp.integrate(S_tr, (t, 0, 4)) == 32,
     "transferencia, «Si se obtuvo» 64: es S(4) · 4 = 16 · 4 (prisma), el doble del volumen")

# Ninguna respuesta de práctica repite una casilla de un oficial (ni de B2017-3)
_resp_num = {sp.Integer(144), sp.Integer(32)}
_nt = lambda c_: c_.replace(" ", "").replace("{", "").replace("}", "").replace("\\,", "")
_resp_txt = {_nt(c_) for c_ in (r"4(9 - t^2)", r"4(r - \lvert t \rvert)^2", r"4t", r"\dfrac{8}{3}\,r^3", r"144", r"32", r"4(9-t^{2})", r"4(r-|t|)^2")}
_rep = repite_clave(_resp_num, _resp_txt)
V.ok(not _rep,
     "prácticas: ninguna respuesta (144, 32, 4(9 − t²), 4(r − |t|)², 8r³/3, 4t) coincide con una casilla de la clave de un oficial" + (f" [coinciden: {_rep}]" if _rep else ""))

# Orden de las prácticas en los archivos
_prac = (CARP / "practica.tex").read_text(encoding="utf-8")
_resp = (CARP / "respuestas.tex").read_text(encoding="utf-8")
_orden = [m_.group(1) for m_ in re.finditer(r"\\(Gemela|Variacion|Transferencia|Combinada)\b", _prac)]
_orden_r = re.findall(r"\\begin\{SolucionPractica\}\{(\w+)\}", _resp)
V.ok(_orden == ["Gemela", "Variacion", "Transferencia", "Combinada"] and _orden_r == ["gemela", "variacion", "transferencia", "combinada"],
     "prácticas: gemela, variación, transferencia y combinada, en ese orden, en practica.tex y en respuestas.tex")
_gem_tex = re.search(r"\\Gemela(.*?)\\Variacion", _prac, re.S).group(1)
_tr_tex = re.search(r"\\Transferencia(.*?)\\Combinada", _prac, re.S).group(1)
V.ok(len(re.findall(r"\\casilla\{", _gem_tex)) == 2 and len(re.findall(r"\\casilla\{", _tr_tex)) == 2
     and "VozExamen" in _gem_tex and "VozExamen" in _tr_tex and "x^{2} + y^{2} \\leq 9" in _gem_tex and "x^{2} \\leq z" in _tr_tex,
     "prácticas: gemela y transferencia en inglés (VozExamen) con 2 casillas; los datos del texto son los comprobados arriba")

# Combinada: tronco de pirámide de base rectangular.
H_tronco = sp.Symbol("H_tronco", positive=True)
alturas = sp.solve((H_tronco - 3) - H_tronco * R(5, 10), H_tronco)
V.ok(alturas == [6] and (alturas[0] - 3) / alturas[0] == R(3, 6),
     "combinada: ambos pares de lados determinan la altura original 6 por semejanza",
     en=[("respuestas:combinada", "el corte está a distancia"),
         ("respuestas:combinada", r"\dfrac{H - 3}{H}")])
H_tronco = alturas[0]
factor = (H_tronco - t) / H_tronco
S_tronco = (10 * factor) * (6 * factor)
V.ok(sp.simplify(10 * factor - (10 - 5*t/3)) == 0 and sp.simplify(6 * factor - (6 - t)) == 0
     and (10 - 5*t/3).subs(t, 3) == 5 and (6 - t).subs(t, 3) == 3
     and (10 - 5*t/3).subs(t, 0) == 10 and (6 - t).subs(t, 0) == 6,
     "combinada: a altura t los lados miden 10(6 − t)/6 = 10 − 5t/3 y 6(6 − t)/6 = 6 − t (en t = 3, 5 y 3; en t = 0, 10 y 6)",
     en=("respuestas:combinada", "ambos lados se multiplican"))
V.igual(S_tronco, (10 - 5*t/3)*(6 - t),
        "combinada: el área del corte es el producto de sus lados homólogos",
        en=("respuestas:combinada", "área de la sección rectangular"))
V.igual((10 - 5*t/3)*(6 - t), 60*(1 - t/6)**2,
        "combinada: (10 − 5t/3)(6 − t) = 60(1 − t/6)²",
        en=("respuestas:combinada", r"S(t) = \left(10 - \dfrac{5t}{3}\right)(6 - t) = 60"))
W_tronco = sp.integrate(S_tronco, (t, 0, 3))
primitiva_tronco = -120 * (1 - t/6)**3
V.ok(sp.simplify(sp.diff(primitiva_tronco, t) - S_tronco) == 0
     and W_tronco == primitiva_tronco.subs(t, 3) - primitiva_tronco.subs(t, 0),
     "combinada: primitiva y extremos de la integral de secciones",
     en=("respuestas:combinada", "volumen por secciones"))
V.ok(sp.simplify(sp.diff(-2 * (1 - t/6)**3, t) - (1 - t/6)**2) == 0 and sp.diff(1 - t/6, t) == -R(1, 6)
     and sp.simplify(60 * (-2 * (1 - t/6)**3) - primitiva_tronco) == 0
     and sp.simplify(sp.diff(60 * (-2 * (1 - t/6)**3), t) - 60 * (1 - t/6)**2) == 0,
     "combinada: −2(1 − t/6)³ es primitiva de (1 − t/6)², con derivada interior −1/6; con el factor 60 queda −120(1 − t/6)³",
     en=("respuestas:combinada", r"-120\left[\left(1 - \dfrac{t}{6}\right)^3\right]_0^3"))
V.ok(R(1, 2)**3 == R(1, 8) and (1 - R(3, 6))**3 == R(1, 8) and (1 - R(0, 6))**3 == 1
     and -120 * (R(1, 8) - 1) == 105 and 120 * R(7, 8) == 105 and W_tronco == 105,
     "combinada: −120(1/8 − 1) = 105, con (1/2)³ = 1/8 en t = 3 y 1 en t = 0",
     en=("respuestas:combinada", r"-120\left(\dfrac{1}{8} - 1\right) = 105"))
V.igual(W_tronco, (60*H_tronco - 15*(H_tronco - 3))/3,
        "combinada: el volumen coincide con la diferencia de pirámides",
        en=("respuestas:combinada", "Por diferencia de pirámides"))
V.confirmar("respuestas:combinada", "H", H_tronco)
V.confirmar("respuestas:combinada", "S", S_tronco)
V.confirmar("respuestas:combinada", "W", W_tronco)
V.ok(r"\Respuesta{$S(t) = \left(10 - \dfrac{5t}{3}\right)(6 - t)$, y el volumen del tronco es $105$.}" in _resp
     and not repite_clave({W_tronco}, {_nt(r"\left(10 - \dfrac{5t}{3}\right)(6 - t)")}),
     "combinada: área y volumen impresos comprobados, distintos de las claves oficiales")

V.fin()
