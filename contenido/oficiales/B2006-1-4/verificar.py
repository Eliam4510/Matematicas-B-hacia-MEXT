"""Verificación de MEXT 2006 · Sección 1 · Pregunta 4 (B2006-1-4).

2006 no tiene clave oficial: la clave del CSV es «verificación propia» y la resolución ciega independiente
(resolucion_ciega.json) la confirma. V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex
(las cuentas numéricas); los renglones con vectores (\\overrightarrow) los cubren las comprobaciones explícitas de aquí:
  1. la solución del oficial y su clave (V.clave);
  2. la Discusión (generalización, producto vectorial, método directo y razones iguales) y la Trampa;
  3. las prácticas (puntos alineados, respuesta única, ninguna igual a la clave de un oficial) y sus soluciones;
  4. la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
R = sp.Rational
t, p, q = V.simbolos("t p q")
a1, a2, a3, b1, b2, b3, z = V.simbolos("a1 a2 a3 b1 b2 b3 z")
M = sp.Matrix
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def colineales(A, B, C):
    """A, B, C del espacio alineados: AB × AC = 0 (con A ≠ B)."""
    ab, ac = M(B) - M(A), M(C) - M(A)
    return ab != sp.zeros(3, 1) and ab.cross(ac) == sp.zeros(3, 1)


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
A, B = M([1, 2, 4]), M([2, 5, 6])
AB = B - A
V.ok(list(AB) == [1, 3, 2], "AB = (2 − 1, 5 − 2, 6 − 4) = (1, 3, 2)",
     en=("solucion", "(2 - 1,\\ 5 - 2,\\ 6 - 4)"))
AC = M([p - 1, q - 2, 10 - 4])
sol = sp.solve([sp.Eq(AC[i], t * AB[i]) for i in range(3)], [p, q, t], dict=True)
V.ok(len(sol) == 1 and sol[0] == {p: 4, q: 11, t: 3} and list(AC) == [p - 1, q - 2, 6],
     "AC = (p − 1, q − 2, 10 − 4) = t (1, 3, 2) tiene la solución única t = 3, p = 4, q = 11",
     en=("solucion", "(p - 1,\\ q - 2,\\ 10 - 4)"))
V.confirmar("solucion", "t", sol[0][t])
V.confirmar("solucion", "p", sol[0][p])
V.confirmar("solucion", "q", sol[0][q])
C = M([4, 11, 10])
V.ok(list(C - A) == [3, 9, 6] and C - A == 3 * AB and colineales(A, B, C),
     "comprobación: AC = (4 − 1, 11 − 2, 10 − 4) = (3, 9, 6) = 3 (1, 3, 2) y AB × AC = 0",
     en=("solucion", "(4 - 1,\\ 11 - 2,\\ 10 - 4)"))
enun = probs["B2006-1-4"]["enunciado"]
puntos_enun = [tuple(int(c) for c in m) for m in re.findall(r"\\\(\((-?\d+), (-?\d+), (-?\d+)\)\\\)", enun)]
V.ok(puntos_enun == [(1, 2, 4), (2, 5, 6)] and list(A) == list(puntos_enun[0]) and list(B) == list(puntos_enun[1])
     and re.search(r"\\phantom\{000\}\}, 10\)", enun) is not None,
     "planteamiento: A(1, 2, 4) y B(2, 5, 6) son los dos puntos con coordenadas del enunciado del CSV, y la tercera coordenada del punto C es 10",
     en=("solucion", "Sean $\\mathrm{A}(1, 2, 4)$"))
V.clave([sol[0][p], sol[0][q]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: C = A + t (B − A); z = a3 + t (b3 − a3); t = (z − a3)/(b3 − a3) si b3 ≠ a3
Ag, Bg = M([a1, a2, a3]), M([b1, b2, b3])
Cg = Ag + t * (Bg - Ag)
sol_t = sp.solve(sp.Eq(Cg[2], z), t)
V.ok(sp.simplify(Cg[2] - (a3 + t * (b3 - a3))) == 0,
     "tercera coordenada de C = A + t (B − A): z = a₃ + t (b₃ − a₃)",
     en=("solucion", "C} = \\mathrm{A} + t\\,(\\mathrm{B} - \\mathrm{A})$, y su tercera coordenada"))
V.ok(len(sol_t) == 1 and sp.simplify(sol_t[0] - (z - a3) / (b3 - a3)) == 0,
     "t = (z − a₃)/(b₃ − a₃) se despeja si b₃ ≠ a₃",
     en=("solucion", "$t = \\dfrac{z - a_3}{b_3 - a_3}$, siempre que"))
V.ok((sp.Integer(10) - 4) / (sp.Integer(6) - 4) == 3,
     "con a₃ = 4, b₃ = 6, z = 10: t = (10 − 4)/(6 − 4) = 3",
     en=("solucion", "$t = \\dfrac{10 - 4}{6 - 4} = 3$"))
# caso b₃ = a₃: con z = a₃, t queda libre; con z ≠ a₃, no hay solución; ejemplo A(1,2,4), B'(2,5,4) y z = 10
Bp = M([2, 5, 4])
tp = sp.Symbol("tp", real=True)
Pt = A + tp * (Bp - A)
V.ok(Pt[2] == 4 and sp.solve(sp.Eq(Pt[2], 10), tp) == [],
     "con A(1, 2, 4) y B′(2, 5, 4): toda la recta tiene z = 4 y ningún punto cumple z = 10")
V.ok(sp.solveset(sp.Eq(Pt[2], 4), tp, sp.S.Reals) == sp.S.Reals,
     "con z = a₃ = 4 la ecuación z = a₃ + t·0 se cumple para todo t: t queda libre")

# 2.2 Producto vectorial
# Fórmula general (la que da la Discusión), criterio de paralelismo y por qué se anula solo si u = t v
cu, cv = V.simbolos("u1 u2 u3"), V.simbolos("v1 v2 v3")
vu, vv = M(cu), M(cv)
cruz_general = [cu[1] * cv[2] - cu[2] * cv[1], cu[2] * cv[0] - cu[0] * cv[2], cu[0] * cv[1] - cu[1] * cv[0]]


def det2(i, j):
    """Determinante 2 × 2 de las coordenadas i y j de u y v (índices desde 0)."""
    return sp.Matrix([[cu[i], cu[j]], [cv[i], cv[j]]]).det()


V.ok(list(map(sp.expand, vu.cross(vv))) == list(map(sp.expand, cruz_general)),
     "fórmula del producto vectorial: u × v = (u₂v₃ − u₃v₂, u₃v₁ − u₁v₃, u₁v₂ − u₂v₁)")
V.ok([sp.expand(c) for c in cruz_general] == [sp.expand(det2(1, 2)), sp.expand(-det2(0, 2)), sp.expand(det2(0, 1))],
     "cada componente es un determinante 2 × 2 de dos coordenadas, la segunda con el signo cambiado")
V.ok(sp.expand((t * vv).cross(vv)) == sp.zeros(3, 1),
     "si u = t v, cada determinante vale t v_i v_j − t v_j v_i = 0 y u × v = 0")
despejes = {(i, j): sp.solve(det2(i, j), cu[j]) for i in range(3) for j in range(3) if i != j}
V.ok(all(len(s) == 1 and sp.simplify(s[0] - (cu[i] / cv[i]) * cv[j]) == 0 for (i, j), s in despejes.items()),
     "recíproco: con v_i ≠ 0 y t = u_i/v_i, el determinante de la pareja (i, j) nulo da u_j = u_i v_j / v_i = t v_j, para las seis parejas")
V.ok(M([1, 2, 3]).cross(M([0, 0, 0])) == sp.zeros(3, 1) and M([1, 2, 3]) != t * M([0, 0, 0]),
     "contraejemplo sin la hipótesis v ≠ 0: con v = (0, 0, 0), u × v = 0 para cualquier u y, sin embargo, (1, 2, 3) no es múltiplo de v")
ab = M([1, 3, 2])
ac = M([p - 1, q - 2, 6])
cruz = ab.cross(ac)
V.ok(list(map(sp.expand, cruz)) == [22 - 2 * q, 2 * p - 8, q - 3 * p + 1],
     "AB × AC = (1, 3, 2) × (p − 1, q − 2, 6) = (22 − 2q, 2p − 8, q − 3p + 1)",
     en=("solucion", "(1, 3, 2) \\times (p - 1,\\ q - 2,\\ 6)"))
V.ok(list(map(sp.expand, cruz)) == [22 - 2 * q, 2 * p - 8, q - 3 * p + 1],
     "segundo eslabón: (22 − 2q, 2p − 8, q − 3p + 1)",
     en=("solucion", "= (22 - 2q,\\ 2p - 8,\\ q - 3p + 1)"))
general_aplicada = [c.subs({cu[0]: 1, cu[1]: 3, cu[2]: 2, cv[0]: p - 1, cv[1]: q - 2, cv[2]: 6}) for c in cruz_general]
V.ok(sp.expand(3 * 6 - 2 * (q - 2)) == 22 - 2 * q and sp.expand(2 * (p - 1) - 1 * 6) == 2 * p - 8
     and sp.expand(1 * (q - 2) - 3 * (p - 1)) == q - 3 * p + 1
     and general_aplicada == [3 * 6 - 2 * (q - 2), 2 * (p - 1) - 1 * 6, 1 * (q - 2) - 3 * (p - 1)],
     "las justificaciones de las tres componentes, 3·6 − 2(q − 2), 2(p − 1) − 1·6 y 1·(q − 2) − 3(p − 1), salen de aplicar la fórmula general a (1, 3, 2) y (p − 1, q − 2, 6)",
     en=("solucion", "producto vectorial, con $10 - 4 = 6$"))
V.ok(sp.solve([22 - 2 * q, 2 * p - 8], [p, q], dict=True) == [{p: 4, q: 11}],
     "las dos primeras componentes se anulan si y solo si q = 11 y p = 4",
     en=("solucion", "Las dos primeras se anulan si y solo si"))
V.ok(cruz[2].subs({p: 4, q: 11}) == 0 and 11 - 12 + 1 == 0,
     "la tercera componente, q − 3p + 1 = 11 − 12 + 1, vale 0",
     en=("solucion", "La tercera, $q - 3p + 1 = 11 - 12 + 1$"))
V.ok(sp.expand(1 * cruz[0] + 3 * cruz[1] + 2 * cruz[2]) == 0 and sp.expand(ab.dot(cruz)) == 0,
     "(1, 3, 2) · (AB × AC) = 0 para todo p y q: 1·(22 − 2q) + 3(2p − 8) + 2(q − 3p + 1) = 0, la tercera componente sale de las otras dos")
V.ok(sp.expand(sp.simplify(M([2, 6, 6]).cross(ab)).norm() ** 2) != 0 and M([2, 6, 6]).cross(ab) != sp.zeros(3, 1),
     "el punto (3, 8, 10) no está en la recta: AC = (2, 6, 6) no es múltiplo de (1, 3, 2)")

# 2.3 Método directo y razones iguales (las razones son el atajo de alcance menor)
V.ok(6 == 3 * 2 and A + 3 * AB == C,
     "método directo: de 4 a 10 hay 6 = 3·2, es decir, 3 pasos; C = (1, 2, 4) + 3 (1, 3, 2) = (4, 11, 10)",
     en=("solucion", "la tercera coordenada sube $2$ por paso"))
V.ok(A + 3 * AB == C,
     "método directo: C = (1, 2, 4) + 3 (1, 3, 2) = (4, 11, 10)",
     en=("solucion", "(1, 2, 4) + 3\\,(1, 3, 2) = (4, 11, 10)"))

# La coordenada nula impide las razones iguales (parte de la Discusión; ejemplo en la práctica b)
# =============================================================================================
# Trampa
# =============================================================================================
Ce = M([3, 8, 10])
cocientes_mal = [(Ce - A)[i] / AB[i] for i in range(3)]
cocientes_bien = [(C - A)[i] / AB[i] for i in range(3)]
V.ok((R(3 - 1, 2 - 1), R(8 - 2, 5 - 2), R(10 - 6, 6 - 4)) == (2, 2, 2) and 1 + 2 * 1 == 3 and 2 + 2 * 3 == 8
     and cocientes_mal == [2, 2, 3] and cocientes_bien == [3, 3, 3] and not colineales(A, B, Ce) and colineales(A, B, C),
     "trampa: las razones (p−1)/1 = (q−2)/3 = (10−6)/2 = 2 dan (3, 8, 10), cuyos cocientes respecto de A son 2, 2 y 3; el punto correcto da 3, 3 y 3")

# =============================================================================================
# 3. Prácticas y respuestas
# =============================================================================================
# 3.1 Gemela: A(2, −1, 3), B(4, 2, 7), C(p, q, 23)
Ag, Bg = M([2, -1, 3]), M([4, 2, 7])
Cg = M([12, 14, 23])
tg = sp.Symbol("tg", real=True)
sol_g = sp.solve([sp.Eq((Ag + tg * (Bg - Ag))[2], 23)], [tg], dict=True)
Cg_calc = Ag + sol_g[0][tg] * (Bg - Ag)
V.ok(list(Bg - Ag) == [2, 3, 4] and sol_g[0][tg] == 5 and list(Cg_calc) == [12, 14, 23] and colineales(Ag, Bg, Cg),
     "gemela: AB = (2, 3, 4), t = 5 y C = (12, 14, 23), alineado con A y B; la respuesta es única (la tercera componente de AB no es 0)",
     en=("respuestas:gemela", "(4 - 2,\\ 2 - (-1),\\ 7 - 3)"))
V.ok(Cg[2] == 23 and sp.solve([sp.Eq((Ag + tg * (Bg - Ag))[i], Cg[i]) for i in range(3)], [tg], dict=True) == [{tg: 5}],
     "gemela: AC = (p − 2, q + 1, 23 − 3) = t (2, 3, 4) con t = 5",
     en=("respuestas:gemela", "(p - 2,\\ q + 1,\\ 23 - 3)"))
V.ok(list(Cg - Ag) == [10, 15, 20] and Cg - Ag == 5 * (Bg - Ag),
     "gemela, comprobación: AC = (12 − 2, 14 + 1, 20) = (10, 15, 20) = 5 (2, 3, 4)",
     en=("respuestas:gemela", "(12 - 2,\\ 14 + 1,\\ 20)"))
V.confirmar("respuestas:gemela", "t", 5)
V.confirmar("respuestas:gemela", "p", 12)
V.confirmar("respuestas:gemela", "q", 14)
# «Si se obtuvo (10, 11)»: diferencia de z medida desde B: (23 − 7)/4 = 4; A + 4 AB tiene z = 19
t_mal = R(23 - 7, 4)
V.ok(t_mal == 4 and list((Ag + t_mal * (Bg - Ag))[:2]) == [10, 11] and (Ag + t_mal * (Bg - Ag))[2] == 19 and 23 - 7 == 16,
     "gemela, «si se obtuvo (10, 11)»: t = (23 − 7)/4 = 4 mezcla A y B; A + 4 AB = (10, 11, 19) tiene z = 19 y no 23")
claves_completas = {r["clave"].replace(" ", "") for r in probs.values()}
V.ok("12|14" not in claves_completas and "4|11" in claves_completas and clave_de_algun_oficial(14) == [],
     "gemela: la respuesta (12, 14) no repite la clave de ningún oficial (la del oficial, 4 | 11, es otra)")

# 3.2 Variación: A(2, 1, −1), B(5, 1, 3); C(p, 1, 19) y D(p, 3, 19)
Av, Bv = M([2, 1, -1]), M([5, 1, 3])
tv = sp.Symbol("tv", real=True)
Cv = M([p, 1, 19])
sol_v = sp.solve([sp.Eq((Av + tv * (Bv - Av))[i], Cv[i]) for i in range(3)], [tv, p], dict=True)
Dv = M([p, 3, 19])
sol_d = sp.solve([sp.Eq((Av + tv * (Bv - Av))[i], Dv[i]) for i in range(3)], [tv, p], dict=True)
V.ok(list(Bv - Av) == [3, 0, 4] and sol_v == [{tv: 5, p: 17}] and sol_d == [],
     "variación: AB = (3, 0, 4); C(p, 1, 19) está en la recta si y solo si t = 5, p = 17; D(p, 3, 19) no está para ningún p",
     en=("respuestas:variacion", "(5 - 2,\\ 1 - 1,\\ 3 - (-1))"))
V.ok(list(Cv - Av) == [p - 2, 1 - 1, 19 + 1] and sol_v[0][tv] == 5,
     "variación (1): AC = (p − 2, 1 − 1, 19 + 1) = (p − 2, 0, 20) = t (3, 0, 4) y t = 5",
     en=("respuestas:variacion", "(p - 2,\\ 1 - 1,\\ 19 - (-1))"))
V.ok(list(Cv - Av) == [p - 2, 0, 20] and list(Dv - Av) == [p - 2, 2, 20] and list(5 * (Bv - Av)) == [15, 0, 20],
     "variación: los segundos eslabones, AC = (p − 2, 0, 20) = t (3, 0, 4) y AD = (p − 2, 2, 20) = t (3, 0, 4), con 20 = 4·5 y 15 = 3·5",
     en=[("respuestas:variacion", "= (p - 2, 0, 20) = t"), ("respuestas:variacion", "= (p - 2, 2, 20) = t")])
V.ok(list(Av + 5 * (Bv - Av)) == [17, 1, 19] and colineales(Av, Bv, M([17, 1, 19])),
     "variación (1): C = (17, 1, 19) está en la recta AB")
V.ok(sol_d == [] and (Av + tv * (Bv - Av))[1] == 1 and list(Dv - Av) == [p - 2, 3 - 1, 19 + 1],
     "variación (2): todos los puntos de la recta AB tienen y = 1; D(p, 3, 19) no pertenece para ningún p (AD = (p − 2, 2, 20))",
     en=("respuestas:variacion", "(p - 2,\\ 3 - 1,\\ 19 - (-1))"))
AD = Dv - Av
V.ok(sp.expand((tv * (Bv - Av))[1]) == 0 and AD[1] == 2 and AD[1] != (tv * (Bv - Av))[1],
     "variación (2): la segunda componente de t·AB es 0·t = 0 para todo t, y la de AD = D − A es 2, distinta de 0 para todo t",
     en=("respuestas:variacion", "Segunda componente"))
V.confirmar("respuestas:variacion", "t", 5)
V.confirmar("respuestas:variacion", "p", 17)
V.ok(clave_de_algun_oficial(17) == [] and casilla_de_algun_oficial(17) == [], "variación: la respuesta p = 17 no repite la clave de ningún oficial")

# 3.3 Transferencia: ℓ por A(3, 1, 2) y B(5, 2, 6)
At, Bt = M([3, 1, 2]), M([5, 2, 6])
tt = sp.Symbol("tt", real=True)
Pl = At + tt * (Bt - At)
t1 = sp.solve(sp.Eq(Pl[2], 0), tt)
t2 = sp.solve(sp.Eq(Pl[0], Pl[1]), tt)
V.ok(list(Bt - At) == [2, 1, 4] and list(Pl) == [3 + 2 * tt, 1 + tt, 2 + 4 * tt]
     and t1 == [R(-1, 2)] and list(Pl.subs(tt, t1[0])) == [2, R(1, 2), 0]
     and t2 == [-2] and list(Pl.subs(tt, t2[0])) == [-1, -1, -6],
     "transferencia: ℓ(t) = (3 + 2t, 1 + t, 2 + 4t); z = 0 en t = −1/2 → (2, 1/2, 0); x = y en t = −2 → (−1, −1, −6)",
     en=("respuestas:transferencia", "(5 - 3,\\ 2 - 1,\\ 6 - 2)"))
V.ok(list(Pl) == [3 + 2 * tt, 1 + tt, 2 + 4 * tt],
     "transferencia: P(t) = A + t AB = (3 + 2t, 1 + t, 2 + 4t)",
     en=("respuestas:transferencia", "(3 + 2t,\\ 1 + t,\\ 2 + 4t)"))
V.ok(sp.solve(sp.Eq(2 + 4 * tt, 0), tt) == [R(-1, 2)] and 3 + 2 * R(-1, 2) == 2 and 1 + R(-1, 2) == R(1, 2),
     "transferencia (1): z = 0 da 2 + 4t = 0, t = −1/2, y las otras coordenadas son 2 y 1/2",
     en=("respuestas:transferencia", "$z = 0$: $2 + 4t = 0$"))
V.ok(sp.solve(sp.Eq(3 + 2 * tt, 1 + tt), tt) == [-2] and 3 + 2 * (-2) == -1 and 1 + (-2) == -1 and 2 + 4 * (-2) == -6,
     "transferencia (2): x = y da 3 + 2t = 1 + t, t = −2, y el punto es (−1, −1, −6)",
     en=("respuestas:transferencia", "$x = y$: $3 + 2t = 1 + t$"))
V.confirmar("respuestas:transferencia", "t", R(-1, 2))
V.confirmar("respuestas:transferencia", "t", -2)
V.ok(Pl.subs(tt, R(1, 2))[2] == 4 and list(Pl.subs(tt, R(1, 2))[:2]) == [4, R(3, 2)],
     "transferencia, «si se obtuvo (4, 3/2)»: t = +1/2 da (4, 3/2, 4), con z = 4 y no 0")
V.ok("2|1/2|-1|-1|-6" not in claves_completas and "2|\\dfrac{1}{2}|-1|-1|-6" not in claves_completas,
     "transferencia: la respuesta de cinco casillas (2, 1/2, −1, −1, −6) no es la clave de ningún oficial")

# 3.4 Combinada (VEC.PARAL + CAL.EXTR): punto de la recta AB más cercano a Q(2, −1, 1)
EC = "respuestas:combinada"
Qc = M([2, -1, 1])
tc = sp.Symbol("tc", real=True)
Pc = A + tc * AB
fc = sp.expand((Pc - Qc).dot(Pc - Qc))
V.ok(list(AB) == [1, 3, 2] and list(Pc) == [1 + tc, 2 + 3 * tc, 4 + 2 * tc],
     "combinada (1): AB = (1, 3, 2) y P(t) = A + t AB = (1 + t, 2 + 3t, 4 + 2t)",
     en=[(EC, r"(1) \M{\overrightarrow{\mathrm{AB}} = (2 - 1,\ 5 - 2,\ 6 - 4)"),
         (EC, r"\mathrm{P}(t) = \mathrm{A} + t\,\overrightarrow{\mathrm{AB}} = (1 + t,\ 2 + 3t,\ 4 + 2t)")])
V.ok(list(Pc - Qc) == [tc - 1, 3 * tc + 3, 2 * tc + 3]
     and sp.expand((1 + tc - 2) ** 2 + (2 + 3 * tc + 1) ** 2 + (4 + 2 * tc - 1) ** 2) == fc,
     "combinada (1): P − Q = (1 + t − 2, 2 + 3t + 1, 4 + 2t − 1) = (t − 1, 3t + 3, 2t + 3)",
     en=[(EC, r"\Ini{\lvert\mathrm{PQ}\rvert^2}{= (1 + t - 2)^2 + (2 + 3t + 1)^2 + (4 + 2t - 1)^2}")])
V.ok(sp.expand((tc - 1) ** 2 + (3 * tc + 3) ** 2 + (2 * tc + 3) ** 2) == fc,
     "combinada (1): (t − 1)² + (3t + 3)² + (2t + 3)² = |PQ|²",
     en=[(EC, r"\Sig{= (t - 1)^2 + (3t + 3)^2 + (2t + 3)^2}")])
V.ok(sp.expand((tc - 1) ** 2) == tc**2 - 2 * tc + 1 and sp.expand((3 * tc + 3) ** 2) == 9 * tc**2 + 18 * tc + 9
     and sp.expand((2 * tc + 3) ** 2) == 4 * tc**2 + 12 * tc + 9
     and sp.expand((tc**2 - 2 * tc + 1) + (9 * tc**2 + 18 * tc + 9) + (4 * tc**2 + 12 * tc + 9)) == 14 * tc**2 + 28 * tc + 19 == fc,
     "combinada (1): |PQ|² = 14t² + 28t + 19, con los tres cuadrados desarrollados",
     en=[(EC, r"\Sig{= t^2 - 2t + 1 + 9t^2 + 18t + 9 + 4t^2 + 12t + 9}"),
         (EC, r"\Sig{= 14t^2 + 28t + 19}")])
dfc = sp.diff(fc, tc)
puntos_c = [R(k, 4) for k in range(-40, 41)]
V.ok(dfc == 28 * tc + 28 and sp.expand(28 * (tc + 1)) == dfc and sp.solve(dfc, tc) == [-1] and sp.diff(fc, tc, 2) == 28,
     "combinada (2): f(t) = 14t² + 28t + 19 tiene f'(t) = 28t + 28 = 28 (t + 1), único crítico t = −1, y f'' = 28 > 0",
     en=[(EC, r"(2) Sea $f(t) = 14t^2 + 28t + 19$")])
V.ok(all(dfc.subs(tc, s) < 0 for s in puntos_c if s < -1) and all(dfc.subs(tc, s) > 0 for s in puntos_c if s > -1)
     and sp.expand(fc - 5 - 14 * (tc + 1) ** 2) == 0 and all(fc.subs(tc, s) >= 5 for s in puntos_c),
     "combinada (2): f' < 0 si t < −1 y f' > 0 si t > −1; mínimo global f(−1) = 5 (f = 14 (t + 1)² + 5 ≥ 5, 81 puntos de prueba)",
     en=[(EC, r"$f' < 0$ si $t < -1$ y $f' > 0$ si $t > -1$")])
V.ok(all(sp.sqrt(fc.subs(tc, s)) >= sp.sqrt(5) for s in puntos_c) and sp.sqrt(fc.subs(tc, -1)) == sp.sqrt(5)
     and all(sp.sqrt(u1) < sp.sqrt(u2) for u1, u2 in [(0, 1), (2, 5), (5, 19)]),
     "combinada (2): |PQ| = √f(t) es mínima donde lo es f: √f(t) ≥ √5 = √f(−1) en 81 puntos y la raíz es creciente",
     en=[(EC, r"$\lvert\mathrm{PQ}\rvert = \sqrt{f(t)}$ y la raíz cuadrada es creciente")])
Pmin = Pc.subs(tc, -1)
V.ok(list(Pmin) == [0, -1, 2] and list(M([1 - 1, 2 - 3, 4 - 2])) == [0, -1, 2] and colineales(A, B, Pmin),
     "combinada (2): P(−1) = (0, −1, 2), que está en la recta AB",
     en=[(EC, r"\mathrm{P}(-1) = (1 - 1,\ 2 - 3,\ 4 - 2) = (0, -1, 2)")])
V.ok(fc.subs(tc, -1) == 14 - 28 + 19 == 5,
     "combinada (2): f(−1) = 14 − 28 + 19 = 5; la distancia mínima es √5",
     en=[(EC, r"\M{f(-1) = 14 - 28 + 19 = 5}")])
# Comprobación independiente de (2): proyección de Q sobre la recta y distancia con el producto vectorial
t_proy = (Qc - A).dot(AB) / AB.dot(AB)
dist_cruz2 = (Qc - A).cross(AB).dot((Qc - A).cross(AB)) / AB.dot(AB)
V.ok(t_proy == -1 and dist_cruz2 == 5 and list(A + t_proy * AB) == list(Pmin),
     "combinada, comprobación independiente: t = AQ·AB/|AB|² = −14/14 = −1 y |AQ × AB|²/|AB|² = 70/14 = 5")
PQ = Qc - Pmin
V.ok(list(PQ) == [2, 0, -1] and list(M([2 - 0, -1 + 1, 1 - 2])) == [2, 0, -1],
     "combinada (3): PQ = Q − P = (2 − 0, −1 + 1, 1 − 2) = (2, 0, −1)",
     en=[(EC, r"(3) \M{\overrightarrow{\mathrm{PQ}} = (2 - 0,\ -1 + 1,\ 1 - 2) = (2, 0, -1)}")])
V.ok(PQ.dot(AB) == 2 * 1 + 0 * 3 + (-1) * 2 == 0 and PQ.dot(PQ) == 5 and PQ.dot(PQ) == fc.subs(tc, -1),
     "combinada (3): PQ · AB = 2·1 + 0·3 + (−1)·2 = 0 y |PQ|² = 5 = f(−1)",
     en=[(EC, r"\overrightarrow{\mathrm{PQ}} \cdot \overrightarrow{\mathrm{AB}} = 2 \cdot 1 + 0 \cdot 3 + (-1) \cdot 2 = 0"),
         (EC, r"\M{\lvert\overrightarrow{\mathrm{PQ}}\rvert = \sqrt{4 + 0 + 1} = \sqrt{5}}")])
V.ok(sp.expand(dfc - 2 * (Pc - Qc).dot(AB)) == 0
     and sp.expand((tc - 1) + 3 * (3 * tc + 3) + 2 * (2 * tc + 3)) == 14 * tc + 14 == sp.expand(14 * (tc + 1))
     and sp.expand(2 * ((tc - 1) + 3 * (3 * tc + 3) + 2 * (2 * tc + 3))) == 28 * tc + 28
     and sp.solve((Pc - Qc).dot(AB), tc) == [-1],
     "combinada: f'(t) = 2 (P − Q) · AB = 28 (t + 1): f' = 0 equivale a P − Q ⟂ AB (el crítico es el pie de la perpendicular)",
     en=[(EC, r"El resultado de (3) no es casual:"),
         (EC, r"\Ini{(\mathrm{P} - \mathrm{Q}) \cdot \overrightarrow{\mathrm{AB}}}{= (t - 1) + 3(3t + 3) + 2(2t + 3)}"),
         (EC, r"\Sig{= 14\,(t + 1)}"),
         (EC, r"\M{f'(t) = 2 \cdot 14\,(t + 1) = 28\,(t + 1)}")])
# «Si se obtuvo √19»: A (t = 0) no es el punto más cercano
AQ = Qc - A
V.ok(fc.subs(tc, 0) == 19 and dfc.subs(tc, 0) == 28 and list(AQ) == [1, -3, -3] and AQ.dot(AB) == -14 and 19 > 5,
     "combinada, «si se obtuvo √19»: f(0) = 19, f'(0) = 28 ≠ 0 y AQ · AB = −14 ≠ 0, de modo que A no es el punto más cercano")
V.ok(clave_de_algun_oficial(sp.sqrt(5)) == [] and casilla_de_algun_oficial(sp.sqrt(5)) == [] and "0|-1|2" not in claves_completas,
     "combinada: la distancia mínima √5 no es casilla de ningún oficial y el punto (0, −1, 2) no es la clave de ninguno")

# 3.5 Inversa: puntos de la recta AB a distancia 2√14 de A
EI = "respuestas:inversa"
ti, dd = sp.symbols("ti dd", real=True)
dpos = sp.Symbol("dpos", positive=True)
Ci = A + ti * AB
V.ok(list(AB) == [1, 3, 2] and AB.dot(AB) == 14 and sp.sqrt(AB.dot(AB)) == sp.sqrt(1 + 9 + 4) == sp.sqrt(14),
     "inversa (1): AB = (1, 3, 2) y |AB| = √(1 + 9 + 4) = √14",
     en=[(EI, r"(1) \M{\overrightarrow{\mathrm{AB}} = (1, 3, 2)}, de módulo")])
V.ok(list(Ci - A) == [ti, 3 * ti, 2 * ti] and sp.expand((Ci - A).dot(Ci - A)) == 14 * ti**2,
     "inversa (1): C = A + t AB, AC = t (1, 3, 2) y |AC|² = 14 t²",
     en=[(EI, r"\M{\mathrm{C} = \mathrm{A} + t\,\overrightarrow{\mathrm{AB}}}, de modo que")])
sol_t = sp.solve(sp.Eq(14 * ti**2, (2 * sp.sqrt(14)) ** 2), ti)
V.ok(sorted(sol_t) == [-2, 2] and sp.sqrt(14 * 2**2) == 2 * sp.sqrt(14) and sp.sqrt(14 * (-2) ** 2) == 2 * sp.sqrt(14),
     "inversa (1): |AC| = |t| √14 = 2√14 ⇔ t² = 4, es decir, |t| = 2 (t = ±2)",
     en=[(EI, r"\lvert\overrightarrow{\mathrm{AC}}\rvert = \lvert t\rvert\,\sqrt{14} = 2\sqrt{14}")])
C_mas, C_menos = A + 2 * AB, A - 2 * AB
V.ok(list(C_mas) == [3, 8, 8] and list(M([1 + 2, 2 + 6, 4 + 4])) == [3, 8, 8] and colineales(A, B, C_mas),
     "inversa (1): t = 2 da C = (1 + 2, 2 + 6, 4 + 4) = (3, 8, 8), alineado con A y B",
     en=[(EI, r"$t = 2$: \M{\mathrm{C} = (1 + 2,")])
V.ok(list(C_menos) == [-1, -4, 0] and list(M([1 - 2, 2 - 6, 4 - 4])) == [-1, -4, 0] and colineales(A, B, C_menos),
     "inversa (1): t = −2 da C = (1 − 2, 2 − 6, 4 − 4) = (−1, −4, 0), alineado con A y B",
     en=[(EI, r"$t = -2$: \M{\mathrm{C} = (1 - 2,")])
V.ok((C_mas - A).dot(C_mas - A) == 56 == (C_menos - A).dot(C_menos - A) == (2 * sp.sqrt(14)) ** 2
     and 2**2 + 6**2 + 4**2 == 56 == (-2) ** 2 + (-6) ** 2 + (-4) ** 2,
     "inversa (1), comprobación: |AC|² = 2² + 6² + 4² = 56 = (−2)² + (−6)² + (−4)² = (2√14)² para los dos puntos",
     en=[(EI, r"Comprobación, para ambos puntos:")])
sol_d = sp.solve(sp.Eq(14 * ti**2, dpos**2), ti)
V.ok(len(sol_d) == 2 and sol_d[0] != sol_d[1] and sp.simplify(sol_d[0] + sol_d[1]) == 0
     and all(sp.simplify(sp.sqrt((A + s_ * AB - A).dot(A + s_ * AB - A)) - dpos) == 0 for s_ in sol_d)
     and sp.solve(sp.Eq(14 * ti**2, 0), ti) == [0],
     "inversa (2): |t| √14 = d da dos valores de t, ±d/√14, y dos puntos distintos si d > 0, simétricos respecto de A; con d = 0 solo t = 0 (el punto A)",
     en=[(EI, r"(2) Con $d \ge 0$:")])
V.ok(sp.solve(sp.Eq(ti * sp.sqrt(14), 2 * sp.sqrt(14)), ti) == [2] and (C_menos - A).dot(AB) < 0 < (C_mas - A).dot(AB)
     and (C_menos - A).dot(C_menos - A) == (C_mas - A).dot(C_mas - A),
     "inversa, «si se obtuvo solo (3, 8, 8)»: t√14 = 2√14 da solo t = 2, pero t = −2 da (−1, −4, 0) a la misma distancia y del lado contrario a B")
V.ok("3|8|8" not in claves_completas and "-1|-4|0" not in claves_completas and "4|11" in claves_completas,
     "inversa: la respuesta de dos puntos (3, 8, 8) y (−1, −4, 0) no repite la clave de ningún oficial (la del oficial, 4 | 11, es otra)")

# =============================================================================================
# 4. Figura (figuras/solucion.tex) y citas
# =============================================================================================
# A: t = 0, B: t = 1, C: t = 3 sobre la recta A + t (1, 3, 2); en el dibujo, P(t) = (4 + 8t, 2 + 3.5t) mm
V.ok([A + tv_ * AB for tv_ in (0, 1, 3)] == [M([1, 2, 4]), M([2, 5, 6]), M([4, 11, 10])]
     and [(4 + 8 * tv_, 2 + R(7, 2) * tv_) for tv_ in (0, 1, 3)] == [(4, 2), (12, R(11, 2)), (28, R(25, 2))],
     "figura: A (t = 0), B (t = 1) y C (t = 3) de la recta, y sus posiciones (4, 2), (12, 5.5), (28, 12.5) mm en el dibujo")
pend = R(7, 2) / 8
V.ok(2 + pend * (-1 - 4) == R(-3, 16) and 2 + pend * (R(67, 2) - 4) == R(477, 32),
     "figura: la recta dibujada pasa por (−1, −0.1875) y (33.5, 14.90625), colineales con los tres puntos")

# Cita a B2023-1-6 (misma idea con vectores del plano): su clave
V.ok(probs["B2023-1-6"]["clave"].startswith("6 |"),
     "cita B2023-1-6: x = 6 y d = (3, 9/2) (clave oficial); la Discusión solo remite al caso de los vectores del plano, sin método ni resultado")

V.fin()
