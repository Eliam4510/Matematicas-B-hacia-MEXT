"""Verificación de MEXT 2018 · Sección 1 · Pregunta 6 (B2018-1-6).

Modelo geométrico: cuadrado de lado 1 en z = 0, A(0,0,0), B(1,0,0), C(1,1,0), D(0,1,0), vértice P(0,0,1).
La parte combinatoria (qué aristas laterales dan dos T y dos R) se comprueba por enumeración exhaustiva.
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
S2, S3 = sp.sqrt(2), sp.sqrt(3)


def d2(X, Y):
    return sp.simplify(sum((u - v)**2 for u, v in zip(X, Y)))


def d(X, Y):
    return sp.sqrt(d2(X, Y))


def clave_orden(v):
    return float(v)


def ms(*vals):
    """Multiconjunto de longitudes, ordenado."""
    return sorted((sp.nsimplify(sp.simplify(v)) for v in vals), key=clave_orden)


def resta(lados, quitar):
    """Quita un lado de un triángulo (multiconjunto) y devuelve los otros dos."""
    r = list(lados)
    r.remove(quitar)
    return sorted(r, key=clave_orden)


def caras_de(e):
    """Pares de aristas laterales consecutivos (PA,PB), (PB,PC), (PC,PD), (PD,PA)."""
    return [tuple(sorted((e[i], e[(i + 1) % 4]), key=clave_orden)) for i in range(4)]


# ---------------------------------------------------------------- 1. Solución del oficial
A, B, C, D, P = (0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1)
base_lado = 1
T = ms(1, 1, S2)
R = ms(1, S2, S3)
aristas_T = resta(T, 1)       # {1, sqrt2}
aristas_R = resta(R, 1)       # {sqrt2, sqrt3}
V.ok(all(d(X, Y) == 1 for X, Y in [(A, B), (B, C), (C, D), (D, A)])
     and aristas_T == [1, S2] and aristas_R == [S2, S3] and S2 != 1 and S3 != 1,
     "caras: el lado de la base mide 1 y los otros dos lados de T son {1, sqrt2}, los de R {sqrt2, sqrt3}",
     en=[("solucion", r"Sean $\mathrm{ABCD}$ el cuadrado"), ("solucion", r"En $T$ (lados $1, 1, \sqrt{2}$)")])

# enumeración: asignaciones de longitudes a PA, PB, PC, PD con cada par consecutivo permitido
valores = [sp.Integer(1), S2, S3]
permitidos = {tuple(aristas_T), tuple(aristas_R)}
validas = [e for e in itertools.product(valores, repeat=4) if all(par in permitidos for par in caras_de(e))]
V.ok(len(validas) == 8 and all((e[0] == S2 and e[2] == S2 and e[1] != S2 and e[3] != S2)
                              or (e[1] == S2 and e[3] == S2 and e[0] != S2 and e[2] != S2) for e in validas),
     "enumeración: de las 3^4 = 81 asignaciones, las 8 válidas alternan sqrt2 en dos aristas opuestas y 1 o sqrt3 en las otras dos",
     en=[("solucion", r"Cada par de aristas consecutivas contiene a $\sqrt{2}$")])


def n_T(e):
    return sum(1 for par in caras_de(e) if par == tuple(aristas_T))


def n_R(e):
    return sum(1 for par in caras_de(e) if par == tuple(aristas_R))


dos_dos = [e for e in validas if n_T(e) == 2 and n_R(e) == 2]
cuatro_T = [e for e in validas if n_T(e) == 4]
cuatro_R = [e for e in validas if n_R(e) == 4]
V.ok(len(dos_dos) == 4 and all(sorted(e, key=clave_orden) == [1, S2, S2, S3] for e in dos_dos)
     and all(e.count(sp.Integer(1)) == 1 and e.count(S3) == 1 for e in dos_dos)
     and all(e.count(sp.Integer(1)) == 2 for e in cuatro_T) and len(cuatro_T) == 2
     and all(e.count(S3) == 2 for e in cuatro_R) and len(cuatro_R) == 2
     and {n_T(e) for e in validas} == {0, 2, 4},
     "conteo: dos T y dos R exigen una arista 1 y una arista sqrt3; dos aristas 1 dan cuatro T, dos aristas sqrt3 cuatro R; nunca hay tres T y una R",
     en=[("solucion", r"Una cara con una arista $1$ es una $T$")])
base = (S3 * 0 + 1, S2, S3, S2)
rotaciones = {tuple(base[(i + k) % 4] for i in range(4)) for k in range(4)}
V.ok(set(dos_dos) == rotaciones and base == (1, S2, S3, S2),
     "las 4 asignaciones con dos T y dos R son las rotaciones de (PA, PB, PC, PD) = (1, sqrt2, sqrt3, sqrt2): se rotula A en la arista 1",
     en=[("solucion", r"Rotulando $\mathrm{A}$ en el vértice de la arista $1$")])
V.ok((d(P, A), d(P, B), d(P, C), d(P, D)) == (1, S2, S3, S2),
     "modelo: P(0,0,1) da PA = 1, PB = sqrt2, PC = sqrt3, PD = sqrt2",
     en=[("solucion", r"Con $\mathrm{A}(0, 0, 0)$, $\mathrm{B}(1, 0, 0)$, $\mathrm{C}(1, 1, 0)$")])
V.ok(d2(P, A) + d2(A, B) == 2 == d2(P, B) and d2(P, A) == 1 and d2(A, B) == 1,
     "PA^2 + AB^2 = 1 + 1 = 2 = PB^2",
     en=[("solucion", r"\mathrm{PA}^2 + \mathrm{AB}^2 = 1 + 1 = 2 = \mathrm{PB}^2")])
V.ok(d2(P, A) + d2(A, D) == 2 == d2(P, D) and d2(A, D) == 1,
     "PA^2 + AD^2 = 1 + 1 = 2 = PD^2",
     en=[("solucion", r"\mathrm{PA}^2 + \mathrm{AD}^2 = 1 + 1 = 2 = \mathrm{PD}^2")])
vP, vB, vD = sp.Matrix(P) - sp.Matrix(A), sp.Matrix(B) - sp.Matrix(A), sp.Matrix(D) - sp.Matrix(A)
V.ok(vP.dot(vB) == 0 and vP.dot(vD) == 0 and vB.cross(vD).norm() != 0 and P[2] == 1 and d(P, A) == 1,
     "PA ⟂ AB y PA ⟂ AD con AB, AD no paralelas; la distancia de P al plano z = 0 es 1 = PA",
     en=[("solucion", r"es perpendicular al plano de la base y $h = \mathrm{PA} = 1$")])
V.ok(d(A, C) == S2 and d2(P, A) + d2(A, C) == 3 == d2(P, C),
     "AC = sqrt2 y PC^2 = PA^2 + AC^2 = 1 + 2 = 3",
     en=[("solucion", r"\mathrm{PC}^2 = \mathrm{PA}^2 + \mathrm{AC}^2 = 1 + 2 = 3")])
caras = {"PAB": ms(d(P, A), d(A, B), d(P, B)), "PAD": ms(d(P, A), d(A, D), d(P, D)),
         "PBC": ms(d(P, B), d(B, C), d(P, C)), "PCD": ms(d(P, C), d(C, D), d(P, D))}
V.ok(caras["PAB"] == T and caras["PAD"] == T and caras["PBC"] == R and caras["PCD"] == R,
     "las cuatro caras de la pirámide son T, T, R, R (existe y cumple el enunciado)",
     en=[("solucion", r"Las caras $\mathrm{PAB}$ y $\mathrm{PAD}$ tienen lados")])
Bs, hs = sp.Integer(1)**2, sp.Integer(1)
Vol = sp.Rational(1, 3) * Bs * hs
V.ok(Vol == sp.Rational(1, 3) and Bs == base_lado**2,
     "V = (1/3) B h = (1/3) · 1^2 · 1 = 1/3",
     en=[("solucion", r"\Ini[Volumen:]{V}{= \dfrac{1}{3}\sigma h = \dfrac{1}{3} \cdot 1^2 \cdot 1 = \dfrac{1}{3}}")])
V.clave([Vol])
V.ok(float(V.fila["puntos"]) == 10 and int(float(V.fila["casillas"])) == 1,
     "nota de la respuesta: 10 puntos en la única casilla")

# ---------------------------------------------------------------- 2. Discusión
# Generalización: lado a -> V = a^3/3; relación PA^2 + PC^2 = PB^2 + PD^2; 4T, 4R y 3T+1R imposibles
a_ = sp.Symbol("a_", positive=True)
V.ok(sp.simplify(sp.Rational(1, 3) * a_**2 * a_ - a_**3 / 3) == 0
     and all(e[0]**2 + e[2]**2 != e[1]**2 + e[3]**2 for e in cuatro_T + cuatro_R)
     and all(e[0]**2 + e[2]**2 == e[1]**2 + e[3]**2 for e in dos_dos)
     and (S3**2 + 1**2, S2**2 + S2**2) == (4, 4)
     and {(e[0]**2 + e[2]**2, e[1]**2 + e[3]**2) for e in cuatro_T} == {(2, 4), (4, 2)}
     and {(e[0]**2 + e[2]**2, e[1]**2 + e[3]**2) for e in cuatro_R} == {(6, 4), (4, 6)},
     "Generalización: V = a^3/3; con dos T y dos R, PA^2 + PC^2 = PB^2 + PD^2 (1 + 3 = 2 + 2); con cuatro T (2 ≠ 4) o cuatro R (6 ≠ 4) no hay pirámide")
V.ok(d2(P, A) + d2(P, C) == d2(P, B) + d2(P, D) and 1 + 3 == 2 + 2,
     "relación de la cuarta arista aplicada a la pirámide del problema: 1 + 3 = 2 + 2")

# La matemática detrás: tres esferas -> dos puntos simétricos; el cubo se divide en tres pirámides congruentes
x_, y_, z_ = sp.symbols("x_ y_ z_", real=True)
sistema = sp.solve([x_**2 + y_**2 + z_**2 - 1, (x_ - 1)**2 + y_**2 + z_**2 - 2, x_**2 + (y_ - 1)**2 + z_**2 - 2], [x_, y_, z_], dict=True)
V.ok(len(sistema) == 2 and {(sl[x_], sl[y_], sl[z_]) for sl in sistema} == {(0, 0, 1), (0, 0, -1)},
     "las esferas de centros A, B, D y radios 1, sqrt2, sqrt2 se cortan exactamente en (0,0,1) y (0,0,-1): simétricos respecto del plano z = 0")
cubo_P = (0, 0, 1)
bases = {
    "z=0": [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)],
    "x=1": [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
    "y=1": [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)],
}
vols = {}
perfiles = {}
for nombre, cuadro in bases.items():
    v1, v2, v3 = (sp.Matrix(cuadro[i]) - sp.Matrix(cuadro[0]) for i in (1, 3, 2))
    Barea = sp.Matrix(cuadro[1]) - sp.Matrix(cuadro[0])
    Barea = (sp.Matrix(cuadro[1]) - sp.Matrix(cuadro[0])).cross(sp.Matrix(cuadro[3]) - sp.Matrix(cuadro[0])).norm()
    normal = (sp.Matrix(cuadro[1]) - sp.Matrix(cuadro[0])).cross(sp.Matrix(cuadro[3]) - sp.Matrix(cuadro[0])) / Barea
    h_ = abs(normal.dot(sp.Matrix(cubo_P) - sp.Matrix(cuadro[0])))
    vols[nombre] = sp.Rational(1, 3) * Barea * h_
    perfiles[nombre] = ms(*[d(cubo_P, X) for X in cuadro])
V.ok(all(vv == sp.Rational(1, 3) for vv in vols.values()) and sum(vols.values()) == 1
     and all(pf == [1, S2, S2, S3] for pf in perfiles.values()) and "x=1" in bases and cubo_P not in sum(bases.values(), []),
     "tres pirámides con vértice P(0,0,1) y bases las caras z=0, x=1, y=1 del cubo: V = 1/3 cada una, suman 1 y tienen las mismas aristas {1, sqrt2, sqrt2, sqrt3}",
     en=[("solucion", r"El cubo se divide en tres pirámides congruentes")])

rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
rr_, t_ = sp.symbols("rr_ t_", positive=True)
V.ok("cross section" in rc["B2017-3"]["enunciado"] and sp.integrate(4 * (rr_**2 - t_**2), (t_, -rr_, rr_)) == sp.Rational(16, 3) * rr_**3
     and "cross section" in rc["B2016-2"]["enunciado"] and sp.integrate(sp.Rational(1, 2) * (rr_**2 - t_**2), (t_, -rr_, rr_)) == sp.Rational(2, 3) * rr_**3,
     "citas B2017-3 y B2016-2: sólidos no piramidales cuyo volumen se obtiene integrando el área de las secciones (comprobado con sus claves)")

# Método directo y método general (coordenadas del vértice)
a, b, p, q, s = sp.Integer(1), sp.Integer(1), sp.Integer(1), S2, S2
xg = (a**2 + p**2 - q**2) / (2 * a)
yg = (b**2 + p**2 - s**2) / (2 * b)
z2g = p**2 - xg**2 - yg**2
V.confirmar("solucion", "x", xg)
V.confirmar("solucion", "y", yg)
V.confirmar("solucion", "z2", z2g)
V.ok(z2g == 1 and z2g > 0 and sp.sqrt(z2g) == 1 and sp.Rational(1, 3) * a * b * sp.sqrt(z2g) == sp.Rational(1, 3),
     "método general: z^2 = 1 > 0, h = |z| = 1 y V = (1/3) a b |z| = 1/3",
     en=[("solucion", r"z^2 = p^2 - x^2 - y^2 = 1"), ("solucion", r"V = \dfrac{1}{3}ab\lvert z \rvert = \dfrac{1}{3}")])
V.ok(sp.Rational(1, 3) * 1**3 == sp.Rational(1, 3) and sp.Rational(1, 3) * a * b * sp.sqrt(z2g) == Vol,
     "ambos métodos dan 1/3")

# Trampa: vértice sobre el centro O
OA2 = (S2 / 2)**2
h_err = sp.sqrt(S2**2 - OA2)
V_err = sp.Rational(1, 3) * 1 * h_err
V.ok(OA2 == sp.Rational(1, 2) and sp.simplify(h_err - S3 * S2 / 2) == 0 and sp.simplify(V_err - S2 * S3 / 6) == 0
     and (1 - OA2, 2 - OA2, 3 - OA2) == (sp.Rational(1, 2), sp.Rational(3, 2), sp.Rational(5, 2))
     and V_err != Vol and d(A, C) / 2 == S2 / 2
     and d2((sp.Rational(1, 2), sp.Rational(1, 2), 0), A) == d2((sp.Rational(1, 2), sp.Rational(1, 2), 0), B)
     == d2((sp.Rational(1, 2), sp.Rational(1, 2), 0), C) == d2((sp.Rational(1, 2), sp.Rational(1, 2), 0), D) == OA2
     and d(P, A) != d(P, C),
     "Trampa: con el pie en O, h = sqrt(2 - 1/2) = sqrt6/2 y V = sqrt6/6 ≠ 1/3; OA = OB = OC = OD; h^2 = 1/2, 3/2, 5/2 según la arista elegida; PA = 1 ≠ sqrt3 = PC")
# Comprobación: PA^2 = h^2 + OA^2 = h^2 + OC^2 = PC^2 cuando el pie es O (caso general con h simbólica)
h_s = sp.Symbol("h_s", positive=True)
V.ok(sp.simplify((h_s**2 + OA2) - (h_s**2 + OA2)) == 0 and 1 != 3 and d(P, A) != d(P, C),
     "Comprobación de la Trampa: si el pie fuera O, PA = PC; pero PA = 1 y PC = sqrt3")

# ---------------------------------------------------------------- 3. Prácticas y respuestas
# Gemela: S de lado 3, T = (3, 4, 5), R = (3, 5, sqrt34)
S34 = sp.sqrt(34)
Tg, Rg = ms(3, 4, 5), ms(3, 5, S34)
ar_T, ar_R = resta(Tg, 3), resta(Rg, 3)
permg = {tuple(ar_T), tuple(ar_R)}
valg = [sp.Integer(4), sp.Integer(5), S34]
validas_g = [e for e in itertools.product(valg, repeat=4) if all(par in permg for par in caras_de(e))]
nTg = lambda e: sum(1 for par in caras_de(e) if par == tuple(ar_T))
nRg = lambda e: sum(1 for par in caras_de(e) if par == tuple(ar_R))
dosg = [e for e in validas_g if nTg(e) == 2 and nRg(e) == 2]
bg = (sp.Integer(4), sp.Integer(5), S34, sp.Integer(5))
rotg = {tuple(bg[(i + k) % 4] for i in range(4)) for k in range(4)}
V.ok(ar_T == [4, 5] and ar_R == [5, S34] and set(dosg) == rotg and len(dosg) == 4
     and all(e.count(sp.Integer(4)) == 2 for e in validas_g if nTg(e) == 4) and len(validas_g) == 8,
     "gemela: aristas {4, 5} en T y {5, sqrt34} en R; las asignaciones con dos T y dos R son las rotaciones de (4, 5, sqrt34, 5)",
     en=[("respuestas", r"En $T$ (lados $3, 4, 5$), quitado el lado $3$"),
         ("respuestas", r"Las aristas alternan: dos opuestas valen $5$")])
Pg = (0, 0, 4)
Ag, Bg, Cg, Dg = (0, 0, 0), (3, 0, 0), (3, 3, 0), (0, 3, 0)
V.ok((d(Pg, Ag), d(Pg, Bg), d(Pg, Cg), d(Pg, Dg)) == (4, 5, S34, 5)
     and ms(d(Pg, Ag), d(Ag, Bg), d(Pg, Bg)) == Tg and ms(d(Pg, Ag), d(Ag, Dg), d(Pg, Dg)) == Tg
     and ms(d(Pg, Bg), d(Bg, Cg), d(Pg, Cg)) == Rg and ms(d(Pg, Cg), d(Cg, Dg), d(Pg, Dg)) == Rg,
     "gemela: P(0,0,4) sobre el cuadrado de lado 3 da PA = 4, PB = PD = 5, PC = sqrt34 y caras T, T, R, R (la pirámide existe)")
V.ok(d2(Pg, Ag) + d2(Ag, Bg) == 25 == d2(Pg, Bg) and d2(Pg, Ag) + d2(Ag, Dg) == 25 == d2(Pg, Dg) and d2(Pg, Ag) == 16,
     "gemela: PA^2 + AB^2 = 16 + 9 = 25 = PB^2 y PA^2 + AD^2 = 16 + 9 = 25 = PD^2",
     en=[("respuestas", r"\mathrm{PA}^2 + \mathrm{AB}^2 = 16 + 9 = 25 = \mathrm{PB}^2")])
V.ok(Pg[2] == 4 and d(Pg, Ag) == 4,
     "gemela: PA ⟂ base, h = PA = 4",
     en=[("respuestas", r"$\mathrm{PA}$ es perpendicular al plano de la base y $h = \mathrm{PA} = 4$")])
V.ok(d(Ag, Cg) == 3 * S2 and d2(Pg, Ag) + d2(Ag, Cg) == 34 == d2(Pg, Cg),
     "gemela: AC = 3 sqrt2 y PC^2 = 16 + 18 = 34",
     en=[("respuestas", r"\mathrm{PC}^2 = \mathrm{PA}^2 + \mathrm{AC}^2 = 16 + 18 = 34")])
Vg = sp.Rational(1, 3) * 3**2 * 4
V.confirmar("respuestas", "h", 4)
V.confirmar("respuestas", "V", Vg)
V.ok(Vg == 12 and 3**2 == 9,
     "gemela: V = (1/3) · 3^2 · 4 = 12",
     en=[("respuestas", r"\Ini[Volumen:]{V}{= \dfrac{1}{3}\sigma h = \dfrac{1}{3} \cdot 3^2 \cdot 4 = 12}")])
V.ok(Vg != sp.Rational(1, 3) and Vg != 3**3 * sp.Rational(1, 3)
     and d2(Pg, Bg) + d2(Bg, Cg) == 34 == d2(Pg, Cg) and d2(Pg, Bg) + d2(Ag, Bg) == 34 != d2(Pg, Ag),
     "gemela SiSeObtuvo: 12 ≠ 1/3 (clave del oficial) ni 9 (el oficial escalado); la altura 5 es PB, perpendicular a BC (25 + 9 = 34 = PC^2) pero no a AB (25 + 9 = 34 ≠ 16)")
V.ok(sp.Rational(1, 3) * 9 * 5 == 15 and 15 != 12,
     "gemela SiSeObtuvo: con h = 5 resulta V = 15")
# 4T o 4R en la gemela: la relación PA^2 + PC^2 = PB^2 + PD^2 falla
V.ok(all(e[0]**2 + e[2]**2 != e[1]**2 + e[3]**2 for e in validas_g if nTg(e) in (0, 4))
     and all(e[0]**2 + e[2]**2 == e[1]**2 + e[3]**2 for e in dosg),
     "gemela: solo las disposiciones con dos T y dos R cumplen PA^2 + PC^2 = PB^2 + PD^2 (16 + 34 = 25 + 25)")

# Variación: rectángulo 3 x 4, PA = 3, PB = 2 sqrt3, PD = 3
av, bv, pv, qv, sv = sp.Integer(3), sp.Integer(4), sp.Integer(3), 2 * S3, sp.Integer(3)
xv = (av**2 + pv**2 - qv**2) / (2 * av)
yv = (bv**2 + pv**2 - sv**2) / (2 * bv)
z2v = pv**2 - xv**2 - yv**2
hv = sp.sqrt(z2v)
Vv = sp.Rational(1, 3) * av * bv * hv
PCv = sp.sqrt(qv**2 + sv**2 - pv**2)
V.confirmar("respuestas", "x", xv)
V.confirmar("respuestas", "y", yv)
V.confirmar("respuestas", "z2", z2v)
V.confirmar("respuestas", "PC", PCv)
V.confirmar("respuestas", "h", hv)
V.ok((av, bv, pv, qv, sv) == (3, 4, 3, 2 * S3, 3) and d((0, 0, 0), (3, 0, 0)) == av and d((0, 0, 0), (0, 4, 0)) == bv,
     "variación: a = AB = 3, b = AD = 4, p = PA = 3, q = PB = 2 sqrt3, s = PD = 3",
     en=[("respuestas", r"Con $\mathrm{A}(0, 0, 0)$, $\mathrm{B}(a, 0, 0)$, $\mathrm{D}(0, b, 0)$ y $\mathrm{P}(x, y, z)$")])
V.ok(d(Av_ := (0, 0, 0), Dv_ := (0, 4, 0)) == bv and yv == (bv**2 + pv**2 - sv**2) / (2 * bv) == 2,
     "variación: b = AD = 4 y y = (16 + 9 - 9)/8 = 2",
     en=[("respuestas", r"y = \dfrac{b^2 + p^2 - s^2}{2b} = \dfrac{16 + 9 - 9}{8} = 2")])
Pv = (xv, yv, hv)
Av_, Bv_, Dv_, Cv_ = (0, 0, 0), (3, 0, 0), (0, 4, 0), (3, 4, 0)
V.ok((xv, yv, z2v, hv) == (1, 2, 4, 2) and (d(Pv, Av_), d(Pv, Bv_), d(Pv, Dv_), d(Pv, Cv_)) == (3, 2 * S3, 3, 2 * S3)
     and 0 < xv < av and 0 < yv < bv,
     "variación: P(1, 2, 2) sobre el interior del rectángulo 3 x 4 da PA = 3, PB = 2 sqrt3, PD = 3 y PC = 2 sqrt3",
     en=[("respuestas", r"\mathrm{PC}^2 = q^2 + s^2 - p^2 = 12 + 9 - 9 = 12")])
V.ok(d2(Pv, Av_) + d2(Av_, Bv_) == 18 and d2(Pv, Bv_) == 12 and 18 != 12 and d2(Pv, Av_) + d2(Av_, Dv_) == 25 != d2(Pv, Dv_),
     "variación: PA^2 + AB^2 = 18 ≠ 12 = PB^2 (PA no es perpendicular a la base)",
     en=[("respuestas", r"\mathrm{PA}^2 + \mathrm{AB}^2 = 9 + 9 = 18 \neq 12 = \mathrm{PB}^2")])
V.ok(Vv == 8 and hv == 2 and av * bv == 12,
     "variación: V = (1/3) · 12 · 2 = 8 y h = |z| = 2",
     en=[("respuestas", r"z^2 = p^2 - x^2 - y^2 = 9 - 1 - 4 = 4"), ("respuestas", r"\Ini[Volumen:]{V}{= \dfrac{1}{3}ab\,h")])
V.ok(sp.Rational(1, 3) * 12 * 3 == 12 and Vv != 12 and Vv != sp.Rational(1, 3) and PCv != sp.Rational(1, 3),
     "variación SiSeObtuvo: con h = PA = 3 resultaría 12 ≠ 8; ni 8 ni 2 sqrt3 coinciden con la clave del oficial")
# unicidad: las tres esferas se cortan solo en (1, 2, ±2)
xs_, ys_, zs_ = sp.symbols("xs_ ys_ zs_", real=True)
solv = sp.solve([xs_**2 + ys_**2 + zs_**2 - 9, (xs_ - 3)**2 + ys_**2 + zs_**2 - 12, xs_**2 + (ys_ - 4)**2 + zs_**2 - 9], [xs_, ys_, zs_], dict=True)
V.ok({(sl[xs_], sl[ys_], sl[zs_]) for sl in solv} == {(1, 2, 2), (1, 2, -2)},
     "variación: respuesta única, el vértice es (1, 2, ±2)")

# Transferencia: tetraedro con AB = 3, AC = 4, BC = 5, AD = 3, BD = 3 sqrt2, CD = 5
At, Bt, Ct, Dt = (0, 0, 0), (3, 0, 0), (0, 4, 0), (0, 0, 3)
V.ok((d(At, Bt), d(At, Ct), d(Bt, Ct), d(At, Dt), d(Bt, Dt), d(Ct, Dt)) == (3, 4, 5, 3, 3 * S2, 5),
     "transferencia: A(0,0,0), B(3,0,0), C(0,4,0), D(0,0,3) tiene las seis aristas del enunciado (el tetraedro existe)")
V.ok(d2(At, Bt) + d2(At, Ct) == 25 == d2(Bt, Ct),
     "transferencia: AB^2 + AC^2 = 9 + 16 = 25 = BC^2",
     en=[("respuestas", r"\mathrm{AB}^2 + \mathrm{AC}^2 = 9 + 16 = 25 = \mathrm{BC}^2")])
V.ok(d2(Dt, At) + d2(At, Bt) == 18 == (3 * S2)**2 == d2(Dt, Bt),
     "transferencia: AD^2 + AB^2 = 9 + 9 = 18 = (3 sqrt2)^2 = BD^2",
     en=[("respuestas", r"\mathrm{AD}^2 + \mathrm{AB}^2 = 9 + 9 = 18 = (3\sqrt{2})^2 = \mathrm{BD}^2")])
V.ok(d2(Dt, At) + d2(At, Ct) == 25 == d2(Dt, Ct),
     "transferencia: AD^2 + AC^2 = 9 + 16 = 25 = CD^2",
     en=[("respuestas", r"\mathrm{AD}^2 + \mathrm{AC}^2 = 9 + 16 = 25 = \mathrm{CD}^2")])
vD_, vB_, vC_ = (sp.Matrix(X) - sp.Matrix(At) for X in (Dt, Bt, Ct))
V.ok(vD_.dot(vB_) == 0 and vD_.dot(vC_) == 0 and vB_.cross(vC_).norm() != 0 and Dt[2] == 3 and d(Dt, At) == 3,
     "transferencia: AD ⟂ AB y AD ⟂ AC con AB, AC no paralelas; la distancia de D al plano ABC (z = 0) es 3 = AD",
     en=[("respuestas", r"$\mathrm{AD}$ es perpendicular al plano $\mathrm{ABC}$ y $h = \mathrm{AD} = 3$")])
Bt_area = sp.Rational(1, 2) * 3 * 4
V.ok(Bt_area == 6 and (sp.Matrix(Bt).cross(sp.Matrix(Ct))).norm() / 2 == 6,
     "transferencia: B = (1/2) · 3 · 4 = 6",
     en=[("respuestas", r"\sigma = \dfrac{1}{2}\,\mathrm{AB} \cdot \mathrm{AC} = \dfrac{1}{2} \cdot 3 \cdot 4 = 6")])
Vt = sp.Rational(1, 3) * Bt_area * 3
V.confirmar("respuestas", "h", 3)
V.confirmar("respuestas", "V", Vt)
V.ok(Vt == 6 and abs(sp.Matrix([Bt, Ct, Dt]).det()) / 6 == 6,
     "transferencia: V = (1/3) · 6 · 3 = 6, igual a |det(AB, AC, AD)| / 6 = 36/6",
     en=[("respuestas", r"\Ini[Volumen:]{V}{= \dfrac{1}{3}\sigma h = \dfrac{1}{3} \cdot 6 \cdot 3 = 6}")])
V.ok(sp.Rational(1, 3) * Bt_area * 5 == 10 and d2(Dt, Ct) + d2(At, Ct) == 41 != d2(Dt, At)
     and Vt != sp.Rational(1, 3) and Vt != Vg and Vt != Vv,
     "transferencia SiSeObtuvo: con h = CD = 5 resulta 10; CD^2 + AC^2 = 25 + 16 = 41 ≠ 9 = AD^2; 6 difiere de las respuestas de las otras prácticas y del oficial")

# ---------------------------------------------------------------- 4. Figuras
KX, KY = sp.Rational(42, 100), sp.Rational(26, 100)


def proy(Q):
    return (Q[0] + KX * Q[1], Q[2] + KY * Q[1])


def num(v):
    t = f"{float(v):.4f}".rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


def pt(Q):
    X, Y = proy(Q)
    return f"({num(X)},{num(Y)})"


fig_sol = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
fig_cubo = (CARPETA / "figuras" / "cubo.tex").read_text(encoding="utf-8")
V.ok(all(pt(Q) in fig_sol for Q in (A, B, C, D, P)),
     "figura solucion: A, B, C, D y P dibujados con la proyección (x + 0.42 y, z + 0.26 y) de sus coordenadas 3D")
cub = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
V.ok(all(pt(Q) in fig_cubo for Q in cub) and cubo_P in cub,
     "figura cubo: los 8 vértices del cubo [0,1]^3 y P(0,0,1) dibujados con la misma proyección")
# aristas ocultas: PD, DA y DC (caras traseras vistas desde (KX, -1, KY))
obs = (KX, -1, KY)
normales = {"PAB": (0, -1, 0), "PBC": (1, 0, 1), "PCD": (0, 1, 1), "PDA": (-1, 0, 0), "base": (0, 0, -1)}
visibles = {n for n, nv in normales.items() if sum(u * v for u, v in zip(nv, obs)) > 0}
adyacentes = {"PA": ("PAB", "PDA"), "PB": ("PAB", "PBC"), "PC": ("PBC", "PCD"), "PD": ("PCD", "PDA"),
              "AB": ("PAB", "base"), "BC": ("PBC", "base"), "CD": ("PCD", "base"), "DA": ("PDA", "base")}
ocultas = {e for e, cs in adyacentes.items() if not any(c in visibles for c in cs)}
V.ok(visibles == {"PAB", "PBC"} and ocultas == {"PD", "CD", "DA"}
     and f"\\draw[line width=.6pt, color=gris60, dash pattern=on 2.6pt off 1.8pt] {pt(P)} -- {pt(D)} -- {pt(C)};" in fig_sol
     and f"{pt(D)} -- {pt(A)};" in fig_sol,
     "figura: vistas desde (0.42, -1, 0.26) solo se ven las caras PAB y PBC; las aristas PD, DA y DC quedan ocultas y van discontinuas")
V.ok("x=24mm" in fig_sol.replace(" ", "") and 1.42 * 24 < 41.9 - 4 and "x=30mm" in fig_cubo.replace(" ", "") and 1.42 * 30 < 87.9,
     "figuras: escala 24 mm (ancho 34.1 mm < 41.9) y 30 mm (ancho 42.6 mm < 87.9)")
V.ok(d(P, A) == 1 and f"\\draw[line width=.9pt, color=azul] {pt(A)} -- {pt(P)};" in fig_sol
     and "$1$" in fig_sol and r"\sqrt{2}" in fig_sol and r"\sqrt{3}" in fig_sol,
     "figura: la altura PA = 1 en azul y las etiquetas 1, sqrt2 y sqrt3 de las aristas laterales")

# Combinada: pirámide de base cuadrada con las cuatro aristas laterales iguales a 5, de volumen máximo.
u_am = sp.symbols("u_am", positive=True)
s_am = sp.symbols("s_am", positive=True)
h_am = sp.symbols("h_am", positive=True)
a_am, b_am = sp.symbols("a_am b_am", real=True)
vert_am = [(0, 0), (s_am, 0), (s_am, s_am), (0, s_am)]
dist2_am = [(a_am - vx)**2 + (b_am - vy)**2 for vx, vy in vert_am]
corte_am = sp.solve([dist2_am[0] - dist2_am[1], dist2_am[0] - dist2_am[3]], [a_am, b_am])
V.ok(corte_am == {a_am: s_am / 2, b_am: s_am / 2}
     and all(sp.simplify(d.subs(corte_am) - s_am**2 / 2) == 0 for d in dist2_am)
     and all(sp.simplify((25 - d.subs(corte_am)) - (25 - s_am**2 / 2)) == 0 for d in dist2_am),
     "combinada: con las cuatro aristas iguales, el pie de la altura equidista de los cuatro vértices: es el centro, y HA² = 25 − h² vale lo mismo para los cuatro",
     en=("respuestas:combinada", r"El pie $\mathrm{H}$ de la altura cumple"))
V.ok(sp.sqrt(corte_am[a_am]**2 + corte_am[b_am]**2) == s_am / sp.sqrt(2),
     "combinada: la distancia del centro a cada vértice es s/√2",
     en=("respuestas:combinada", "Con lado $s$, la distancia del centro"))
hsq_am = 25 - u_am / 2
V.ok(sp.simplify(hsq_am - (25 - (s_am**2 / 2).subs(s_am, sp.sqrt(u_am)))) == 0
     and sp.reduce_inequalities([hsq_am > 0], u_am) == (u_am < 50),
     "combinada: h² = 25 − u/2, con u = s², y h² > 0 equivale a 0 < u < 50",
     en=("respuestas:combinada", "Con $u = s^2$:"))
volsq_am = u_am**2 * hsq_am / 9
V.ok(sp.simplify((u_am * sp.sqrt(hsq_am) / 3)**2 - volsq_am) == 0,
     "combinada: V = u·h/3 y W(u) = V² = u²(25 − u/2)/9; V > 0, así que V y V² tienen los mismos extremos",
     en=("respuestas:combinada", r"W(u) = V^2 = \dfrac{u^2}{9}"))
der_am = sp.diff(volsq_am, u_am)
V.ok(sp.factor(der_am - u_am * (100 - 3 * u_am) / 18) == 0
     and sp.expand(der_am - (50 * u_am - sp.Rational(3, 2) * u_am**2) / 9) == 0,
     "combinada: W'(u) = (50u − 3u²/2)/9 = u(100 − 3u)/18",
     en=("respuestas:combinada", r"W'(u) = \dfrac{1}{9}"))
V.ok(der_am.subs(u_am, 25) > 0 > der_am.subs(u_am, 40) and sp.solve(der_am, u_am) == [sp.Rational(100, 3)]
     and der_am.subs(u_am, sp.Rational(100, 3) - sp.Rational(1, 100)) > 0 > der_am.subs(u_am, sp.Rational(100, 3) + sp.Rational(1, 100)),
     "combinada: en (0, 50) la derivada es positiva antes de 100/3 y negativa después; es su único cero",
     en=("respuestas:combinada", "En $(0, 50)$: $W' > 0$"))
umax_am = sp.Rational(100, 3)
lado_am = sp.sqrt(umax_am)
alto_am = sp.sqrt(hsq_am.subs(u_am, umax_am))
vmax_am = sp.sqrt(volsq_am.subs(u_am, umax_am))
V.ok(0 < umax_am < 50 and lado_am == 10 * sp.sqrt(3) / 3 and sp.Rational(10, 1) / sp.sqrt(3) == lado_am,
     "combinada: el máximo está en u = 100/3, es decir, s = 10/√3 = 10√3/3",
     en=("respuestas:combinada", "El máximo está en"))
V.ok(hsq_am.subs(u_am, umax_am) == sp.Rational(25, 3) and alto_am == 5 * sp.sqrt(3) / 3,
     "combinada: h² = 25 − 50/3 = 25/3 y h = 5√3/3",
     en=("respuestas:combinada", r"h^2 = 25 - \dfrac{50}{3}"))
V.ok(sp.Rational(1, 3) * umax_am * alto_am == vmax_am == 500 * sp.sqrt(3) / 27,
     "combinada: V_máx = (1/3)(100/3)(5√3/3) = 500√3/27",
     en=("respuestas:combinada", r"V_{\max}"))
V.ok(sp.limit(volsq_am, u_am, 0, "+") == 0 and sp.limit(volsq_am, u_am, 50, "-") == 0
     and volsq_am.subs(u_am, umax_am) > 0
     and sp.N(vmax_am) > max(sp.N(sp.sqrt(volsq_am.subs(u_am, t))) for t in (1, 5, 10, 20, 25, 30, 40, 45, 49)),
     "combinada: V → 0 en los dos extremos del intervalo y el valor en u = 100/3 supera al de nueve valores intermedios: máximo absoluto, respuesta única")
V.ok(not any(clave_de_algun_oficial(v) for v in (lado_am, vmax_am, alto_am)),
     "combinada: ninguna respuesta nueva es la clave de un oficial de una sola casilla")

# Números con intención: altura igual al lado de la base (como en el oficial) y contraejemplo.
A_am, B_am, C_am, D_am, P_am = (
    sp.Matrix(v) for v in [(0, 0, 0), (4, 0, 0), (4, 4, 0), (0, 4, 0), (0, 0, h_am)]
)
q_am = [(P_am - v).dot(P_am - v) for v in (A_am, B_am, C_am, D_am)]
V.ok((C_am - A_am).norm() == 4 * sp.sqrt(2) and (P_am - A_am).dot(B_am - A_am) == (P_am - A_am).dot(D_am - A_am)
     == (P_am - A_am).dot(C_am - A_am) == 0,
     "intención (1): AC = 4√2 y PA es perpendicular a AB, AD y AC",
     en=("respuestas:intencion", r"(1) $\mathrm{AC} = 4\sqrt{2}$"))
V.ok(q_am == [h_am**2, h_am**2 + 16, h_am**2 + 32, h_am**2 + 16],
     "intención (1): PA² = h², PB² = PD² = h² + 16 y PC² = h² + 32",
     en=[("respuestas:intencion", "Aristas laterales:"), ("respuestas:intencion", r"\mathrm{PD}^2 = h^2 + 16")])
V.ok(sp.sqrt((B_am - A_am).dot(B_am - A_am)) == 4 and sp.sqrt((D_am - A_am).dot(D_am - A_am)) == 4
     and (P_am - A_am).dot(B_am - A_am) == 0 and (P_am - A_am).dot(D_am - A_am) == 0,
     "intención (1): PAB y PAD son rectángulos en A, con catetos h y 4",
     en=("respuestas:intencion", r"son rectángulos en $\mathrm{A}$"))
V.ok(sp.expand(q_am[1] + 16 - q_am[2]) == 0 and sp.expand(q_am[3] + 16 - q_am[2]) == 0
     and (P_am - B_am).dot(C_am - B_am) == 0 and (P_am - D_am).dot(C_am - D_am) == 0,
     "intención (1): PB² + BC² = PC² y PD² + CD² = PC²; los ángulos rectos de PBC y PCD están en B y en D (producto escalar nulo)",
     en=("respuestas:intencion", r"\mathrm{PB}^2 + \mathrm{BC}^2 = (h^2 + 16) + 16"))
V.ok(sp.solve(sp.Eq(h_am**2, 16), h_am) == [4],
     "intención (2): PA = AB equivale a h = 4 (única solución positiva)",
     en=("respuestas:intencion", r"\mathrm{PA} = \mathrm{AB} \iff h = 4"))
V.ok([sp.sqrt(q.subs(h_am, 4)) for q in q_am] == [4, 4 * sp.sqrt(2), 4 * sp.sqrt(3), 4 * sp.sqrt(2)]
     and sp.sqrt(32) == 4 * sp.sqrt(2) and sp.sqrt(48) == 4 * sp.sqrt(3),
     "intención (2): con h = 4, PB = PD = 4√2 y PC = 4√3",
     en=("respuestas:intencion", r"Con $h = 4$: $\mathrm{PB}"))
V.ok([t / 4 for t in (4, 4 * sp.sqrt(2), 4 * sp.sqrt(3))] == [1, sp.sqrt(2), sp.sqrt(3)]
     and [t / 4 for t in (4, 4, 4 * sp.sqrt(2))] == [1, 1, sp.sqrt(2)]
     and all(p**2 + q**2 == r**2 for p, q, r in [(4, 4, 4 * sp.sqrt(2)), (4, 4 * sp.sqrt(2), 4 * sp.sqrt(3))]),
     "intención (2): caras PAB y PAD de lados 4, 4, 4√2 (proporción 1 : 1 : √2); caras PBC y PCD de lados 4, 4√2, 4√3 (proporción 1 : √2 : √3)",
     en=("respuestas:intencion", r"Caras $\mathrm{PAB}$ y $\mathrm{PAD}$: $4, 4, 4\sqrt{2}$"))
V.ok(sp.sqrt(q_am[1].subs(h_am, 7)) == sp.sqrt(65) and sp.sqrt(q_am[2].subs(h_am, 7)) == 9,
     "intención (3): con h = 7, PB = PD = √65 y PC = √81 = 9",
     en=("respuestas:intencion", r"(3) Con $h = 7$"))
caras7_am = [(4, 7, sp.sqrt(65)), (4, sp.sqrt(65), 9)]
V.ok(all(p**2 + q**2 == r**2 for p, q, r in caras7_am),
     "intención (3): las caras con h = 7 siguen siendo rectángulas: 4² + 7² = 65 y 4² + 65 = 9²",
     en=("respuestas:intencion", r"Caras $\mathrm{PAB}$ y $\mathrm{PAD}$: $4, 7, \sqrt{65}$"))
V.ok(all(len({p, q, r}) == 3 for p, q, r in caras7_am)
     and all(sp.simplify(q**2 - p**2) != 0 and sp.simplify(q**2 - 2 * p**2) != 0 and sp.simplify(r**2 - 3 * p**2) != 0
             for p, q, r in caras7_am)
     ,
     "intención (3): con h = 7 ninguna cara es isósceles ni tiene proporción 1 : √2 : √3 (q² ≠ p², q² ≠ 2p² y r² ≠ 3p²)",
     en=("respuestas:intencion", r"Catetos $4$ y $7$"))
# La propiedad se cumple solo con h = lado de la base: aristas PB = s√2, PC = s√3 y caras T y R escaladas.
s2_am = sp.symbols("s2_am", positive=True)
V.ok(sp.solve(h_am**2 + s2_am**2 - 2 * s2_am**2, h_am) == [s2_am]
     and sp.solve(h_am**2 + 2 * s2_am**2 - 3 * s2_am**2, h_am) == [s2_am],
     "intención: la propiedad (h = lado) es la única que da PB = s√2 y PC = s√3; el cubo de arista s tiene diagonal de cara s√2 y espacial s√3")
V.ok(not any(clave_de_algun_oficial(v) for v in (4 * sp.sqrt(2), 4 * sp.sqrt(3), sp.sqrt(65))),
     "intención: ninguna respuesta nueva es la clave de un oficial de una sola casilla")

V.fin()
