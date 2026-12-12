"""Verificación de R25 · MEXT 2027 · Sección 1 · Pregunta 5 (R2027-1-5), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la Solución: los cortes de la esfera con cada eje (deducidos de su ecuación, no supuestos), la posición
     del origen, el octaedro como poliedro (sus vértices son los seis cortes y sus caras, ocho triángulos), su
     volumen por las dos pirámides y por los ocho tetraedros, y la clave consensuada (V.clave);
  2. la Discusión: la generalización en el caso general, la potencia del origen, cada hipótesis de las reglas
     con su contraejemplo (origen fuera de la esfera, eje que no corta, diagonales oblicuas) y la cita a
     MEXT 2018 · Sección 1 · Pregunta 6, contra su enunciado, su solución y su clave oficial;
  3. la Trampa;
  4. la práctica gemela, desde su enunciado: misma propiedad, respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex;
  5. la figura: coordenadas proyectadas, aristas ocultas y visibles, ventana y escala.

Uso:  python contenido/reconstrucciones/R2027-1-5/verificar.py      (código de salida 0 = verde)
"""
import itertools
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
x, y, z = V.simbolos("x y z")
R = sp.Rational


def leer(nombre):
    return (CARPETA / nombre).read_text(encoding="utf-8")


PATRON_DATOS = (r"center (?:\$|\\\()\\mathrm\{K\}\((-?\d+), (-?\d+), (-?\d+)\)(?:\$|\\\)) and radius "
                r"(?:\$|\\\()r = (\d+)(?:\$|\\\))")


def datos_de(texto, respaldo=None):
    """Centro y radio leídos del enunciado en inglés: «center $\\mathrm{K}(a, b, c)$ and radius $r = n$».
    Si el texto no tiene esa forma (enunciado alterado), se anota la falla y se leen de «respaldo» (la fila del
    CSV), para que el resto de la verificación siga y el cotejo del enunciado diga dónde está la diferencia."""
    m = re.search(PATRON_DATOS, texto)
    V.ok(m is not None, "el enunciado da el centro K(a, b, c) y el radio r = n en la forma esperada")
    if m is None and respaldo is not None:
        m = re.search(PATRON_DATOS, respaldo)
    return tuple(sp.Integer(m.group(i)) for i in (1, 2, 3)), sp.Integer(m.group(4))


def cortes(K, r):
    """Cortes de la esfera |X − K| = r con los ejes x, y, z: {eje: [menor, mayor]}, de su ecuación."""
    esfera = (x - K[0])**2 + (y - K[1])**2 + (z - K[2])**2 - r**2
    res = {}
    for var, otras in ((x, (y, z)), (y, (x, z)), (z, (x, y))):
        sols = sp.solve(esfera.subs({o: 0 for o in otras}), var)
        res[str(var)] = sorted((sp.nsimplify(sp.radsimp(s)) for s in sols), key=lambda t: float(t))
    return res


def puntos(c):
    """Los seis cortes como puntos 3D; A, C y E son los de coordenada menor."""
    (a1, a2), (c1, c2), (e1, e2) = c["x"], c["y"], c["z"]
    return {"A": (a1, 0, 0), "B": (a2, 0, 0), "C": (0, c1, 0), "D": (0, c2, 0), "E": (0, 0, e1), "F": (0, 0, e2)}


def caras_octaedro(P):
    """Ocho planos (normal, término) de las caras: un vértice por eje, con la desigualdad n·X ≤ 1."""
    caras = []
    for X, Y, Z in itertools.product("AB", "CD", "EF"):
        n = (1 / P[X][0], 1 / P[Y][1], 1 / P[Z][2])
        caras.append(((X, Y, Z), n, 1))
    return caras


def vertices(planos):
    """Vértices del poliedro {X : n·X ≤ b} (numérico): intersecciones de tres planos que cumplen todo."""
    N = np.array([[float(t) for t in n] for n, b in planos])
    bb = np.array([float(b) for n, b in planos])
    ver = []
    for i, j, k in itertools.combinations(range(len(planos)), 3):
        M = N[[i, j, k]]
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        X = np.linalg.solve(M, bb[[i, j, k]])
        if np.all(N @ X <= bb + 1e-9) and not any(np.allclose(X, w, atol=1e-9) for w in ver):
            ver.append(X)
    return ver


def mismo_conjunto(ver, pts):
    pts = [np.array([float(t) for t in p]) for p in pts]
    return len(ver) == len(pts) and all(any(np.allclose(v, p, atol=1e-9) for p in pts) for v in ver)


def vol_tetra(P0, P1, P2, P3):
    M = sp.Matrix([[P1[i] - P0[i] for i in range(3)], [P2[i] - P0[i] for i in range(3)], [P3[i] - P0[i] for i in range(3)]])
    return sp.Abs(M.det()) / 6


def vol_ocho(P):
    """Suma de los ocho tetraedros O–X–Y–Z, uno por octante."""
    return sp.nsimplify(sp.radsimp(sum(vol_tetra((0, 0, 0), P[X], P[Y], P[Z])
                                       for X, Y, Z in itertools.product("AB", "CD", "EF"))))


def estudio(K, r):
    """Todo lo que la solución calcula, a partir del centro y el radio."""
    c = cortes(K, r)
    P = puntos(c)
    L = {"AB": c["x"][1] - c["x"][0], "CD": c["y"][1] - c["y"][0], "EF": c["z"][1] - c["z"][0]}
    O = {k: sp.Abs(v[0] + v[1] + v[2]) for k, v in P.items()}
    sigma = sp.radsimp(sp.expand((O["A"] * O["C"] + O["C"] * O["B"] + O["B"] * O["D"] + O["D"] * O["A"]) / 2))
    vol = sp.radsimp(sigma * O["E"] / 3 + sigma * O["F"] / 3)
    return c, P, L, O, sp.nsimplify(sigma), sp.nsimplify(vol)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
