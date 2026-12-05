"""Verificación de la Herramienta «Volúmenes por secciones» (CAL.VOLSEC).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
Cubre: la demostración (Fubini sobre un sólido concreto, revolución, corona, esfera), cada afirmación de
«Cuándo sirve» y «Cuándo no sirve» (con sus contraejemplos), las remisiones contra el enunciado y la clave
oficial de datos/problemas.csv, y las coordenadas de la figura.

Uso:  python contenido/herramientas/CAL.VOLSEC/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
x, y, z = sp.symbols("x y z", real=True)
t = sp.Symbol("t", real=True)
r, h, R, c = sp.symbols("r h R c", positive=True)
sig = sp.Symbol("sigma", positive=True)
rho, th = sp.symbols("rho theta", positive=True)
H = sp.Rational

csv = {f["id"]: f for f in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
cl = lambda i: csv[i]["clave"].replace(" ", "")


def disco(r_ext, r_int=0):
    """Área de la corona r_int ≤ ρ ≤ r_ext, integrando en coordenadas polares (no se usa la fórmula π r²)."""
    return sp.integrate(sp.integrate(rho, (rho, r_int, r_ext)), (th, 0, 2 * sp.pi))


# =====================================================================================================
# 1. Demostración
# =====================================================================================================
V.exento("herramienta", r"V = \iiint_S dx\,dy\,dz", "definición de volumen (integral triple de 1)")

# Fubini sobre un sólido concreto S = {0 ≤ z ≤ 2, x² + y² ≤ z} (paraboloide): por secciones z = t (primero en x e y)
# y, de forma independiente, primero en z y al final sobre el disco x² + y² ≤ 2.
A_t = disco(sp.sqrt(t))
V_secc = sp.integrate(A_t, (t, 0, 2))
V_otro = sp.integrate(sp.integrate((2 - rho**2) * rho, (rho, 0, sp.sqrt(2))), (th, 0, 2 * sp.pi))
V.ok(sp.simplify(A_t - sp.pi * t) == 0 and V_secc == 2 * sp.pi and sp.simplify(V_otro - V_secc) == 0,
     "Fubini en el paraboloide 0 ≤ z ≤ 2, x² + y² ≤ z: las secciones z = t son discos de área πt y ∫₀² πt dt = 2π; "
     "integrando primero en z y después sobre el disco x² + y² ≤ 2 (otro orden) también sale 2π",
     en=[("herramienta", r"V = \int_a^b \left(\iint_{S_t} dx\,dy\right) dt"),
         ("herramienta", r"\iint_{S_t} dx\,dy = A(t)")])

# Revolución: (x, y, z) ∈ S ⇔ a ≤ x ≤ b y y² + z² ≤ f(x)². Con f = √(R² − x²), S es la bola de radio R.
V.ok(sp.expand((x**2 + y**2 + z**2 - R**2) - ((y**2 + z**2) - (R**2 - x**2))) == 0
     and sp.simplify(disco(sp.sqrt(R**2 - t**2)) - sp.pi * (R**2 - t**2)) == 0
     and sp.simplify(disco(c) - sp.pi * c**2) == 0,
     "y² + z² ≤ R² − x² ⇔ x² + y² + z² ≤ R² (con f = √(R² − x²) el sólido es la bola); el círculo y² + z² ≤ ρ² tiene "
     "área πρ² (integral polar): la sección por x = t es un círculo de área π f(t)²",
     en=("herramienta", r"(x, y, z) \in S \iff a \le x \le b"))

# Fórmula de revolución: cono (f = cx) y esfera, con su fórmula clásica
V_cono = sp.pi * sp.integrate((c * x)**2, (x, 0, h))
V_esf = sp.pi * sp.integrate(r**2 - x**2, (x, -r, r))
V.ok(sp.simplify(V_cono - H(1, 3) * sp.pi * (c * h)**2 * h) == 0 and V_esf == H(4, 3) * sp.pi * r**3,
     "π ∫ f² dx reproduce el cono (f = cx, radio ch, V = π(ch)²h/3) y la esfera (V = 4πr³/3)",
     en=("herramienta", r"A(t) = \pi f(t)^2, \qquad V = \pi \int_a^b f(x)^2\,dx"))

# Corona g ≤ ρ ≤ f: π(f² − g²); cilindro de radio 2 y longitud 3 con agujero de radio 1
fa, ga = sp.symbols("f_a g_a", positive=True)
V.ok(sp.simplify(disco(fa, ga) - sp.pi * (fa**2 - ga**2)) == 0
     and sp.pi * sp.integrate(2**2 - 1**2, (x, 0, 3)) == 9 * sp.pi == sp.pi * 2**2 * 3 - sp.pi * 1**2 * 3,
     "corona g ≤ ρ ≤ f: área π(f² − g²) (integral polar); cilindro de radio 2 y longitud 3 con agujero de radio 1: 12π − 3π = 9π",
     en=("herramienta", r"g(t)^2 \le y^2 + z^2 \le f(t)^2"))

# Esfera (último renglón de la demostración)
V.ok(sp.pi * sp.integrate(r**2 - x**2, (x, -r, r)) == sp.pi * (2 * r**3 - 2 * r**3 / 3) == H(4, 3) * sp.pi * r**3,
     "π ∫₋ᵣʳ (r² − x²) dx = π(2r³ − 2r³/3) = 4πr³/3",
     en=("herramienta", r"V = \pi \int_{-r}^{r} (r^2 - x^2)\,dx = \pi\left(2r^3 - \dfrac{2r^3}{3}\right)"))

# =====================================================================================================
# 2. Resultado: áreas de las secciones tipo (cuadrado, triángulo rectángulo isósceles, círculo, corona)
# =====================================================================================================
lado, cat = sp.symbols("lado cat", positive=True)
ri, re_ = sp.symbols("r_i r_e", positive=True)
V.ok(sp.integrate(sp.integrate(1, (y, 0, lado)), (x, 0, lado)) == lado**2
     and sp.integrate(sp.integrate(1, (y, 0, cat - x)), (x, 0, cat)) == cat**2 / 2
     and sp.simplify(disco(re_, ri) - sp.pi * (re_**2 - ri**2)) == 0,
     "áreas de las secciones tipo (integrales dobles): cuadrado ℓ², triángulo rectángulo isósceles de cateto c, c²/2, "
     "círculo πρ² y corona π(ρ_e² − ρ_i²)")

# =====================================================================================================
# 3. Cuándo sirve
# =====================================================================================================
# 1.º  B2017-3 y B2016-2: primero el área de la sección y después el volumen; el volumen es la integral de esa área
e17, e16 = csv["B2017-3"]["enunciado"], csv["B2016-2"]["enunciado"]
r_, t_ = sp.symbols("r_ t_", positive=True)
V.ok(e17.find("cross section") < e17.find("Express the volume") and e16.find("cross section") < e16.find("Calculate the volume")
     and "plane \\(z = t\\)" in e17 and "plane \\(x = t\\)" in e16 and "cylinders" in e17 and "cylinder" in e16
     and sp.integrate(4 * (r_**2 - t_**2), (t_, -r_, r_)) == H(16, 3) * r_**3 and r"\dfrac{16}{3}r^{3}" in csv["B2017-3"]["clave"]
     and sp.integrate(H(1, 2) * (r_**2 - t_**2), (t_, -r_, r_)) == H(2, 3) * r_**3 and r"\dfrac{2}{3}r^{3}" in csv["B2016-2"]["clave"],
     "citas B2017-3 y B2016-2: ambos piden primero el área de la sección por un plano coordenado (z = t, x = t) y después el "
     "volumen, que en la clave oficial es la integral del área de la sección (comprobado)")

# 2.º  Simetría: A par ⇒ V = 2 ∫₀ᵇ A; y partir en t₀ cuando aparece |t| (octaedro regular de arista 1)
A_par = sp.pi * (r**2 - t**2)
V.ok(sp.integrate(A_par, (t, -r, r)) == 2 * sp.integrate(A_par, (t, 0, r)) and sp.simplify(A_par.subs(t, -t) - A_par) == 0,
     "A(t) = π(r² − t²) es par y ∫₋ᵣʳ A = 2 ∫₀ʳ A",
     en=("herramienta", r"V = 2\int_0^b A(t)\,dt"))
bb = sp.sqrt(2) / 2
A_oct = (1 - sp.sqrt(2) * sp.Abs(t))**2          # octaedro regular de arista 1: sección cuadrada de lado 1 − √2|t|
V_oct = 2 * sp.integrate((1 - sp.sqrt(2) * t)**2, (t, 0, bb))
V_sin_partir = sp.integrate((1 - sp.sqrt(2) * t)**2, (t, -bb, bb))      # error: usar la fórmula de t ≥ 0 en todo el intervalo
V.ok(sp.simplify(V_oct - sp.sqrt(2) / 3) == 0 and sp.simplify(sp.integrate(A_oct, (t, -bb, bb)) - V_oct) == 0
     and sp.simplify(V_sin_partir - V_oct) != 0 and sp.simplify(A_oct.subs(t, bb)) == 0 and sp.simplify(A_oct.subs(t, 0)) == 1,
     "octaedro regular de arista 1: A(t) = (1 − √2|t|)² cambia de fórmula en t = 0; V = 2∫₀^{√2/2} (1 − √2 t)² dt = √2/3, "
     "y usar la fórmula de t ≥ 0 en todo [−√2/2, √2/2] da otro valor")

# 3.º  m(b − a) ≤ V ≤ M(b − a) (con m y M el menor y el mayor valor de A en [a, b])
casos = [(sp.pi * (1 - t**2), -1, 1, 0, sp.pi), (4 * (1 - t**2), -1, 1, 0, 4), (t**2 + 1, 0, 3, 1, 10),
         (sp.sin(t) + 2, 0, 5, 1, 3)]
cota = True
for Af, a0, b0, m0, M0 in casos:
    Vv = sp.N(sp.integrate(Af, (t, a0, b0)))
    muestras = [sp.N(Af.subs(t, a0 + (b0 - a0) * H(i, 400))) for i in range(401)]
    cota &= (abs(min(muestras) - m0) < 1e-3 and abs(max(muestras) - M0) < 1e-3
             and m0 * (b0 - a0) <= Vv <= M0 * (b0 - a0))
V.ok(cota, "m(b − a) ≤ ∫ₐᵇ A ≤ M(b − a), con m y M el mínimo y el máximo de A, en cuatro ejemplos (esfera, 4(1 − t²), t² + 1 y sen t + 2)",
     en=("herramienta", r"m\,(b - a) \le V \le M\,(b - a)"))

# 4.º  B2020-3 (3): paramétricas con x creciente, V = π ∫ y² x′ dθ = 5π² (clave oficial)
thh = sp.Symbol("thh", real=True)
xt, yt = thh - sp.sin(thh), 1 - sp.cos(thh)
V20 = sp.pi * sp.integrate(sp.expand(yt**2 * sp.diff(xt, thh)), (thh, 0, 2 * sp.pi))
V.ok(sp.simplify(V20 - 5 * sp.pi**2) == 0 and sp.simplify(sp.diff(xt, thh) - yt) == 0 and r"5\pi^{2}" in cl("B2020-3")
     and "rotation" in csv["B2020-3"]["enunciado"] and "\\(x\\)-axis" in csv["B2020-3"]["enunciado"]
     and "parametric" in csv["B2020-3"]["enunciado"],
     "cita B2020-3 (3): curva paramétrica, giro alrededor del eje x, x(θ) creciente (x′ = 1 − cos θ ≥ 0) y π ∫ y² x′ dθ = 5π² (clave oficial)")

# =====================================================================================================
# 4. Cuándo no sirve
# =====================================================================================================
# Cubo [0,1]³ cortado por los planos x + y = t: rectángulo de lados √2 t y 1 (0 ≤ t ≤ 1), √2 (2 − t) y 1 (1 ≤ t ≤ 2)
def lados(P):
    u_, v_ = sp.Matrix(P[1]) - sp.Matrix(P[0]), sp.Matrix(P[3]) - sp.Matrix(P[0])
    w_ = sp.Matrix(P[2]) - sp.Matrix(P[0])
    assert u_.dot(v_) == 0 and sp.simplify(w_ - u_ - v_) == sp.zeros(3, 1)          # rectángulo
    return sp.sqrt(u_.dot(u_)), sp.sqrt(v_.dot(v_))


P1 = [(t, 0, 0), (0, t, 0), (0, t, 1), (t, 0, 1)]                        # 0 ≤ t ≤ 1
P2 = [(1, t - 1, 0), (t - 1, 1, 0), (t - 1, 1, 1), (1, t - 1, 1)]        # 1 ≤ t ≤ 2
def area_en(P, v):
    a_, b_ = lados([tuple(sp.sympify(co).subs(t, v) for co in Q) for Q in P])
    return sp.simplify(a_ * b_)


muestras1 = [H(i, 10) for i in range(1, 11)]                              # 0 < t ≤ 1
muestras2 = [1 + H(i, 10) for i in range(0, 10)]                          # 1 ≤ t < 2
en_plano = all(sp.simplify(Q[0] + Q[1] - t) == 0 for Q in P1 + P2)
V.ok(en_plano
     and all(area_en(P1, v) == sp.sqrt(2) * v for v in muestras1)
     and all(area_en(P2, v) == sp.sqrt(2) * (2 - v) for v in muestras2)
     and sp.integrate(sp.sqrt(2) * t, (t, 0, 1)) + sp.integrate(sp.sqrt(2) * (2 - t), (t, 1, 2)) == sp.sqrt(2),
     "cubo [0,1]³ cortado por x + y = t: todos los vértices cumplen x + y = t; rectángulo de lados √2·t y 1 (0 ≤ t ≤ 1) y √2(2 − t) y 1 "
     "(1 ≤ t ≤ 2), comprobado en 20 valores de t; ∫₀² A dt = √2 ≠ 1",
     en=("herramienta", r"\int_0^2 A\,dt = \sqrt{2}"))
n = sp.Matrix([1, 1, 0])
V_corr = sp.integrate(sp.sqrt(2) * t / sp.sqrt(n.dot(n)), (t, 0, 1)) + sp.integrate(sp.sqrt(2) * (2 - t) / sp.sqrt(n.dot(n)), (t, 1, 2))
V.ok(n.dot(n) == 2 and V_corr == 1,
     "la distancia entre x + y = 0 y x + y = t es t/|(1, 1, 0)| = t/√2; ∫ A ds = ∫ A dt/√2 = 1, el volumen del cubo",
     en=("herramienta", r"s = t/\sqrt{2}"))

# Revolución con g < 0: región entre f = 1 y g = −1 sobre [0, 1] → cilindro de radio 1 y longitud 1 (volumen π)
V.ok(sp.pi * 1**2 * 1 == sp.pi and sp.pi * sp.integrate(1**2 - (-1)**2, (x, 0, 1)) == 0 and max(1, -(-1)) == 1,
     "región entre f = 1 y g = −1 sobre [0, 1]: cilindro de radio 1 y longitud 1 (volumen π), mientras π ∫ (f² − g²) dx = 0",
     en=("herramienta", r"\pi\int_0^1 \bigl(1^2 - (-1)^2\bigr)\,dx = 0"))
# con g < 0 < f, p. ej. f = 2 y g = −1 sobre [0, 1]: radio max{f, −g} = 2 y volumen 4π, no π ∫ (f² − g²) = 3π
V.ok(sp.pi * max(2, -(-1))**2 * 1 == 4 * sp.pi and sp.pi * sp.integrate(2**2 - (-1)**2, (x, 0, 1)) == 3 * sp.pi
     and sp.Max(2, 1) == 2 and sp.Max(1, 3) == 3,
     "con g < 0 < f (f = 2, g = −1) el radio de la sección es max{f, −g} = 2 y V = 4π, no π ∫ (f² − g²) = 3π")

# El corte horizontal correcto es una corona. Con y = √x, los círculos
# del radio interior pertenecen a otra región y su volumen es distinto.
V_cas = 2 * sp.pi * sp.integrate(x * sp.sqrt(x), (x, 0, 1))
V_ara = sp.pi * sp.integrate(1 - y**4, (y, 0, 1))
V_cir = sp.pi * sp.integrate(y**4, (y, 0, 1))
V.ok(V_cas == V_ara == H(4, 5) * sp.pi and V_cir == H(1, 5) * sp.pi and V_cir != V_ara,
     "y = √x en [0, 1]: los cascarones y las coronas dan 4π/5, y los círculos interiores dan π/5",
     en=("herramienta", r"\pi\int_0^1 (1 - y^4)\,dy"))
V_cas2 = 2 * sp.pi * sp.integrate(x * 2 * x, (x, 1, 2))
V_ara2 = sp.pi * sp.integrate(2**2 - 1**2, (y, 0, 2)) + sp.pi * sp.integrate(2**2 - (y / 2)**2, (y, 2, 4))
V.ok(V_cas2 == V_ara2 == H(28, 3) * sp.pi,
     "y = 2x en [1, 2]: las coronas cambian de radio interior en y = 2 y coinciden con los cascarones")

# Radios que no forman un intervalo: f(x) = (x − 2)² sobre [0, 4]. A cada altura y, con 0 < y < 4, los radios
# admitidos son [0, 2 − √y] ∪ [2 + √y, 4]: un círculo (incluye el radio 0) y una corona. Los cascarones no los necesitan.
TEXTO = " ".join((CARPETA / "herramienta.tex").read_text(encoding="utf-8").split())
yp = sp.Symbol("yp", positive=True)
f_ni = (x - 2)**2
radios = {h0: sp.Intersection(sp.Interval(0, 4), sp.solveset(f_ni >= h0, x, sp.S.Reals)) for h0 in (H(1, 4), 1, 2, H(7, 2))}
V_cas_ni = 2 * sp.pi * sp.integrate(x * f_ni, (x, 0, 4))
V_secc_ni = sp.pi * sp.integrate((2 - sp.sqrt(yp))**2 + 4**2 - (2 + sp.sqrt(yp))**2, (yp, 0, 4))
V_una_corona = sp.pi * sp.integrate(4**2 - (2 + sp.sqrt(yp))**2, (yp, 0, 4))
V.ok(all(isinstance(rad, sp.Union) and len(rad.args) == 2 and 0 in rad
         and rad == sp.Union(sp.Interval(0, 2 - sp.sqrt(h0)), sp.Interval(2 + sp.sqrt(h0), 4)) for h0, rad in radios.items())
     and radios[1] == sp.Union(sp.Interval(0, 1), sp.Interval(3, 4))
     and V_cas_ni == V_secc_ni == H(64, 3) * sp.pi and V_una_corona != V_cas_ni
     and "si forman varios intervalos, la sección reúne una corona por cada uno (un círculo, si el intervalo incluye el radio $0$)" in TEXTO
     and "Los cascarones evitan hallar esos radios a cada altura, porque integran directamente en $x$" in TEXTO,
     "f(x) = (x − 2)² sobre [0, 4]: a cada altura 0 < y < 4 los radios admitidos son [0, 2 − √y] ∪ [2 + √y, 4], dos intervalos "
     "(con y = 1, [0, 1] ∪ [3, 4]), un círculo y una corona; las secciones dan π∫₀⁴ [(2 − √y)² + 4² − (2 + √y)²] dy = 64π/3, "
     "igual que los cascarones 2π∫₀⁴ x(x − 2)² dx, y tomar una sola corona da otro volumen; las frases están en el texto")

# Superficie: cono de radio 3 y altura 4
rad = 3 * (1 - t / 4)
perimetros = sp.integrate(2 * sp.pi * rad, (t, 0, 4))
lateral = sp.pi * 3 * sp.sqrt(3**2 + 4**2)
V.ok(perimetros == 12 * sp.pi and lateral == 15 * sp.pi and perimetros != lateral,
     "cono de radio 3 y altura 4: ∫₀⁴ 2π·3(1 − t/4) dt = 12π, pero el área lateral es π·3·√(3² + 4²) = 15π")
# Cilindro recto de radio R y altura h (pared perpendicular a los planos de corte): la integral de los perímetros SÍ es el área lateral.
# El área lateral se calcula aparte, como integral de superficie de la parametrización (R cos θ, R sen θ, t): |∂/∂θ × ∂/∂t| = R.
_par = sp.Matrix([R * sp.cos(th), R * sp.sin(th), t])
_normal = _par.diff(th).cross(_par.diff(t))
_elem = sp.simplify(sp.sqrt(_normal.dot(_normal)))
_lateral_cil = sp.integrate(sp.integrate(_elem, (th, 0, 2 * sp.pi)), (t, 0, h))
_perim_cil = sp.integrate(2 * sp.pi * R, (t, 0, h))
V.ok(_elem == R and sp.simplify(_perim_cil - 2 * sp.pi * R * h) == 0 and sp.simplify(_lateral_cil - 2 * sp.pi * R * h) == 0
     and sp.simplify(_perim_cil - _lateral_cil) == 0,
     "cilindro recto de radio R y altura h (pared perpendicular a los cortes): ∫₀ʰ 2πR dt = 2πRh es el área lateral, "
     "calculada aparte como integral de superficie (elemento R dθ dt)",
     en=("herramienta", r"\int_0^h 2\pi R\,dt = 2\pi R h"))
# B2016-2 (3) y (4): se pide el área de la pared lateral, con a = longitud de arco y b = altura de la pared
V.ok("arc" in e16 and "(3)" in e16 and "(4)" in e16 and "area of the side" in e16
     and sp.integrate(r * sp.sin(th) * r, (th, 0, sp.pi)) == 2 * r**2 and r"2r^{2}" in cl("B2016-2"),
     "cita B2016-2 (3)-(4): área de la pared lateral con a = longitud de arco y b = altura; ∫ b da = ∫₀^π r sen θ · r dθ = 2r² (clave oficial)")
V.ok(sp.integrate(sig, (t, 0, h)) == sig * h and sp.integrate(sig * ((h - t) / h)**2, (t, 0, h)) == sig * h / 3,
     "prisma (A = σ constante): V = σh; pirámide o cono (A = σ((h − t)/h)²): V = σh/3")

# =====================================================================================================
# 5. Figura (figuras/herramienta.tex)
# =====================================================================================================
fig = (CARPETA / "figuras" / "herramienta.tex").read_text(encoding="utf-8")
K = H(28, 100)
rho_f = lambda z_: H(11, 10) + H(55, 100) * z_ - H(125, 1000) * z_**2
drho_f = lambda z_: H(55, 100) - H(25, 100) * z_
zb, zt, dz = 4, H(12, 5), H(1, 5)


def num(v):
    s = f"{float(v):.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


V.ok(rho_f(0) == H(11, 10) and rho_f(zb) == H(13, 10) and rho_f(zt) == H(17, 10) and 0 < zt < zt + dz < zb
     and all(rho_f(H(i, 24) * zb) > 0 for i in range(25)),
     "figura: radio ρ(z) = 1.1 + 0.55z − 0.125z²: ρ(0) = 1.1, ρ(4) = 1.3, ρ(2.4) = 1.7 y ρ > 0 en [0, 4]; a < t < t + dt < b")
puntos_ok = True
for sg in (-1, 1):
    for i in range(25):
        z_ = H(i, 24) * zb
        X = sg * rho_f(z_) * sp.sqrt(1 - (K * drho_f(z_))**2)
        Y = z_ - K**2 * rho_f(z_) * drho_f(z_)
        puntos_ok &= f"({num(X)},{num(Y)})" in fig
V.ok(puntos_ok, "figura: los 50 puntos de la silueta (±ρ√(1 − k²ρ′²), z − k²ρρ′), con k = 0.28, son los del archivo de la figura")
# la silueta toca la elipse de cada cota: sen φ = −kρ′ en el punto de contacto, que está sobre la elipse
tang = True
for z_ in (0, zt, zb):
    sph = -K * drho_f(z_)
    X = rho_f(z_) * sp.sqrt(1 - sph**2)
    Y = z_ + K * rho_f(z_) * sph
    tang &= (sp.simplify((X / rho_f(z_))**2 + ((Y - z_) / (K * rho_f(z_)))**2 - 1) == 0
             and sp.simplify(Y - (z_ - K**2 * rho_f(z_) * drho_f(z_))) == 0)
V.ok(tang, "figura: la silueta toca la elipse de cada cota (z = 0, t, b) en un punto de ella: (X/ρ)² + ((Y − z)/(kρ))² = 1")
V.ok(f"({num(rho_f(zt))},{num(zt)})" in fig and f"({num(rho_f(zb))},{num(zb)})" in fig and "at (0,2.4) {$A(t)$}" in fig,
     "figura: la elipse de la sección z = t = 2.4 arranca en (1.7, 2.4), la de la base superior en (1.3, 4) y A(t) está en (0, 2.4)")
V.ok(all(f"{{${nm}$}}" in fig for nm in ("a", "t", "b", "z", "dt")) and "x=7mm, y=7mm" in fig,
     "figura: están los rótulos a, t, b, z y dt; escala 7 mm por unidad")
# anchura: de −2.35 − 0.08 (marca) − 0.4 (rótulo) a ρ_máx + 0.12 + 0.12 + 0.6 (llave y «dt») < 41.9 mm
izq = H(235, 100) + H(8, 100) + H(4, 10)
der = H(1705, 1000) + H(12, 100) + H(12, 100) + H(6, 10)
V.ok((izq + der) * 7 < H(419, 10), f"figura: anchura estimada ({float(izq + der):.2f} u × 7 mm = {float((izq + der) * 7):.1f} mm) < 41.9 mm")

V.fin()
