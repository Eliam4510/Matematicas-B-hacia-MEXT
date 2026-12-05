import csv
import re
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, L, sp  # noqa: E402


class VerificacionVectorial(Item):
    def _coincide(self, valor, oficial_tex):
        if isinstance(valor, str) and r"\vec" in valor and r"\vec" in oficial_tex:
            def como_coordenadas(tex):
                plano = re.sub(r"\\vec\s*(?:\{([abc])\}|([abc]))", lambda m: m.group(1) or m.group(2), tex)
                return L.a_sympy(plano, {})
            try:
                return sp.expand(como_coordenadas(valor) - como_coordenadas(oficial_tex)) == 0
            except Exception:
                return False
        return super()._coincide(valor, oficial_tex)


V = VerificacionVectorial(__file__)
R = sp.Rational

def comprobar(archivo, condicion, mensaje, *fragmentos):
    V.ok(condicion, mensaje, en=[(archivo, f) for f in fragmentos])


V.enunciado_difiere("el CSV numera los apartados; el verificador común elimina las etiquetas de inciso antes de contar cifras")
V.ok(re.findall(r"\\Inciso\{(\(\d\))\}", (CARPETA / "enunciado.tex").read_text(encoding="utf8")) == ["(1)", "(2)"] * 2,
     "se conservaron ambas etiquetas del examen")

texto = (CARPETA / "enunciado.tex").read_text(encoding="utf8")
original = texto.split(r"\begin{EnunciadoOriginal}")[1].split(r"\end{EnunciadoOriginal}")[0]


def normalizar(cuerpo):
    cuerpo = re.sub(r"\\Inciso\{[^}]+\}|\\casilla\{\d\}|\\Figura\{[^}]+\}", "", cuerpo)
    cuerpo = re.sub(r"\\boxed\{(?:[^{}]|\{[^{}]*\})*\}|<img[^>]*>|<br>", "", cuerpo)
    cuerpo = re.sub(r"\\[()]|\$|\s", "", cuerpo)
    return cuerpo.replace("{", "").replace("}", "")


V.ok(normalizar(original) == normalizar(re.sub(r"\([12]\)\s*", "", V.fila["enunciado"])), "enunciado: texto y fórmulas del CSV")
V.ok(re.findall(r"\\casilla\{(\d)\}", original) == ["1", "2"]
     and re.findall(r"\\cnum\{(\d)\}", texto) == ["1", "2"],
     "enunciado y traducción: números de las casillas en orden")


a, b, c = V.simbolos("a b c")
A, B, C = (sp.Matrix(v) for v in [(0, 0), (1, 4), (5, 0)])


def area(P, Q, T):
    return abs(sp.det(sp.Matrix.hstack(Q - P, T - P))) / 2


def datos(r, s, t):
    total = r + s + t
    punto = (s * A + t * B + r * C) / total
    corte = (s * A + r * C) / (r + s)
    parciales = [area(punto, A, B), area(punto, B, C), area(punto, C, A)]
    return punto, corte, parciales


P, Q, (pab, pbc, pca) = datos(2, 3, 5)
cociente = (Q - A).norm() / (C - Q).norm()
fraccion = (P - Q).norm() / (B - Q).norm()
coeficientes = sp.Matrix.hstack(B - A, C - A).inv() * (P - A)
pesos = (1 - sum(coeficientes), *coeficientes)
den = sp.ilcm(*(v.q for v in pesos))
num = [int(v * den) for v in pesos]
respuesta = rf"\dfrac{{1}}{{{den}}}({num[0]}\vec{{a}} + {num[1]}\vec{{b}} + {num[2]}\vec{{c}})"
V.clave([f"{cociente.p}:{cociente.q}", respuesta])
comprobar("solucion", pab == area(Q, A, B) - area(Q, A, P)
          and pbc == area(Q, B, C) - area(Q, C, P)
          and pab / pbc == cociente == R(2, 3)
          and all(area(T, Q, A) / area(T, Q, C) == cociente for T in [P, B]),
          "las áreas se restan y mantienen la razón de las bases",
          "$[PAB] = [QAB]", "$[PBC] = [QBC]", "$[QAB]/[QBC]", "$[QAP]/[QCP]", r"\dfrac{AQ}{QC}")