K, r = datos_de(leer("enunciado.tex"), V.fila["enunciado"])
V.ok(K == (1, 2, 3) and r == 5, "datos del enunciado: centro K(1, 2, 3) y radio r = 5")
c, P, L, OL, sigma, vol = estudio(K, r)
S3, S15, S5 = sp.sqrt(3), sp.sqrt(15), sp.sqrt(5)
V.ok(sp.expand((x - 1)**2 + (y - 2)**2 + (z - 3)**2 - 25 - ((x - K[0])**2 + (y - K[1])**2 + (z - K[2])**2 - r**2)) == 0,
     "la ecuación de la esfera es (x − 1)² + (y − 2)² + (z − 3)² = 25 (distancia 5 a K)",
     en=("solucion", "(x - 1)^2 + (y - 2)^2 + (z - 3)^2 = 25"))
V.ok(sp.solve((x - 1)**2 + 4 + 9 - 25, x) == sp.solve((x - 1)**2 - 12, x) and c["x"] == [1 - 2 * S3, 1 + 2 * S3]
     and sp.sqrt(12) == 2 * S3,
     "eje x: (x − 1)² + 4 + 9 = 25 ⇔ (x − 1)² = 12, x = 1 ± 2√3: A(1 − 2√3, 0, 0), B(1 + 2√3, 0, 0)",
     en=[("solucion", "$(x - 1)^2 + 4 + 9 = 25$"), ("solucion", "$x = 1 \\pm 2\\sqrt{3}$")])
V.ok(K[1]**2 + K[2]**2 == 4 + 9 and r**2 - K[1]**2 - K[2]**2 == 12,
     "eje x: con y = z = 0 los otros dos sumandos son (0 − 2)² + (0 − 3)² = 4 + 9, y 25 − 13 = 12")
V.ok(L["AB"] == sp.expand((1 + 2 * S3) - (1 - 2 * S3)) == 4 * S3 and c["x"] == [1 - 2 * S3, 1 + 2 * S3],
     "AB = (1 + 2√3) − (1 − 2√3) = 4√3, la diferencia de los dos cortes del eje x",
     en=("solucion", "\\mathrm{AB} = (1 + 2\\sqrt{3}) - (1 - 2\\sqrt{3}) = 4\\sqrt{3}"))
V.ok(c["y"] == [2 - S15, 2 + S15] and r**2 - K[0]**2 - K[2]**2 == 25 - 1 - 9 == 15 and L["CD"] == 2 * S15,
     "eje y: (y − 2)² = 25 − 1 − 9 = 15, y = 2 ± √15 y CD = 2√15",
     en=("solucion", "$(y - 2)^2 = 25 - 1 - 9 = 15$"))
V.ok(c["z"] == [3 - 2 * S5, 3 + 2 * S5] and r**2 - K[0]**2 - K[1]**2 == 25 - 1 - 4 == 20 and L["EF"] == 4 * S5,
     "eje z: (z − 3)² = 25 − 1 − 4 = 20, z = 3 ± 2√5 y EF = 4√5",
     en=("solucion", "$(z - 3)^2 = 25 - 1 - 4 = 20$"))
for nombre in ("AB", "CD", "EF"):
    V.confirmar("solucion", nombre, L[nombre])
# Posición del origen: entre los dos cortes de cada eje
entre = all(v[0] < 0 < v[1] for v in c.values())
V.ok(entre, "el origen está entre los dos cortes de cada eje: 1 − 2√3 < 0, 2 − √15 < 0, 3 − 2√5 < 0 y los otros positivos")
V.ok(all(P[k][2] == 0 for k in "ABCD") and P["E"][2] < 0 < P["F"][2],
     "A, B, C, D están en el plano z = 0; E queda debajo y F encima")
for k in "ABCDEF":
    V.confirmar("solucion", "O" + k, OL[k])
V.ok(all(sp.simplify(OL[a] + OL[b] - L[a + b]) == 0 for a, b in ("AB", "CD", "EF")),
     "O entre los cortes: OA + OB = AB, OC + OD = CD, OE + OF = EF")
# El octaedro como poliedro: sus vértices son los seis cortes y cada cara contiene tres de ellos
caras = caras_octaedro(P)
ver = vertices([(n, b) for _, n, b in caras])
V.ok(mismo_conjunto(ver, P.values()) and len(caras) == 8
     and all(sum(abs(sum(float(ni) * float(Pi) for ni, Pi in zip(n, P[q])) - 1) < 1e-12 for q in P) == 3
             for _, n, _b in caras),
     "el poliedro limitado por los 8 planos (un vértice por eje) tiene por vértices exactamente los seis cortes, y "
     "cada cara contiene tres: es el octaedro que tienen por vértices los seis puntos, de diagonales AB, CD y EF")
# Base ACBD: convexa, con O dentro; área por los cuatro triángulos
base = [P["A"][:2], P["C"][:2], P["B"][:2], P["D"][:2]]
cruces = [sp.nsimplify((base[(i + 1) % 4][0] - base[i][0]) * (base[(i + 2) % 4][1] - base[(i + 1) % 4][1])
                       - (base[(i + 1) % 4][1] - base[i][1]) * (base[(i + 2) % 4][0] - base[(i + 1) % 4][0]))
          for i in range(4)]
zapato = sp.nsimplify(sp.radsimp(sum(base[i][0] * base[(i + 1) % 4][1] - base[(i + 1) % 4][0] * base[i][1]
                                     for i in range(4)) / 2))
V.ok(all(t > 0 for t in cruces) and zapato == sigma == sp.radsimp(L["AB"] * L["CD"] / 2) == 12 * S5,
     "ACBD es un cuadrilátero convexo (giros del mismo signo) de área (fórmula del polígono) 12√5 = AB·CD/2, "
     "la suma de los cuatro triángulos rectángulos en O",
     en=[("solucion", "cuatro triángulos rectángulos en $\\mathrm{O}$"), ("solucion", "\\Ini{\\sigma}{")])
