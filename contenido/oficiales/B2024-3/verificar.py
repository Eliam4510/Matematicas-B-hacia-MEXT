"""Verificación de MEXT 2024 · Sección 3 (B2024-3).

Modelo exacto de la figura (F en el origen): F(0, 0), F1(-6, 0), F2(10, 0), P(-8, 0);
E1: centro O1(-3, 0), a = 5, b = 4; E2: centro O2(5, 0), a = 13, b = 12; Q1(-3, 4), Q2(5, 12).
Comprueba la clave, cada longitud con coordenadas reales (no con conjunciones triviales), la propiedad
focal, el intervalo de la distancia a un foco, la unicidad del punto común (resolviendo el sistema),
la fórmula general con un ejemplo girado, la Trampa, las tres prácticas y las coordenadas de la figura.

Uso:  python contenido/oficiales/B2024-3/verificar.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
x, y = sp.symbols("x y", real=True)
t = sp.Symbol("t", real=True)
R = sp.Rational


def dist(P, Q):
    return sp.sqrt(sum((p - q) ** 2 for p, q in zip(P, Q)))


def en_elipse(X, C, a, b):
    """Pertenencia exacta a la elipse de centro C y semiejes a (eje x) y b (eje y)."""
    X, C = tuple(map(sp.sympify, X)), tuple(map(sp.sympify, C))
    a, b = sp.sympify(a), sp.sympify(b)
    return sp.simplify((X[0] - C[0]) ** 2 / a**2 + (X[1] - C[1]) ** 2 / b**2 - 1) == 0


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
F, F1, F2 = (0, 0), (-6, 0), (10, 0)
O1, O2 = (-3, 0), (5, 0)
Q1, Q2 = (-3, 4), (5, 12)
P = (-8, 0)

# Datos del enunciado leídos del CSV: ejes menores 8 y 24; F1F = 6 y F2F = 10
enun = V.fila["enunciado"]
V.ok("are 8 and 24" in enun and r"\overline{\mathrm{F_1F}} = 6" in enun and r"\overline{\mathrm{F_2F}} = 10" in enun,
     "datos del CSV: ejes menores 8 y 24, F1F = 6 y F2F = 10")

b1, c1 = R(8, 2), R(6, 2)
b2, c2 = R(24, 2), R(10, 2)
a1 = sp.sqrt(b1**2 + c1**2)
a2 = sp.sqrt(b2**2 + c2**2)
V.confirmar("solucion", "b_1", b1)
V.confirmar("solucion", "c_1", c1)
V.confirmar("solucion", "b_2", b2)
V.confirmar("solucion", "c_2", c2)
V.confirmar("solucion", "a_1", a1)
V.confirmar("solucion", "a_2", a2)

# El modelo de coordenadas reproduce los datos: focos a distancia 2c, eje menor 2b, c² = a² − b²
V.ok(dist(F1, F) == 6 and dist(F2, F) == 10 and 2 * dist(O1, Q1) == 8 and 2 * dist(O2, Q2) == 24
     and dist(O1, F1) == dist(O1, F) == c1 and dist(O2, F2) == dist(O2, F) == c2,
     "(1): en el modelo, F1F = 6 = 2c₁, F2F = 10 = 2c₂ y los ejes menores miden 2·4 = 8 y 2·12 = 24",
     en=("solucion", "Los datos son longitudes completas"))
V.ok(O1 == ((F1[0] + F[0]) / 2, 0) and dist(O1, Q1) == b1 == 4 and dist(O1, F) == c1 == 3
     and (Q1[0] - O1[0]) * (F[0] - O1[0]) + (Q1[1] - O1[1]) * (F[1] - O1[1]) == 0,
     "(1): O1 es el punto medio de F1F; O1Q1 = 4, O1F = 3 y el ángulo Q1O1F es recto",
     en=("solucion", "El centro $\\mathrm{O_1}$ de $E_1$ es el punto medio"))
V.ok(dist(Q1, F1) == dist(Q1, F) == 5 and dist(Q1, F1) + dist(Q1, F) == 2 * a1 == 10 and Q1[0] == (F1[0] + F[0]) / 2
     and en_elipse(Q1, O1, a1, b1),
     "(1): Q1 está en la mediatriz de F1F (x = −3), Q1F1 = Q1F = 5 y la suma 10 = 2a₁ confirma que Q1 ∈ E1",
     en=("solucion", "está en la mediatriz de $\\mathrm{F_1F}$"))
V.ok(dist(O2, Q2) == b2 == 12 and dist(O2, F) == c2 == 5 and dist(Q2, F) == 13 == a2 and dist(Q2, F2) == 13
     and en_elipse(Q2, O2, a2, b2) and dist(Q2, F2) + dist(Q2, F) == 2 * a2,
     "(1): O2Q2 = 12, O2F = 5, Q2F = Q2F2 = 13 = a₂ y Q2 ∈ E2",
     en=("solucion", "Análogamente, $\\mathrm{Q_2F} = a_2$"))
V.ok(a1 > b1 > c1 and a2 > b2 > c2 and 2 * c1 < 2 * a1 and 2 * c2 < 2 * a2
     and sp.sqrt(a1**2 - b1**2) == c1 and sp.sqrt(a2**2 - b2**2) == c2,
     "(2): a > b > c en ambas elipses y c = √(a² − b²)")

# (3): P es el punto común; se comprueba con distancias reales
V.ok(en_elipse(P, O1, a1, b1) and en_elipse(P, O2, a2, b2)
     and dist(F1, P) + dist(F, P) == 10 == 2 * a1,
     "(3): P(−8, 0) ∈ E1 y F1P + FP = 2 + 8 = 10 = 2a₁",
     en=("solucion", "$\\mathrm{P} \\in E_1$, con focos"))
V.ok(dist(F2, P) + dist(F, P) == 26 == 2 * a2,
     "(3): F2P + FP = 18 + 8 = 26 = 2a₂",
     en=("solucion", "$\\mathrm{P} \\in E_2$, con focos"))
V.ok((dist(F2, P) + dist(F, P)) - (dist(F1, P) + dist(F, P)) == dist(F2, P) - dist(F1, P) == 16,
     "(3): al restar, FP se cancela y F2P − F1P = 26 − 10 = 16",
     en=("solucion", "Restando miembro a miembro"))
V.ok(abs(dist(F1, P) - dist(F2, P)) == 16 == abs(-16),
     "(3): |F1P − F2P| = |2 − 18| = 16",
     en=("solucion", "\\lvert\\mathrm{F_1P} - \\mathrm{F_2P}\\rvert = \\lvert -16\\rvert = 16"))
V.clave([dist(Q1, F), dist(Q2, F), 2 * a1, 2 * a2, abs(dist(F1, P) - dist(F2, P))])
V.ok(float(V.fila["puntos"]) == 5 * 5 and V.fila["casillas"].startswith("5") and "169" in V.fila["respuesta_oficial"],
     "nota de la respuesta: 5 pts × 5 casillas = 25 pts; la clave acepta √169 en ②")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Apartado 1 · Generalización
a_, b_, c_ = sp.symbols("a b c", positive=True)
ce = sp.sqrt(a_**2 - b_**2)
V.ok(sp.simplify(dist((0, b_), (ce, 0))**2 - a_**2) == 0,
     "Generalización: en toda elipse (a ≥ b) el extremo del eje menor dista √(b² + c²) = a de cada foco",
     en=("solucion", "a_1 = \\sqrt{b_1^2 + c_1^2},\\qquad a_2 = \\sqrt{b_2^2 + c_2^2}"))
A1, A2, FPs = sp.symbols("A1 A2 FP", positive=True)
V.ok(sp.simplify(sp.Abs((2 * A1 - FPs) - (2 * A2 - FPs)) - 2 * sp.Abs(A2 - A1)) == 0,
     "Generalización: |(2a₁ − FP) − (2a₂ − FP)| = 2|a₂ − a₁|, sea cual sea FP",
     en=("solucion", "\\lvert(2a_1 - \\mathrm{FP}) - (2a_2 - \\mathrm{FP})\\rvert"))


def interseccion_girada(a_i, c_i, a_j, c_j, ang_j_deg, d_i_ang_deg=180):
    """Dos elipses de foco común F = (0, 0): E1 con otro foco a distancia 2c_i en la dirección d_i_ang_deg y E2 en
    la dirección ang_j_deg. En coordenadas polares desde F: r = (a² − c²)/(a − c·cos α), con α el ángulo respecto
    de la dirección de F_i. Devuelve los puntos comunes y los focos."""
    f1 = (2 * c_i * math.cos(math.radians(d_i_ang_deg)), 2 * c_i * math.sin(math.radians(d_i_ang_deg)))
    f2 = (2 * c_j * math.cos(math.radians(ang_j_deg)), 2 * c_j * math.sin(math.radians(ang_j_deg)))

    def r(th, a, c, ang):
        return (a * a - c * c) / (a - c * math.cos(th - math.radians(ang)))

    g = lambda th: r(th, a_i, c_i, d_i_ang_deg) - r(th, a_j, c_j, ang_j_deg)
    pts, N = [], 20000
    ths = [2 * math.pi * k / N for k in range(N + 1)]
    for k in range(N):
        lo, hi = ths[k], ths[k + 1]
        if g(lo) * g(hi) < 0:
            for _ in range(60):
                mid = (lo + hi) / 2
                if g(lo) * g(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            th = (lo + hi) / 2
            rr = r(th, a_i, c_i, d_i_ang_deg)
            pts.append((rr * math.cos(th), rr * math.sin(th)))
    return pts, f1, f2


# Ejemplo girado (E2 con otro foco a 100°): dos puntos comunes y la misma fórmula para ambos
pts_g, f1_g, f2_g = interseccion_girada(5, 3, 6, 4, 100)
d2 = lambda A_, B_: math.hypot(A_[0] - B_[0], A_[1] - B_[1])
V.ok(len(pts_g) == 2 and all(abs(abs(d2(f1_g, p) - d2(f2_g, p)) - 2 * abs(6 - 5)) < 1e-9 for p in pts_g)
     and all(abs(d2(f1_g, p) + d2((0, 0), p) - 10) < 1e-9 and abs(d2(f2_g, p) + d2((0, 0), p) - 12) < 1e-9 for p in pts_g),
     "Generalización: con otra posición relativa (E2 girada, a₁ = 5, a₂ = 6) hay dos puntos comunes y en ambos |F1P − F2P| = 2|a₂ − a₁| = 2")
V.ok(2 * (a2 - a1) == 16, "Generalización: 2(a₂ − a₁) = 2(13 − 5) = 16")

# Apartado 2 · Intervalo de la distancia a un foco (elipse genérica x²/a² + y²/b² = 1, foco (c, 0), c² = a² − b²)
X_ = (a_ * sp.cos(t), b_ * sp.sin(t))
Fc, F1c = (ce, 0), (-ce, 0)
FP_cuadrado = sp.simplify((X_[0] - Fc[0])**2 + (X_[1] - Fc[1])**2)
F1P_cuadrado = sp.simplify((X_[0] - F1c[0])**2 + (X_[1] - F1c[1])**2)
V.ok(sp.simplify(FP_cuadrado - (a_ - ce * sp.cos(t))**2) == 0
     and sp.simplify(F1P_cuadrado - (a_ + ce * sp.cos(t))**2) == 0
     and all(abs(float(sp.sqrt(FP_cuadrado.subs({a_: 5, b_: 4, t: tt})) + sp.sqrt(F1P_cuadrado.subs({a_: 5, b_: 4, t: tt}))) - 10) < 1e-12
             for tt in (0, 0.7, 1.5, 2.2, 3.1)),
     "Apartado 2: en una elipse, FP = a − c·cos t y F1P = a + c·cos t (propiedad focal FP + F1P = 2a, comprobada con a = 5, b = 4)")
V.ok(all(abs((a_ - ce * sp.cos(t)).subs({a_: 5, b_: 4, t: tt}) - (a_ + ce * sp.cos(t)).subs({a_: 5, b_: 4, t: tt}))
         <= 2 * ce.subs({a_: 5, b_: 4}) + 1e-12 for tt in (0, 0.7, 1.5, 2.2, 3.14159))
     and sp.simplify((a_ - ce * sp.cos(t)) - (a_ + ce * sp.cos(t)) + 2 * ce * sp.cos(t)) == 0
     and sp.Abs(2 * ce * sp.cos(t)).subs({a_: 5, b_: 4, t: 0}) == 2 * ce.subs({a_: 5, b_: 4}),
     "Apartado 2: |FP − F1P| = 2c|cos t| ≤ 2c = F1F, con igualdad en los vértices del eje mayor",
     en=("solucion", "desigualdad triangular en $\\triangle\\mathrm{FF_1P}$"))
V.ok(sp.simplify(sp.expand((2 * (a_ - ce * sp.cos(t)) - 2 * a_)) + 2 * ce * sp.cos(t)) == 0,
     "Apartado 2: con F1P = 2a − FP, |2FP − 2a| = 2c|cos t| ≤ 2c",
     en=("solucion", "Con $\\mathrm{F_1P} = 2a - \\mathrm{FP}$"))
V.ok(sp.simplify((a_ - ce * sp.cos(t)).subs(t, 0) - (a_ - ce)) == 0 and sp.simplify((a_ - ce * sp.cos(t)).subs(t, sp.pi) - (a_ + ce)) == 0
     and all(a_.subs(a_, 5) - 3 <= 5 - 3 * sp.cos(tt) <= 5 + 3 for tt in (0, 1, 2, 3)),
     "Apartado 2: a − c ≤ FP ≤ a + c, extremos en los vértices (t = 0 y t = π); ejemplo a = 5, c = 3",
     en=("solucion", "dividir entre $2$; extremos en los vértices del eje mayor"))

# Distancias reales desde F a los puntos de E1 y E2 (cota superior 8 y cota inferior 8), con un único punto en común
dF_E1 = sp.simplify((O1[0] + 5 * sp.cos(t) - F[0])**2 + (4 * sp.sin(t))**2)
dF_E2 = sp.simplify((O2[0] + 13 * sp.cos(t) - F[0])**2 + (12 * sp.sin(t))**2)
V.ok(sp.simplify(dF_E1 - (5 - 3 * sp.cos(t))**2) == 0 and all(2 <= 5 - 3 * math.cos(s / 10) <= 8 for s in range(63)),
     "FP en E1: FP = 5 − 3 cos t ∈ [2, 8] y el máximo es a₁ + c₁ = 8",
     en=("solucion", "\\mathrm{FP} \\le a_1 + c_1 = 5 + 3 = 8"))
V.ok(sp.simplify(dF_E2 - (13 + 5 * sp.cos(t))**2) == 0 and all(8 <= 13 + 5 * math.cos(s / 10) <= 18 for s in range(63)),
     "FP en E2: FP = 13 + 5 cos t ∈ [8, 18] y el mínimo es a₂ − c₂ = 8",
     en=("solucion", "\\mathrm{FP} \\ge a_2 - c_2 = 13 - 5 = 8"))
V.ok(sp.solve(sp.Eq(5 - 3 * sp.cos(t), 8), t) and sp.solve(sp.Eq(13 + 5 * sp.cos(t), 8), t)
     and sp.simplify(sp.cos(t).subs(t, sp.pi)) == -1
     and (O1[0] + 5 * sp.cos(sp.pi), 4 * sp.sin(sp.pi)) == P == (O2[0] + 13 * sp.cos(sp.pi), 12 * sp.sin(sp.pi))
     and dist(P, F) == 8,
     "un punto común tiene FP = 8: es el vértice de E1 más lejano (t = π, (−8, 0)) y el de E2 más cercano",
     en=("solucion", "Un punto común tiene $\\mathrm{FP} = 8$ exactamente"))
V.ok(2 * a1 - 8 == dist(F1, P) == 2 and 2 * a2 - 8 == dist(F2, P) == 18,
     "F1P = 10 − 8 = 2 y F2P = 26 − 8 = 18",
     en=("solucion", "2a_1 - 8 = 2"))
V.ok(abs(dist(F, P) - dist(F1, P)) == 6 == dist(F1, F) and abs(dist(F, P) - dist(F2, P)) == 10 == dist(F2, F)
     and dist(F, P) - dist(F1, P) == 6 and dist(F2, P) - dist(F, P) == 10,
     "igualdad en la desigualdad triangular: |FP − F1P| = 6 = F1F y |FP − F2P| = 10 = F2F",
     en=("solucion", "igualdad en el triángulo: puntos alineados"))
V.ok(P[0] < F1[0] < F[0] < F2[0] and P[1] == F1[1] == F[1] == F2[1] == 0
     and dist(F1, P) + dist(F, P) == 10 and dist(F2, P) + dist(F, P) == 26,
     "orden P, F1, F, F2 sobre una recta; F1P + FP = 10 y F2P + FP = 26",
     en=("solucion", "Sobre una recta, el orden es"))

# E1 dentro de E2 (todo punto de E1 a distancia ≤ 8 de F y de E2 a ≥ 8) y el contacto es solo P
sist = sp.solve([(x + 3)**2 / 25 + y**2 / 16 - 1, (x - 5)**2 / 169 + y**2 / 144 - 1], [x, y], dict=True)
reales = [s for s in sist if all(v.is_real for v in s.values())]
V.ok(reales == [{x: -8, y: 0}],
     "el sistema E1 ∩ E2 tiene como única solución real (−8, 0) (resuelto con SymPy)")

# Método directo
V.ok(sp.sqrt(4**2 + 3**2) == 5 and sp.sqrt(12**2 + 5**2) == 13 and dist(Q1, F) == 5 and dist(Q2, F) == 13
     and 2 * 5 == 10 and 2 * 13 == 26,
     "método directo: a₁ = √(4² + 3²) = 5, a₂ = √(12² + 5²) = 13 (= Q1F y Q2F), ejes 10 y 26",
     en=("solucion", "\\sqrt{4^2 + 3^2} = 5,\\qquad a_2 = \\sqrt{12^2 + 5^2} = 13"))
V.ok(abs(dist(F1, P) - dist(F2, P)) == 2 * (13 - 5) == 16,
     "método directo: |F1P − F2P| = 2(a₂ − a₁) = 16",
     en=("solucion", "sumas focales restadas, sin situar"))

# Método general: ecuaciones reducidas y sistema
c1v = sp.sqrt(25 - 16)
c2v = sp.sqrt(169 - 144)
V.ok(c1v == 3 and c2v == 5 and (O1[0] - c1v, O1[0] + c1v) == (F1[0], F[0]) and (O2[0] - c2v, O2[0] + c2v) == (F[0], F2[0])
     and en_elipse(Q1, O1, 5, 4) and en_elipse(Q2, O2, 13, 12) and en_elipse(P, O1, 5, 4) and en_elipse(P, O2, 13, 12),
     "método general: E1 y E2 tienen sus focos en F1, F y F, F2 (c = 3 y 5), contienen a Q1, Q2 y a P",
     en=("solucion", "E_1\\colon\\ \\dfrac{(x + 3)^2}{25}"))
y2_E1 = sp.Rational(16, 25) * (x + 8) * (2 - x)
y2_E2 = sp.Rational(144, 169) * (x + 8) * (18 - x)
V.ok(sp.expand(25 - (x + 3)**2 - (x + 8) * (2 - x)) == 0
     and sp.expand(16 * (1 - (x + 3)**2 / 25) - y2_E1) == 0,
     "método general: 25 − (x + 3)² = (x + 8)(2 − x) y y² = 16(1 − (x + 3)²/25) = (16/25)(x + 8)(2 − x)",
     en=[("solucion", "En $E_1$: \\M{y^2 = 16"), ("solucion", "Diferencias de cuadrados: $25 - (x + 3)^2")])
V.ok(sp.expand(169 - (x - 5)**2 - (x + 8) * (18 - x)) == 0
     and sp.expand(144 * (1 - (x - 5)**2 / 169) - y2_E2) == 0,
     "método general: 169 − (x − 5)² = (x + 8)(18 − x) y y² = 144(1 − (x − 5)²/169) = (144/169)(x + 8)(18 − x)",
     en=("solucion", "En $E_2$: \\M{y^2 = 144"))
corchete = sp.Rational(16, 25) * (2 - x) - sp.Rational(144, 169) * (18 - x)
V.ok(sp.expand(y2_E1 - y2_E2 - (x + 8) * corchete) == 0,
     "método general: y²(E1) − y²(E2) = (x + 8)·[(16/25)(2 − x) − (144/169)(18 − x)]",
     en=("solucion", "Igualando:"))
x_raiz = sp.solve(corchete, x)
V.ok(x_raiz == [R(464, 7)] and (y2_E1.subs(x, R(464, 7)) < 0) and R(464, 7) > 2 and R(464, 7) + 8 > 0,
     "método general: el corchete se anula solo en x = 464/7 y allí y² < 0 (sin puntos reales)",
     en=("solucion", "El corchete se anula en"))
V.ok(y2_E1.subs(x, -8) == 0 and y2_E2.subs(x, -8) == 0 and abs(-8 + 6) == 2 and abs(-8 - 10) == 18,
     "método general: x = −8 da y² = 0, P = (−8, 0), F1P = 2 y F2P = 18",
     en=("solucion", "Queda $x = -8$ y $y^2 = 0$"))
V.ok(abs(2 - 18) == 16,
     "método general: |2 − 18| = 16",
     en=("solucion", "\\lvert\\mathrm{F_1P} - \\mathrm{F_2P}\\rvert = \\lvert 2 - 18\\rvert = 16"))

# Remisión a B2025-1-3 (solo la herramienta)
PROBS = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(PROBS["B2025-1-3"]["subtema_cod"] == "GEO.CONICA" == V.fila["subtema_cod"]
     and "B2024-3" in PROBS["B2025-1-3"]["similares"] and "B2025-1-3" in V.fila["similares"]
     and PROBS["B2025-1-3"]["clave"] not in V.fila["clave"],
     "cita B2025-1-3: misma herramienta (GEO.CONICA), problemas afines entre sí; solo se cita la herramienta, no su resultado")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.sqrt(8**2 + 6**2) == 10 and sp.sqrt(24**2 + 10**2) == 26 and 2 * 10 == 20 and 2 * 26 == 52 and 52 - 20 == 32
     and 10 == 2 * a1 and 26 == 2 * a2 and 32 == 2 * 16 and (8, 6, 10) == tuple(2 * v for v in (4, 3, 5))
     and (24, 10, 26) == tuple(2 * v for v in (12, 5, 13)),
     "Trampa: con 8, 6, 24 y 10 como semiejes salen 10, 26, 20, 52 y 32 = 2×(5, 13, 10, 26, 16); ternas 6-8-10 y 10-24-26 = 2×(3-4-5) y 2×(5-12-13)")
V.ok(dist((0, 4), (3, 0)) == 5 and sp.sqrt(25 - 9) == 4 and sp.sqrt(100 - 9) == sp.sqrt(91) and sp.sqrt(91) != 4
     and dist(O1, Q1) == 4 and dist(F1, F) == 6,
     "Trampa: el triángulo F1Q1F con lados 5, 5, 6 tiene altura 4 = mitad del eje menor; con 10, 10, 6 la altura sería √91 ≠ 4")

# Lo que te llevas
V.ok(a1**2 == b1**2 + c1**2 and a2**2 == b2**2 + c2**2 and a1 + c1 == a2 - c2 == 8,
     "Lo que te llevas: a² = b² + c² en las dos elipses y a₁ + c₁ = a₂ − c₂ = 8 (regla 3)")

# =============================================================================================
# 4. Prácticas y soluciones
# =============================================================================================
claves_oficial = {"5", "13", "10", "26", "16"}

# --- Gemela: minor axes 30 y 70, F1F = 16, F2F = 24
g_b1, g_c1, g_b2, g_c2 = R(30, 2), R(16, 2), R(70, 2), R(24, 2)
g_a1, g_a2 = sp.sqrt(g_b1**2 + g_c1**2), sp.sqrt(g_b2**2 + g_c2**2)
V.ok((g_b1, g_c1, g_b2, g_c2) == (15, 8, 35, 12) and g_a1 == 17 and g_a2 == 37,
     "gemela: b₁ = 15, c₁ = 8, b₂ = 35, c₂ = 12, a₁ = 17 y a₂ = 37 (ternas 8-15-17 y 12-35-37, como las del oficial: 3-4-5 y 5-12-13)",
     en=[("respuestas", "b_1 = \\dfrac{30}{2} = 15"), ("respuestas", "b_2 = \\dfrac{70}{2} = 35"),
         ("respuestas", "\\mathrm{Q_1F} = a_1 = \\sqrt{15^2 + 8^2}"), ("respuestas", "\\mathrm{Q_2F} = a_2 = \\sqrt{35^2 + 12^2}")])
V.ok(g_a1 + g_c1 == g_a2 - g_c2 == 25,
     "gemela: conserva la propiedad del oficial: a₁ + c₁ = a₂ − c₂ (= 25), de modo que el contacto único es posible")
gF, gF1, gF2 = (0, 0), (-16, 0), (24, 0)
gO1, gO2 = (-8, 0), (12, 0)
gP = (-25, 0)
g_sist = sp.solve([(x + 8)**2 / 17**2 + y**2 / 15**2 - 1, (x - 12)**2 / 37**2 + y**2 / 35**2 - 1], [x, y], dict=True)
g_reales = [s for s in g_sist if all(v.is_real for v in s.values())]
V.ok(g_reales == [{x: -25, y: 0}] and en_elipse(gP, gO1, 17, 15) and en_elipse(gP, gO2, 37, 35)
     and dist(gF1, gP) == 9 and dist(gF, gP) == 25 and dist(gF2, gP) == 49
     and dist(gF1, gP) + dist(gF, gP) == 34 and dist(gF2, gP) + dist(gF, gP) == 74,
     "gemela: la configuración existe y es única: E1 ∩ E2 = {(−25, 0)} (SymPy); F1P = 9, FP = 25, F2P = 49")
V.ok(2 * g_a1 == 34 and 2 * g_a2 == 74 and 2 * (g_a2 - g_a1) == 40 == abs(dist(gF1, gP) - dist(gF2, gP)),
     "gemela: ejes mayores 34 y 74; |F1P − F2P| = 2(37 − 17) = 40 (comprobado con P)",
     en=[("respuestas", "2a_1 = 2 \\cdot 17 = 34"), ("respuestas", "2(a_2 - a_1) = 2(37 - 17) = 40")])
V.ok({str(g_a1), str(g_a2), str(2 * g_a1), str(2 * g_a2), str(2 * (g_a2 - g_a1))}.isdisjoint(claves_oficial)
     and sp.sqrt(30**2 + 16**2) == 34 and sp.sqrt(70**2 + 24**2) == 74 and 2 * (74 - 34) == 80
     and sp.sqrt(30**2 + 16**2) == 2 * g_a1,
     "gemela: ninguna respuesta (17, 37, 34, 74, 40) coincide con la clave del oficial; con los datos completos como semiejes saldrían 34, 74 y 80 = 2×(17, 37, 40)")
# La gemela en inglés tiene 5 casillas y las cifras del enunciado
_pr = (CARPETA / "practica.tex").read_text(encoding="utf-8")
_gem = re.search(r"\\Gemela(.*?)\\Variacion", _pr, re.S).group(1)
V.ok(sorted(set(re.findall(r"\\casilla\{(\d)\}", _gem))) == ["1", "2", "3", "4", "5"]
     and all(s in _gem for s in ("are 30 and 70", r"\overline{\mathrm{F_1F}} = 16", r"\overline{\mathrm{F_2F}} = 24")),
     "gemela: cinco casillas y datos 30, 70, 16 y 24 como en el texto")

# --- Variación: pregunta inversa con |F1P − F2P| = 30
v_b1, v_c1, v_b2 = R(12, 2), R(16, 2), R(48, 2)
v_a1 = sp.sqrt(v_b1**2 + v_c1**2)
v_sol_flat = [v_a1 + 15, v_a1 - 15]   # 2|a₂ − a₁| = 30  ⇒  a₂ − a₁ = ±15
V.ok(v_a1 == 10 and sorted(v_sol_flat) == [-5, 25] and [s for s in v_sol_flat if s > 0] == [25],
     "variación: a₁ = 10; 2|a₂ − 10| = 30 da a₂ = 25 o a₂ = −5, y solo vale 25",
     en=[("respuestas", "a_1 = \\sqrt{b_1^2 + c_1^2} = \\sqrt{6^2 + 8^2} = 10"), ("respuestas", "a_2 = 25\\ \\text{ o }\\ a_2 = -5")])
v_a2 = 25
v_c2 = sp.sqrt(v_a2**2 - v_b2**2)
V.ok(v_c2 == 7 and 2 * v_c2 == 14,
     "variación: c₂ = √(25² − 24²) = 7 y F2F = 14",
     en=[("respuestas", "c_2 = \\sqrt{a_2^2 - b_2^2} = \\sqrt{25^2 - 24^2}"), ("respuestas", "\\mathrm{F_2F} = 2c_2 = 14")])
# Configuración real: F1(−16, 0), F(0, 0), F2(14, 0), P(−18, 0): E1 centro (−8, 0), E2 centro (7, 0)
vF, vF1, vF2, vP = (0, 0), (-16, 0), (14, 0), (-18, 0)
v_sist = sp.solve([(x + 8)**2 / 100 + y**2 / 36 - 1, (x - 7)**2 / 625 + y**2 / 576 - 1], [x, y], dict=True)
v_reales = [s for s in v_sist if all(v.is_real for v in s.values())]
V.ok(v_reales == [{x: -18, y: 0}] and abs(dist(vF1, vP) - dist(vF2, vP)) == abs(2 - 32) == 30
     and dist(vF1, vF2) == 30 == dist(vF1, vF) + dist(vF, vF2) == 16 + 14,
     "variación: existe la configuración (E1 ∩ E2 = {(−18, 0)}): F1P = 2, F2P = 32, |F1P − F2P| = 30 y F1F2 = 16 + 14 = 30",
     en=[("respuestas", "30 = \\lvert\\mathrm{F_1P} - \\mathrm{F_2P}\\rvert \\le \\mathrm{F_1F_2}"),
         ("respuestas", "\\mathrm{F_1F_2} = 30")])
V.ok({"14", "30"}.isdisjoint(claves_oficial) and v_c2 == 7 and 2 * v_c2 == 14,
     "variación: las respuestas (14 y 30) no coinciden con la clave del oficial; el error típico F2F = 7 es c₂ sin duplicar")

# --- Transferencia: ecuaciones en coordenadas
tr_c1 = sp.sqrt(25 - 9)
tr_c2 = sp.sqrt(36 - 27)
V.ok(tr_c1 == 4 and tr_c2 == 3,
     "transferencia: c₁ = √(25 − 9) = 4 y c₂ = √(36 − 27) = 3",
     en=("respuestas", "c_1 = \\sqrt{25 - 9} = 4"))
focos1 = {(-4, 0), (4, 0)}
focos2 = {(1 - 3, 0), (1 + 3, 0)}
comun_f = focos1 & focos2
V.ok(focos2 == {(-2, 0), (4, 0)} and comun_f == {(4, 0)},
     "transferencia: focos de E1 (±4, 0), de E2 (1 ± 3, 0); el común es F = (4, 0), F1 = (−4, 0), F2 = (−2, 0)",
     en=[("respuestas", "$E_1$ (centro $(0, 0)$)"), ("respuestas", "$\\mathrm{F} = (4, 0)$ es común")])
tF, tF1, tF2 = (4, 0), (-4, 0), (-2, 0)
V.ok(2 * (6 - 5) == 2,
     "transferencia: |F1P − F2P| = 2(a₂ − a₁) = 2(6 − 5) = 2",
     en=("respuestas", "2(a_2 - a_1) = 2(6 - 5) = 2"))
yy_E1 = R(9, 25) * (5 - x) * (5 + x)
yy_E2 = R(3, 4) * (7 - x) * (5 + x)
V.ok(sp.expand(9 * (1 - x**2 / 25) - yy_E1) == 0 and sp.expand(27 * (1 - (x - 1)**2 / 36) - yy_E2) == 0
     and sp.expand(25 - x**2 - (5 - x) * (5 + x)) == 0 and sp.expand(36 - (x - 1)**2 - (7 - x) * (5 + x)) == 0,
     "transferencia: y² = (9/25)(5 − x)(5 + x) en E1 y y² = (3/4)(7 − x)(5 + x) en E2",
     en=[("respuestas", "E_1\\colon\\ y^2 = 9\\left(1"), ("respuestas", "E_2\\colon\\ y^2 = 27\\left(1")])
br = R(9, 25) * (5 - x) - R(3, 4) * (7 - x)
V.ok(sp.expand(yy_E1 - yy_E2 - (x + 5) * br) == 0,
     "transferencia: y²(E1) − y²(E2) = (x + 5)·[(9/25)(5 − x) − (3/4)(7 − x)]",
     en=("respuestas", "(x + 5)\\left[\\dfrac{9}{25}(5 - x) - \\dfrac{3}{4}(7 - x)\\right] = 0"))
tr_x = sp.solve(br, x)
V.ok(tr_x == [R(115, 13)] and R(115, 13) > 5 and yy_E1.subs(x, R(115, 13)) < 0,
     "transferencia: el corchete se anula en x = 115/13 > 5, donde y² < 0 en E1 (sin puntos reales)",
     en=[("respuestas", "El corchete se anula en"), ("respuestas", "x = \\frac{115}{13}")])
t_sist = sp.solve([x**2 / 25 + y**2 / 9 - 1, (x - 1)**2 / 36 + y**2 / 27 - 1], [x, y], dict=True)
t_reales = [s for s in t_sist if all(v.is_real for v in s.values())]
tP = (-5, 0)
V.ok(t_reales == [{x: -5, y: 0}] and dist(tF1, tP) == 1 and dist(tF2, tP) == 3 and abs(1 - 3) == 2
     and dist(tF1, tP) + dist(tF, tP) == 10 and dist(tF2, tP) + dist(tF, tP) == 12,
     "transferencia: E1 ∩ E2 = {(−5, 0)} (SymPy), F1P = 1, F2P = 3 y |1 − 3| = 2 (coincide con (2))",
     en=("respuestas", "\\mathrm{P} = (-5, 0),\\quad"))
V.ok(all(r["clave"].replace(" ", "") != "(4,0)|2|(-5,0)" for r in PROBS.values()),
     "transferencia: sus respuestas ((4, 0), 2, (−5, 0)) no coinciden con la clave de ningún oficial")

# =============================================================================================
# 5. Figura (figuras/solucion.tex)
# =============================================================================================
_fig = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
V.ok("(5,0) ellipse [x radius=13, y radius=12]" in _fig and "(-3,0) ellipse [x radius=5, y radius=4]" in _fig,
     "figura: E1 (centro (−3, 0), 5 y 4) y E2 (centro (5, 0), 13 y 12) como en la Solución")
V.ok("(-3,4) -- (0,0)" in _fig and "(5,12) -- (0,0)" in _fig and en_elipse((-3, 4), O1, 5, 4) and en_elipse((5, 12), O2, 13, 12)
     and dist((-3, 4), (0, 0)) == 5 and dist((5, 12), (0, 0)) == 13,
     "figura: Q1(−3, 4) ∈ E1 y Q2(5, 12) ∈ E2; Q1F = 5 y Q2F = 13 (rótulos azules)")
_pts = [tuple(int(v) for v in m) for m in re.findall(r"\{\((-?\d+),(-?\d+)\), \((-?\d+),(-?\d+)\), \((-?\d+),(-?\d+)\), \((-?\d+),(-?\d+)\), \((-?\d+),(-?\d+)\), \((-?\d+),(-?\d+)\)\}", _fig)]
V.ok(_pts == [(-8, 0, -6, 0, 0, 0, 10, 0, -3, 4, 5, 12)],
     "figura: puntos P(−8, 0), F1(−6, 0), F(0, 0), F2(10, 0), Q1 y Q2 como en la Solución")
esc = 1.35  # mm por unidad (x=1.35mm, y=1.35mm en figuras/solucion.tex)
xmin, xmax = min(O1[0] - 5, O2[0] - 13), O2[0] + 13
ymax = 12
puntos_fig = [P, F1, F, F2, Q1, Q2]
V.ok("x=1.35mm, y=1.35mm" in _fig and xmin == -8 and xmax == 18
     and all(xmin <= p[0] <= xmax and -ymax <= p[1] <= ymax for p in puntos_fig)
     and (xmax - xmin) * esc <= 41.9 - 4 and 2 * ymax * esc < 40,
     "figura: la ventana x ∈ [−8, 18], |y| ≤ 12 contiene todos los puntos y mide ≈ 35 mm de ancho (≤ 41.9 mm del carril lateral, con ≈ 4 mm de rótulos)")
# El pie afirma: F1, F, F2 alineados con F en medio; E1 dentro de E2 y tangentes en P
cc = sp.Symbol("cc", real=True)
g_inc = sp.factor(sp.expand((-8 + 5 * cc)**2 / 169 + R(16, 144) * (1 - cc**2) - 1))
V.ok(sp.simplify(g_inc - R(8, 1521) * (cc + 1) * (7 * cc - 97)) == 0
     and all(g_inc.subs(cc, v) < 0 for v in (R(-9, 10), 0, R(1, 2), 1)) and g_inc.subs(cc, -1) == 0
     and F1[0] < F[0] < F2[0] and F1[1] == F[1] == F2[1] == 0,
     "pie de la figura: todo punto de E1 (x = −3 + 5c, y = 4s) cumple (x − 5)²/169 + y²/144 − 1 = 8(c + 1)(7c − 97)/1521 ≤ 0, con igualdad solo en c = −1 (P): E1 dentro de E2, tangentes en P; F1, F, F2 alineados con F en medio")


# =============================================================================================
# 6. Enunciado fiel (el CSV conserva las etiquetas (1)-(3) de los incisos)
# =============================================================================================
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (CARPETA / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(sorted(set(re.findall(r"\\casilla\{(\d)\}", _en))) == ["1", "2", "3", "4", "5"]
     and sorted(set(re.findall(r"\\cnum\{(\d)\}", _en_raw))) == ["1", "2", "3", "4", "5"],
     "enunciado y traducción: casillas ①–⑤ en el orden de la clave (el CSV repite ① y ② en el inciso (2))")


# =============================================================================================
# 7. Extensión medida en la vista previa (ESTANDAR §8 y §14)
# =============================================================================================
def medir_previa(V):
    """Páginas de la Solución (de la Estrategia al final de «Lo que te llevas») y líneas de la
    Estrategia y de la Trampa, medidas con PyMuPDF. None si no hay vista previa al día."""
    pdf = CARPETA.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [CARPETA / "solucion.tex", CARPETA / "enunciado.tex", *(CARPETA / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en páginas: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    MM = 72 / 25.4
    ARRIBA, ABAJO = 24 * MM, 720 - 18 * MM
    CAJA = ABAJO - ARRIBA
    lineas = []
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip(),
                                       max((s["size"] for s in ln["spans"]), default=0)))

    def primera(texto, desde=(-1, 0)):
        return next((l for l in lineas if l[4] == texto and (l[0], l[1]) > desde), None)

    est = primera("Estrategia")
    sol = primera("Solución", (est[0], est[1]))
    tra = next(l for l in lineas if l[4].endswith("Trampa") and (l[0], l[1]) > (sol[0], sol[1]))
    lqt = primera("Lo que te llevas", (tra[0], tra[1]))
    pra = primera("Práctica", (lqt[0], lqt[1]))
    fin = max(l[2] for l in lineas if l[0] == lqt[0] and l[1] > lqt[1] and (pra is None or pra[0] != lqt[0] or l[1] < pra[1]))
    inicio = est[1] - 4
    paginas = (fin - inicio) / CAJA if est[0] == lqt[0] else \
        (ABAJO - inicio) / CAJA + (lqt[0] - est[0] - 1) + (fin - ARRIBA) / CAJA

    def renglones(desde, hasta, xmax, cuerpo_min=0):
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax
                    and l[5] >= cuerpo_min)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320, 9.5),
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


_m = medir_previa(V)
if _m:
    V.ok(6 <= _m["estrategia"] <= 10, f"extensión del largo (vista previa): Estrategia de {_m['estrategia']} líneas (6–10)")
    # Tope orientativo de 3 páginas (§8); el exceso hasta 3.4 está justificado en meta.json («notas»)
    V.ok(_m["paginas"] <= 3.4, f"extensión del largo (vista previa): Solución de {_m['paginas']} páginas (tope 3, exceso justificado en meta.json)")

# Combinada: continuidad del ángulo focal y área obtenida sin coordenadas.
ad, bd = sp.sqrt(289), sp.sqrt(64)
cd = sp.sqrt(ad**2 - bd**2)
V.ok((ad, bd, cd) == (17, 8, 15),
     "combinada: semiejes y semidistancia focal",
     en=("respuestas:combinada", r"c^2 = 17^2 - 8^2"))
f1d, f2d = sp.Matrix([-cd, 0]), sp.Matrix([cd, 0])
a_extremo = sp.Matrix([ad, 0])
b_extremo = sp.Matrix([0, bd])
calc_cos_d = lambda p: (f1d-p).dot(f2d-p) / ((f1d-p).norm() * (f2d-p).norm())
V.ok(calc_cos_d(a_extremo) == 1 and cd < ad,
     "combinada: los vectores hacia los focos en el extremo mayor son paralelos con igual sentido",
     en=("respuestas:combinada", r"Desde $(17, 0)$"))
cos_b = calc_cos_d(b_extremo)
V.ok((f1d-b_extremo).norm() == (f2d-b_extremo).norm() == ad
     and sp.simplify((2*ad**2 - (2*cd)**2) / (2*ad**2) - cos_b) == 0 and cos_b < 0,
     "combinada: coseno en el extremo menor negativo por ley de cosenos, comprobado por producto escalar",
     en=("respuestas:combinada", r"30^2 = 2\cdot17^2"))
yd2 = sp.factor(bd**2 * (ad**2 - cd**2) / (ad**2 - bd**2))
p_right_d = sp.Matrix([sp.sqrt(cd**2 - yd2), sp.sqrt(yd2)])
V.ok(yd2 > 0 and p_right_d[0] > 0
     and p_right_d[0]**2 / ad**2 + p_right_d[1]**2 / bd**2 == 1
     and sp.simplify(calc_cos_d(p_right_d)) == 0,
     "combinada: comprobación independiente de existencia en el arco, a partir de la intersección con x² + y² = c²",
     en=("respuestas:combinada", r"Por continuidad"))
ud, vd = (sp.sqrtdenest((p_right_d - foco).norm()) for foco in (f1d, f2d))
V.ok(sp.simplify(ud + vd) == 2 * ad and sp.simplify(ud**2 + vd**2) == (2 * cd)**2,
     "combinada: suma focal y suma de cuadrados en el punto de ángulo recto",
     en=("respuestas:combinada", r"u + v = 34"))
area_d = ((2 * ad)**2 - (2 * cd)**2) / 4
V.ok(area_d == 64 and sp.simplify(ud * vd / 2) == area_d
     and cd * p_right_d[1] == area_d and not clave_de_algun_oficial(area_d),
     "combinada: área por lados perpendiculares coincide con el cálculo independiente de base y altura",
     en=("respuestas:combinada", r"2uv = 34^2 - 30^2"))

V.fin()