comprobar("solucion", Q == (3 * A + 2 * C) / 5 and pab + pbc + pca == area(A, B, C) == 10
          and pca / area(A, B, C) == fraccion == R(1, 2)
          and P == (B + Q) / 2 and pesos == (R(3, 10), R(1, 2), R(1, 5)),
          "la división de cada segmento y los vectores se comprueban en coordenadas",
          r"\overrightarrow{OQ} = (3", "(2 + 3 + 5)k", r"\dfrac{PQ}{BQ}",
          "P$ es el punto medio", r"\dfrac{\vec{b} +", r"\dfrac{3\vec{a} +")
r, s, t = sp.symbols("r s t", positive=True)
u, v = sp.symbols("u v", positive=True)
matriz = sp.Matrix.hstack(B-A, C-A)
P_sim = A + u*(B-A) + v*(C-A)
det = matriz.det()
comprobar("solucion", sp.expand(sp.Matrix.hstack(B-A, P_sim-A).det() - v*det) == 0
          and sp.expand(sp.Matrix.hstack(P_sim-A, C-A).det() - u*det) == 0
          and sp.expand(sp.Matrix.hstack(B-P_sim, C-P_sim).det() - (1-u-v)*det) == 0
          and all(sp.simplify(i-j) == 0 for i,j in zip((s*A+t*B+r*C)/(r+s+t),
              P_sim.subs({u:t/(r+s+t), v:r/(r+s+t)}, simultaneous=True)))
          and sp.Matrix.hstack(B-A, B-A).det() == 0
          and area(P, A, B) == abs(sp.Matrix.hstack(B-A, P-A).det()) / 2
          and area(P, C, A) == abs(sp.Matrix.hstack(P-A, C-A).det()) / 2,
          "las razones orientadas dan los tres pesos: det(AB, uAB + vAC) = v det(AB, AC) porque det(AB, AB) = 0",
          r"\dfrac{s\vec{a}", r"\det(\overrightarrow{AB}, u\overrightarrow{AB} + v\overrightarrow{AC})", "$v=[PAB]", "$1-u-v=[PBC]")
afuera = A - (B-A) / 2 + (C-A) / 5
V.ok(sum(area(afuera, X, Y) for X,Y in [(A,B),(B,C),(C,A)]) > area(A,B,C),
     "contraejemplo exterior: se necesita el signo de los determinantes")
renglon_erroneo = (2*A+3*B+5*C)/10
V.ok(renglon_erroneo != P and renglon_erroneo[1] != P[1], "orden de los pesos: la trampa cambia la altura")
figura = (CARPETA / "figuras/solucion.tex").read_text(encoding="utf8")
vertices = {n: sp.Matrix([sp.Rational(x), sp.Rational(y)]) for n,x,y in
            re.findall(r"\\coordinate \(([A-Z])\) at \(([-.\d]+),([-.\d]+)\)", figura)}
V.ok(vertices == dict(zip("ABCQP", (A,B,C,Q,P))) and all(0 <= v[0] <= 5 and 0 <= v[1] <= 4 for v in vertices.values()),
     "figura: se leen las cinco coordenadas y se comprueba su rango y su posición")

P_g, Q_g, areas_g = datos(4, 7, 2)
norma = (B-Q_g).norm()
comprobar("respuestas:gemela", (Q_g-A).norm() / (C-Q_g).norm() == areas_g[0]/areas_g[1] == R(4, 7)
          and Q_g == (7*A+4*C)/11 and sum(areas_g)==area(A,B,C)
          and sp.Integer(4)+7+2 == 13 and (P_g-Q_g).norm()/norma == R(2,13)
          and (P_g-B).norm()/norma == R(11,13)
          and P_g == (2*B+11*Q_g)/13 == (7*A+2*B+4*C)/13,
          "gemela: la razón de áreas, las dos divisiones y la posición se calculan con determinantes",
          "$AQ:QC", "fracción $4/11$", "(4+7+2)k", "$PQ/BQ", "$BP/BQ",
          r"\dfrac{2\vec b", r"\dfrac{7\vec a")
P_b, Q_b, areas_b = datos(8, 5, 3)
total = area(A,B,C)
comprobar("respuestas:variacion", 5+3+8 == 16 and P_b == (5*A+3*B+8*C)/16
          and [p/total for p in areas_b] == [R(8,16),R(5,16),R(3,16)]
          and (P_b-Q_b).norm()/(B-Q_b).norm() == R(3,16)
          and (P_b-B).norm()/(B-Q_b).norm() == R(13,16)
          and (P_b-B).norm()/(P_b-Q_b).norm() == R(13,3),
          "variación: se recuperan las áreas y BP:PQ a partir del vector",
          "$5+3+8=16$", "$[PAB]/[ABC]", "$[PBC]/[ABC]", "$[PCA]/[ABC]",
          "$[PAB]:[PBC]:[PCA]", "$PQ/BQ", "$BP:PQ")