V.confirmar("solucion", "sigma", sigma)
dir_EF = sp.Matrix(P["F"]) - sp.Matrix(P["E"])
V.ok(dir_EF.cross(sp.Matrix([0, 0, 1])) == sp.zeros(3, 1) and P["E"][2] < 0 < P["F"][2]
     and sp.radsimp(L["EF"] - OL["E"] - OL["F"]) == 0 and (OL["E"], OL["F"]) == (sp.Abs(P["E"][2]), sp.Abs(P["F"][2])),
     "EF es normal al plano z = 0 y E, F están a distintos lados: las alturas de las pirámides son OE y OF, de suma EF",
     en=("solucion", "es perpendicular al plano $z = 0$"))
# Las dos pirámides con datos independientes de estudio(): base por la fórmula del polígono (zapato) y alturas
# leídas de la coordenada z de E y F
dos_pir_num = sp.expand(R(1, 3) * zapato * sp.Abs(P["E"][2]) + R(1, 3) * zapato * sp.Abs(P["F"][2]))
V.ok(dos_pir_num == 80 and vol == 80,
     "V = σ·OE/3 + σ·OF/3 con V = σh/3 en cada pirámide (GEO.G3D), con la base por la fórmula del polígono y "
     "las alturas |z_E| y |z_F|: V = 80",
     en=("solucion", "$V = \\frac{1}{3}\\sigma h$ en cada pirámide"))
V.ok(vol_ocho(P) == vol, "comprobación: la suma de los ocho tetraedros O–X–Y–Z (uno por octante) también da 80")
V.confirmar("solucion", "V", vol)
V.clave([L["AB"], vol])

# =============================================================================================
# 2. Discusión
# =============================================================================================
p, q, s = V.simbolos("p q s")
rr, = V.simbolos("rr", positive=True)
eq_x = sp.expand((x - p)**2 + q**2 + s**2 - rr**2)
V.ok(eq_x == sp.expand(x**2 - 2 * p * x + p**2 + q**2 + s**2 - rr**2),
     "generalización: en el eje x, (x − p)² + q² + s² = r² ⇔ x² − 2px + p² + q² + s² − r² = 0",
     en=("solucion", "x^2 - 2px + p^2 + q^2 + s^2 - r^2 = 0"))
raices_x = sp.solve(eq_x, x)
w = sp.sqrt(rr**2 - q**2 - s**2)
V.ok(set(sp.simplify(t - p) for t in raices_x) == {w, -w}
     and sp.expand(sp.prod(raices_x)) == sp.expand(p**2 + q**2 + s**2 - rr**2),
     "generalización: raíces p ± √(r² − q² − s²), de producto p² + q² + s² − r² = OK² − r²",
     en=[("solucion", "Producto de las raíces: $p^2 + q^2 + s^2 - r^2"), ("solucion", "Raíces $p \\pm \\sqrt{r^2 - q^2 - s^2}$")])
# OK < r se escribe r² = OK² + eps con eps > 0 (p, q, s reales cualesquiera, también p = 0). Entonces el radicando
# r² − q² − s² = p² + eps es positivo, la ecuación del eje x tiene dos raíces reales y su producto, OK² − r² = −eps,
# es negativo: los dos cortes quedan a distintos lados del origen.
eps, = V.simbolos("eps", positive=True)
r2_eps = p**2 + q**2 + s**2 + eps
radicando_eps = sp.expand(r2_eps - q**2 - s**2)
raices_eps = sp.solve(sp.expand((x - p)**2 + q**2 + s**2 - r2_eps), x)
prod_eps = sp.expand(sp.prod(raices_eps))
V.ok(radicando_eps.is_positive is True
     and len(raices_eps) == 2 and all(t.is_real is True for t in raices_eps)
     and sp.expand(prod_eps - (p**2 + q**2 + s**2 - r2_eps)) == 0 and prod_eps.is_negative is True,
     "con OK < r (r² = OK² + ε, ε > 0): r² − q² − s² = p² + ε > 0, así que hay dos cortes reales en el eje x, y su "
     "producto p² − (r² − q² − s²) = OK² − r² = −ε < 0 los pone a distintos lados del origen",
     en=("solucion", "$q^2 + s^2 \\le \\mathrm{OK}^2 < r^2$"))
Kg = (p, q, s)
u1, u2, u3 = V.simbolos("u1 u2 u3")
tt, = V.simbolos("tt")
rec = sp.expand(sum((tt * ui - ki)**2 for ui, ki in zip((u1, u2, u3), Kg)) - rr**2)
pol = sp.Poly(rec, tt)
V.ok(sp.simplify((pol.all_coeffs()[2] / pol.all_coeffs()[0]) - (p**2 + q**2 + s**2 - rr**2) / (u1**2 + u2**2 + u3**2)) == 0,
     "potencia del origen: en la recta tt·u (|u| = 1) por O, el producto de los parámetros de los cortes es "
     "OK² − r², el mismo en toda recta; en cada eje, el producto de las raíces de la ecuación del eje",
     en=("solucion", "el mismo producto, $\\mathrm{OK}^2 - r^2$"))
def eje_general(i):
    """Ecuación del eje i (las otras dos coordenadas nulas) para la esfera de centro (p, q, s) y radio rr."""
    return sp.expand((x - Kg[i])**2 + sum(Kg[j]**2 for j in range(3) if j != i) - rr**2)


V.ok(all(sp.simplify(sp.prod(sp.solve(eje_general(i), x)) - (p**2 + q**2 + s**2 - rr**2)) == 0 for i in range(3)),
     "en los tres ejes el producto de los dos cortes es el mismo, OK² − r²")
