"""Verificación de R5 · MEXT 2021 · Sección 2 (R2021-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con E y F obtenidos como intersecciones de rectas (geometría de SymPy), no con la fórmula
     de la solución, y con tres triángulos distintos (el resultado depende solo de las razones);
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones con vectores, determinantes y razones de longitudes, que la máquina no interpreta sola;
  3. la Discusión (fórmula con p y q, casos frontera, relación de Ceva, pesos), la Trampa y las citas;
  4. la práctica gemela: misma estructura (C y D interiores a sus lados), respuesta única y limpia, su
     solución y V.clave_ajena con los \\Valor impresos en respuestas.tex;
  5. las coordenadas de la figura.

Uso:  python contenido/reconstrucciones/R2021-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
R = sp.Rational
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cubre(archivo, cond, msg, *fragmentos):
    """Comprobación explícita que cubre los renglones que contienen cada fragmento."""
    return V.ok(cond, msg, en=[(archivo, f) for f in fragmentos])


# =============================================================================================
# Modelo geométrico independiente de las fórmulas de la solución
# =============================================================================================
def dist(P, Q):
    return sp.sqrt(sp.simplify((P - Q).dot(P - Q)))


def pt(punto):
    return sp.Matrix(list(punto.args))


def modelo(O0, A0, B0, rc, rd):
    """Triángulo OAB, C en OA con OC:CA = rc y D en OB con OD:DB = rd. E = AD ∩ BC (rectas de SymPy),
    F = OE ∩ AB. Devuelve todo lo que usan los renglones."""
    O, A, B = (sp.Matrix(p) for p in (O0, A0, B0))
    u, v = A - O, B - O
    C = O + R(rc[0], sum(rc)) * u                  # construcción; sus propiedades se comprueban abajo
    D = O + R(rd[0], sum(rd)) * v
    E = pt(sp.Line(tuple(A), tuple(D)).intersection(sp.Line(tuple(B), tuple(C)))[0])
    F = pt(sp.Line(tuple(O), tuple(E)).intersection(sp.Line(tuple(A), tuple(B)))[0])
    a, b = sp.Matrix.hstack(u, v).solve(E - O)     # OE = a u + b v
    s = (E - A).dot(D - A) / (D - A).dot(D - A)    # E = A + s (D − A)
    t = (E - B).dot(C - B) / (C - B).dot(C - B)    # E = B + t (C − B)
    k = (F - O).dot(E - O) / (E - O).dot(E - O)    # OF = k OE
    r = (F - A).dot(B - A) / (B - A).dot(B - A)    # OF = (1 − r) u + r v
    return dict(O=O, A=A, B=B, u=u, v=v, C=C, D=D, E=E, F=F, a=a, b=b, s=s, t=t, k=k, r=r,
                razon=dist(A, F) / dist(B, F), oc_ca=dist(O, C) / dist(C, A), od_db=dist(O, D) / dist(D, B),
                bd_do=dist(B, D) / dist(D, O), af_fb=dist(A, F) / dist(F, B), rc=rc, rd=rd)


TRIANGULOS = [((0, 0), (5, 1), (2, 7)), ((1, 2), (7, 3), (2, 9)), ((-3, 1), (4, -2), (0, 7))]
M = [modelo(*tri, (2, 1), (3, 2)) for tri in TRIANGULOS]        # el problema
M0 = M[0]
todos = lambda f: all(f(m) for m in M)                          # noqa: E731

# ---- datos del enunciado: C y D están en los lados con las razones dadas
V.ok(todos(lambda m: sp.Segment(tuple(m["O"]), tuple(m["A"])).contains(sp.Point(*m["C"])) and m["oc_ca"] == 2
           and sp.Segment(tuple(m["O"]), tuple(m["B"])).contains(sp.Point(*m["D"])) and m["od_db"] == R(3, 2)),
     "C está en el lado OA con OC : CA = 2 : 1 y D en el lado OB con OD : DB = 3 : 2 (tres triángulos)")
V.ok(todos(lambda m: sp.Matrix.hstack(m["u"], m["v"]).det() != 0),
     "O, A y B no están alineados: u = OA y v = OB no son paralelos (tres triángulos)")
V.ok(todos(lambda m: sp.Point(*m["E"]) in sp.Line(tuple(m["A"]), tuple(m["D"])) and
           sp.Point(*m["E"]) in sp.Line(tuple(m["B"]), tuple(m["C"]))
           and sp.Segment(tuple(m["A"]), tuple(m["B"])).contains(sp.Point(*m["F"]))),
     "E está en AD y en BC; F está en la recta OE y dentro del lado AB (tres triángulos)")

# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
cubre("solucion", todos(lambda m: m["C"] - m["O"] == R(2, 3) * m["u"] and m["D"] - m["O"] == R(3, 5) * m["v"]),
      "OC = (2/3) u y OD = (3/5) v, con OC : CA = 2 : 1 y OD : DB = 3 : 2",
      r"\overrightarrow{\mathrm{OC}}=\dfrac{2}{3}\,\vec{u}")
s_, t_ = sp.symbols("s_ t_")
cubre("solucion", todos(lambda m: sp.expand(m["A"] + s_ * (m["D"] - m["A"]) - m["O"]
                                           - ((1 - s_) * m["u"] + s_ * (m["D"] - m["O"]))) == sp.zeros(2, 1)),
      "recta AD: OE = (1 − s) u + s OD, con s real (misma recta que A + s (D − A))",
      r"(1-s)\,\vec{u}+s\,\overrightarrow{\mathrm{OD}}")
cubre("solucion", todos(lambda m: sp.expand((1 - s_) * m["u"] + s_ * (m["D"] - m["O"])
                                           - ((1 - s_) * m["u"] + R(3) * s_ / 5 * m["v"])) == sp.zeros(2, 1)),
      "OD = (3/5) v: OE = (1 − s) u + (3s/5) v",
      r"(1-s)\,\vec{u}+\dfrac{3s}{5}\,\vec{v}")
cubre("solucion", todos(lambda m: sp.expand(m["B"] + t_ * (m["C"] - m["B"]) - m["O"]
                                           - ((1 - t_) * m["v"] + t_ * (m["C"] - m["O"]))) == sp.zeros(2, 1)),
      "recta BC: OE = (1 − t) v + t OC, con t real",
      r"(1-t)\,\vec{v}+t\,\overrightarrow{\mathrm{OC}}")
cubre("solucion", todos(lambda m: sp.expand((1 - t_) * m["v"] + t_ * (m["C"] - m["O"])
                                           - (R(2) * t_ / 3 * m["u"] + (1 - t_) * m["v"])) == sp.zeros(2, 1)),
      "OC = (2/3) u: OE = (2t/3) u + (1 − t) v",
      r"\dfrac{2t}{3}\,\vec{u}+(1-t)\,\vec{v}")
# Igualar coeficientes: la diferencia de las dos expresiones es e1·u + e2·v; con u y v independientes se anula
# si y solo si e1 = e2 = 0, y ese sistema tiene una única solución.
e1, e2 = (1 - s_) - R(2) * t_ / 3, R(3) * s_ / 5 - (1 - t_)
sist = sp.solve([e1, e2], [s_, t_], dict=True)
cubre("solucion", todos(lambda m: sp.expand(((1 - s_) * m["u"] + R(3) * s_ / 5 * m["v"])
                                           - (R(2) * t_ / 3 * m["u"] + (1 - t_) * m["v"])
                                           - (e1 * m["u"] + e2 * m["v"])) == sp.zeros(2, 1)
                        and sp.Matrix.hstack(m["u"], m["v"]).nullspace() == [])
      and sist == [{s_: R(5, 9), t_: R(2, 3)}],
      "la diferencia de las dos expresiones de OE es e1·u + e2·v; con u y v independientes e1 = e2 = 0, es decir "
      "1 − s = 2t/3 y 3s/5 = 1 − t, y ese sistema tiene la única solución s = 5/9, t = 2/3",
      r"1-s=\dfrac{2t}{3}")
det_sis = sp.Matrix([[1, R(2, 3)], [R(3, 5), 1]]).det()
cubre("solucion", det_sis == 1 - R(2, 3) * R(3, 5) == R(3, 5) and sp.Matrix([[1, R(2, 3)], [R(3, 5), 1]]).det() != 0
      and todos(lambda m: sp.Matrix.hstack(m["D"] - m["A"], m["C"] - m["B"]).det() != 0),
      "determinante del sistema 1·1 − (2/3)(3/5) = 3/5 ≠ 0, y las rectas AD y BC no son paralelas (tres triángulos)",
      r"\begin{vmatrix}1&\frac{2}{3}")
V.confirmar("solucion", "s", M0["s"])
V.confirmar("solucion", "t", M0["t"])
V.ok(todos(lambda m: m["s"] == R(5, 9) and m["t"] == R(2, 3)),
     "los parámetros de E sobre AD y sobre BC (intersección de rectas de SymPy) son s = 5/9 y t = 2/3 en los tres triángulos")
cubre("solucion", todos(lambda m: m["E"] - m["O"] == (1 - R(5, 9)) * m["u"] + R(3, 5) * R(5, 9) * m["v"]),
      "con s = 5/9 en la recta AD: OE = (1 − 5/9) u + (3/5)(5/9) v",
      r"\left(1-\dfrac{5}{9}\right)\vec{u}")
cubre("solucion", todos(lambda m: m["E"] - m["O"] == R(4, 9) * m["u"] + R(1, 3) * m["v"]
                        and m["E"] - m["O"] == R(2, 3) * R(2, 3) * m["u"] + (1 - R(2, 3)) * m["v"]),
      "OE = (4/9) u + (1/3) v, y la recta BC con t = 2/3 da los mismos coeficientes (tres triángulos)",
      r"\dfrac{4}{9}\,\vec{u}+\dfrac{1}{3}\,\vec{v}")
V.confirmar("solucion", "a", M0["a"])
V.confirmar("solucion", "b", M0["b"])
V.ok(todos(lambda m: (m["a"], m["b"]) == (R(4, 9), R(1, 3))
           and 0 < m["a"] and 0 < m["b"] and m["a"] + m["b"] == R(7, 9) < 1),
     "E: a = 4/9 y b = 1/3 son positivos y suman 7/9 < 1: E es interior al triángulo OAB (tres triángulos)",
     en=("solucion", r"\dfrac{4}{9}>0,\quad\dfrac{1}{3}>0"))

# ---- Parte (2)
cubre("solucion", todos(lambda m: m["E"] != m["O"] and m["F"] - m["O"] == m["k"] * (m["E"] - m["O"])
                        and m["k"] == R(9, 7)
                        and sp.expand(m["k"] * (R(4, 9) * m["u"] + R(1, 3) * m["v"]) - (R(4, 9) * m["k"] * m["u"]
                                                                                       + m["k"] / 3 * m["v"])) == sp.zeros(2, 1)),
      "F está en la recta OE (OE ≠ 0): OF = k·OE = (4k/9) u + (k/3) v, con k = 9/7 en los tres triángulos",
      r"\overrightarrow{\mathrm{OF}}=k\,\overrightarrow{\mathrm{OE}}=\dfrac{4k}{9}")
k_, r_ = sp.symbols("k_ r_")
sist2 = sp.solve([R(4, 9) * k_ - (1 - r_), k_ / 3 - r_], [k_, r_], dict=True)
cubre("solucion", todos(lambda m: m["F"] - m["O"] == (1 - R(3, 7)) * m["u"] + R(3, 7) * m["v"]
                        and m["F"] - m["O"] == m["u"] + R(3, 7) * (m["v"] - m["u"]))
      and sist2 == [{k_: R(9, 7), r_: R(3, 7)}],
      "F en AB: OF = (1 − r) u + r v; igualar con (4k/9) u + (k/3) v da 4k/9 = 1 − r y k/3 = r, de solución única k = 9/7, r = 3/7",
      r"(1-r)\,\vec{u}+r\,\vec{v},\qquad\dfrac{4k}{9}=1-r")
V.confirmar("solucion", "k", M0["k"])
V.confirmar("solucion", "r", M0["r"])
V.ok(todos(lambda m: m["k"] == R(9, 7) and m["r"] == R(3, 7) == m["k"] / 3),
     "k = 9/7 y r = k/3 = 3/7 (intersección de rectas de SymPy) en los tres triángulos")
V.ok(R(4, 9) * R(9, 7) + R(1, 3) * R(9, 7) == R(7, 9) * R(9, 7) == 1,
     "los coeficientes de OF suman 1: 4k/9 + k/3 = 7k/9 = 1 con k = 9/7",
     en=("solucion", r"\dfrac{4k}{9}+\dfrac{k}{3}=\dfrac{7k}{9}=1"))
cubre("solucion", todos(lambda m: m["F"] - m["O"] == R(4, 7) * m["u"] + R(3, 7) * m["v"]),
      "OF = (9/7)·((4/9) u + (1/3) v) = (4/7) u + (3/7) v",
      r"\dfrac{4}{7}\,\vec{u}+\dfrac{3}{7}\,\vec{v}")
cubre("solucion", todos(lambda m: m["F"] - m["A"] == R(3, 7) * (m["B"] - m["A"]) and m["B"] - m["F"] == R(4, 7) * (m["B"] - m["A"])
                        and 0 < R(3, 7) < 1),
      "AF = (3/7) AB y FB = (4/7) AB, con 0 < 3/7 < 1: F cae dentro del lado AB",
      r"\overrightarrow{\mathrm{AF}}=r\,\overrightarrow{\mathrm{AB}}")
cubre("solucion", todos(lambda m: m["razon"] == R(3, 4) == R(3, 7) / (1 - R(3, 7)) and m["af_fb"] == R(3, 4)),
      "AF/BF = r/(1 − r) = (3/7)/(4/7) = 3/4, con las longitudes calculadas por distancia (tres triángulos)",
      r"\dfrac{\mathrm{AF}}{\mathrm{BF}}=\dfrac{r}{1-r}")
V.clave([M0["a"], M0["b"], M0["razon"]])
V.ok(todos(lambda m: (m["a"], m["b"], m["razon"]) == (R(4, 9), R(1, 3), R(3, 4))),
     "la clave no depende del triángulo: los tres triángulos dan (4/9, 1/3, 3/4)")
V.ok(todos(lambda m: m["razon"] == m["af_fb"] and m["razon"] != 1 and 1 / m["razon"] != m["razon"]),
     "casilla 3: AF/BF y AF/FB son la misma razón (FB = BF, longitudes calculadas por distancia) y valen 3/4 ≠ 1, "
     "así que el orden de los segmentos importa: su inverso 4/3 es otro valor (tres triángulos)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización con OC = p·OA y OD = q·OB
p, q = sp.symbols("p q", positive=True)
sp_, tp_ = sp.symbols("sp_ tp_")
sol_g = sp.solve([(1 - sp_) - p * tp_, q * sp_ - (1 - tp_)], [sp_, tp_], dict=True)[0]
den = 1 - p * q
V.ok(sp.simplify(sol_g[sp_] - (1 - p) / den) == 0 and sp.simplify(sol_g[tp_] - (1 - q) / den) == 0,
     "generalización: las ecuaciones 1 − s = p t y q s = 1 − t dan s = (1 − p)/(1 − pq) y t = (1 − q)/(1 − pq)",
     en=("solucion", r"s=\dfrac{1-p}{1-pq}"))
V.ok(sp.Matrix([[1, p], [q, 1]]).det() == den and sp.expand(den - ((1 - p) + p * (1 - q))) == 0
     and all(1 - R(i, 10) * R(j, 10) > 0 for i in range(1, 10) for j in range(1, 10)),
     "generalización: el determinante es 1 − pq = (1 − p) + p(1 − q), positivo si 0 < p, q < 1 (y en la cuadrícula de prueba)",
     en=("solucion", r"\begin{vmatrix}1&p\\q&1\end{vmatrix}"))
a_g = sp.simplify(1 - sol_g[sp_])
b_g = sp.simplify(q * sol_g[sp_])
V.ok(sp.simplify(a_g - p * (1 - q) / den) == 0 and sp.simplify(b_g - q * (1 - p) / den) == 0
     and sp.simplify(p * sol_g[tp_] - a_g) == 0 and sp.simplify((1 - sol_g[tp_]) - b_g) == 0,
     "generalización: a = 1 − s = p t = p(1 − q)/(1 − pq) y b = q s = 1 − t = q(1 − p)/(1 − pq)",
     en=("solucion", r"a=\dfrac{p\,(1-q)}{1-pq}"))


def razon_general(pv, qv):
    """AF/BF para OC = pv·OA y OD = qv·OB, con E y F por intersección de rectas (tres triángulos)."""
    out = []
    for tri in TRIANGULOS:
        O, A, B = (sp.Matrix(x) for x in tri)
        C, D = O + pv * (A - O), O + qv * (B - O)
        E = pt(sp.Line(tuple(A), tuple(D)).intersection(sp.Line(tuple(B), tuple(C)))[0])
        F = pt(sp.Line(tuple(O), tuple(E)).intersection(sp.Line(tuple(A), tuple(B)))[0])
        out.append(sp.simplify(dist(A, F) / dist(B, F)))
    return out


casos = [(R(2, 3), R(3, 5)), (R(1, 3), R(1, 4)), (R(4, 5), R(1, 7)), (R(1, 2), R(1, 2)), (R(5, 7), R(2, 3))]
b_a = sp.simplify(b_g / a_g)
V.ok(sp.simplify(b_a - q * (1 - p) / (p * (1 - q))) == 0
     and sp.simplify((b_g / (a_g + b_g)) / (1 - b_g / (a_g + b_g)) - b_a) == 0
     and all(razon_general(pv, qv) == [b_a.subs({p: pv, q: qv})] * 3 for pv, qv in casos),
     "generalización: con r = b/(a + b), r/(1 − r) = b/a = q(1 − p)/(p(1 − q)); coincide con la intersección de rectas "
     "en cinco pares (p, q) y tres triángulos",
     en=("solucion", r"\dfrac{\mathrm{AF}}{\mathrm{BF}}=\dfrac{b}{a}=\dfrac{q\,(1-p)}{p\,(1-q)}"))
sub = {p: R(2, 3), q: R(3, 5)}
V.ok((a_g.subs(sub), b_g.subs(sub), b_a.subs(sub)) == (R(4, 9), R(1, 3), R(3, 4)),
     "generalización: con p = 2/3 y q = 3/5 salen a = 4/9, b = 1/3 y AF/BF = 3/4",
     en=("solucion", r"\M{a=\dfrac{4}{9},\quad b=\dfrac{1}{3},\quad\dfrac{\mathrm{AF}}{\mathrm{BF}}"))
# casos frontera
Pf = [sp.Matrix(x) for x in TRIANGULOS[0]]
Of, Af, Bf = Pf
# con p = q = 1 se construyen C y D desde p y q; el sistema 1 − s = p t, q s = 1 − t queda con un parámetro libre
C1, D1 = Of + 1 * (Af - Of), Of + 1 * (Bf - Of)
recta_AD1, recta_BC1 = sp.Line(tuple(Af), tuple(D1)), sp.Line(tuple(Bf), tuple(C1))
sist_1 = sp.solve([(1 - sp_) - 1 * tp_, 1 * sp_ - (1 - tp_)], [sp_, tp_], dict=True)
puntos_comunes = [Af + sv * (D1 - Af) for sv in (R(1, 4), R(1, 2), R(3, 2))]
V.ok(C1 == Af and D1 == Bf and recta_AD1.equals(recta_BC1)
     and sp.Matrix([[1, p], [q, 1]]).det().subs({p: 1, q: 1}) == 0
     and len(sist_1) == 1 and set(sist_1[0]) == {sp_} and sp.simplify(sist_1[0][sp_] - (1 - tp_)) == 0
     and len(set(tuple(P0) for P0 in puntos_comunes)) == 3
     and all(sp.Point(*P0) in recta_AD1 and sp.Point(*P0) in recta_BC1 for P0 in puntos_comunes),
     "frontera p = q = 1: C = O + 1·OA = A y D = O + 1·OB = B; las rectas AD y BC coinciden (la recta AB), el "
     "determinante 1 − pq se anula y el sistema 1 − s = t, s = 1 − t deja t libre (s = 1 − t): infinitos puntos "
     "comunes, E no queda determinado")
C2 = Of + 2 * (Af - Of)
D2 = Of + R(1, 2) * (Bf - Of)
V.ok((p * q).subs({p: 2, q: R(1, 2)}) == 1
     and sp.Line(tuple(Af), tuple(D2)).is_parallel(sp.Line(tuple(Bf), tuple(C2)))
     and not sp.Line(tuple(Af), tuple(D2)).equals(sp.Line(tuple(Bf), tuple(C2)))
     and sp.Line(tuple(Af), tuple(D2)).intersection(sp.Line(tuple(Bf), tuple(C2))) == []
     and sp.Matrix([[1, p], [q, 1]]).det().subs({p: 2, q: R(1, 2)}) == 0
     and sp.solve([(1 - sp_) - 2 * tp_, R(1, 2) * sp_ - (1 - tp_)], [sp_, tp_], dict=True) == [],
     "frontera pq = 1 (p = 2, q = 1/2): AD y BC son paralelas y distintas, sin punto común (determinante 0)")
# Regla de «Lo que te llevas»: AD y BC se cortan en un único punto si y solo si pq ≠ 1. Con pq ≠ 1 el determinante
# 1 − pq no se anula (solución única, arriba); con pq = 1 (q = 1/p) el sistema no tiene solución salvo p = 1, en
# que tiene infinitas: en ningún caso hay un único punto común.
pl = sp.Symbol("pl", nonzero=True)
# con q = 1/p, la combinación (1.ª ecuación) + p·(2.ª ecuación) elimina s y t y deja la constante 1 − p
comb = sp.expand(((1 - sp_) - pl * tp_) + pl * (sp_ / pl - (1 - tp_)))
V.ok(sp.simplify(sp.Matrix([[1, pl], [1 / pl, 1]]).det()) == 0 and comb == 1 - pl
     and all(sp.solve([(1 - sp_) - pv * tp_, sp_ / pv - (1 - tp_)], [sp_, tp_], dict=True) == []
             for pv in (R(-2), R(1, 3), R(2), R(5, 2))),
     "regla «punto único si y solo si pq ≠ 1»: con q = 1/p el determinante se anula y las ecuaciones combinadas dan "
     "0 = 1 − p, sin solución si p ≠ 1 (comprobado también con p = −2, 1/3, 2 y 5/2); con p = q = 1 hay infinitas "
     "(abajo); con pq ≠ 1 el determinante 1 − pq no se anula y la solución es única")
# Signos de a y b en OE = a u + b v: F está dentro del lado AB si y solo si a·b > 0, y entonces AF/BF = b/a; con
# a·b < 0, F queda fuera del lado y la razón de longitudes es |b/a| ≠ b/a.
ua, vb = Af - Of, Bf - Of


def corte_AB(av, bv):
    """F = (recta OE) ∩ (recta AB) para OE = av·u + bv·v, por intersección de rectas de SymPy."""
    Ev = Of + av * ua + bv * vb
    return pt(sp.Line(tuple(Of), tuple(Ev)).intersection(sp.Line(tuple(Af), tuple(Bf)))[0])


seg_AB = sp.Segment(tuple(Af), tuple(Bf))
pos = [(R(1, 5), R(1, 2)), (R(3, 4), R(1, 6)), (R(1, 3), R(1, 3))]
neg = [(R(-1, 3), R(-1, 3)), (R(-1, 5), R(-2, 5)), (R(-3, 2), R(-1, 4))]
mixtos = [(R(6), R(-3)), (R(-1, 2), R(1, 4)), (R(1, 3), R(-2))]
ok_signos = all(seg_AB.contains(sp.Point(*corte_AB(av, bv)))
                and sp.simplify(dist(Af, corte_AB(av, bv)) / dist(Bf, corte_AB(av, bv)) - bv / av) == 0
                for av, bv in pos + neg)
ok_neg = all(av < 0 and bv < 0 for av, bv in neg) and \
    sp.simplify(dist(Af, corte_AB(R(-1, 3), R(-1, 3))) / dist(Bf, corte_AB(R(-1, 3), R(-1, 3)))) == 1 and \
    sp.simplify(dist(Af, corte_AB(R(-1, 5), R(-2, 5))) / dist(Bf, corte_AB(R(-1, 5), R(-2, 5)))) == 2
ok_mixtos = all(av * bv < 0 and not seg_AB.contains(sp.Point(*corte_AB(av, bv)))
                and sp.simplify(dist(Af, corte_AB(av, bv)) / dist(Bf, corte_AB(av, bv)) - abs(bv / av)) == 0
                and bv / av < 0
                for av, bv in mixtos)
av, bv = a_g.subs({p: R(3, 2), q: R(3, 5)}), b_g.subs({p: R(3, 2), q: R(3, 5)})   # caso del método general
fuera = (av, bv) == (6, -3) and not seg_AB.contains(sp.Point(*corte_AB(av, bv)))
# Prueba general con a, b simbólicos: F = (a u + b v)/(a + b), es decir r = b/(a + b); 0 < r < 1 equivale a a·b > 0.
a_y, b_y = sp.symbols("a_y b_y", nonzero=True)
r_y = b_y / (a_y + b_y)
ok_ab = all((0 < r_y.subs({a_y: x1, b_y: y1}) < 1) == (x1 * y1 > 0)
            for x1 in (R(-3), R(-1, 2), R(1, 3), R(2)) for y1 in (R(-5, 2), R(-1, 3), R(1, 4), R(3))
            if x1 + y1 != 0) and sp.simplify(r_y / (1 - r_y) - b_y / a_y) == 0
# a + b = 0 con a simbólico no nulo: OE = a u − a v. Su dirección es paralela a AB = v − u para todo a, y
# OF = k·OE = (1 − r) u + r v exige k a = 1 − r y −k a = r, que suman 0 = 1: no hay F.
a_s, k_s, r_s = sp.symbols("a_s k_s r_s")
dir_OE = a_s * ua - a_s * vb
paralela = sp.simplify(sp.Matrix.hstack(dir_OE, vb - ua).det()) == 0 \
    and sp.Matrix.hstack(ua, vb).det() != 0 \
    and sp.solve([k_s * a_s - (1 - r_s), -k_s * a_s - r_s], [k_s, r_s], dict=True) == []
V.ok(ok_signos and ok_neg and ok_ab,
     "la regla AF/BF = b/a vale cuando a·b > 0: F cae dentro de AB y AF/BF = b/a con a, b > 0 (tres pares) y con "
     "a, b < 0 (tres pares; a = b = −1/3 da 1 y a = −1/5, b = −2/5 da 2); con a, b simbólicos r = b/(a + b) está "
     "entre 0 y 1 exactamente cuando a·b > 0 (cuadrícula de 16 pares) y r/(1 − r) = b/a")
V.ok(ok_mixtos and fuera and paralela,
     "con a·b < 0 (a = 6, b = −3 del método general y otros dos pares) F cae fuera del lado AB, b/a es negativo y "
     "la razón de longitudes AF/BF vale |b/a|; con a + b = 0 (a simbólico) la recta OE es paralela a AB y no existe F")
# Contraejemplo de la regla «x + y = 1 ⇔ en la recta AB» sin su hipótesis: con O, A y B alineados, un punto de la
# recta AB admite coeficientes de suma distinta de 1 (y los coeficientes dejan de ser únicos).
Oc, Ac, Bc = sp.Matrix([0, 0]), sp.Matrix([1, 0]), sp.Matrix([2, 0])
xc, yc = 3, 0
Pc = Oc + xc * (Ac - Oc) + yc * (Bc - Oc)
otros = sp.solve(list(Oc + sp_ * (Ac - Oc) + tp_ * (Bc - Oc) - Pc), [sp_, tp_], dict=True)   # todos los (x, y) de P
V.ok(sp.Matrix.hstack(Ac - Oc, Bc - Oc).det() == 0 and sp.Point(*Pc) in sp.Line(tuple(Ac), tuple(Bc))
     and xc + yc != 1 and len(otros) == 1 and set(otros[0]) == {sp_}
     and (otros[0][sp_] + tp_).subs(tp_, 2) == 1 and Pc == Oc + (-1) * (Ac - Oc) + 2 * (Bc - Oc),
     "hipótesis de «x + y = 1»: con O, A y B alineados, P = 3·OA + 0·OB está en la recta AB con 3 + 0 ≠ 1, y también "
     "P = −1·OA + 2·OB: sin OA y OB no paralelos la regla y la unicidad fallan")
V.ok(razon_general(R(1, 2), R(1, 2)) == [1, 1, 1],
     "p = q = 1/2 (medianas): E es el baricentro y F el punto medio, AF/BF = 1")

# 2.2 La matemática detrás: Ceva y suma de coeficientes
cubre("solucion", todos(lambda m: m["oc_ca"] == 2 and m["bd_do"] == R(2, 3)),
      "OC/CA = 2 y BD/DO = 2/3, de OC : CA = 2 : 1 y DB : OD = 2 : 3 (tres triángulos)",
      r"\dfrac{\mathrm{OC}}{\mathrm{CA}}=2,\qquad\dfrac{\mathrm{BD}}{\mathrm{DO}}=\dfrac{2}{3}")
cubre("solucion", todos(lambda m: m["oc_ca"] * m["af_fb"] * m["bd_do"] == 1),
      "Ceva: con AD, BC y OF concurrentes en E (rectas de SymPy), OC/CA · AF/FB · BD/DO = 1 (tres triángulos)",
      r"\dfrac{\mathrm{OC}}{\mathrm{CA}}\cdot\dfrac{\mathrm{AF}}{\mathrm{FB}}\cdot\dfrac{\mathrm{BD}}{\mathrm{DO}}=1")
x_ = sp.Symbol("x_")
cubre("solucion", sp.solve(sp.Eq(2 * x_ * R(2, 3), 1), x_) == [R(3, 4)],
      "2 · (AF/FB) · (2/3) = 1 da AF/FB = 3/4",
      r"2\cdot\dfrac{\mathrm{AF}}{\mathrm{FB}}\cdot\dfrac{2}{3}=1")
# Regla de Ceva, dirección «concurren ⇒ producto 1»: con otro punto F' interior a AB, OF' no pasa por E y el
# producto (razones por distancias) no vale 1.
Fm = (Af + Bf) / 2
Em = M0["E"]
af_fb_m = sp.simplify(dist(Af, Fm) / dist(Fm, Bf))
prod_m = sp.simplify(M0["oc_ca"] * af_fb_m * M0["bd_do"])
V.ok(sp.Segment(tuple(Af), tuple(Bf)).contains(sp.Point(*Fm)) and af_fb_m == 1 and prod_m == R(4, 3) != 1
     and sp.Point(*Em) not in sp.Line(tuple(Of), tuple(Fm)),
     "Ceva: con F' en el punto medio de AB, AF'/F'B = 1 (por distancias), el producto vale 2 · 1 · 2/3 = 4/3 ≠ 1 y "
     "OF' no pasa por E")
# Dirección «producto 1 ⇒ concurren» con F interior: F = A + ρ(B − A), 0 < ρ < 1, tiene AF/FB = ρ/(1 − ρ), y el
# producto vale 1 solo con ρ = 3/7, que es el punto de AB alineado con O y E.
rho = sp.Symbol("rho", positive=True)
Frho = Af + rho * (Bf - Af)
sol_rho = sp.solve(sp.Eq(M0["oc_ca"] * rho / (1 - rho) * M0["bd_do"], 1), rho)
V.ok(all(sp.simplify(dist(Af, Frho.subs(rho, rv)) / dist(Frho.subs(rho, rv), Bf) - rv / (1 - rv)) == 0
             for rv in (R(1, 5), R(3, 7), R(2, 3)))
     and sol_rho == [R(3, 7)] and sp.Point(*Em) in sp.Line(tuple(Of), tuple(Frho.subs(rho, R(3, 7)))),
     "Ceva, recíproco con F interior: AF/FB = ρ/(1 − ρ) y el producto 2 · ρ/(1 − ρ) · 2/3 = 1 solo con ρ = 3/7, "
     "y ese F está en la recta OE: las tres rectas concurren")
# Hipótesis «puntos interiores a los lados»: con F'' en la recta AB fuera del segmento, F'' = A − 3(B − A), el
# producto sin signo vale 1 y aun así OF'' no pasa por E.
Fx = Af - 3 * (Bf - Af)
af_fb_x = sp.simplify(dist(Af, Fx) / dist(Fx, Bf))
prod_x = sp.simplify(M0["oc_ca"] * af_fb_x * M0["bd_do"])
V.ok(sp.Point(*Fx) in sp.Line(tuple(Af), tuple(Bf)) and not sp.Segment(tuple(Af), tuple(Bf)).contains(sp.Point(*Fx))
     and af_fb_x == R(3, 4) and prod_x == 1
     and sp.Point(*Em) not in sp.Line(tuple(Of), tuple(Fx))
     and sp.Line(tuple(Of), tuple(Fx)).intersection(sp.Line(tuple(Af), tuple(M0["D"])))[0]
     != sp.Line(tuple(Of), tuple(Fx)).intersection(sp.Line(tuple(Bf), tuple(M0["C"])))[0],
     "hipótesis de Ceva (puntos interiores): con F'' = A − 3(B − A), fuera del lado AB, AF''/F''B = 3/4 por "
     "distancias y el producto sin signo 2 · 3/4 · 2/3 vale 1, pero OF'' no pasa por E: las tres rectas no concurren")
# Fórmula con p y q, para la regla de la Lo que te llevas: producto de Ceva en general
V.ok(sp.simplify(p / (1 - p) * b_a * (1 - q) / q - 1) == 0,
     "Ceva con p y q: (p/(1 − p)) · (AF/FB) · ((1 − q)/q) = 1 con AF/FB = q(1 − p)/(p(1 − q))")
# Suma de coeficientes: x + y = 1 ⇔ en la recta AB; x, y > 0 y x + y < 1 ⇔ interior al triángulo OAB
tri = sp.Triangle(tuple(Of), tuple(Af), tuple(Bf))
ok_sum = ok_int = True
for i in range(-3, 8):
    for j in range(-3, 8):
        x0, y0 = R(i, 4), R(j, 4)
        P0 = Of + x0 * ua + y0 * vb
        en_recta = sp.Point(*P0) in sp.Line(tuple(Af), tuple(Bf))
        dentro = tri.encloses_point(sp.Point(*P0))
        ok_sum &= (en_recta == (x0 + y0 == 1))
        ok_int &= (dentro == (x0 > 0 and y0 > 0 and x0 + y0 < 1))
V.ok(ok_sum and ok_int,
     "OP = x u + y v está en la recta AB si y solo si x + y = 1, y está dentro del triángulo si y solo si x, y > 0 y "
     "x + y < 1 (cuadrícula de 11 × 11 puntos, bordes incluidos)")
V.ok(todos(lambda m: m["E"] - m["O"] == R(7, 9) * (m["F"] - m["O"]) and m["k"] == R(9, 7)),
     "E está en el segmento OF a 7/9 de O: estirar OE por 9/7 lleva a F")

# 2.3 Método directo (pesos) y método general
al, be, ga = (1 - M0["a"] - M0["b"], M0["a"], M0["b"])        # coordenadas baricéntricas de E respecto de O, A, B
wO_, wA_, wB_ = al * 9, be * 9, ga * 9                         # pesos enteros derivados de E
V.ok((al, be, ga) == (R(2, 9), R(4, 9), R(3, 9)) and (wO_, wA_, wB_) == (2, 4, 3),
     "pesos de E: las coordenadas baricéntricas (2/9, 4/9, 3/9) dan w_O : w_A : w_B = 2 : 4 : 3")
cubre("solucion", todos(lambda m: m["oc_ca"] == wA_ / wO_ == 2 and m["od_db"] == wB_ / wO_ == R(3, 2)),
      "OC : CA = w_A : w_O = 4 : 2 = 2 : 1 y OD : DB = w_B : w_O = 3 : 2 con los pesos (w_O, w_A, w_B) = (2, 4, 3) "
      "derivados de E, y las razones medidas por distancia (tres triángulos)",
      r"w_{\mathrm{A}}:w_{\mathrm{O}}=2:1")
cubre("solucion", todos(lambda m: m["E"] - m["O"] == (wA_ * m["u"] + wB_ * m["v"]) / (wO_ + wA_ + wB_)
                        and wO_ + wA_ + wB_ == 9),
      "OE = (w_A u + w_B v)/(w_O + w_A + w_B) = (4u + 3v)/9 con los pesos derivados de E (tres triángulos)",
      r"\overrightarrow{\mathrm{OE}}=\dfrac{w_{\mathrm{A}}\,\vec{u}")
wO, wA, wB = sp.symbols("wO wA wB", positive=True)
Fw = (wA * ua + wB * vb) / (wA + wB)              # F = punto de AB alineado con O y E
Ew = (wA * ua + wB * vb) / (wO + wA + wB)
V.ok(sp.simplify(Ew - (wO + wA + wB) ** -1 * (wA + wB) * Fw) == sp.zeros(2, 1)
     and sp.simplify((Fw - ua).norm() ** 2 - (wB / (wA + wB)) ** 2 * (vb - ua).norm() ** 2) == 0
     and sp.simplify((vb - Fw).norm() ** 2 - (wA / (wA + wB)) ** 2 * (vb - ua).norm() ** 2) == 0
     and todos(lambda m: m["razon"] == (wB / wA).subs({wA: wA_, wB: wB_}) == R(3, 4)),
     "OE tiene los coeficientes w_A/(Σ) y w_B/(Σ); OE corta AB en F = (w_A u + w_B v)/(w_A + w_B), con "
     "AF = w_B/(w_A + w_B) · AB y FB = w_A/(w_A + w_B) · AB: AF/BF = w_B/w_A = 3/4",
     en=("solucion", r"\dfrac{\mathrm{AF}}{\mathrm{BF}}=\dfrac{w_{\mathrm{B}}}{w_{\mathrm{A}}}"))
pg, qg = R(3, 2), R(3, 5)
ag, bg = a_g.subs({p: pg, q: qg}), b_g.subs({p: pg, q: qg})
Cg, Dg = Of + pg * ua, Of + qg * vb
Eg = pt(sp.Line(tuple(Af), tuple(Dg)).intersection(sp.Line(tuple(Bf), tuple(Cg)))[0])
V.ok((ag, bg) == (6, -3) and Eg - Of == ag * ua + bg * vb
     and not sp.Segment(tuple(Of), tuple(Af)).contains(sp.Point(*Cg)),
     "método general: con p = 3/2 (C más allá de A, fuera del lado) y q = 3/5, la intersección de las rectas AD y BC "
     "da OE = 6u − 3v, y la fórmula con parámetros da a = 6 y b = −3: la cuenta con parámetros sigue valiendo")
# Pesos con signo: OC : CA = w_A : w_O con segmentos orientados, es decir w_A/w_O = p/(1 − p); igual para w_B.
wOg = 1
wAg, wBg = wOg * pg / (1 - pg), wOg * qg / (1 - qg)
oc_ca_sig = ((Cg - Of).dot(Af - Of)) / ((Af - Cg).dot(Af - Of))     # razón orientada OC / CA a lo largo de OA
od_db_sig = ((Dg - Of).dot(Bf - Of)) / ((Bf - Dg).dot(Bf - Of))   # razón orientada OD / DB a lo largo de OB
Ew_g = (wAg * ua + wBg * vb) / (wOg + wAg + wBg)
k_g, r_g = sp.symbols("k_g r_g")
sol_Fg = sp.solve([k_g * ag - (1 - r_g), k_g * bg - r_g], [k_g, r_g], dict=True)
Fg = pt(sp.Line(tuple(Of), tuple(Eg)).intersection(sp.Line(tuple(Af), tuple(Bf)))[0])
V.ok((wAg, wBg) == (-3, R(3, 2)) and oc_ca_sig == wAg / wOg and od_db_sig == wBg / wOg
     and wOg + wAg + wBg == R(-1, 2) and Ew_g == Eg - Of
     and sol_Fg == [{k_g: R(1, 3), r_g: -1}] and Fg - Of == 2 * ua - vb == (1 - (-1)) * ua + (-1) * vb
     and not sp.Segment(tuple(Af), tuple(Bf)).contains(sp.Point(*Fg)),
     "método general con pesos con signo: las razones orientadas OC/CA = −3 y OD/DB = 3/2 dan (w_O, w_A, w_B) = "
     "(1, −3, 3/2), de suma −1/2, y (w_A u + w_B v)/Σ reproduce OE = 6u − 3v; pero OE corta la recta AB en "
     "OF = 2u − v (k = 1/3, r = −1), fuera del segmento AB: falla la hipótesis del método directo (pesos positivos, "
     "puntos dentro de los lados)")
# cita B2009-3: datos las áreas 2 : 3 : 5; clave 2:3 y (3a + 5b + 2c)/10
e09 = OFICIALES["B2009-3"]
V.ok("2 : 3 : 5" in e09["enunciado"] and e09["clave"].split(" | ")[0].strip() == "2:3"
     and re.sub(r"\s+", "", e09["clave"].split(" | ")[1]) == r"\dfrac{1}{10}(3\vec{a}+5\vec{b}+2\vec{c})",
     "cita B2009-3: los datos son las áreas [PAB] : [PBC] : [PCA] = 2 : 3 : 5 y la clave oficial da pesos 3, 5 y 2 sobre 10")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(R(4, 7) > R(1, 2) and todos(lambda m: m["razon"] < 1 and dist(m["A"], m["F"]) < dist(m["B"], m["F"])
                                 and dist(m["A"], m["F"]) / dist(m["A"], m["B"]) == R(3, 7)
                                 and dist(m["F"], m["B"]) / dist(m["A"], m["B"]) == R(4, 7)),
     "Trampa: F está más cerca de A que de B (AF = 3/7 AB, FB = 4/7 AB): el cociente es menor que 1 y 4/3 es imposible")
V.ok(R(4, 3) != M0["razon"] and R(4, 3) == 1 / M0["razon"],
     "Trampa: 4/3 es el inverso del valor correcto (leer los coeficientes en el orden en que aparecen)")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
G = [modelo(*tri, (5, 2), (2, 1)) for tri in TRIANGULOS]
G0 = G[0]
tg = lambda f: all(f(m) for m in G)                                         # noqa: E731
enun = (CARPETA / "practica.tex").read_text(encoding="utf-8")
V.ok("OC} : \\mathrm{CA} = 5 : 2" in enun and "OD} : \\mathrm{DB} = 2 : 1" in enun,
     "gemela: el enunciado impreso dice OC : CA = 5 : 2 y OD : DB = 2 : 1")
V.ok(tg(lambda m: sp.Segment(tuple(m["O"]), tuple(m["A"])).contains(sp.Point(*m["C"])) and m["oc_ca"] == R(5, 2)
        and sp.Segment(tuple(m["O"]), tuple(m["B"])).contains(sp.Point(*m["D"])) and m["od_db"] == 2
        and sp.Segment(tuple(m["A"]), tuple(m["B"])).contains(sp.Point(*m["F"]))),
     "gemela: C y D están dentro de los lados con las razones dadas y F cae dentro de AB (tres triángulos)")
V.ok(tg(lambda m: (m["a"], m["b"], m["razon"]) == (R(5, 11), R(4, 11), R(4, 5)) and m["a"] > 0 and m["b"] > 0
        and m["a"] + m["b"] == R(9, 11) < 1),
     "gemela: E interior (a, b > 0 con suma 9/11 < 1) y (a, b, AF/BF) = (5/11, 4/11, 4/5) en los tres triángulos, "
     "por intersección de rectas")
V.ok(sp.Matrix([[1, R(5, 7)], [R(2, 3), 1]]).det() == R(11, 21) != 0 and tg(lambda m: sp.Matrix.hstack(m["u"], m["v"]).det() != 0),
     "gemela: el sistema del problema tiene determinante 1 − (5/7)(2/3) = 11/21 ≠ 0: solución única")
V.ok(tg(lambda m: m["oc_ca"] * m["af_fb"] * m["bd_do"] == 1) and G0["razon"] == R(4, 5),
     "gemela: Ceva da 5/2 · (AF/FB) · (1/2) = 1, es decir AF/FB = 4/5")
# renglones de respuestas.tex
ra = "respuestas:gemela"
cubre(ra, tg(lambda m: m["C"] - m["O"] == R(5, 7) * m["u"] and m["D"] - m["O"] == R(2, 3) * m["v"]),
      "OC = (5/7) u y OD = (2/3) v, con OC : CA = 5 : 2 y OD : DB = 2 : 1",
      r"\overrightarrow{\mathrm{OC}}=\dfrac{5}{7}\,\vec{u}")
cubre(ra, tg(lambda m: sp.expand(m["A"] + s_ * (m["D"] - m["A"]) - m["O"] - ((1 - s_) * m["u"] + R(2) * s_ / 3 * m["v"]))
             == sp.zeros(2, 1)),
      "recta AD: OE = (1 − s) u + (2s/3) v", r"(1-s)\,\vec{u}+\dfrac{2s}{3}\,\vec{v}")
cubre(ra, tg(lambda m: sp.expand(m["B"] + t_ * (m["C"] - m["B"]) - m["O"] - (R(5) * t_ / 7 * m["u"] + (1 - t_) * m["v"]))
             == sp.zeros(2, 1)),
      "recta BC: OE = (5t/7) u + (1 − t) v", r"\dfrac{5t}{7}\,\vec{u}+(1-t)\,\vec{v}")
f1, f2 = (1 - s_) - R(5) * t_ / 7, R(2) * s_ / 3 - (1 - t_)
cubre(ra, tg(lambda m: sp.expand(((1 - s_) * m["u"] + R(2) * s_ / 3 * m["v"]) - (R(5) * t_ / 7 * m["u"] + (1 - t_) * m["v"])
                              - (f1 * m["u"] + f2 * m["v"])) == sp.zeros(2, 1))
      and sp.solve([f1, f2], [s_, t_], dict=True) == [{s_: R(6, 11), t_: R(7, 11)}],
      "gemela: la diferencia es f1·u + f2·v y 1 − s = 5t/7, 2s/3 = 1 − t tiene la única solución s = 6/11, t = 7/11",
      r"1-s=\dfrac{5t}{7}")
cubre(ra, sp.Matrix([[1, R(5, 7)], [R(2, 3), 1]]).det() == 1 - R(5, 7) * R(2, 3) == R(11, 21)
      and sp.Matrix([[1, R(5, 7)], [R(2, 3), 1]]).det() != 0,
      "gemela: determinante 1 − (5/7)(2/3) = 11/21 ≠ 0",
      r"\begin{vmatrix}1&\frac{5}{7}")
V.confirmar("respuestas", "s", G0["s"])
V.confirmar("respuestas", "t", G0["t"])
cubre(ra, tg(lambda m: m["s"] == R(6, 11) and m["t"] == R(7, 11)
             and m["E"] - m["O"] == (1 - R(6, 11)) * m["u"] + R(2, 3) * R(6, 11) * m["v"]
             and m["E"] - m["O"] == R(5, 7) * R(7, 11) * m["u"] + (1 - R(7, 11)) * m["v"]
             and m["E"] - m["O"] == R(5, 11) * m["u"] + R(4, 11) * m["v"]),
      "gemela: s = 6/11, t = 7/11 y OE = (5/11) u + (4/11) v por las dos rectas (tres triángulos)",
      r"\left(1-\dfrac{6}{11}\right)\vec{u}")
V.confirmar("respuestas", "a", G0["a"])
V.confirmar("respuestas", "b", G0["b"])
cubre(ra, tg(lambda m: m["F"] - m["O"] == m["k"] * (m["E"] - m["O"]) and m["k"] == R(11, 9)
             and R(5, 11) * R(11, 9) + R(4, 11) * R(11, 9) == 1),
      "gemela: OF = k·OE con 5k/11 + 4k/11 = 9k/11 = 1, k = 11/9 (tres triángulos)",
      r"\overrightarrow{\mathrm{OF}}=k\,\overrightarrow{\mathrm{OE}},")
V.confirmar("respuestas", "k", G0["k"])
cubre(ra, tg(lambda m: m["F"] - m["O"] == R(5, 9) * m["u"] + R(4, 9) * m["v"] and m["r"] == R(4, 9) and 0 < m["r"] < 1),
      "gemela: OF = (5/9) u + (4/9) v y r = 4/9, con 0 < r < 1: F dentro del lado AB",
      r"\overrightarrow{\mathrm{OF}}=\dfrac{5}{9}\,\vec{u}+\dfrac{4}{9}\,\vec{v}")
V.confirmar("respuestas", "r", G0["r"])
cubre(ra, tg(lambda m: m["razon"] == R(4, 5) == R(4, 9) / (1 - R(4, 9)) == m["b"] / m["a"] and m["af_fb"] == R(4, 5)),
      "gemela: AF/BF = r/(1 − r) = (4/9)/(5/9) = 4/5 = b/a",
      r"\dfrac{\mathrm{AF}}{\mathrm{BF}}=\dfrac{r}{1-r}")
V.ok(R(5, 4) == 1 / G0["razon"] and R(5, 4) != G0["razon"] and tg(lambda m: m["af_fb"] == R(4, 5)),
     "gemela, «Si se obtuvo 5/4»: es el inverso de AF/BF = 4/5, la razón leída en el orden de los coeficientes 5 y 4")
V.ok(all(G0[c] != M0[c] for c in ("a", "b", "razon")),
     "gemela: ninguna casilla coincide con la del problema (otros números, misma estructura)")
V.clave_ajena([G0["a"], G0["b"], G0["razon"]])
V.ok(re.sub(r"\s+", "", (CARPETA / "respuestas.tex").read_text(encoding="utf-8")).count(
         r"\Valor{1}{$\dfrac{5}{11}$}\Valor{2}{$\dfrac{4}{11}$}\Valor{3}{$\dfrac{4}{5}$}") == 1,
     "gemela: la Respuesta impresa en respuestas.tex es (5/11, 4/11, 4/5)")

# =============================================================================================
# 5. Figura (figuras/solucion.tex): coordenadas del modelo O(0, 0), A(5, 1), B(2, 7)
# =============================================================================================
fig = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
coords = {n: sp.Matrix([sp.Float(x), sp.Float(y)]) for n, x, y in
          re.findall(r"\\coordinate \(([A-Z])\) at \(([-.\d]+),([-.\d]+)\)", fig)}
esperadas = {"O": M0["O"], "A": M0["A"], "B": M0["B"], "C": M0["C"], "D": M0["D"], "E": M0["E"], "F": M0["F"]}
V.ok(set(coords) == set(esperadas)
     and all((coords[n] - sp.Matrix(esperadas[n])).norm() < 1e-6 for n in esperadas),
     "figura: las coordenadas de O, A, B, C, D, E y F son las del modelo (C, D, E y F con 7 decimales)")
V.ok(all(0 <= c[0] <= 5 and 0 <= c[1] <= 7 for c in coords.values())
     and all(sp.Point(*esperadas[n]) in sp.Line(tuple(esperadas["A"]), tuple(esperadas["D"])) for n in "AD")
     and sp.Point(*esperadas["E"]) in sp.Line(tuple(esperadas["A"]), tuple(esperadas["D"]))
     and sp.Point(*esperadas["E"]) in sp.Line(tuple(esperadas["B"]), tuple(esperadas["C"]))
     and sp.Point(*esperadas["F"]) in sp.Line(tuple(esperadas["O"]), tuple(esperadas["E"]))
     and sp.Point(*esperadas["F"]) in sp.Line(tuple(esperadas["A"]), tuple(esperadas["B"])),
     "figura: todo cabe en la ventana [0, 5] × [0, 7]; E está en AD y en BC, y F en OE y en AB")
V.ok(M0["oc_ca"] == 2 and M0["od_db"] == R(3, 2) and M0["af_fb"] == R(3, 4),
     "pie de la figura: AF : FB = 3 : 4 en el modelo dibujado (con OC : CA = 2 : 1 y OD : DB = 3 : 2)")
# Rótulos de razones: cada «\path (X)--(Y) node[midway,…] {n}» marca el tramo XY con el número n; en cada lado, los
# dos tramos tienen longitudes proporcionales a sus números (medidas en el modelo dibujado).
rotulos = {(x, y): int(n) for x, y, n in re.findall(r"\\path \(([A-Z])\)--\(([A-Z])\) node\[midway[^\]]*\] \{(\d+)\}", fig)}
lados = [(("O", "C"), ("C", "A")), (("O", "D"), ("D", "B")), (("A", "F"), ("F", "B"))]
V.ok(set(rotulos) == {t for par in lados for t in par}
     and [tuple(rotulos[t] for t in par) for par in lados] == [(2, 1), (3, 2), (3, 4)]
     and all(sp.simplify(dist(esperadas[t1[0]], esperadas[t1[1]]) * rotulos[t2]
                         - dist(esperadas[t2[0]], esperadas[t2[1]]) * rotulos[t1]) == 0 for t1, t2 in lados),
     "figura: los rótulos 2 : 1 (OC : CA), 3 : 2 (OD : DB) y 3 : 4 (AF : FB) coinciden con las longitudes del modelo")

V.fin()