masas = sp.Matrix([2,3,7])
momento = sp.Matrix([[0,12,0], [0,0,12]]) * masas
centro = momento / sum(masas)
comprobar("respuestas:transferencia", sum(masas) == 12 and momento == sp.Matrix([36,84]) and centro == sp.Matrix([3,7]),
          "transferencia: la masa es 12 y los momentos dan el centro (3,7)", "$(36/12,84/12)=(3,7)$")

# ---- Combinada: AD corta a FG, con BD:DC = 1:2, F punto medio de AB y AG:GC = 2:1.
# Se prueba con tres triángulos distintos y con a, b, c simbólicos
# (a, b, c hacen de una misma coordenada de los tres vectores de posición: las identidades son lineales).
com = "respuestas:combinada"
TRIANGULOS = [tuple(sp.Matrix(p) for p in tri) for tri in
              [((0, 0), (1, 4), (5, 0)), ((1, 2), (7, 3), (2, 9)), ((-3, 1), (4, -2), (0, 7))]]
ps, pt = sp.symbols("s t")           # parámetros de AD y de FG
OD, OF, OG = (2 * b + c) / 3, (a + b) / 2, (a + 2 * c) / 3
en_AD = (1 - ps) * a + ps * OD                  # P sobre AD
en_FG = (1 - pt) * OF + pt * OG                 # P sobre FG


def coef(expr, simbolo):
    return sp.expand(expr).coeff(simbolo)


def corte_rectas(P1, P2, P3, P4):
    """Punto común de las rectas P1P2 y P3P4, con la geometría de SymPy (independiente de la solución)."""
    punto = sp.Line(tuple(P1), tuple(P2)).intersection(sp.Line(tuple(P3), tuple(P4)))[0]
    return sp.Matrix(punto.args)


def pesos_en_punto(Ac, Bc, Cc, Pc):
    """Coeficientes (p, q, r) con p + q + r = 1 y Pc = p Ac + q Bc + r Cc (únicos si ABC no es degenerado)."""
    q_, r_ = sp.Matrix.hstack(Bc - Ac, Cc - Ac).inv() * (Pc - Ac)
    return 1 - q_ - r_, q_, r_


cortes = []
for Ac, Bc, Cc in TRIANGULOS:
    Dc, Fc, Gc = Bc + (Cc - Bc) / 3, (Ac + Bc) / 2, Ac + 2 * (Cc - Ac) / 3
    cortes.append((Ac, Bc, Cc, Dc, Fc, Gc, corte_rectas(Ac, Dc, Fc, Gc)))
def razon_longitudes(X, Y):
    return sp.simplify(X.norm() / Y.norm())


def det2(X, Y):
    return sp.Matrix.hstack(X, Y).det()


ok_vertices = ok_DFG = ok_P = ok_pesos = ok_areas = ok_interior = ok_orden = True
for Ac, Bc, Cc, Dc, Fc, Gc, Pc in cortes:
    ok_DFG = ok_DFG and Dc == (2 * Bc + Cc) / 3 and razon_longitudes(Dc - Bc, Cc - Dc) == R(1, 2) \
        and Fc == (Ac + Bc) / 2 and razon_longitudes(Fc - Ac, Bc - Fc) == 1 \
        and Gc == (Ac + 2 * Cc) / 3 and razon_longitudes(Gc - Ac, Cc - Gc) == 2
    ok_vertices = ok_vertices and all(det2(Gc - Fc, X - Fc) != 0 for X in (Ac, Bc, Cc))
    ok_P = ok_P and Pc == Fc + R(3, 11) * (Gc - Fc) == Ac + R(6, 11) * (Dc - Ac)
    ok_pesos = ok_pesos and pesos_en_punto(Ac, Bc, Cc, Pc) == (R(5, 11), R(4, 11), R(2, 11))
    total_c = area(Ac, Bc, Cc)
    pbc, pca, pab = area(Pc, Bc, Cc), area(Pc, Cc, Ac), area(Pc, Ac, Bc)
    ok_areas = ok_areas and pbc + pca + pab == total_c \
        and (pbc / total_c, pca / total_c, pab / total_c) == (R(5, 11), R(4, 11), R(2, 11)) \
        and (pbc / pab, pca / pab) == (R(5, 2), 2)                          # [PBC] : [PCA] : [PAB] = 5 : 4 : 2
    ok_orden = ok_orden and tuple(2 * x / pab for x in (pab, pbc, pca)) == (2, 5, 4)   # [PAB] : [PBC] : [PCA] = 2 : 5 : 4
    # las tres áreas con signo (determinantes) tienen el signo de [ABC]: P es interior
    signo = det2(Bc - Ac, Cc - Ac)
    ok_interior = ok_interior and all(d * signo > 0 for d in (det2(Bc - Pc, Cc - Pc), det2(Cc - Pc, Ac - Pc), det2(Ac - Pc, Bc - Pc)))