cg = {1: 2 * sp.sqrt(rr**2 - p**2 - s**2), 2: 2 * sp.sqrt(rr**2 - p**2 - q**2)}
V.ok(all({sp.simplify(t - Kg[i]) for t in sp.solve(eje_general(i), x)} == {cg[i] / 2, -cg[i] / 2} for i in (1, 2)),
     "generalización: raíces q ± √(r² − p² − s²) y s ± √(r² − p² − q²): CD = 2√(r² − p² − s²), EF = 2√(r² − p² − q²)",
     en=("solucion", "En los otros ejes, \\M{\\mathrm{CD} = 2\\sqrt{r^2 - p^2 - s^2}"))
# Volumen general: ocho tetraedros con O interior (al, a2, … > 0 son las distancias de O a los cortes)
a1, a2, c1, c2, e1, e2 = V.simbolos("a1 a2 c1 c2 e1 e2", positive=True)
Pg = {"A": (-a1, 0, 0), "B": (a2, 0, 0), "C": (0, -c1, 0), "D": (0, c2, 0), "E": (0, 0, -e1), "F": (0, 0, e2)}
ocho = sp.expand(sum(vol_tetra((0, 0, 0), Pg[X], Pg[Y], Pg[Z]) for X, Y, Z in itertools.product("AB", "CD", "EF")))
dos_pir = sp.expand(R(1, 3) * ((a1 + a2) * (c1 + c2) / 2) * e1 + R(1, 3) * ((a1 + a2) * (c1 + c2) / 2) * e2)
V.ok(sp.expand(ocho - (a1 + a2) * (c1 + c2) * (e1 + e2) / 6) == 0 and sp.expand(dos_pir - ocho) == 0,
     "regla 2, en general: con O interior a las tres diagonales perpendiculares, los ocho tetraedros y las dos "
     "pirámides dan V = AB·CD·EF/6 = (1/3)(AB·CD/2)·EF",
     en=[("solucion", "\\Ini{V}{= \\dfrac{\\mathrm{AB} \\cdot \\mathrm{CD} \\cdot \\mathrm{EF}}{6}}"),
         ("solucion", "la Solución: $V = \\frac{1}{3}")])
uu, vv, ww = V.simbolos("uu vv ww", positive=True)
V.ok(sp.simplify(2 * sp.sqrt(uu) * 2 * sp.sqrt(vv) * 2 * sp.sqrt(ww) / 6 - R(4, 3) * sp.sqrt(uu * vv * ww)) == 0,
     "generalización: AB·CD·EF/6 = (4/3)√((r² − q² − s²)(r² − p² − s²)(r² − p² − q²))",
     en=("solucion", "\\Sig{= \\dfrac{4}{3}\\sqrt{(r^2 - q^2 - s^2)"))
radicandos = [r**2 - K[1]**2 - K[2]**2, r**2 - K[0]**2 - K[2]**2, r**2 - K[0]**2 - K[1]**2]
prod_rad = sp.prod(radicandos)
vol_rad = R(4, 3) * sp.sqrt(prod_rad)
V.ok(radicandos == [12, 15, 20] and prod_rad == 3600 and sp.sqrt(prod_rad) == 60
     and vol_rad.is_rational is True and vol_rad == vol and vol.is_integer is True and vol == 80
     and all(not sp.sqrt(t).is_rational for t in radicandos),
     "aquí (4/3)√(12·15·20) = (4/3)·60: el producto de radicandos es un cuadrado, así que el volumen es racional "
     "(en este caso, el entero 80) aunque ninguna diagonal sea entera")
# El cuadrado perfecto solo da un volumen racional: (4/3)·n con n entero es entero solo si 3 divide a 4n.
# Ejemplo: radicandos 20, 44, 55 (producto 220²) dan (4/3)·220 = 880/3, racional y no entero.
V.ok(sp.sqrt(20 * 44 * 55) == 220 and (R(4, 3) * 220).is_rational is True and (R(4, 3) * 220).is_integer is False,
     "el producto de radicandos cuadrado no basta para un volumen entero: 20·44·55 = 220² da (4/3)·220 = 880/3")
# Cuadrilátero plano de la analogía: para cualquier cuadrilátero simple ABCD, el área con signo (fórmula del
# polígono) es (1/2)(C − A)×(D − B); con diagonales perpendiculares, |área| = d1·d2/2 sin pedir que se corten
# en un punto interior a las dos (en el plano esa hipótesis no hace falta).
qa = V.simbolos("qa1 qa2 qb1 qb2 qc1 qc2 qd1 qd2")
QA, QB, QC, QD = (qa[0], qa[1]), (qa[2], qa[3]), (qa[4], qa[5]), (qa[6], qa[7])
poli = [QA, QB, QC, QD]
zap_g = sum(poli[i][0] * poli[(i + 1) % 4][1] - poli[(i + 1) % 4][0] * poli[i][1] for i in range(4)) / 2
cruz_g = ((QC[0] - QA[0]) * (QD[1] - QB[1]) - (QC[1] - QA[1]) * (QD[0] - QB[0])) / 2
dardo = [(0, 0), (2, 1), (1, 0), (2, -1)]
area_dardo = sp.Abs(R(sum(dardo[i][0] * dardo[(i + 1) % 4][1] - dardo[(i + 1) % 4][0] * dardo[i][1]
                          for i in range(4)), 2))
diag_ac = sp.Matrix(dardo[2]) - sp.Matrix(dardo[0])
diag_bd = sp.Matrix(dardo[3]) - sp.Matrix(dardo[1])
V.ok(sp.expand(zap_g - cruz_g) == 0 and diag_ac.dot(diag_bd) == 0
     and area_dardo == 1 == R(1, 2) * diag_ac.norm() * diag_bd.norm(),
     "analogía plana: el área de un cuadrilátero ABCD es |(C − A)×(D − B)|/2, que con diagonales perpendiculares "
     "es d1·d2/2; en el dardo (0, 0), (2, 1), (1, 0), (2, −1) (diagonales 1 y 2 que no se cortan dentro) vale 1")
