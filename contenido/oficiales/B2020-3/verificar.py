"""Verificación de MEXT 2020 · Sección 3 (B2020-3).

Comprueba la pendiente, el área y el volumen de la cicloide (clave oficial de 3 casillas), la hipótesis
de la sustitución (x' >= 0, nula solo en los extremos), la generalización al radio a, las cotas de la
Discusión (concavidad, triángulo y rectángulo, Cauchy–Schwarz), el método directo con integrales de
Wallis, la regla de la región entre dos ramas (por cortes horizontales), el error de la Trampa, las cuatro prácticas (gemela, variación, transferencia y combinada, con sus
respuestas únicas y distintas de cualquier clave oficial), la propiedad que conserva la gemela, las
coordenadas de la figura y las citas a otros oficiales.

Las integrales en θ no las interpreta la máquina sola (el diferencial es «d\\theta»): cada renglón con
integrales se cubre con una comprobación explícita que lo cita (en=...).

Uso:  python contenido/oficiales/B2020-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
th, x, u = V.simbolos("theta x u")
a_ = sp.Symbol("a", positive=True)
R = sp.Rational
pi = sp.pi
RAIZ = Path(__file__).resolve().parents[3]
probs = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


def I(f, lo, hi, var=th):
    """Integral definida exacta."""
    return sp.simplify(sp.integrate(f, (var, lo, hi)))


def cero(e):
    return sp.simplify(e) == 0


def num_igual(f, g, puntos, tol=1e-12):
    return all(abs(float(sp.N(f.subs(th, p) - g.subs(th, p), 30))) < tol for p in puntos)


def cubre(archivo, fragmentos, cond, msg):
    V.ok(bool(cond), msg, en=[(archivo, f) for f in fragmentos])


C, S_ = sp.cos(th), sp.sin(th)
PTS = [R(1, 3), R(7, 10), 1, R(5, 2), 4, R(11, 2)]          # puntos de prueba en (0, 2π)

# =============================================================================================
# 1. El oficial: pendiente, área y volumen
# =============================================================================================
xs, ys = th - S_, 1 - C
dx_, dy_ = sp.diff(xs, th), sp.diff(ys, th)
pend = S_ / (1 - C)
S = I(ys * dx_, 0, 2 * pi)
Vol = pi * I(ys**2 * dx_, 0, 2 * pi)

# --- (1) pendiente
cubre("solucion", [r"Derivamos respecto del parámetro"],
      cero(dx_ - (1 - C)) and cero(dy_ - S_),
      "(1): x' = 1 - cos θ e y' = sin θ")
cubre("solucion", [r"Donde $x'(\theta) \neq 0$, es decir"],
      cero(dy_ / dx_ - pend) and all(float(dx_.subs(th, p)) != 0 for p in PTS),
      "(1): dy/dx = y'/x' = sin θ/(1 - cos θ), con x' != 0 en (0, 2π)")
cubre("solucion", [r"Con $\sin\theta = 2\sin\frac{\theta}{2}"],
      num_igual(pend, sp.cot(th / 2), PTS)
      and num_igual(S_, 2 * sp.sin(th / 2) * sp.cos(th / 2), PTS)
      and num_igual(1 - C, 2 * sp.sin(th / 2)**2, PTS),
      "(1): sin θ = 2 sin(θ/2) cos(θ/2), 1 - cos θ = 2 sin²(θ/2), luego dy/dx = cot(θ/2)")
cubre("solucion", [r"En $\theta = \pi$ la pendiente es"],
      sp.cot(pi / 2) == 0 and ys.subs(th, pi) == 2 and xs.subs(th, pi) == pi
      and sp.limit(sp.cot(th / 2), th, 0, "+") == sp.oo
      and sp.limit(sp.cot(th / 2), th, 2 * pi, "-") == -sp.oo
      and sp.limit(pend, th, 0, "+") == sp.oo,
      "(1): pendiente 0 en la cima (π, 2); límites +∞ en 0⁺ y -∞ en 2π⁻")

# --- (2) área
cubre("solucion", [r"En $[0, 2\pi]$, $y = 0 \iff"],
      sp.solveset(sp.Eq(ys, 0), th, sp.Interval(0, 2 * pi)) == sp.FiniteSet(0, 2 * pi)
      and xs.subs(th, 0) == 0 and xs.subs(th, 2 * pi) == 2 * pi,
      "(2): y = 0 solo en θ = 0 y 2π, con x(0) = 0 y x(2π) = 2π")
cubre("solucion", [r"$x'(\theta) = 1 - \cos\theta \ge 0$ y solo se anula"],
      sp.solveset(sp.Eq(dx_, 0), th, sp.Interval(0, 2 * pi)) == sp.FiniteSet(0, 2 * pi)
      and all(float(dx_.subs(th, p)) > 0 for p in PTS) and all(float(ys.subs(th, p)) > 0 for p in PTS),
      "(2): x' >= 0 con ceros solo en 0 y 2π; y >= 0")
cuad = sp.expand((1 - C) ** 2)
cubre("solucion", [r"\Ini{S}{= \int_0^{2\pi} y\,dx"],
      cero(ys * dx_ - (1 - C) ** 2) and I((1 - C) * (1 - C), 0, 2 * pi) == 3 * pi,
      "(2): S = ∫ y dx = ∫_0^{2π} (1 - cos θ)² dθ (dx = x' dθ)")
cubre("solucion", [r"\Sig{= \int_0^{2\pi} (1 - 2\cos\theta + \cos^2\theta)"],
      cero(cuad - (1 - 2 * C + C**2)),
      "(2): (1 - cos θ)² = 1 - 2 cos θ + cos² θ")
cubre("solucion", [r"\Sig{= \int_0^{2\pi} \left(\dfrac{3}{2} - 2\cos\theta"],
      num_igual(1 - 2 * C + C**2, R(3, 2) - 2 * C + sp.cos(2 * th) / 2, PTS),
      "(2): cos² θ = (1 + cos 2θ)/2 da 3/2 - 2 cos θ + (1/2) cos 2θ")
prim_S = R(3, 2) * th - 2 * S_ + sp.sin(2 * th) / 4
cubre("solucion", [r"\Sig{= \left[\dfrac{3}{2}\,\theta - 2\sin\theta + \dfrac{1}{4}\sin 2\theta\right]_0^{2\pi}}"],
      cero(sp.diff(prim_S, th) - (R(3, 2) - 2 * C + sp.cos(2 * th) / 2))
      and prim_S.subs(th, 2 * pi) - prim_S.subs(th, 0) == 3 * pi,
      "(2): la primitiva derivada devuelve el integrando y vale 3π entre 0 y 2π")

# --- (3) volumen
cubre("solucion", [r"Un plano perpendicular al eje $x$ corta"],
      cero(pi * ys**2 * dx_ - pi * (1 - C) ** 2 * (1 - C)) and Vol == 5 * pi**2,
      "(3): V = ∫ π y² dx = π ∫_0^{2π} (1 - cos θ)³ dθ")
cubo = sp.expand((1 - C) ** 3)
cubre("solucion", [r"\Ini{V}{= \pi\int_0^{2\pi} (1 - 3\cos\theta"],
      cero(cubo - (1 - 3 * C + 3 * C**2 - C**3)),
      "(3): (1 - cos θ)³ = 1 - 3 cos θ + 3 cos² θ - cos³ θ")
cubre("solucion", [r"$\displaystyle\int_0^{2\pi} \cos^2\theta\,d\theta = \pi$"],
      I(C**2, 0, 2 * pi) == pi and I(C, 0, 2 * pi) == 0 and I(R(1, 2) * (1 + sp.cos(2 * th)), 0, 2 * pi) == pi,
      "(3): ∫_0^{2π} cos² θ dθ = π y ∫_0^{2π} cos θ dθ = 0")
cubre("solucion", [r"Para la potencia impar, $\cos^3\theta"],
      num_igual(C**3, C * (1 - S_**2), PTS)
      and cero(sp.diff(S_ - S_**3 / 3, th) - C**3)
      and (S_ - S_**3 / 3).subs(th, 2 * pi) - (S_ - S_**3 / 3).subs(th, 0) == 0
      and I(C**3, 0, 2 * pi) == 0,
      "(3): cos³ θ = cos θ (1 - sin² θ), primitiva sin θ - sin³ θ/3 y ∫_0^{2π} cos³ θ dθ = 0")
cubre("solucion", [r"\Ini[Sustituyendo:]{V}{= \pi\,(2\pi - 3\cdot 0"],
      pi * (2 * pi - 3 * 0 + 3 * pi - 0) == 5 * pi**2,
      "(3): π (2π - 3·0 + 3π - 0) = 5π²")
V.clave([r"\dfrac{\sin\theta}{1 - \cos\theta}", S, Vol])
V.ok(S == 3 * pi and Vol == 5 * pi**2 and cero(pend - sp.sin(th) / (1 - sp.cos(th))),
     "resultado: S = 3π y V = 5π² (integración exacta con SymPy)")

# Enunciado fiel (el CSV conserva etiquetas (1)-(3) y sus cifras; se compara aparte)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 3 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 3,
     "enunciado y traducción: 3 casillas ① a ③ en el orden de la clave")

# Figura de la solución
V.ok(xs.subs(th, pi) == pi and ys.subs(th, pi) == 2 and xs.subs(th, 2 * pi) == 2 * pi and ys.subs(th, 2 * pi) == 0
     and abs(float(xs.subs(th, R(19, 10))) - 0.9537) < 5e-5 and abs(float(ys.subs(th, R(19, 10))) - 1.3233) < 5e-5
     and all(-0.5 < float(xs.subs(th, p)) < 6.9 and -0.5 < float(ys.subs(th, p)) < 2.6 for p in PTS)
     and 6.9 - (-0.5) <= 7.4 + 1e-9 and (6.9 + 0.5) * 5.3 <= 41.9,
     "figura solucion: cima (π, 2), extremos (0, 0) y (2π, 0), franja en θ = 1.9 (x = 0.9537, y = 1.3233), ventana [-0.5, 6.9] × [-0.5, 2.6] y ancho 39.2 mm")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Apartado 1: circunferencia rodante y radio a
V.ok(cero((xs - th) ** 2 + (ys - 1) ** 2 - 1)
     and xs.subs(th, 0) == 0 and ys.subs(th, 0) == 0,
     "Discusión 1: el punto (θ - sin θ, 1 - cos θ) está a distancia 1 del centro (θ, 1): rueda sin deslizar")
xa_, ya_ = a_ * (th - S_), a_ * (1 - C)
dxa_, dya_ = sp.diff(xa_, th), sp.diff(ya_, th)
Sa = I(ya_ * dxa_, 0, 2 * pi)
Va = pi * I(ya_**2 * dxa_, 0, 2 * pi)
cubre("solucion", [r"\Ini{\dfrac{dy}{dx}}{= \dfrac{a\sin\theta}{a\,(1 - \cos\theta)}"],
      cero(dya_ / dxa_ - pend),
      "Discusión 1: con radio a, dy/dx = sin θ/(1 - cos θ) (a se simplifica)")
cubre("solucion", [r"\Ini{S}{= \int_0^{2\pi} a\,(1 - \cos\theta)"],
      cero(Sa - 3 * pi * a_**2),
      "Discusión 1: con radio a, S = 3π a²")
cubre("solucion", [r"\Ini{V}{= \pi\int_0^{2\pi} a^2"],
      cero(Va - 5 * pi**2 * a_**3),
      "Discusión 1: con radio a, V = 5π² a³")

# Apartado 2: concavidad, triángulo, rectángulo, Cauchy–Schwarz
d2 = sp.simplify(sp.diff(sp.cot(th / 2), th) / dx_)
V.ok(cero(d2 + 1 / (4 * sp.sin(th / 2) ** 4)) and all(float(d2.subs(th, p)) < 0 for p in PTS)
     and all(float(sp.diff(sp.cot(th / 2), th).subs(th, p)) < 0 for p in PTS),
     "Discusión 2: cot(θ/2) decrece, x crece con θ y d²y/dx² = -1/(4 sin⁴(θ/2)) < 0: el arco es cóncavo")
# el arco queda sobre el triángulo de vértices (0,0), (π,2), (2π,0) y bajo el rectángulo [0,2π]×[0,2]
def _tienda(xv):
    return 2 * xv / pi if xv <= pi else 2 * (2 * pi - xv) / pi
mallas = [R(k, 50) * 2 * pi for k in range(1, 50)]
V.ok(all(float(ys.subs(th, p)) >= float(_tienda(xs.subs(th, p))) - 1e-12 and float(ys.subs(th, p)) <= 2 + 1e-12
         for p in mallas)
     and R(1, 2) * 2 * pi * 2 == 2 * pi and 2 * pi * 2 == 4 * pi and 2 * pi < S < 4 * pi,
     "Discusión 2: el arco queda sobre el triángulo (área 2π) y bajo el rectángulo (área 4π): 2π < S = 3π < 4π (49 puntos)")
cubre("solucion", [r"Triángulo $\subset \mathrm{A} \subset$ rectángulo"],
      2 * pi < S < 4 * pi and R(1, 2) * 2 * pi * 2 == 2 * pi,
      "Discusión 2: 2π < 3π < 4π")
y2 = sp.Function("yy")
cubre("solucion", [r"$V = \pi\displaystyle\int y^2\,dx \le"],
      all(float(ys.subs(th, p) ** 2) <= float(2 * ys.subs(th, p)) + 1e-12 for p in mallas)
      and 2 * pi * S == 6 * pi**2 and Vol <= 6 * pi**2,
      "Discusión 2: y² <= 2y porque 0 <= y <= 2, luego V <= 2πS = 6π²")
Iy2 = I(ys**2 * dx_, 0, 2 * pi)         # ∫ y² dx = 5π
cubre("solucion", [r"$S^2 \le \displaystyle\int y^2"],
      S**2 <= Iy2 * 2 * pi and 2 * Vol == 2 * pi * Iy2 and R(1, 2) * S**2 == R(9, 2) * pi**2,
      "Discusión 2: Cauchy–Schwarz con ∫dx = 2π: S² = 9π² <= 2V = 10π², es decir V >= S²/2 = 9π²/2")
V.ok(R(9, 2) * pi**2 <= Vol <= 6 * pi**2 and 4.5 <= 5 <= 6,
     "Discusión 2: 9π²/2 <= V = 5π² <= 6π² (4.5 <= 5 <= 6)")

# Apartado 3: emparejar las dos mitades y generalizar con Wallis.
cubo = (1-C)**3
pareja = sp.expand(cubo + cubo.subs(th, th + pi))
cubre("solucion", [r"(1-\cos\theta)^3+(1+\cos\theta)^3=2+6\cos^2\theta",
                   r"V=\pi\int_0^\pi (2+6\cos^2\theta)\,d\theta",
                   r"V=\pi\left(2\pi+6\cdot\dfrac{\pi}{2}\right)=5\pi^2"],
      sp.expand(pareja - (2+6*C**2)) == 0 and I(C**2, 0, pi) == pi/2
      and pi * I(pareja, 0, pi) == Vol == 5*pi**2,
      "Método directo: emparejar θ y θ+π deja 2+6 cos² θ e integra el volumen 5π²")
W = lambda m_: sp.integrate(sp.sin(u) ** m_, (u, 0, pi))
cubre("solucion", [r"\Ini{\int_0^{2\pi} (1 - \cos\theta)^n\,d\theta}", r"\Sig{= 2^{n+1}\,W_{2n}}"],
      all(sp.simplify(I((1 - C) ** n_, 0, 2 * pi) - 2 ** (n_ + 1) * W(2 * n_)) == 0 for n_ in range(1, 6))
      and all(cero(sp.expand_trig((1 - C) ** n_) - 2 ** n_ * sp.sin(th / 2) ** (2 * n_)) or
              num_igual((1 - C) ** n_, 2 ** n_ * sp.sin(th / 2) ** (2 * n_), PTS) for n_ in range(1, 6))
      and all(sp.simplify(I(sp.sin(th / 2) ** (2 * n_), 0, 2 * pi) - 2 * W(2 * n_)) == 0 for n_ in range(1, 6)),
      "Wallis: ∫_0^{2π} (1 - cos θ)ⁿ dθ = 2ⁿ ∫ sin^{2n}(θ/2) dθ = 2^{n+1} W_{2n}, con n = 1, ..., 5")
cubre("solucion", [r"Por partes, con $m \ge 2$, derivando"],
      all(sp.simplify(W(m_) - (m_ - 1) * (W(m_ - 2) - W(m_))) == 0 for m_ in range(2, 9))
      and all(sp.simplify(sp.integrate(sp.sin(u) ** (m_ - 2) * sp.cos(u) ** 2, (u, 0, pi)) - (W(m_ - 2) - W(m_))) == 0
              for m_ in range(2, 9))
      and all((-sp.sin(u) ** (m_ - 1) * sp.cos(u)).subs(u, pi) - (-sp.sin(u) ** (m_ - 1) * sp.cos(u)).subs(u, 0) == 0
              for m_ in range(2, 9)),
      "Wallis: por partes, W_m = (m - 1)(W_{m-2} - W_m) para m = 2, ..., 8 (término integrado nulo)")
cubre("solucion", [r"\M{W_m = \dfrac{m - 1}{m}"],
      W(0) == pi and all(sp.simplify(W(m_) - R(m_ - 1, m_) * W(m_ - 2)) == 0 for m_ in range(2, 9)),
      "Wallis: W_0 = π y W_m = ((m - 1)/m) W_{m-2} para m = 2, ..., 8")
cubre("solucion", [r"$W_2 = \dfrac{\pi}{2}$, $W_4"],
      W(2) == pi / 2 and W(4) == 3 * pi / 8 and W(6) == 5 * pi / 16
      and R(3, 4) * (pi / 2) == 3 * pi / 8 and R(5, 6) * (3 * pi / 8) == 5 * pi / 16,
      "Wallis: W_2 = π/2, W_4 = 3π/8 y W_6 = 5π/16")
cubre("solucion", [r"$S = 2^{3}\,W_4"],
      2**3 * W(4) == 3 * pi and pi * 2**4 * W(6) == 5 * pi**2 and S == 3 * pi and Vol == 5 * pi**2,
      "Wallis: S = 2³ W_4 = 3π y V = π 2⁴ W_6 = 5π²")
# Fórmula general de la Regla 3 y de «Wallis»
V.ok(all(sp.simplify(I((1 - C) ** n_, 0, 2 * pi) - 2 ** (n_ + 1) * pi * sp.factorial2(2 * n_ - 1) / sp.factorial2(2 * n_)) == 0
         for n_ in range(1, 7)),
     "Wallis: ∫_0^{2π} (1 - cos θ)ⁿ dθ = 2^{n+1} π (2n - 1)!!/(2n)!!, con n = 1, ..., 6")

# Regla 1, región entre dos ramas, con el ejemplo de CAL.PARAM: x = 4θ - θ², y = 3θ - θ², 0 <= θ <= 3.
# La región la cierran la curva y el segmento del eje x de (0, 0) a (3, 0). Se mide por cortes horizontales
# (sin usar ramas ni discos) y se contrasta con la regla: restar la altura inferior (área) y el área del disco
# interior (volumen); elevar al cuadrado la diferencia de alturas da otro valor.
xr, yr = 4 * th - th**2, 3 * th - th**2
h_ = sp.Symbol("h", positive=True)
ida, vuelta = 2 - sp.sqrt(4 - x), 2 + sp.sqrt(4 - x)           # inversas de x(θ) en [0, 2] y en [2, 3]
y_sup, y_inf = yr.subs(th, ida), yr.subs(th, vuelta)
_hs = [R(k, 40) for k in range(1, 90)]                          # alturas en (0, 9/4)
_xs = [3 + R(k, 40) for k in range(1, 40)]                      # abscisas en (3, 4)
raices = sorted(sp.solve(sp.Eq(yr, h_), th), key=lambda e: float(e.subs(h_, 1)))
ancho = sp.simplify(xr.subs(th, raices[1]) - xr.subs(th, raices[0]))
A_cortes = sp.integrate(ancho, (h_, 0, R(9, 4)))
V_cascarones = 2 * pi * sp.integrate(h_ * ancho, (h_, 0, R(9, 4)))
A_regla = sp.simplify(sp.integrate(y_sup, (x, 0, 4)) - sp.integrate(y_inf, (x, 3, 4)))
V_regla = sp.simplify(pi * sp.integrate(y_sup**2, (x, 0, 4)) - pi * sp.integrate(y_inf**2, (x, 3, 4)))
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
V_dif2 = sp.simplify(pi * sp.integrate(y_sup**2, (x, 0, 3)) + pi * sp.integrate(sp.expand((y_sup - y_inf) ** 2), (x, 3, 4)))
V.ok(sp.simplify(xr.subs(th, ida) - x) == 0 and sp.simplify(xr.subs(th, vuelta) - x) == 0
     and xr.subs(th, 2) == 4 and xr.subs(th, 3) == 3 and sp.solve(sp.Eq(yr, 0), th) == [0, 3]
     and all(float(y_inf.subs(x, xv)) > 0 and float(y_sup.subs(x, xv)) > float(y_inf.subs(x, xv)) for xv in _xs)
     and all(0 <= float(raices[0].subs(h_, hv)) < 1.5 < float(raices[1].subs(h_, hv)) <= 3 for hv in _hs)
     and sp.simplify(ancho - sp.sqrt(9 - 4 * h_)) == 0
     and A_cortes == R(9, 2) == A_regla and V_cascarones == R(81, 10) * pi == V_regla
     and pi * I(yr**2 * sp.diff(xr, th), 0, 3) == V_regla
     and V_dif2 == R(191, 30) * pi and V_dif2 != V_regla
     and "se resta la altura inferior para el área y el área del disco interior para el volumen" in _sol,
     "Regla (dos ramas): con x = 4θ - θ², y = 3θ - θ² (0 <= θ <= 3), las inversas 2 ∓ √(4 - x) cumplen x(θ) = x y "
     "en (3, 4) la rama de vuelta es positiva y queda bajo la de ida; cada altura h de (0, 9/4) corta la curva en "
     "dos puntos a distancia √(9 - 4h), de donde área ∫√(9 - 4h) dh = 9/2 y volumen 2π∫h√(9 - 4h) dh = 81π/10. "
     "Restar la altura inferior da 9/2 y restar el disco interior, π∫(y_sup² - y_inf²) dx, da 81π/10 (igual que "
     "π∫y² x' dθ); elevar al cuadrado la diferencia de alturas daría 191π/30 (la frase está en «Lo que te llevas»)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(I(1 - C, 0, 2 * pi) == 2 * pi and pi * I((1 - C) ** 2, 0, 2 * pi) == 3 * pi**2
     and cero(dx_ - (1 - C)) and I(1 - C, 0, 2 * pi) == R(1, 2) * 2 * pi * 2
     and S != I(1 - C, 0, 2 * pi) and Vol != 3 * pi**2,
     "Trampa: omitir x' da S = ∫(1 - cos θ) dθ = 2π (el área del triángulo, menor que 3π) y V = 3π² (≠ 5π²)")

# =============================================================================================
# 4. Citas a otros oficiales
# =============================================================================================
r_ = sp.Symbol("r", positive=True)
t_ = sp.Symbol("t", real=True)
b17, b16 = probs["B2017-3"], probs["B2016-2"]
V.ok(b17["subtema_cod"] == "CAL.VOLSEC" and b16["subtema_cod"] == "CAL.VOLSEC"
     and sp.integrate(4 * (r_**2 - t_**2), (t_, -r_, r_)) == sp.Rational(16, 3) * r_**3
     and sp.integrate(r_ * sp.sin(th) * r_, (th, 0, pi)) == 2 * r_**2
     and sp.simplify(sp.integrate((r_**2 - t_**2) / 2, (t_, -r_, r_))) == sp.Rational(2, 3) * r_**3,
     "citas: B2017-3 (volumen por la integral del área de la sección) y B2016-2 (área lateral ∫ b da con da = r dθ) son de CAL.VOLSEC; sus claves se reproducen sin citarlas")
V.ok(r"2r^{2}" in b16["clave"] and r"\dfrac{16}{3}r^{3}" in b17["clave"],
     "citas: las claves de B2016-2 y B2017-3 contienen los valores reproducidos arriba (no se imprimen)")

# =============================================================================================
# 5. Prácticas y respuestas
# =============================================================================================
# 5.1 Gemela: x = 3(θ - sin θ), y = 2(1 - cos θ)
xg, yg = 3 * (th - S_), 2 * (1 - C)
dxg, dyg = sp.diff(xg, th), sp.diff(yg, th)
pg = sp.simplify(dyg / dxg)
Sg = I(yg * dxg, 0, 2 * pi)
Vg = pi * I(yg**2 * dxg, 0, 2 * pi)
EG = "respuestas:gemela"
cubre(EG, [r"$x'(\theta) = 3(1 - \cos\theta)$ e $y'(\theta) = 2\sin\theta$"],
      cero(dxg - 3 * (1 - C)) and cero(dyg - 2 * S_), "gemela: x' = 3(1 - cos θ), y' = 2 sin θ")
cubre(EG, [r"Para $0 < \theta < 2\pi$:"],
      cero(pg - 2 * S_ / (3 * (1 - C))) and all(float(dxg.subs(th, p)) != 0 for p in PTS),
      "gemela (1): dy/dx = 2 sin θ/(3 (1 - cos θ))")
cubre(EG, [r"\Ini{S}{= \int_0^{2\pi} y\,x'\,d\theta = \int_0^{2\pi} 2(1 - \cos\theta)"],
      cero(yg * dxg - 6 * (1 - C) ** 2) and all(float(dxg.subs(th, p)) > 0 for p in PTS),
      "gemela (2): y x' = 6 (1 - cos θ)², con x' >= 0 salvo en 0 y 2π")
cubre(EG, [r"\Sig{= 6\int_0^{2\pi} (1 - 2\cos\theta + \cos^2\theta)"],
      cero(6 * (1 - C) ** 2 - 6 * (1 - 2 * C + C**2)), "gemela (2): 6 (1 - cos θ)² = 6 (1 - 2 cos θ + cos² θ)")
cubre(EG, [r"\Sig{= 6\left[\dfrac{3}{2}\,\theta - 2\sin\theta + \dfrac{1}{4}\sin 2\theta\right]_0^{2\pi}}"],
      6 * (prim_S.subs(th, 2 * pi) - prim_S.subs(th, 0)) == 18 * pi and Sg == 18 * pi,
      "gemela (2): 6 [3θ/2 - 2 sin θ + (1/4) sin 2θ] de 0 a 2π = 18π")
cubre(EG, [r"\Ini{V}{= \pi\int_0^{2\pi} y^2\,x'\,d\theta}",
           r"\Sig{= \pi\int_0^{2\pi} 4(1 - \cos\theta)^2 \cdot 3(1 - \cos\theta)\,d\theta}"],
      cero(pi * yg**2 * dxg - 12 * pi * (1 - C) ** 3), "gemela (3): π y² x' = 12π (1 - cos θ)³")
cubre(EG, [r"\Sig{= 12\pi\int_0^{2\pi} (1 - 3\cos\theta"],
      cero(12 * pi * (1 - C) ** 3 - 12 * pi * (1 - 3 * C + 3 * C**2 - C**3)),
      "gemela (3): (1 - cos θ)³ = 1 - 3 cos θ + 3 cos² θ - cos³ θ")
cubre(EG, [r"\Sig{= 12\pi\,(2\pi - 0 + 3\pi - 0)}"],
      I(C, 0, 2 * pi) == 0 and I(C**2, 0, 2 * pi) == pi and I(C**3, 0, 2 * pi) == 0
      and 12 * pi * (2 * pi - 0 + 3 * pi - 0) == 60 * pi**2 and Vg == 60 * pi**2,
      "gemela (3): ∫cos = 0, ∫cos² = π, ∫cos³ = 0 en [0, 2π]; V = 12π · 5π = 60π²")
V.ok(Sg == 18 * pi and Vg == 60 * pi**2 and cero(pg - 2 * S_ / (3 * (1 - C))),
     "gemela: dy/dx = 2 sin θ/(3(1 - cos θ)), S = 18π, V = 60π² (y es la cicloide con factores 3 y 2)")
V.ok(cero(1 / pg - 3 * (1 - C) / (2 * S_)) and pg != 1 / pg,
     "gemela, «Si se obtuvo»: 3(1 - cos θ)/(2 sin θ) es el inverso de la pendiente correcta")

# 5.2 Variación: tangente en θ = π/2 y región hasta x = x(π/2)
xP, yP = xs.subs(th, pi / 2), ys.subs(th, pi / 2)
mP = sp.simplify(pend.subs(th, pi / 2))
EV = "respuestas:variacion"
Sv = I((1 - C) ** 2, 0, pi / 2)
Vv = pi * I((1 - C) ** 3, 0, pi / 2)
cubre(EV, [r"En $\theta = \frac{\pi}{2}$: $x = \frac{\pi}{2} - \sin\frac{\pi}{2}"],
      xP == pi / 2 - 1 and yP == 1, "variación: P = (π/2 - 1, 1)")
cubre(EV, [r"Pendiente en $\mathrm{P}$:"], mP == 1, "variación (1): pendiente 1 en θ = π/2")
cubre(EV, [r"Tangente: $y - 1 = 1\cdot"],
      sp.simplify((x - pi / 2 + 2) - (1 + 1 * (x - (pi / 2 - 1)))) == 0
      and (x - pi / 2 + 2).subs(x, xP) == yP,
      "variación (1): la tangente y = x - π/2 + 2 pasa por P con pendiente 1")
cubre(EV, [r"La recta vertical por $\mathrm{P}$ es $x = \frac{\pi}{2} - 1$"],
      xP == pi / 2 - 1 and xs.subs(th, 0) == 0 and all(float(dx_.subs(th, p)) > 0 for p in (R(1, 5), 1, R(3, 2))),
      "variación (2): la región va de θ = 0 a θ = π/2 (x crece)")
cubre(EV, [r"\Ini{S}{= \int_0^{\pi/2} (1 - \cos\theta)^2",
           r"\Sig{= \int_0^{\pi/2} \left(\dfrac{3}{2} - 2\cos\theta + \dfrac{1}{2}\cos 2\theta\right)d\theta}"],
      cero(ys * dx_ - (1 - C) ** 2) and num_igual((1 - C) ** 2, R(3, 2) - 2 * C + sp.cos(2 * th) / 2, PTS),
      "variación (2): y x' = (1 - cos θ)² = 3/2 - 2 cos θ + (1/2) cos 2θ")
cubre(EV, [r"\Sig{= \left[\dfrac{3}{2}\,\theta - 2\sin\theta + \dfrac{1}{4}\sin 2\theta\right]_0^{\pi/2}}"],
      cero(sp.diff(prim_S, th) - (R(3, 2) - 2 * C + sp.cos(2 * th) / 2)), "variación (2): primitiva")
cubre(EV, [r"\Ini{V}{= \pi\int_0^{\pi/2} (1 - 3\cos\theta"],
      cero(pi * ys**2 * dx_ - pi * (1 - 3 * C + 3 * C**2 - C**3)), "variación (3): π y² x' = π (1 - cos θ)³ desarrollado")
cubre(EV, [r"En $\left[0, \frac{\pi}{2}\right]$: $\displaystyle\int 1\,d\theta"],
      I(1, 0, pi / 2) == pi / 2 and I(C, 0, pi / 2) == 1 and I(C**2, 0, pi / 2) == pi / 4 and I(C**3, 0, pi / 2) == R(2, 3)
      and cero(sp.diff(th / 2 + sp.sin(2 * th) / 4, th) - C**2)
      and (th / 2 + sp.sin(2 * th) / 4).subs(th, pi / 2) == pi / 4
      and (S_ - S_**3 / 3).subs(th, pi / 2) == R(2, 3),
      "variación (3): en [0, π/2], ∫1 = π/2, ∫cos = 1, ∫cos² = π/4, ∫cos³ = 2/3")
cubre(EV, [r"\Ini[Sustituyendo:]{V}{= \pi\left(\dfrac{\pi}{2}"],
      pi * (pi / 2 - 3 + 3 * pi / 4 - R(2, 3)) == pi * (5 * pi / 4 - R(11, 3)) and Vv == pi * (5 * pi / 4 - R(11, 3)),
      "variación (3): π (π/2 - 3 + 3π/4 - 2/3) = π (5π/4 - 11/3)")
cubre(EV, [r"\Sig{= \pi\left(\dfrac{5\pi}{4} - \dfrac{11}{3}\right)"],
      sp.expand(pi * (5 * pi / 4 - R(11, 3)) - (5 * pi**2 / 4 - 11 * pi / 3)) == 0 and pi / 2 + 3 * pi / 4 == 5 * pi / 4 and 3 + R(2, 3) == R(11, 3),
      "variación (3): π (5π/4 - 11/3) = 5π²/4 - 11π/3")
cubre(EV, [r"Comprobación de tamaño:"],
      Sv == 3 * pi / 4 - 2 and 0.355 < float(Sv) < 0.357 and 0.570 < float(pi / 2 - 1) < 0.572 and float(Sv) < float(pi / 2 - 1)
      and 0.817 < float(Vv) < 0.819,
      "variación: S = 3π/4 - 2 ≈ 0.356 < (π/2 - 1)·1 ≈ 0.571 y V ≈ 0.818 > 0")
V.ok(Sv == 3 * pi / 4 - 2 and sp.expand(Vv - (5 * pi**2 / 4 - 11 * pi / 3)) == 0 and xP == pi / 2 - 1 and mP == 1,
     "variación: tangente y = x - π/2 + 2, S = 3π/4 - 2, V = 5π²/4 - 11π/3")
# La recta x = x(π/2) corta a C solo en P (x crece en (0, 2π)) y deja dos regiones con el eje x:
# la del arco de 0 a π/2 (la pedida) y la del arco de π/2 a 2π. El enunciado precisa cuál se pide.
S_der = I((1 - C) ** 2, pi / 2, 2 * pi)
_prac = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
V.ok(all(float(dx_.subs(th, p)) > 0 for p in mallas) and xs.subs(th, pi / 2) == xP
     and S_der == 9 * pi / 4 + 2 and S_der == S - Sv and S_der != Sv
     and r"el arco de $\mathrm{C}$ que va del origen a $\mathrm{P}$ $\left(0 \le \theta \le \frac{\pi}{2}\right)$" in _prac,
     "variación (2): la recta vertical por P corta a C solo en P y deja dos regiones; la pedida es la del arco de 0 a π/2 (S = 3π/4 - 2, y el enunciado lo precisa) y la otra, la de π/2 a 2π, daría 9π/4 + 2 = 3π - S, distinta: la respuesta es única")

# 5.3 Transferencia: x = -2 cot θ, y = 2 sin² θ en [π/4, 3π/4]
xt, yt = -2 * sp.cot(th), 2 * S_**2
dxt, dyt = sp.diff(xt, th), sp.diff(yt, th)
pt_ = sp.simplify(dyt / dxt)
St = sp.simplify(sp.integrate(sp.simplify(yt * dxt), (th, pi / 4, 3 * pi / 4)))
Vt = sp.simplify(pi * sp.integrate(sp.simplify(yt**2 * dxt), (th, pi / 4, 3 * pi / 4)))
ET = "respuestas:transferencia"
cubre(ET, [r"$x'(\theta) = \dfrac{2}{\sin^2\theta}$ e $y'(\theta) = 4\sin\theta\cos\theta$"],
      cero(dxt - 2 / S_**2) and cero(dyt - 4 * S_ * C) and cero(sp.diff(sp.cot(th), th) + 1 / S_**2),
      "transferencia: x' = 2/sin² θ, y' = 4 sin θ cos θ")
cubre(ET, [r"\Ini{\dfrac{dy}{dx}}{= \dfrac{y'(\theta)}{x'(\theta)} = \dfrac{4\sin\theta\cos\theta}"],
      cero(pt_ - 2 * S_**3 * C), "transferencia (1): dy/dx = 2 sin³ θ cos θ")
cubre(ET, [r"$x = -2$ para $\theta = \frac{\pi}{4}$"],
      xt.subs(th, pi / 4) == -2 and xt.subs(th, 3 * pi / 4) == 2 and yt.subs(th, pi / 4) == 1 and yt.subs(th, 3 * pi / 4) == 1
      and all(float(dxt.subs(th, p)) > 0 for p in (R(4, 5), 1, R(3, 2), 2, R(9, 4))),
      "transferencia: extremos x = ±2 en θ = π/4 y 3π/4 con y = 1; x' > 0")
cubre(ET, [r"\Ini{S}{= \int_{\pi/4}^{3\pi/4} y\,x'"],
      cero(yt * dxt - 4), "transferencia (2): y x' = 4")
cubre(ET, [r"\Sig{= \int_{\pi/4}^{3\pi/4} 4\,d\theta"],
      I(4, pi / 4, 3 * pi / 4) == 2 * pi and St == 2 * pi, "transferencia (2): S = 4 · π/2 = 2π")
cubre(ET, [r"\Ini{V}{= \pi\int_{\pi/4}^{3\pi/4} y^2\,x'"],
      cero(pi * yt**2 * dxt - 8 * pi * S_**2), "transferencia (3): π y² x' = 8π sin² θ")
cubre(ET, [r"\Sig{= 8\pi\int_{\pi/4}^{3\pi/4} \dfrac{1 - \cos 2\theta}{2}"],
      cero(S_**2 - (1 - sp.cos(2 * th)) / 2), "transferencia (3): sin² θ = (1 - cos 2θ)/2")
prim_t = th / 2 - sp.sin(2 * th) / 4
cubre(ET, [r"\Sig{= 8\pi\left[\dfrac{\theta}{2} - \dfrac{\sin 2\theta}{4}\right]_{\pi/4}^{3\pi/4}}"],
      cero(sp.diff(prim_t, th) - S_**2) and prim_t.subs(th, 3 * pi / 4) - prim_t.subs(th, pi / 4) == pi / 4 + R(1, 2),
      "transferencia (3): primitiva de sin² θ y su valor π/4 + 1/2 entre π/4 y 3π/4")
V.ok(St == 2 * pi and sp.expand(Vt - (2 * pi**2 + 4 * pi)) == 0 and cero(pt_ - 2 * S_**3 * C),
     "transferencia: dy/dx = 2 sin³ θ cos θ, S = 2π, V = 2π² + 4π")
xx = sp.Symbol("xx", real=True)
ycur = 8 / (4 + xx**2)
V.ok(cero(sp.simplify((2 * S_**2).subs(S_**2, 1 / (1 + sp.cot(th) ** 2))) - 2 / (1 + sp.cot(th) ** 2))
     and all(abs(float(yt.subs(th, p)) - float(ycur.subs(xx, xt.subs(th, p)))) < 1e-12 for p in (R(4, 5), 1, R(3, 2), 2, R(9, 4)))
     and sp.integrate(ycur, (xx, -2, 2)) == 2 * pi
     and sp.simplify(4 * (sp.atan(1) + sp.atan(1)) - 2 * pi) == 0,
     "transferencia: eliminando θ, y = 8/(4 + x²) y ∫_{-2}^{2} y dx = 4 (π/4 + π/4) = 2π",
     en=[(ET, r"Comprobación sin parámetro:"),
         (ET, r"\Ini{S}{= \int_{-2}^{2} \dfrac{8}{4 + x^2}\,dx}"),
         (ET, r"\Sig{= \left[4\arctan\dfrac{x}{2}\right]_{-2}^{2} = 4\left(\dfrac{\pi}{4} + \dfrac{\pi}{4}\right) = 2\pi}")])

# 5.4 Combinada (CAL.PARAM + GEO.CONICA): elipse x = a cos θ, y = b sin θ con focos (±4, 0) que pasa por (0, 3)
EC = "respuestas:combinada"
ac, bc, cc = sp.symbols("ac bc cc", positive=True)
xe, ye = 5 * C, 3 * S_                                   # la elipse hallada en (1)
dxe, dye = sp.diff(xe, th), sp.diff(ye, th)
PTS_E = [R(k, 20) * pi for k in range(1, 20)]            # 19 puntos de (0, π)
# (1) b = 3 por (0, 3) ∈ C y a = 5 por los focos
cos0 = sp.solveset(sp.cos(th), th, sp.Interval(0, 2 * pi))
b_por_th = [sp.solve(sp.Eq(bc * sp.sin(t0), 3), bc) for t0 in sorted(cos0, key=float)]
cubre(EC, [r"(1) Con $a > 0$, $a\cos\theta = 0$ da"],
      cos0 == sp.FiniteSet(pi / 2, 3 * pi / 2) and b_por_th == [[3], []] and sp.sin(pi / 2) == 1 and sp.sin(3 * pi / 2) == -1,
      "combinada (1): a cos θ = 0 solo en θ = π/2 y 3π/2 (sin θ = ±1); b sin θ = 3 con b > 0 solo tiene solución con sin θ = 1, y b = 3")
sol_abc = sp.solve([sp.Eq(bc, 3), sp.Eq(cc, 4), sp.Eq(ac**2, bc**2 + cc**2)], [ac, bc, cc], dict=True)
foco_sum = sp.sqrt((xe - 4) ** 2 + ye**2) + sp.sqrt((xe + 4) ** 2 + ye**2)
cubre(EC, [r"Los focos son $(\pm c, 0)$ con $c = 4$"],
      sp.sqrt(5**2 - 3**2) == 4 and 5 > 3
      and all(abs(float(sp.N(foco_sum.subs(th, p) - 10, 30))) < 1e-12 for p in PTS_E + [0, pi, 3 * pi / 2]),
      "combinada (1): la elipse de semiejes 5 y 3 tiene c = √(25 − 9) = 4 y sus focos (±4, 0): PF₁ + PF₂ = 10 = 2a en 22 puntos de la curva")
cubre(EC, [r"\M{a^2 = b^2 + c^2 = 9 + 16 = 25}, de donde $a = 5$"],
      len(sol_abc) == 1 and sol_abc[0] == {ac: 5, bc: 3, cc: 4} and 9 + 16 == 25 and sp.sqrt(25) == 5
      and sp.solve(sp.Eq(ac**2, 9 + 16), ac) == [5],
      "combinada (1): a² = b² + c² = 9 + 16 = 25 con a > 0 da a = 5, y la solución es única (a = 5, b = 3)")
cubre(EC, [r"\M{\dfrac{x^2}{25} + \dfrac{y^2}{9} = \cos^2\theta + \sin^2\theta = 1}"],
      cero(xe**2 / 25 + ye**2 / 9 - 1) and xe.subs(th, pi / 2) == 0 and ye.subs(th, pi / 2) == 3 and 5 > 3,
      "combinada (1), comprobación: x²/25 + y²/9 = cos² θ + sin² θ = 1, el punto (0, 3) está en la curva (θ = π/2) y a = 5 > b = 3")
# (2) área de la semielipse superior
cubre(EC, [r"(2) $x'(\theta) = -5\sin\theta \le 0$"],
      cero(dxe + 5 * S_) and all(float(dxe.subs(th, p)) < 0 for p in PTS_E)
      and xe.subs(th, 0) == 5 and xe.subs(th, pi) == -5 and all(float(ye.subs(th, p)) > 0 for p in PTS_E),
      "combinada (2): x' = −5 sin θ < 0 en (0, π), x(0) = 5 y x(π) = −5, y ≥ 0: la curva se recorre de derecha a izquierda")
xx_ = sp.Symbol("xx_", real=True)
S_cart = sp.integrate(3 * sp.sqrt(1 - xx_**2 / 25), (xx_, -5, 5))
S_inv = I(ye * dxe, pi, 0)
S_abs = I(ye * (-dxe), 0, pi)
cubre(EC, [r"\Ini{S}{= \int_{-5}^{5} y\,dx = \int_{\pi}^{0} y\,x'\,d\theta"],
      sp.simplify(S_cart - 15 * pi / 2) == 0 and S_inv == 15 * pi / 2 and S_abs == 15 * pi / 2
      and I(ye * dxe, 0, pi) == -15 * pi / 2 and all(float(-dxe.subs(th, p)) == float(abs(dxe.subs(th, p))) for p in PTS_E),
      "combinada (2): S = ∫_{-5}^{5} y dx = ∫_π^0 y x' dθ = ∫_0^π y |x'| dθ = 15π/2 (en x, con y = 3√(1 − x²/25), da lo mismo); con los extremos 0 y π sin cambiar el orden da −15π/2")
cubre(EC, [r"\Sig{= \int_0^\pi 3\sin\theta \cdot 5\sin\theta\,d\theta"],
      cero(ye * (-dxe) - 15 * S_**2) and num_igual(15 * S_**2, 15 * (1 - sp.cos(2 * th)) / 2, PTS_E),
      "combinada (2): y |x'| = 3 sin θ · 5 sin θ = 15 sin² θ = 15 (1 − cos 2θ)/2")
prim_e = th / 2 - sp.sin(2 * th) / 4
cubre(EC, [r"\Sig{= 15\left[\dfrac{\theta}{2} - \dfrac{\sin 2\theta}{4}\right]_0^\pi = 15 \cdot \dfrac{\pi}{2} = \dfrac{15\pi}{2}}"],
      cero(sp.diff(prim_e, th) - S_**2) and 15 * (prim_e.subs(th, pi) - prim_e.subs(th, 0)) == 15 * pi / 2
      and sp.sin(2 * pi) == 0 and sp.sin(0) == 0,
      "combinada (2): la primitiva θ/2 − sin 2θ/4 de sin² θ vale π/2 entre 0 y π; S = 15 · π/2 = 15π/2")
S_c = I(ye * (-dxe), 0, pi)
V_c = pi * I(ye**2 * (-dxe), 0, pi)
tri = lambda xv: 3 * (1 - abs(xv) / 5)
mallas_e = [R(k, 40) * pi for k in range(1, 40)]
cubre(EC, [r"Comprobación de tamaño:"],
      S_c == 15 * pi / 2 and R(1, 2) * 10 * 3 == 15 and 10 * 3 == 30 and 15 < S_c < 30 and 23.5 < float(S_c) < 23.6
      and all(float(ye.subs(th, p)) >= float(tri(xe.subs(th, p))) - 1e-12 and float(ye.subs(th, p)) <= 3 + 1e-12 for p in mallas_e),
      "combinada (2): 15 = (1/2)·10·3 < S = 15π/2 ≈ 23.6 < 10·3 = 30; la semielipse queda sobre el triángulo de vértices (±5, 0), (0, 3) y bajo el rectángulo [−5, 5] × [0, 3] (39 puntos)")
# (3) volumen
V_cart = sp.integrate(9 * (1 - xx_**2 / 25), (xx_, -5, 5)) * pi
cubre(EC, [r"(3) \Ini{V}{= \pi\int_{-5}^{5} y^2\,dx",
           r"\Sig{= \pi\int_0^\pi 9\sin^2\theta \cdot 5\sin\theta\,d\theta = 45\pi\int_0^\pi \sin^3\theta\,d\theta}"],
      V_c == 60 * pi and sp.simplify(V_cart - 60 * pi) == 0 and cero(pi * ye**2 * (-dxe) - 45 * pi * S_**3)
      and pi * I(ye**2 * dxe, pi, 0) == 60 * pi and pi * I(ye**2 * dxe, 0, pi) == -60 * pi,
      "combinada (3): V = π ∫_{-5}^{5} y² dx = π ∫_0^π y² |x'| dθ = π ∫ 9 sin² θ · 5 sin θ dθ = 60π (en x da lo mismo); sin invertir el orden da −60π")
cubre(EC, [r"\Sig{= 45\pi\int_0^\pi \sin\theta\,(1 - \cos^2\theta)\,d\theta}"],
      num_igual(S_**3, S_ * (1 - C**2), PTS_E) and cero(45 * pi * S_ * (1 - C**2) - 45 * pi * S_**3),
      "combinada (3): sin³ θ = sin θ (1 − cos² θ)")
prim_e3 = -C + C**3 / 3
cubre(EC, [r"\Sig{= 45\pi\left[-\cos\theta + \dfrac{\cos^3\theta}{3}\right]_0^\pi}"],
      cero(sp.diff(prim_e3, th) - S_ * (1 - C**2)) and I(S_**3, 0, pi) == R(4, 3),
      "combinada (3): la primitiva −cos θ + cos³ θ/3 tiene por derivada sin θ (1 − cos² θ), y ∫_0^π sin³ θ dθ = 4/3")
cubre(EC, [r"\Sig{= 45\pi\left[\left(1 - \dfrac{1}{3}\right) - \left(-1 + \dfrac{1}{3}\right)\right] = 45\pi \cdot \dfrac{4}{3} = 60\pi}"],
      prim_e3.subs(th, pi) == R(2, 3) and prim_e3.subs(th, 0) == -R(2, 3)
      and (1 - R(1, 3)) - (-1 + R(1, 3)) == R(4, 3) and 45 * pi * R(4, 3) == 60 * pi,
      "combinada (3): cos π = −1 y cos 0 = 1 dan [(1 − 1/3) − (−1 + 1/3)] = 4/3 y V = 45π · 4/3 = 60π")
cubre(EC, [r"Comprobación sin parámetro, con $y^2 = 9",
           r"\M{9\pi\left[x - \dfrac{x^3}{75}\right]_{-5}^{5} = 9\pi \cdot \dfrac{20}{3} = 60\pi}"],
      cero(ye**2 - 9 * (1 - xe**2 / 25))
      and sp.integrate(1 - xx_**2 / 25, (xx_, -5, 5)) == R(20, 3) and 9 * pi * R(20, 3) == 60 * pi
      and cero(sp.diff(xx_ - xx_**3 / 75, xx_) - (1 - xx_**2 / 25))
      and ((5 - R(5, 3)) - (-5 + R(5, 3))) == R(20, 3) and R(125, 75) == R(5, 3),
      "combinada (3), comprobación: V = 9π ∫_{-5}^{5} (1 − x²/25) dx = 9π [x − x³/75] = 9π · 20/3 = 60π")
# Propiedades que usa el texto: «Si se obtuvo» y respuesta única
V.ok(I(ye * dxe, 0, pi) == -S_c and pi * I(ye**2 * dxe, 0, pi) == -V_c and sp.sqrt(5**2 - 3**2) == 4
     and sp.sqrt(4**2 - 3**2) == sp.sqrt(7) and float(sp.sqrt(7)) < 3,
     "combinada, «Si se obtuvo»: integrar y x' de 0 a π da −15π/2 y −60π (signo de x' ≤ 0), y c² = a² + b² (hipérbola) daría a = √7 ≈ 2.65 < b = 3, que contradice a > b")
EG_prop = (sp.Symbol("ag", positive=True), sp.Symbol("bg", positive=True))
ag_, bg_ = EG_prop
Sgen = I(bg_ * (1 - C) * ag_ * (1 - C), 0, 2 * pi)
Vgen = pi * I(bg_**2 * (1 - C) ** 2 * ag_ * (1 - C), 0, 2 * pi)
V.ok(cero(Sgen - 3 * pi * ag_ * bg_) and cero(Vgen - 5 * pi**2 * ag_ * bg_**2)
     and Sgen.subs({ag_: 3, bg_: 2}) == Sg == 18 * pi and Vgen.subs({ag_: 3, bg_: 2}) == Vg == 60 * pi**2
     and cero(Sgen.subs({ag_: a_, bg_: a_}) - Sa) and cero(Vgen.subs({ag_: a_, bg_: a_}) - Va)
     and sp.solveset(sp.Eq(yg, 0), th, sp.Interval(0, 2 * pi)) == sp.FiniteSet(0, 2 * pi)
     and all(float(dxg.subs(th, p)) > 0 for p in PTS) and all(float(yg.subs(th, p)) > 0 for p in PTS),
     "gemela conserva la propiedad del oficial: arco completo 0 ≤ θ ≤ 2π con x' ≥ 0 (nula solo en 0 y 2π) e y ≥ 0, y las leyes S = 3π·a·b y V = 5π²·a·b² (con a = 3, b = 2: 18π y 60π²; con a = b queda 3πa² y 5π²a³, las del oficial)")

# 5.5 Las respuestas de las prácticas no coinciden con la clave de ningún oficial
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


def _val(tok):
    """Valor numérico (float) de un token de clave si no tiene símbolos libres; si no, None."""
    try:
        import latexsym as L
        e = L.a_sympy(tok, {})
        if e.free_symbols:
            return None
        return float(sp.N(e, 20))
    except Exception:
        return None


_resp_tex = {
    "gemela": [r"\frac{2\sin\theta}{3(1-\cos\theta)}", "18\\pi", "60\\pi^{2}"],
    "variacion": [r"y=x-\frac{\pi}{2}+2", r"\frac{3\pi}{4}-2", r"\frac{5\pi^{2}}{4}-\frac{11\pi}{3}"],
    "transferencia": [r"2\sin^{3}\theta\cos\theta", "2\\pi", "2\\pi^{2}+4\\pi"],
    "combinada": [r"\frac{15\pi}{2}", "60\\pi"],
}
_resp_num = {
    "gemela": [float(Sg), float(Vg)],
    "variacion": [float(Sv), float(Vv)],
    "transferencia": [float(St), float(Vt)],
    "combinada": [float(S_c), float(V_c)],
}
_resp_all = [_norm_clave(s) for v in _resp_tex.values() for s in v]
_claves = {i_: [_norm_clave(tk) for tk in r["clave"].split("|")] for i_, r in probs.items()}
_iguales = [i_ for i_, cl in _claves.items() if i_ != "B2020-3" and any(c_ in _resp_all for c_ in cl)]
_numericos = {}
for i_, cl in _claves.items():
    if i_ == "B2020-3":
        continue
    vals = [_val(c_) for c_ in cl]
    if vals and all(v_ is not None for v_ in vals):
        _numericos[i_] = vals
_coinciden = []
for nom, nums in _resp_num.items():
    for i_, vals in _numericos.items():
        if len(vals) == len(nums) and all(abs(a1 - b1) < 1e-9 for a1, b1 in zip(sorted(vals), sorted(nums))):
            _coinciden.append((nom, i_))
        elif len(vals) == 1 and any(abs(vals[0] - b1) < 1e-9 for b1 in nums):
            _coinciden.append((nom, i_ + " (casilla única)"))
V.ok(not _coinciden,
     f"prácticas: ninguna de sus respuestas numéricas coincide con la clave completa de otro oficial ({len(_claves)} claves; coincidencias: {_coinciden})")
V.ok(sorted({round(float(v_), 6) for v_ in (S, Vol)}) != sorted({round(float(Sg), 6), round(float(Vg), 6)})
     and len({round(float(v_), 6) for v_ in (S, Vol, Sg, Vg, Sv, Vv, St, Vt, S_c, V_c)}) == 10,
     "prácticas: sus áreas y volúmenes son distintos entre sí y del oficial (10 valores diferentes)")
V.ok(clave_de_algun_oficial(15 * pi / 2) == [] and clave_de_algun_oficial(60 * pi) == []
     and "5|3" not in {r["clave"].replace(" ", "") for r in probs.values()}
     and "\\dfrac{15\\pi}{2}|60\\pi" not in {r["clave"].replace(" ", "") for r in probs.values()},
     "combinada: ni 15π/2 ni 60π son la clave de una sola casilla de un oficial, ni (5, 3) ni (15π/2, 60π) la clave completa de ninguno")
V.ok(sp.simplify(pg - pend) != 0 and sp.simplify(pt_ - pend) != 0,
     "prácticas: ninguna pendiente repite la casilla ① del oficial")

V.fin()