comprobar(com, ok_DFG,
          "D, F y G: OD = (2b + c)/3 con BD:DC = 1:2, OF = (a + b)/2 y OG = (a + 2c)/3 con AG:GC = 2:1 (tres triángulos)",
          r"\overrightarrow{OD}=\vec b+", r"\overrightarrow{OF}=\dfrac{\vec a+\vec b}{2}", r"\overrightarrow{OG}=\vec a+")
comprobar(com, sp.expand(en_AD - (a + ps * (OD - a))) == 0
          and sp.expand(en_AD - ((1 - ps) * a + 2 * ps / 3 * b + ps / 3 * c)) == 0
          and all(sp.expand(sp.Matrix(Ac + ps * (Dc - Ac)) - ((1 - ps) * Ac + 2 * ps / 3 * Bc + ps / 3 * Cc)) == sp.zeros(2, 1)
                  for Ac, Bc, Cc, Dc, Fc, Gc, _ in cortes),
          "sobre AD: OP = a + s(OD − a) = (1 − s) a + (2s/3) b + (s/3) c",
          r"\overrightarrow{OP}=(1-s)\,\vec a+s\,\overrightarrow{OD}=")
comprobar(com, sp.expand(en_FG - (OF + pt * (OG - OF))) == 0,
          "sobre FG: OP = (1 − t) OF + t OG = OF + t(OG − OF)",
          r"(1-t)\,\overrightarrow{OF}+t\,\overrightarrow{OG}$")
comprobar(com, (coef(en_FG, a), coef(en_FG, b), coef(en_FG, c)) == ((3 - pt) / 6, (1 - pt) / 2, 2 * pt / 3)
          and sp.expand((1 - pt) / 2 + pt / 3 - (3 - pt) / 6) == 0,
          "sobre FG: los coeficientes de a, b y c son (3 − t)/6, (1 − t)/2 y 2t/3",
          r"\dfrac{3-t}{6}\,\vec a+\dfrac{1-t}{2}\,\vec b+\dfrac{2t}{3}\,\vec c")
dif = sp.expand(en_AD - en_FG)
ec_b, ec_c = coef(dif, b), coef(dif, c)
comprobar(com, ec_b == 2 * ps / 3 - (1 - pt) / 2 and ec_c == ps / 3 - 2 * pt / 3
          and sp.expand(sum(coef(en_AD, x) for x in (a, b, c)) - 1) == 0
          and sp.expand(sum(coef(en_FG, x) for x in (a, b, c)) - 1) == 0
          and sp.expand(dif - (ec_b * (b - a) + ec_c * (c - a))) == 0
          and all(sp.Matrix.hstack(Bc - Ac, Cc - Ac).det() != 0 and sp.Matrix.hstack(Bc - Ac, Cc - Ac).nullspace() == []
                  for Ac, Bc, Cc, *_ in cortes)
          and sp.solve([ec_b, ec_c], [ps, pt]) == {ps: R(6, 11), pt: R(3, 11)},
          "coeficientes únicos: con suma 1, la resta es (coef. de b) AB + (coef. de c) AC, AB y AC no son paralelos y el sistema tiene solución única",
          r"\dfrac{2s}{3}=\dfrac{1-t}{2}$ y")
comprobar(com, sp.expand(3 * ec_c - (ps - 2 * pt)) == 0 and sp.solve(ec_c, ps) == [2 * pt],
          "de la igualdad de los coeficientes de c: s = 2t",
          "la segunda igualdad, multiplicada")
comprobar(com, sp.expand(6 * ec_b.subs(ps, 2 * pt) - (11 * pt - 3)) == 0 and sp.expand((8 * pt - (3 - 3 * pt)) - (11 * pt - 3)) == 0
          and sp.expand(ec_b.subs(ps, 2 * pt) - (4 * pt / 3 - (1 - pt) / 2)) == 0,
          "con s = 2t, la primera igualdad es 4t/3 = (1 − t)/2, es decir, 8t = 3 − 3t",
          r"\dfrac{4t}{3}=\dfrac{1-t}{2}$, es decir")