# Contraejemplo de la hipótesis OK < r: centro (2, 2, 2), radio 3
c_mal = cortes((2, 2, 2), 3)
P_mal = puntos(c_mal)
tronco = [((-1, 0, 0), 0), ((0, -1, 0), 0), ((0, 0, -1), 0), ((-1, -1, -1), -1), ((1, 1, 1), 3)]
ver_t = vertices(tronco)
grande = vol_tetra((0, 0, 0), (3, 0, 0), (0, 3, 0), (0, 0, 3))
chico = vol_tetra((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
caras_t = [sum(1 for v in ver_t if abs(np.dot([float(t) for t in n], v) - float(b)) < 1e-9) for n, b in tronco]
V.ok(2**2 * 3 == 12 > 9 and all(v == [1, 3] for v in c_mal.values())
     and mismo_conjunto(ver_t, P_mal.values()) and all(k >= 3 for k in caras_t) and len(tronco) == 5
     and grande - chico == R(13, 3) and grande == R(27, 6) and chico == R(1, 6)
     and R(2 * 2 * 2, 6) == R(4, 3) != grande - chico,
     "contraejemplo de OK < r: centro (2, 2, 2), radio 3 (OK² = 12 > 9) da cortes 1 y 3 en cada eje; el sólido de "
     "vértices los seis cortes es el tronco {x, y, z ≥ 0, 1 ≤ x + y + z ≤ 3} (sus vértices son esos seis puntos y "
     "tiene 5 caras), de volumen 27/6 − 1/6 = 13/3 ≠ 2·2·2/6 = 4/3")
# Regla 2, punto de corte fuera de un solo segmento: cortes 1 y 3 en x, ±1 en y y en z. La pirámide de vértice
# (3, 0, 0) y base el cuadrado (0, ±1, 0), (0, 0, ±1) es {x ≥ 0, x/3 ± y ± z ≤ 1} (cinco planos). Sus vértices,
# calculados con vertices(), son exactamente esos cinco puntos, y los seis extremos cumplen los cinco planos: la
# envolvente de los seis puntos está dentro de la pirámide y contiene sus vértices, así que es la pirámide.
# (1, 0, 0) = (1/3)(3, 0, 0) + (2/3)O queda dentro y no es vértice.
planos_pir = [((-1, 0, 0), 0)] + [((R(1, 3), sy, sz), 1) for sy in (1, -1) for sz in (1, -1)]
cinco = [(3, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
ver_pir = vertices(planos_pir)


def en_pir(X):
    return all(sum(ni * Xi for ni, Xi in zip(n, X)) <= b for n, b in planos_pir)


def vol_pir():
    """Volumen de la pirámide: el cuadrado base se parte por la diagonal (0, ±1, 0) en dos triángulos."""
    return (vol_tetra(cinco[0], cinco[1], cinco[3], cinco[2]) + vol_tetra(cinco[0], cinco[2], cinco[4], cinco[1]))


def formula(seis):
    """AB·CD·EF/6 con las longitudes leídas de los extremos A, B (eje x), C, D (eje y), E, F (eje z)."""
    return sp.prod((sp.Matrix(seis[2 * i + 1]) - sp.Matrix(seis[2 * i])).norm() for i in range(3)) / 6


def posicion_corte(seis):
    """Parámetro t con O = A + t(B − A), donde O es el punto de corte de los tres ejes: el origen de los segmentos
    CD y EF (comparten x), con A y B sobre el eje x."""
    A, B, C, D, E, F = (sp.Matrix(P) for P in seis)
    assert list(A[1:]) == list(B[1:]) == [0, 0] and C[0] == D[0] == E[0] == F[0]
    return (C[0] - A[0]) / (B[0] - A[0])


seis_fuera = [(1, 0, 0), (3, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
dentro = (R(1, 3) * sp.Matrix([3, 0, 0]) + R(2, 3) * sp.Matrix([0, 0, 0])) == sp.Matrix(seis_fuera[0])
t_fuera = posicion_corte(seis_fuera)
V.ok(mismo_conjunto(ver_pir, cinco) and all(en_pir(X) for X in seis_fuera) and dentro
     and t_fuera == R(-1, 2) and not 0 <= t_fuera <= 1 and vol_pir() == 2 and formula(seis_fuera) == R(4, 3) != vol_pir(),
     "regla 2, punto de corte fuera de un solo segmento: con cortes 1 y 3 en x y ±1 en y y en z, los vértices de la "
     "envolvente son exactamente (3, 0, 0), (0, ±1, 0), (0, 0, ±1): el sólido es la pirámide de vértice (3, 0, 0), "
     "de volumen 2, no 2·2·2/6 = 4/3")
# Caso frontera: el punto de corte O es un extremo (A = O). La envolvente de los seis puntos es la misma pirámide
# (O está en la base, dentro del cuadrado, y no es vértice), y la fórmula coincide: 3·2·2/6 = 2. Por eso el texto
# dice «puede fallar» y no «falla» cuando el punto de corte no es interior a los tres segmentos.
seis_frontera = [(0, 0, 0), (3, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
t_frontera = posicion_corte(seis_frontera)
V.ok(mismo_conjunto(ver_pir, cinco) and all(en_pir(X) for X in seis_frontera)
     and t_frontera in (0, 1)
     and formula(seis_frontera) == vol_pir() == 2,
     "caso frontera (O = A, extremo de un segmento): la envolvente es la pirámide de vértice (3, 0, 0), de volumen "
     "2 = 3·2·2/6; la fórmula coincide, y por eso sin el punto de corte interior la fórmula «puede fallar», no «falla»")
texto_sol = leer("solucion.tex")
V.ok("la fórmula puede fallar, como en el tronco" in texto_sol and "la fórmula puede no valer" in texto_sol
     and "la fórmula falla" not in texto_sol and "la fórmula no vale" not in texto_sol,
     "La matemática detrás y el Método general dicen que, sin el punto de corte interior, la fórmula «puede fallar» "
     "(no «falla»), de acuerdo con el caso frontera anterior")
# Contraejemplo de la hipótesis «perpendiculares»: (±1, 0, 0), ±(1, 1, 0), (0, 0, ±1)
Po = {"A": (-1, 0, 0), "B": (1, 0, 0), "C": (-1, -1, 0), "D": (1, 1, 0), "E": (0, 0, -1), "F": (0, 0, 1)}
cuad = [Po["A"][:2], Po["C"][:2], Po["B"][:2], Po["D"][:2]]
giros = [(cuad[(i + 1) % 4][0] - cuad[i][0]) * (cuad[(i + 2) % 4][1] - cuad[(i + 1) % 4][1])
         - (cuad[(i + 1) % 4][1] - cuad[i][1]) * (cuad[(i + 2) % 4][0] - cuad[(i + 1) % 4][0]) for i in range(4)]
area_o = sp.Rational(sum(cuad[i][0] * cuad[(i + 1) % 4][1] - cuad[(i + 1) % 4][0] * cuad[i][1] for i in range(4)), 2)
vol_o = R(1, 3) * area_o * 1 + R(1, 3) * area_o * 1
d1, d2, d3 = 2, 2 * sp.sqrt(2), 2
V.ok(all(g > 0 for g in giros) and area_o == 2 and vol_o == R(4, 3)
     and sp.Matrix([1, 0, 0]).dot(sp.Matrix([1, 1, 0])) != 0
     and sp.simplify(R(1, 6) * d1 * d2 * d3 - 4 * sp.sqrt(2) / 3) == 0 and vol_o != R(1, 6) * d1 * d2 * d3,
     "contraejemplo de la perpendicularidad: con diagonales oblicuas (±1, 0, 0), ±(1, 1, 0), (0, 0, ±1) el "
     "octaedro (dos pirámides sobre un cuadrilátero convexo de área 2) vale 4/3, no (1/6)·2·2√2·2 = 4√2/3")
# Regla 1, hipótesis q² + s² < r²: con centro (0, 3, 4) y radio 5 el eje x es tangente (un solo punto)
V.ok(sp.solve(x**2 + 9 + 16 - 25, x) == [0] and 3**2 + 4**2 == 5**2,
     "regla 1, hipótesis q² + s² < r²: con centro (0, 3, 4) y radio 5 (q² + s² = r²) el eje x toca la esfera "
     "en un solo punto y no hay cuerda")
# Regla 1, «condición análoga» en cada eje: la del eje x no sirve para el eje y. Centro (5, 0, 0), radio 3:
# q² + s² = 0 < 9 y el eje x se corta en 2 y 8, pero p² + s² = 25 > 9 y el eje y no corta la esfera.
esf_53 = (x - 5)**2 + y**2 + z**2 - 9
V.ok(sp.solve(esf_53.subs({y: 0, z: 0}), x) == [2, 8] and 0**2 + 0**2 < 3**2
     and 5**2 + 0**2 > 3**2 and sp.solve(esf_53.subs({x: 0, z: 0}), y) == []
     and sp.discriminant(sp.expand(esf_53.subs({x: 0, z: 0})), y) < 0,
     "regla 1, condición análoga: con centro (5, 0, 0) y radio 3, q² + s² = 0 < 9 (el eje x corta en 2 y 8) "
     "pero p² + s² = 25 > 9 y el eje y no corta: cada eje pide su propia condición")
# La matemática detrás: potencia del origen
pot = [sp.expand((2 * S3 - 1) * (2 * S3 + 1)), sp.expand((S15 - 2) * (S15 + 2)), sp.expand((2 * S5 - 3) * (2 * S5 + 3))]
V.ok(pot == [11, 11, 11] and all(sp.simplify(OL[a] * OL[b] - 11) == 0 for a, b in ("AB", "CD", "EF")),
     "OA·OB = OC·OD = OE·OF = 11",
     en=("solucion", "$\\mathrm{OA} \\cdot \\mathrm{OB} = \\mathrm{OC} \\cdot \\mathrm{OD} = \\mathrm{OE} \\cdot \\mathrm{OF}$"))
OK2 = sum(k**2 for k in K)
V.ok(OK2 == 1 + 4 + 9 == 14 and r**2 - OK2 == 25 - 14 == 11 == pot[0],
     "r² − OK² = 25 − 14 = 11, la misma cantidad",
     en=("solucion", "r^2 - \\mathrm{OK}^2 = 25 - 14 = 11"))
V.ok(all(sp.simplify(c[e][0] * c[e][1] - (OK2 - r**2)) == 0 for e in "xyz") and OK2 - r**2 == -11 < 0
     and all(sp.simplify(OL[a] * OL[b] + c[e][0] * c[e][1]) == 0 for (a, b), e in zip(("AB", "CD", "EF"), "xyz")),
     "producto de las raíces (cortes con signo) en cada eje: OK² − r² = −11; cambiado de signo es "
     "OA·OB = OC·OD = OE·OF = r² − OK² = 11 (la potencia del origen de «La matemática detrás», con su signo)")
# Cita a MEXT 2018 · Sección 1 · Pregunta 6
o18 = OFICIALES["B2018-1-6"]
sol18 = (RAIZ / "contenido" / "oficiales" / "B2018-1-6" / "solucion.tex").read_text(encoding="utf-8")
V.ok("pyramid" in o18["enunciado"] and "volume" in o18["enunciado"] and o18["clave"].strip() == r"\dfrac{1}{3}"
     and r"\dfrac{1}{3}\sigma h" in sol18 and "perpendicular al plano de la base" in sol18,
     "cita B2018-1-6: pide el volumen de una pirámide; su solución usa V = σh/3 tras probar que una arista es "
     "perpendicular a la base (clave oficial 1/3)")
# Método directo
d2K = K[1]**2 + K[2]**2
V.ok(OK2 < r**2 and d2K == 13 and sp.sqrt(2**2 + 3**2) == sp.sqrt(13)
     and 2 * sp.sqrt(r**2 - d2K) == 2 * sp.sqrt(12) == 4 * S3 == L["AB"],
     "método directo: OK² = 14 < 25; distancia de K al eje x √(2² + 3²) = √13 y cuerda 2√(25 − 13) = 4√3 = AB",
     en=[("solucion", "$\\mathrm{OK}^2 = 1 + 4 + 9 = 14 < 25$"), ("solucion", "\\mathrm{AB} = 2\\sqrt{25 - 13}")])
# Distancia de K a cada eje: |K × u| con u el vector unitario del eje (no se suponen los sumandos)
dist2 = [sp.Matrix(K).cross(sp.Matrix(u)).dot(sp.Matrix(K).cross(sp.Matrix(u)))
         for u in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
V.ok(dist2 == [13, 10, 5] and dist2[1] == 1**2 + 3**2 and dist2[2] == 1**2 + 2**2
     and sp.radsimp(2 * sp.sqrt(r**2 - dist2[1])) == 2 * sp.sqrt(25 - 10) == 2 * S15 == L["CD"]
     and sp.radsimp(2 * sp.sqrt(r**2 - dist2[2])) == 2 * sp.sqrt(25 - 5) == 4 * S5 == L["EF"],
     "método directo: distancias de K a los ejes y y z √(1² + 3²) = √10 y √(1² + 2²) = √5; cuerdas "
     "CD = 2√(25 − 10) = 2√15 y EF = 2√(25 − 5) = 4√5, iguales a las de la Solución",
     en=[("solucion", "$\\mathrm{CD} = 2\\sqrt{25 - 10} = 2\\sqrt{15}$"),
         ("solucion", "$\\mathrm{EF} = 2\\sqrt{25 - 5} = 4\\sqrt{5}$"),
         ("solucion", "$\\sqrt{1^2 + 3^2} = \\sqrt{10}$ y $\\sqrt{1^2 + 2^2} = \\sqrt{5}$")])
V.ok(sp.radsimp(L["AB"] * L["CD"] * L["EF"] / 6) == 80 == vol and sp.sqrt(3 * 15 * 5) == 15,
     "método directo: V = 4√3·2√15·4√5/6 = 32·15/6 = 80",
     en=("solucion", "V = \\dfrac{4\\sqrt{3} \\cdot 2\\sqrt{15} \\cdot 4\\sqrt{5}}{6}"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
mal = sp.radsimp(R(1, 3) * L["AB"] * L["CD"] * L["EF"])
V.ok(sp.radsimp(L["AB"] * L["CD"]) == 24 * S5 and mal == 160 == 2 * vol and sp.radsimp(L["AB"] * L["CD"] / 2) == sigma,
     "Trampa: con el producto de las diagonales como área (24√5) sale 160 = 2·80; el área es la mitad, 12√5")
Pu = {"A": (-1, 0, 0), "B": (1, 0, 0), "C": (0, -1, 0), "D": (0, 1, 0), "E": (0, 0, -1), "F": (0, 0, 1)}
V.ok(vol_ocho(Pu) == R(4, 3) == 2 * R(1, 3) * 2 * 1 == R(2 * 2 * 2, 6) and R(1, 3) * 2 * 2 * 2 == R(8, 3)
     and mismo_conjunto(vertices([(n, b) for _, n, b in caras_octaedro(Pu)]), Pu.values()),
     "Trampa, comprobación: el octaedro (±1, 0, 0), (0, ±1, 0), (0, 0, ±1) vale 4/3 = 2·2·2/6; la cuenta errónea, 8/3")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
Kg2, rg = datos_de(leer("practica.tex"))
cg2, Pg2, Lg, OLg, sigma_g, vol_g = estudio(Kg2, rg)
S11, S55 = sp.sqrt(11), sp.sqrt(55)
V.ok(Kg2 == (1, 5, 6) and rg == 9 and sum(k**2 for k in Kg2) == 62 < rg**2,
     "gemela: centro (1, 5, 6), radio 9; OK² = 62 < 81, el origen está dentro de la esfera (misma propiedad)")
V.ok(cg2 == {"x": [1 - 2 * S5, 1 + 2 * S5], "y": [5 - 2 * S11, 5 + 2 * S11], "z": [6 - S55, 6 + S55]}
     and all(v[0] < 0 < v[1] for v in cg2.values()),
     "gemela: cortes x = 1 ± 2√5, y = 5 ± 2√11, z = 6 ± √55, de signos opuestos en cada eje",
     en=[("respuestas", "$(x - 1)^2 = 81 - 25 - 36 = 20$"), ("respuestas", "$(y - 5)^2 = 81 - 1 - 36 = 44$"),
         ("respuestas", "$(z - 6)^2 = 81 - 1 - 25 = 55$"), ("respuestas", "(x - 1)^2 + (y - 5)^2 + (z - 6)^2 = 81")])
V.ok(sp.sqrt(20 * 44 * 55) == 220 and [20, 44, 55] == [rg**2 - Kg2[1]**2 - Kg2[2]**2, rg**2 - Kg2[0]**2 - Kg2[2]**2,
                                                       rg**2 - Kg2[0]**2 - Kg2[1]**2],
     "gemela: el producto de los radicandos, 20·44·55 = 220², es un cuadrado (volumen racional)")
V.ok(mismo_conjunto(vertices([(n, b) for _, n, b in caras_octaedro(Pg2)]), Pg2.values()),
     "gemela: el poliedro de las 8 caras tiene por vértices exactamente los seis cortes")
for nombre in ("AB", "CD", "EF"):
    V.confirmar("respuestas", nombre, Lg[nombre])
for k in "ABCDEF":
    V.confirmar("respuestas", "O" + k, OLg[k])
V.confirmar("respuestas", "sigma", sigma_g)
V.confirmar("respuestas", "V", vol_g)
V.ok(vol_ocho(Pg2) == vol_g == R(880, 3) and Lg["AB"] == 4 * S5,
     "gemela: AB = 4√5 y V = 880/3 (dos pirámides y ocho tetraedros coinciden); respuesta única y limpia")
V.ok(sp.radsimp(R(1, 3) * Lg["AB"] * Lg["CD"] * Lg["EF"]) == R(1760, 3) and sp.radsimp(Lg["AB"] * Lg["CD"]) == 16 * S55
     and 2 * sigma_g == 16 * S55,
     "gemela, «Si se obtuvo 1760/3»: (1/3)·AB·CD·EF = 1760/3; el producto de las diagonales, 16√55, es el doble "
     "del área de ACBD")
V.ok((Lg["AB"], vol_g) != (L["AB"], vol), "gemela: otra respuesta que la del problema")
V.clave_ajena([Lg["AB"], vol_g])

# =============================================================================================
# 5. Figura (figuras/solucion.tex): proyección (x, y, z) -> (y − 0.85 x, z − 0.35 x)
# =============================================================================================
fig = leer("figuras/solucion.tex")
KX, KY = 0.85, 0.35


def proy(Q):
    return (float(Q[1]) - KX * float(Q[0]), float(Q[2]) - KY * float(Q[0]))


coords = {n: (float(a), float(b)) for n, a, b in re.findall(r"\\coordinate \(([A-Z])\) at \(([-.\d]+),([-.\d]+)\)", fig)}
esperadas = dict(P)
esperadas.update({"K": K, "O": (0, 0, 0)})
V.ok(set(coords) == set(esperadas)
     and all(abs(coords[n][0] - proy(esperadas[n])[0]) < 6e-4 and abs(coords[n][1] - proy(esperadas[n])[1]) < 6e-4
             for n in esperadas),
     "figura: A, B, C, D, E, F, K y O son las proyecciones (tres decimales) de los cortes, el centro y el origen")
vista = (1, KX, KY)
visible = {cara: float(sum(float(ni) * vi for ni, vi in zip(n, vista))) > 0 for cara, n, _b in caras}
aristas = {tuple(sorted(par)) for cara in visible for par in itertools.combinations(cara, 2)}
vis_ar = {a for a in aristas if any(visible[cara] for cara in visible if set(a) <= set(cara))}
ocultas_fig = {tuple(sorted(m)) for m in re.findall(r"\(([A-F])\) -- \(([A-F])\)", fig.split("% aristas ocultas")[1].split("\n")[1])}
visibles_fig = {tuple(sorted(m)) for m in re.findall(r"\(([A-F])\) -- \(([A-F])\)", fig.split("% aristas visibles")[1].split("\n")[1])}
V.ok(len(aristas) == 12 and visibles_fig == vis_ar and ocultas_fig == aristas - vis_ar
     and ocultas_fig == {("A", "C"), ("A", "D"), ("A", "E"), ("A", "F"), ("B", "C"), ("C", "E"), ("C", "F")}
     and "dash pattern=on 2.6pt off 1.8pt] (A)" in fig,
     "figura: vistas desde (1, 0.85, 0.35), las aristas ocultas son AC, AD, AE, AF, BC, CE y CF (discontinuas) y "
     "las otras cinco, visibles (continuas)")
V.ok("\\draw[line width=.9pt, color=azul] (A) -- (B) (C) -- (D) (E) -- (F);" in fig
     and "\\foreach \\p in {A,B,C,D,E,F} {\\fill[azul]" in fig and "fill=papel] (K)" in fig,
     "figura: las diagonales AB, CD, EF en azul, los cortes como resultados (azul) y K como dato (hueco)")
V.ok(all(P[k][i] < 0 for k, i in (("A", 0), ("C", 1), ("E", 2))) and entre,
     "pie de la figura: A, C y E en la parte negativa de cada eje y O dentro de las tres diagonales")
# Ejes: cada flecha va de un punto del eje a otro (proyectados), y sus dos cortes quedan entre los extremos
ejes = [((float(a), float(b)), (float(c_), float(d_))) for a, b, c_, d_ in re.findall(
    r"Stealth\[length=1\.8mm, width=1\.3mm\]\}\] \(([-.\d]+),([-.\d]+)\) -- \(([-.\d]+),([-.\d]+)\);", fig)]
dirs = [(-KX, -KY), (1.0, 0.0), (0.0, 1.0)]          # imagen de los vectores (1, 0, 0), (0, 1, 0), (0, 0, 1)
parametros = []
for (ini, fin_), dv in zip(ejes, dirs):
    t_ini = ini[0] / dv[0] if dv[0] else ini[1] / dv[1]
    t_fin = fin_[0] / dv[0] if dv[0] else fin_[1] / dv[1]
    sobre_eje = all(abs(pt[0] - t * dv[0]) < 6e-3 and abs(pt[1] - t * dv[1]) < 6e-3 for pt, t in ((ini, t_ini), (fin_, t_fin)))
    parametros.append((t_ini, t_fin, sobre_eje))
V.ok(len(ejes) == 3 and all(se for *_, se in parametros)
     and all(ti < float(v[0]) and float(v[1]) < tf for (ti, tf, _), v in zip(parametros, (c["x"], c["y"], c["z"]))),
     "figura: los ejes x, y, z (flechas hacia la parte positiva) se dibujan sobre su dirección proyectada y se "
     "extienden más allá de sus dos cortes")
xs = [v[0] for v in coords.values()] + [pt[0] for e in ejes for pt in e]
V.ok("x=3.3mm" in fig.replace(" ", "") and (max(xs) - min(xs)) * 3.3 < 41.9 - 4,
     "figura: escala 3.3 mm (ancho del dibujo 37.3 mm < 41.9 con rótulos)")

V.fin()