comprobar(com, sp.solve(11 * pt - 3, pt) == [R(3, 11)] and 2 * R(3, 11) == R(6, 11)
          and ec_b.subs({ps: R(6, 11), pt: R(3, 11)}) == 0 and ec_c.subs({ps: R(6, 11), pt: R(3, 11)}) == 0,
          "t = 3/11 y s = 6/11 anulan las dos ecuaciones",
          r"t=\dfrac{3}{11}, \qquad s=\dfrac{6}{11}")
comprobar(com, ok_P and 0 < R(3, 11) < 1 and 0 < R(6, 11) < 1,
          "AD corta el segmento FG: la intersección independiente (SymPy) es F + (3/11)(G − F) = A + (6/11)(D − A), con 0 < t < 1 y 0 < s < 1",
          "AD corta de verdad")
comprobar(com, ok_pesos and (1 - R(6, 11), 2 * R(6, 11) / 3, R(6, 11) / 3) == (R(5, 11), R(4, 11), R(2, 11)),
          "OP = (5a + 4b + 2c)/11: los coeficientes sobre AD con s = 6/11 coinciden con los de la intersección independiente",
          r"\overrightarrow{OP}=\dfrac{5\vec a+4\vec b+2\vec c}{11}")
comprobar(com, tuple(sp.simplify(x.subs(pt, R(3, 11))) for x in ((3 - pt) / 6, (1 - pt) / 2, 2 * pt / 3))
          == (R(5, 11), R(4, 11), R(2, 11)),
          "comprobación sobre FG: con t = 3/11 los coeficientes son 5/11, 4/11 y 2/11",
          r"\dfrac{3-t}{6}=\dfrac{5}{11}")
comprobar(com, all(x > 0 for x in (R(5, 11), R(4, 11), R(2, 11))) and R(5, 11) + R(4, 11) + R(2, 11) == 1 and ok_interior,
          "P es interior: coeficientes positivos con suma 1 y las tres áreas con signo (determinantes) tienen el signo de [ABC]",
          r"son positivos y suman $1$")
comprobar(com, ok_areas,
          "[PBC] : [PCA] : [PAB] = 5 : 4 : 2, con cada área = coeficiente × [ABC] (determinantes en tres triángulos)",
          r"$[PBC]:[PCA]:[PAB]=5:4:2$")
comprobar(com, ok_orden,
          "[PAB] : [PBC] : [PCA] = 2 : 5 : 4 (el orden del enunciado, con el coeficiente de cada vértice como área opuesta)",
          r"[PAB]:[PBC]:[PCA]=2:5:4}")
V.ok(ok_vertices,
     "la combinada necesita cortar rectas: FG no pasa por ningún vértice, así que la Herramienta de áreas sola no da P (tres triángulos)")

# ---- Ninguna respuesta de práctica repite una casilla de la clave de un oficial
with (RAIZ / "datos/problemas.csv").open(encoding="utf-8-sig") as archivo:
    claves = {fila["id"]: fila["clave"].split(" | ") for fila in csv.DictReader(archivo)}
RESPUESTAS_PRACTICAS = {
    "gemela": ["4:7", r"(7\vec a+2\vec b+4\vec c)/13"],
    "variación": ["8:5:3", "13:3"],
    "transferencia": ["(3,7)"],
    "combinada": [r"(5\vec a+4\vec b+2\vec c)/11", "2:5:4"],
}
impreso = re.sub(r"\s+", "", (CARPETA / "respuestas.tex").read_text(encoding="utf8"))
V.ok(all(re.sub(r"\s+", "", valor) in impreso for valores in RESPUESTAS_PRACTICAS.values() for valor in valores),
     "los valores que se comparan con las claves son los que imprime respuestas.tex")
V.ok(V._coincide("2:3", claves["B2009-3"][0]) and V._coincide(r"(3\vec a+5\vec b+2\vec c)/10", claves["B2009-3"][1])
     and not V._coincide(r"(5\vec a+4\vec b+2\vec c)/11", claves["B2009-3"][1]),
     "el detector de coincidencias reconoce la clave de este oficial aunque se escriba de otro modo")
coincidencias = [(nombre, valor, id_, casilla) for nombre, valores in RESPUESTAS_PRACTICAS.items() for valor in valores
                 for id_, casillas in claves.items() for casilla in casillas if V._coincide(valor, casilla)]
for coincidencia in coincidencias:
    print("coincidencia:", coincidencia)
V.ok(not coincidencias,
     "ningún valor de ninguna práctica coincide con ninguna casilla de ninguna clave oficial (125 claves)")
V.fin()
