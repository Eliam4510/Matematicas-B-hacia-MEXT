"""Verificación de R18 · MEXT 2026 · Sección 1 · Pregunta 5 (R2026-1-5), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. el cubo, leído del rotulado que imprime la nota de reconstrucción (enunciado.tex), y la clave consensuada
     (V.clave): el desarrollo se obtiene girando las caras (no se supone), las longitudes se comparan con las del
     espacio y el mínimo se confirma también por exploración en una malla de (p, q);
  2. la simetría del otro rotulado de la base, el ángulo por producto escalar y por ley de cosenos;
  3. la Discusión (caja de aristas a, b, h en general, ángulos iguales con la arista, método por vectores con la
     desigualdad triangular demostrada en general), la Trampa, las reglas con un contraejemplo de cada hipótesis
     y la cita a otro problema, contra su enunciado, su solución y su clave oficial;
  4. la práctica gemela, con sus datos leídos de practica.tex, y V.clave_ajena con los \\Valor impresos;
  5. las coordenadas de las dos figuras.

Uso:  python contenido/reconstrucciones/R2026-1-5/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
p, q, t, th = V.simbolos("p q t th")
a, b, h, m = sp.symbols("a b h m", positive=True)
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
R = sp.Rational


def leer(nombre):
    return (CARPETA / nombre).read_text(encoding="utf-8")


def M(X):
    return sp.Matrix(X)


def vec(X, Y):
    """Vector de X a Y."""
    return M(Y) - M(X)


def norma2(v):
    return sp.factor(sp.expand(sum(c**2 for c in v)))


def dist(X, Y):
    return sp.sqrt(norma2(vec(X, Y)))


def coseno(Pv, X, Y):
    """cos del ángulo XPY en el vértice Pv."""
    u, w = vec(Pv, X), vec(Pv, Y)
    return sp.simplify(u.dot(w) / sp.sqrt(norma2(u) * norma2(w)))


def giro(X, eje_P, eje_d, ang):
    """Gira el punto X un ángulo ang alrededor de la recta por eje_P con dirección unitaria eje_d (Rodrigues)."""
    k = M(eje_d)
    v = M(X) - M(eje_P)
    r = v * sp.cos(ang) + k.cross(v) * sp.sin(ang) + k * k.dot(v) * (1 - sp.cos(ang))
    return tuple(sp.simplify(c) for c in (M(eje_P) + r))


def desplegar(X, eje_P, eje_d, lejos_de):
    """Lleva X, por un giro alrededor del eje, al plano de la cara superior (z del eje) y al lado opuesto a lejos_de.
    Devuelve el punto girado y el ángulo; exige que haya exactamente un giro así en (−π, π]."""
    zc = M(eje_P)[2]
    cands = []
    for ang in (sp.pi / 2, -sp.pi / 2, sp.pi):
        Y = giro(X, eje_P, eje_d, ang)
        if sp.simplify(Y[2] - zc) == 0:
            cands.append((ang, Y))
    lado = [(ang, Y) for ang, Y in cands
            if sp.sign(sp.simplify((M(Y) - M(eje_P)).dot(M(lejos_de) - M(eje_P)))) < 0]
    assert len(lado) == 1, (X, cands)
    return lado[0][1], lado[0][0]


def caja(OA, OC, OD):
    """Vértices de la caja OABC-DEFG con D, E, F, G sobre O, A, B, C (rotulado de la nota)."""
    return {"O": (0, 0, 0), "A": (OA, 0, 0), "B": (OA, OC, 0), "C": (0, OC, 0),
            "D": (0, 0, OD), "E": (OA, 0, OD), "F": (OA, OC, OD), "G": (0, OC, OD)}


def resolver(K, OA):
    """Camino mínimo O-P-Q-B con P en DE y Q en FG de la caja K, por desarrollo. Devuelve un diccionario."""
    Pp = tuple(M(K["D"]) + p * vec(K["D"], K["E"]) / OA)          # P(p, 0, OD): DP = p
    Qq = tuple(M(K["G"]) + q * vec(K["G"], K["F"]) / OA)          # Q(q, OC, OD)
    dDE = vec(K["D"], K["E"]) / OA
    Op, angO = desplegar(K["O"], K["D"], dDE, K["G"])           # cara OAED girada alrededor de DE
    Bp, angB = desplegar(K["B"], K["G"], dDE, K["D"])           # cara GFBC girada alrededor de FG
    L = vec(Op, Bp)
    linea = M(Op) + t * L
    tP = sp.solve(sp.Eq(linea[1], K["D"][1]), t)[0]
    tQ = sp.solve(sp.Eq(linea[1], K["G"][1]), t)[0]
    P0 = tuple(sp.simplify(c) for c in linea.subs(t, tP))
    Q0 = tuple(sp.simplify(c) for c in linea.subs(t, tQ))
    return dict(P=Pp, Q=Qq, Op=Op, Bp=Bp, angO=angO, angB=angB, L=L, tP=tP, tQ=tQ, P0=P0, Q0=Q0,
                pmin=sp.simplify(P0[0]), qmin=sp.simplify(Q0[0]))


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
m_nota = re.search(r"\\NotaReconstruccion\{(.*)\}\s*\n", leer("enunciado.tex"))
nota = m_nota.group(1) if m_nota else ""
rot = {n: tuple(sp.Integer(c) for c in xyz.split(","))
       for n, xyz in re.findall(r"\\mathrm\{([A-Z])\}\((-?\d+, -?\d+, -?\d+)\)", nota)}
V.ok(set(rot) == set("OABCDEFG") and rot == caja(1, 1, 1),
     "nota: el rotulado impreso da los ocho vértices O(0,0,0) … G(0,1,1), con D, E, F, G sobre O, A, B, C")
# Sin la nota (o con un rotulado incompleto) lo anterior ya es [FALLA]; el resto se comprueba con el cubo unidad
# de ese rotulado para que V.fin() informe de todo.
K = rot if set(rot) == set("OABCDEFG") else caja(1, 1, 1)
aristas = [("O", "A"), ("A", "B"), ("B", "C"), ("C", "O"), ("D", "E"), ("E", "F"), ("F", "G"), ("G", "D"),
           ("O", "D"), ("A", "E"), ("B", "F"), ("C", "G")]
V.ok(all(dist(K[X], K[Y]) == 1 for X, Y in aristas) and all(K[s][2] == 1 for s in "DEFG")
     and all(K[s][:2] == K[t_][:2] for s, t_ in zip("DEFG", "OABC")),
     "con ese rotulado OABC-DEFG es un cubo unidad: las 12 aristas miden 1 y DEFG es la cara superior")
V.ok(vec(K["D"], K["E"]).cross(vec(K["G"], K["F"])).norm() == 0 and dist(K["D"], K["G"]) == 1
     and K["D"][2] == K["G"][2] == 1,
     "DE y FG son aristas opuestas (paralelas, a distancia 1) de la cara superior z = 1")

S = resolver(K, 1)
Pp, Qq = S["P"], S["Q"]
V.ok(Pp == (p, 0, 1) and Qq == (q, 1, 1) and dist(K["D"], Pp) == sp.sqrt(p**2) and dist(K["D"], K["E"]) == 1,
     "P = D + p·DE = (p, 0, 1), Q = G + q·GF = (q, 1, 1); DP = |p| = p en 0 ≤ p ≤ 1 y DE = 1",
     en=("solucion", r"Sean $\mathrm{P}(p, 0, 1)$ y $\mathrm{Q}(q, 1, 1)$"))
OP, PQ, QB = dist(K["O"], Pp), dist(Pp, Qq), dist(Qq, K["B"])
V.ok(sp.simplify(OP - sp.sqrt(p**2 + 1)) == 0 and sp.simplify(PQ - sp.sqrt((q - p)**2 + 1)) == 0
     and sp.simplify(QB - sp.sqrt((1 - q)**2 + 1)) == 0,
     "OP = √(p² + 1), PQ = √((q − p)² + 1), QB = √((1 − q)² + 1)",
     en=[("solucion", r"\mathrm{OP} = \sqrt{p^2 + 1}, \qquad \mathrm{QB}"), ("solucion", r"\mathrm{PQ} = \sqrt{(q - p)^2 + 1}}")])
caras = {"OAED": ("O", "A", "E", "D"), "DEFG": ("D", "E", "F", "G"), "GFBC": ("G", "F", "B", "C")}


def en_plano(cara, pts, eje, val):
    return all(sp.simplify(sp.sympify(X[eje]) - val) == 0 for X in [K[s] for s in caras[cara]] + pts)


V.ok(en_plano("OAED", [K["O"], Pp], 1, 0) and en_plano("DEFG", [Pp, Qq], 2, 1) and en_plano("GFBC", [Qq, K["B"]], 1, 1),
     "OP está en la cara OAED (y = 0), PQ en DEFG (z = 1) y QB en GFBC (y = 1): cada tramo une puntos de una cara",
     en=("solucion", r"está en la cara $\mathrm{OAED}$ ($y = 0$)"))
V.ok(S["Op"] == (0, -1, 1) and S["Bp"] == (1, 2, 1) and {sp.Abs(S["angO"]), sp.Abs(S["angB"])} == {sp.pi / 2},
     "el giro de OAED alrededor de DE (y el de GFBC alrededor de FG) que lleva la cara al plano z = 1, fuera de DEFG, "
     "es de un cuarto de vuelta y da O' = (0, −1, 1), B' = (1, 2, 1)",
     en=("solucion", r"Se gira $\mathrm{OAED}$ alrededor de $\mathrm{DE}$"))
Op, Bp = S["Op"], S["Bp"]
V.ok(sp.simplify(dist(Op, Pp) - OP) == 0 and sp.simplify(dist(Qq, Bp) - QB) == 0
     and giro(Pp, K["D"], (1, 0, 0), S["angO"]) == Pp and giro(Qq, K["G"], (1, 0, 0), S["angB"]) == Qq,
     "P y Q están en los ejes de giro y no se mueven; O'P = OP y QB' = QB para todo p, q",
     en=("solucion", r"\mathrm{O'P} = \sqrt{p^2 + 1} = \mathrm{OP}"))
# desigualdad triangular: |O'P| + |PQ| + |QB'| ≥ |O'B'| se comprueba en una malla y con igualdad en el punto hallado
f = OP + PQ + QB
fn = sp.lambdify((p, q), f, "math")
N = 60
malla = [(i / N, j / N) for i in range(N + 1) for j in range(N + 1)]
d0 = float(dist(Op, Bp))
V.ok(min(fn(u, w) for u, w in malla) >= d0 - 1e-12,
     "OP + PQ + QB = O'P + PQ + QB' ≥ O'B' en toda la malla 61 × 61 de [0, 1]²",
     en=("solucion", r"\mathrm{O'P} + \mathrm{PQ} + \mathrm{QB'} \ge \mathrm{O'B'}"))
V.ok(S["L"] == M([1, 3, 0]) and dist(Op, Bp) == sp.sqrt(10),
     "O'B' = (1, 3, 0) y |O'B'| = √(1 + 9 + 0) = √10", en=("solucion", r"\mathrm{O'B'} = \sqrt{1^2 + 3^2 + 0^2} = \sqrt{10}"))
# f es suma de normas de vectores afines en (p, q): cada componente tiene derivadas segundas nulas y f es esa suma
tr_afin = [vec(Op, Pp), vec(Pp, Qq), vec(Qq, Bp)]
V.ok(all(sp.diff(c, x, y) == 0 for T in tr_afin for c in T for x in (p, q) for y in (p, q))
     and sp.simplify(f - sum(sp.sqrt(sum(c**2 for c in T)) for T in tr_afin)) == 0,
     "OP + PQ + QB = |O'P| + |PQ| + |QB'|, suma de normas de vectores afines en (p, q): f es convexa")
crit = sp.solve([sp.diff(f, p), sp.diff(f, q)], [p, q], dict=True)
Hf = sp.hessian(f, (p, q)).subs({p: R(1, 3), q: R(2, 3)})
V.ok(crit == [{p: R(1, 3), q: R(2, 3)}] and sp.simplify(Hf[0, 0]) > 0 and sp.simplify(Hf.det()) > 0
     and sp.simplify(f.subs({p: R(1, 3), q: R(2, 3)}) - sp.sqrt(10)) == 0,
     "igualdad solo con P y Q en el segmento O'B': el único punto crítico de OP + PQ + QB es (1/3, 2/3), con hessiano "
     "definido positivo (f es convexa, suma de normas de funciones afines), y ahí la suma vale √10",
     en=("solucion", r"Hay igualdad si y solo si $\mathrm{P}$ y $\mathrm{Q}$ están en el segmento"))
V.ok(S["tP"] == R(1, 3) and S["tQ"] == R(2, 3)
     and tuple(sp.expand(c) for c in M(Op) + t * S["L"]) == (t, -1 + 3 * t, 1),
     "O' + t·O'B' = (t, −1 + 3t, 1): y = 0 en t = 1/3 e y = 1 en t = 2/3",
     en=("solucion", r"Los puntos de $\mathrm{O'B'}$ son $(t, -1 + 3t, 1)$"))
pm, qm = S["pmin"], S["qmin"]
V.confirmar("solucion", "p", pm)
V.confirmar("solucion", "q", qm)
V.ok(S["P0"] == (pm, 0, 1) and S["Q0"] == (qm, 1, 1) and 0 < pm < qm < 1
     and sp.simplify(f.subs({p: pm, q: qm}) - sp.sqrt(10)) == 0,
     "P(1/3, 0, 1) y Q(2/3, 1, 1), interiores a DE y FG (0 < 1/3 < 2/3 < 1); la suma vale √10 ahí",
     en=("solucion", r"el mínimo, $\sqrt{10}$, se alcanza solo ahí"))
P0, Q0 = S["P0"], S["Q0"]
razon = dist(K["D"], P0) / dist(K["D"], K["E"])
V.ok(razon == R(1, 3), "DP/DE = (1/3)/1 = 1/3: casilla ①",
     en=("solucion", r"\dfrac{\mathrm{DP}}{\mathrm{DE}} = \dfrac{1/3}{1} = \dfrac{1}{3}"))
# El ángulo, en el espacio
uPO, uPQ = vec(P0, K["O"]), vec(P0, Q0)
V.ok(uPO == M([-R(1, 3), 0, -1]) and uPQ == M([R(1, 3), 1, 0]),
     "PO = (−1/3, 0, −1) y PQ = (1/3, 1, 0)", en=("solucion", r"\overrightarrow{\mathrm{PO}} = \left(-\dfrac{1}{3}, 0, -1\right)"))
V.ok(uPO.dot(uPQ) == -R(1, 9), "PO · PQ = −1/9 + 0 + 0 = −1/9",
     en=("solucion", r"\overrightarrow{\mathrm{PO}} \cdot \overrightarrow{\mathrm{PQ}} = -\dfrac{1}{9} + 0 + 0"))
V.ok(norma2(uPO) == norma2(uPQ) == R(10, 9), "PO² = PQ² = 1/9 + 1 = 10/9",
     en=("solucion", r"\mathrm{PO}^2 = \dfrac{1}{9} + 1 = \dfrac{10}{9}"))
cosv = coseno(P0, K["O"], Q0)
V.ok(cosv == -R(1, 10), "cos∠OPQ = (−1/9)/(10/9) = −1/10: casilla ②",
     en=("solucion", r"\cos\angle\mathrm{OPQ} = \dfrac{-1/9}{10/9}"))
OQ2 = norma2(vec(K["O"], Q0))
V.ok(OQ2 == R(22, 9), "OQ² = 4/9 + 1 + 1 = 22/9", en=("solucion", r"\mathrm{OQ}^2 = \dfrac{4}{9} + 1 + 1"))
lc = (norma2(uPO) + norma2(uPQ) - OQ2) / (2 * sp.sqrt(norma2(uPO) * norma2(uPQ)))
V.ok(lc == cosv == -R(1, 10), "ley de cosenos: (10 + 10 − 22)/9 entre 20/9 = −1/10, igual que con el producto escalar",
     en=[("solucion", r"{= \dfrac{\mathrm{OP}^2 + \mathrm{PQ}^2 - \mathrm{OQ}^2}"), ("solucion", r"\dfrac{(10 + 10 - 22)/9}{20/9}")])
V.clave([razon, cosv])

# El otro sentido de la base: A y C intercambiados (y E y G). La simetría (x, y, z) -> (y, x, z) lleva un rotulado al
# otro, es ortogonal, y la suma y el coseno, recalculados con el otro rotulado, son los mismos.
Sim = sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 1]])
K2 = dict(K, A=K["C"], C=K["A"], E=K["G"], G=K["E"])
P2 = tuple(M(K2["D"]) + p * vec(K2["D"], K2["E"]))
Q2 = tuple(M(K2["G"]) + q * vec(K2["G"], K2["F"]))
f2 = dist(K2["O"], P2) + dist(P2, Q2) + dist(Q2, K2["B"])
V.ok(Sim.T * Sim == sp.eye(3) and all(tuple(Sim * M(K[s])) == K2[s] for s in "OABCDEFG")
     and sp.simplify(f2 - f) == 0
     and coseno(tuple(Sim * M(P0)), K2["O"], tuple(Sim * M(Q0))) == cosv
     and tuple(Sim * M(P0)) == tuple(M(K2["D"]) + pm * vec(K2["D"], K2["E"])),
     "rotulado en el otro sentido: la simetría respecto de x = y lleva un rotulado al otro, conserva distancias, "
     "da la misma suma f(p, q) y el mismo coseno −1/10 con DP/DE = 1/3")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: caja OA = a, OC = b, OD = h, con m = b + 2h
G = caja(a, b, h)
SG = resolver(G, a)
V.ok(SG["Op"] == (0, -h, h) and SG["Bp"] == (a, b + h, h),
     "generalización: los mismos giros llevan O a O'(0, −h, h) y B a B'(a, b + h, h)")
V.ok(sp.simplify(dist(SG["Op"], SG["Bp"]) - sp.sqrt(a**2 + (b + 2 * h)**2)) == 0,
     "generalización: O'B' = √(a² + m²) con m = b + 2h (franja de ancho a y largo m)",
     en=("solucion", r"\mathrm{QB} \ge \mathrm{O'B'} = \sqrt{a^2 + m^2}"))
# la cota se alcanza: P y Q de la recta caen dentro de las aristas para todo a, b, h > 0
V.ok(sp.simplify(SG["tP"] - h / (b + 2 * h)) == 0 and sp.simplify(SG["tQ"] - (b + h) / (b + 2 * h)) == 0
     and sp.simplify(SG["tP"]).is_positive and sp.simplify(SG["tQ"] - SG["tP"]).is_positive
     and sp.simplify(1 - SG["tQ"]).is_positive,
     "generalización: O'B' corta y = 0 en t = h/m y y = b en t = (b + h)/m, con 0 < h/m < (b + h)/m < 1: "
     "la cota se alcanza en cualquier caja", en=("solucion", r"\mathrm{O'B'}$ corta $y = 0$ en $t = \dfrac{h}{m}$"))
razG = sp.simplify(dist(G["D"], SG["P0"]) / dist(G["D"], G["E"]))
V.ok(sp.simplify(razG - h / (b + 2 * h)) == 0 and razG.free_symbols == {b, h},
     "generalización: DP/DE = h/m = h/(b + 2h), que no depende de a")
mm = b + 2 * h
uPOg, uPQg = vec(SG["P0"], G["O"]), vec(SG["P0"], SG["Q0"])
V.ok(sp.simplify(uPOg - M([-a * h / mm, 0, -h])) == sp.zeros(3, 1) and sp.simplify(uPQg - M([a * b / mm, b, 0])) == sp.zeros(3, 1),
     "generalización: PO = (−ah/m, 0, −h), PQ = (ab/m, b, 0)",
     en=("solucion", r"\overrightarrow{\mathrm{PO}} = \left(-\dfrac{ah}{m}, 0, -h\right)"))
cosG = coseno(SG["P0"], G["O"], SG["Q0"])
V.ok(sp.simplify(cosG + a**2 / (a**2 + mm**2)) == 0
     and sp.simplify(uPOg.dot(uPQg) + a**2 * b * h / mm**2) == 0
     and sp.simplify(sp.sqrt(norma2(uPOg)) - h / mm * sp.sqrt(a**2 + mm**2)) == 0
     and sp.simplify(sp.sqrt(norma2(uPQg)) - b / mm * sp.sqrt(a**2 + mm**2)) == 0,
     "generalización: PO·PQ = −a²bh/m², |PO| = (h/m)√(a² + m²), |PQ| = (b/m)√(a² + m²) y cos∠OPQ = −a²/(a² + m²)",
     en=("solucion", r"= -\dfrac{a^2}{a^2 + m^2}"))
V.ok(cosG.subs({a: 1, b: 1, h: 1}) == cosv and razG.subs({b: 1, h: 1}) == razon and mm.subs({b: 1, h: 1}) == 3
     and sp.simplify(cosG + 1).is_positive and sp.simplify(-cosG).is_positive,
     "generalización: con a = b = h = 1, m = 3, 1/3 y −1/10; para a, b, h > 0, −1 < cos∠OPQ < 0 (obtuso, nunca llano)")

# 2.2 La matemática detrás: ángulos iguales con la arista (Herón)
uPD, uPE = vec(P0, K["D"]), vec(P0, K["E"])
cOPD, cQPE = coseno(P0, K["O"], K["D"]), coseno(P0, Q0, K["E"])
V.ok(vec(K["D"], K["O"]).dot(vec(K["D"], P0)) == 0 and cOPD == dist(K["D"], P0) / dist(K["O"], P0) == 1 / sp.sqrt(10),
     "cos∠OPD = DP/OP = (1/3)/(√10/3) = 1/√10, en el triángulo ODP rectángulo en D",
     en=("solucion", r"\cos\angle\mathrm{OPD} = \dfrac{\mathrm{DP}}{\mathrm{OP}}"))
V.ok(uPE == M([R(2, 3), 0, 0]) and uPQ.dot(uPE) == R(2, 9) and dist(P0, Q0) == sp.sqrt(10) / 3
     and dist(P0, K["E"]) == R(2, 3) and cQPE == 1 / sp.sqrt(10) == cOPD,
     "cos∠QPE = (2/9)/((√10/3)(2/3)) = 1/√10 = cos∠OPD", en=("solucion", r"\cos\angle\mathrm{QPE} = \dfrac{"))
# en el desarrollo: O'P y PQ son rayos opuestos, y también PD y PE: los ángulos O'PD y QPE son opuestos por el vértice,
# y el giro de la cara OAED (que fija P y D) lleva el ángulo OPD al O'PD
V.ok(vec(P0, Op).cross(uPQ).norm() == 0 and vec(P0, Op).dot(uPQ) < 0 and uPD.cross(uPE).norm() == 0 and uPD.dot(uPE) < 0
     and coseno(P0, Op, K["D"]) == cOPD and giro(K["D"], K["D"], (1, 0, 0), S["angO"]) == K["D"],
     "en el desarrollo los ángulos O'PD y QPE son opuestos por el vértice; el giro fija P y D, y ∠O'PD = ∠OPD")
V.ok(sp.simplify(coseno(SG["P0"], G["O"], G["D"]) - coseno(SG["P0"], SG["Q0"], G["E"])) == 0,
     "∠OPD = ∠QPE también en cualquier caja a × b × h con el camino mínimo")
# Ley de Herón en general: A(0, α) y B(d, β) del mismo lado (α, β > 0) de la recta y = 0; X(x, 0).
al, be, dd = sp.symbols("alpha beta d", positive=True)
xh = sp.Symbol("xh", real=True)
fH = sp.sqrt(xh**2 + al**2) + sp.sqrt((dd - xh)**2 + be**2)
xs = dd * al / (al + be)                       # donde el segmento de A'(0, −α) a B corta y = 0
dfH = sp.diff(fH, xh)
cosA = xh / sp.sqrt(xh**2 + al**2)             # coseno del ángulo de XA con la dirección de X hacia el origen
cosB = (dd - xh) / sp.sqrt((dd - xh)**2 + be**2)  # coseno del ángulo de XB con la dirección de X hacia (d, 0)
d2H = al**2 / (xh**2 + al**2)**R(3, 2) + be**2 / ((dd - xh)**2 + be**2)**R(3, 2)   # suma de términos positivos
V.ok(sp.simplify(dfH.subs(xh, xs)) == 0 and sp.simplify(sp.diff(fH, xh, 2) - d2H) == 0 and d2H.is_positive
     and sp.simplify(dfH - (cosA - cosB)) == 0 and sp.simplify((cosA - cosB).subs(xh, xs)) == 0,
     "Herón, en general: con A(0, α), B(d, β), α, β > 0, la suma AX + XB es convexa en x, su único mínimo está en "
     "x = dα/(α + β), y ahí (derivada nula) los ángulos de XA y XB con la recta son iguales")
# contraejemplo de «el más corto»: otro camino que toca la recta no forma ángulos iguales
V.ok(sp.simplify((cosA - cosB).subs({al: 1, be: 1, dd: 2, xh: 0})) != 0,
     "Herón, contraejemplo de «el más corto»: con A(0, 1), B(2, 1) y X en el origen, los ángulos con la recta difieren")
# cita: B2018-1-6 coloca la pirámide en el cubo unidad [0, 1]^3 en su método directo
e18 = OFICIALES["B2018-1-6"]
sol18 = (RAIZ / "contenido" / "oficiales" / "B2018-1-6" / "solucion.tex").read_text(encoding="utf-8")
md18 = sol18[sol18.index(r"\begin{MetodoDirecto}"):sol18.index(r"\end{MetodoDirecto}")]
V.ok("pyramid" in e18["enunciado"] and r"vértices del cubo $[0, 1]^3$" in md18 and r"\mathrm{P}(0, 0, 1)" in md18
     and r"\sqrt{3}" in md18 and e18["clave"].strip() in (r"\frac{1}{3}", r"\dfrac{1}{3}"),
     "cita B2018-1-6: pirámide cuyo método directo coloca los vértices en el cubo [0, 1]³ (longitudes 1, √2, √3); "
     "clave oficial 1/3")

# 2.3 Método directo y general
V.ok(S["L"][0] == 1 and S["L"][1] == 3 and [S["tP"] * S["L"][1], S["tQ"] * S["L"][1]] == [1, 2]
     and [S["tP"] * S["L"][0], S["tQ"] * S["L"][0]] == [R(1, 3), R(2, 3)],
     "método directo: en la franja 1 × 3 el segmento avanza 1 a lo ancho en 3 de largo; cruza las aristas "
     "(a largo 1 y 2) a 1/3 y 2/3")
# u, v, w son los tramos O'P, PQ y QB' del desarrollo, leídos en el plano z = 1 con sus coordenadas (x, y): se
# obtienen de O' y B' (girados) y de P y Q (en las aristas), no se escriben a mano
tramos3 = [vec(Op, Pp), vec(Pp, Qq), vec(Qq, Bp)]
V.ok(all(c[2] == 0 for c in tramos3), "método general: los tramos O'P, PQ y QB' están en el plano z = 1 del desarrollo")
u, v, w = (M([c[0], c[1]]) for c in tramos3)
V.ok([sp.expand(c) for c in u] == [p, 1] and [sp.expand(c) for c in v] == [q - p, 1]
     and [sp.expand(c) for c in w] == [1 - q, 1],
     "método general: los tramos del desarrollo son u = (p, 1), v = (q − p, 1) y w = (1 − q, 1)")
V.ok(sp.simplify(sp.sqrt(norma2(u)) + sp.sqrt(norma2(v)) + sp.sqrt(norma2(w)) - f) == 0
     and u + v + w == M([1, 3]) and sp.sqrt(norma2(u + v + w)) == sp.sqrt(10),
     "método general: |u| + |v| + |w| es la suma OP + PQ + QB, y u + v + w = (1, 3), de norma √10",
     en=("solucion", r"\ge \lvert\vec{u} + \vec{v} + \vec{w}\rvert = \lvert(1, 3)\rvert = \sqrt{10}"))
# regla 3 (vectores r, s; aquí X_, Y_), en el espacio, que contiene al plano (tercera componente 0):
#   (|X| + |Y|)² − |X + Y|² = 2(|X||Y| − X·Y)                     … la desigualdad equivale a |X||Y| ≥ X·Y
#   |X|²|Y|² − (X·Y)² = |X × Y|²   (identidad de Lagrange)         … |X||Y| ≥ |X·Y| ≥ X·Y
#   igualdad ⇔ |X||Y| = X·Y ⇔ X·Y ≥ 0 y |X × Y| = 0
#   |X|² Y − (X·Y) X = X × (Y × X)                                  … si X × Y = 0 y X ≠ 0, Y = k X con k = X·Y/|X|² ≥ 0
#   (si X = 0, X = 0·Y); y, al revés, Y = k X con k ≥ 0 da X × Y = 0 y X·Y = k|X|² ≥ 0
x1, x2, x3, y1, y2, y3 = sp.symbols("x1 x2 x3 y1 y2 y3", real=True)
X_, Y_ = M([x1, x2, x3]), M([y1, y2, y3])
V.ok(sp.expand(norma2(X_) * norma2(Y_) - X_.dot(Y_)**2 - norma2(X_.cross(Y_))) == 0
     and sp.expand(norma2(X_ + Y_) - norma2(X_) - norma2(Y_) - 2 * X_.dot(Y_)) == 0,
     "regla 3, en el espacio: |r|²|s|² − (r·s)² = |r × s|² ≥ 0 (Lagrange) y |r + s|² = |r|² + |s|² + 2 r·s, "
     "de donde |r| + |s| ≥ |r + s|, con igualdad si y solo si r·s ≥ 0 y r × s = 0")
kx = sp.Symbol("kx", nonnegative=True)
V.ok(sp.expand(norma2(X_) * Y_ - X_.dot(Y_) * X_ - X_.cross(Y_.cross(X_))) == sp.zeros(3, 1)
     and X_.cross(kx * X_) == sp.zeros(3, 1) and sp.expand(X_.dot(kx * X_) - kx * norma2(X_)) == 0,
     "regla 3, «solo si»: |r|² s − (r·s) r = r × (s × r), así que r × s = 0 y r ≠ 0 dan s = k r con k = r·s/|r|² ≥ 0; "
     "y s = k r con k ≥ 0 da r × s = 0 y r·s = k|r|² ≥ 0")
kk = sp.Symbol("kk", nonnegative=True)
V.ok(sp.simplify(sp.sqrt(norma2(X_)) + sp.sqrt(norma2(kk * X_)) - sp.sqrt(norma2(X_ + kk * X_))) == 0,
     "regla 3: con s = k·r y k ≥ 0 hay igualdad, |r| + |kr| = |(1 + k)r|")
V.ok(sp.sqrt(2) + sp.sqrt(2) > sp.sqrt(norma2(M([1, 1]) + M([-1, -1])))
     and 1 + 1 > sp.sqrt(norma2(M([1, 0]) + M([0, 1]))),
     "regla 3, contraejemplos de la hipótesis «múltiplo por un número ≥ 0»: (1, 1) y (−1, −1) dan 2√2 > 0, "
     "y (1, 0) y (0, 1), 2 > √2")
sol_iguales = sp.solve([sp.Eq(p, q - p), sp.Eq(q - p, 1 - q)], [p, q], dict=True)
V.ok(sol_iguales == [{p: pm, q: qm}] and sp.solve([2 * p - q, 2 * q - 1 - p], [p, q], dict=True) == sol_iguales,
     "método general: u = v = w ⇔ p = q − p = 1 − q ⇔ 2p = q y 2q = 1 + p ⇔ p = 1/3, q = 2/3, lo mismo que el desarrollo",
     en=[("solucion", r"deben ser iguales: $p = q - p = 1 - q$"), ("solucion", r"p = \dfrac{1}{3}, \qquad q = \dfrac{2}{3}")])
# «mismo sentido» con segundas componentes iguales y positivas: si v = k·u con k ≥ 0 y u2 = v2 > 0, entonces k = 1
kk2 = sp.Symbol("kk2", nonnegative=True)
V.ok([u[1], v[1], w[1]] == [dist(K["O"], K["D"]), dist(K["D"], K["G"]), dist(K["G"], K["C"])]
     and len({u[1], v[1], w[1]}) == 1 and u[1] > 0
     and sp.solve(sp.Eq(kk2 * u[1], v[1]), kk2) == [1] and sp.solve(sp.Eq(kk2 * v[1], w[1]), kk2) == [1],
     "método general: las segundas componentes son las aristas OD = DG = GC del cubo, iguales y positivas; un múltiplo "
     "k ≥ 0 con la misma segunda componente tiene k = 1, así que «mismo sentido» exige vectores iguales")

# =============================================================================================
# 3. Trampa y reglas (contraejemplos de las hipótesis)
# =============================================================================================
llano = coseno(P0, Op, Q0)
V.ok(llano == -1 and cosv != llano, "Trampa: en el desarrollo O', P, Q están alineados (cos = −1), pero en el espacio "
     "cos∠OPQ = −1/10")
V.ok(dist(K["O"], P0) + dist(P0, Q0) == 2 * sp.sqrt(10) / 3 and (2 * sp.sqrt(10) / 3)**2 == R(40, 9) and OQ2 == R(22, 9) != R(40, 9),
     "Trampa, comprobación: si fuera llano, OQ = OP + PQ = 2√10/3 y OQ² = 40/9; pero OQ² = 22/9")
# regla 1, hipótesis «cada tramo en una cara»: el segmento PB atraviesa el cubo y su longitud cambia al desplegar
V.ok(dist(P0, K["B"]) == sp.sqrt(R(22, 9)) and dist(P0, Bp) == sp.sqrt(R(40, 9)),
     "regla 1, hipótesis «cada tramo en una cara»: el tramo PB, que atraviesa el cubo, mide √(22/9) en el espacio y "
     "√(40/9) en el desarrollo")
# regla 1, hipótesis «el segmento corta las aristas donde pueden estar los vértices»: si P solo puede estar en
# 1/2 ≤ p ≤ 1, el segmento O'B' corta DE fuera de esa parte y la cota √10 no se alcanza
restr = [fn(0.5 + i / (2 * N), w_) for i in range(N + 1) for w_ in [j / N for j in range(N + 1)]]
V.ok(pm < R(1, 2) and min(restr) > d0 + 0.01,
     "regla 1, contraejemplo: con P limitado a 1/2 ≤ p ≤ 1 (el segmento cruza DE en p = 1/3) el mínimo supera √10")
# regla 2, en cualquier caja a × b × h: el coseno del ángulo O'PQ, calculado con las coordenadas del desarrollo, es −1
# (P está estrictamente entre O' y Q), y el de OPQ en el espacio es mayor
llanoG = sp.simplify(coseno(SG["P0"], SG["Op"], SG["Q0"]))
V.ok(llanoG == -1 and sp.simplify(cosG - llanoG).is_positive,
     "regla 2, para toda caja: en el desarrollo P está entre O' y Q (ángulo llano, coseno −1), pero en el espacio "
     "cos∠OPQ = −a²/(a² + m²) > −1: el desarrollo no conserva ese ángulo")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
gem = leer("practica.tex")
dat = dict(re.findall(r"\\mathrm\{(OA|OC|OD)\} = (\d+)", gem))
gA, gC, gD = (sp.Integer(dat[k_]) for k_ in ("OA", "OC", "OD"))
V.ok((gA, gC, gD) == (2, 2, 1) and "directly above" in gem and "times the length" in gem,
     "gemela: OA = 2, OC = 2, OD = 1, con el rotulado y la razón DP/DE fijados en el enunciado")
KG = caja(gA, gC, gD)
SGm = resolver(KG, gA)
V.ok(KG["B"] == (2, 2, 0) and KG["E"] == (2, 0, 1) and KG["F"] == (2, 2, 1) and KG["G"] == (0, 2, 1),
     "gemela: B(2, 2, 0), D(0, 0, 1), E(2, 0, 1), F(2, 2, 1), G(0, 2, 1)",
     en=("respuestas", r"$\mathrm{O}(0, 0, 0)$, $\mathrm{B}(2, 2, 0)$"))
V.ok(SGm["P"] == (p, 0, 1) and SGm["Q"] == (q, 2, 1), "gemela: P(p, 0, 1) en DE y Q(q, 2, 1) en FG",
     en=("respuestas", r"Sean $\mathrm{P}(p, 0, 1)$ y $\mathrm{Q}(q, 2, 1)$"))
OPg, PQg, QBg = dist(KG["O"], SGm["P"]), dist(SGm["P"], SGm["Q"]), dist(SGm["Q"], KG["B"])
V.ok(sp.simplify(OPg - sp.sqrt(p**2 + 1)) == 0 and sp.simplify(PQg - sp.sqrt((q - p)**2 + 4)) == 0
     and sp.simplify(QBg - sp.sqrt((2 - q)**2 + 1)) == 0 and gC**2 == 4,
     "gemela: OP = √(p² + 1), PQ = √((q − p)² + 4), QB = √((2 − q)² + 1)",
     en=[("respuestas", r"\mathrm{OP} = \sqrt{p^2 + 1}, \qquad \mathrm{QB}"), ("respuestas", r"\mathrm{PQ} = \sqrt{(q - p)^2 + 2^2}")])
V.ok(SGm["Op"] == (0, -1, 1) and SGm["Bp"] == (2, 3, 1)
     and sp.simplify(dist(SGm["Op"], SGm["P"]) - OPg) == 0 and sp.simplify(dist(SGm["Q"], SGm["Bp"]) - QBg) == 0,
     "gemela: O'(0, −1, 1), B'(2, 3, 1), con O'P = OP y QB' = QB",
     en=("respuestas", r"Giros por $\mathrm{DE}$ y por $\mathrm{FG}$"))
fg = sp.lambdify((p, q), OPg + PQg + QBg, "math")
dg = float(dist(SGm["Op"], SGm["Bp"]))
mallag = [(2 * i / N, 2 * j / N) for i in range(N + 1) for j in range(N + 1)]
V.ok(dist(SGm["Op"], SGm["Bp"]) == 2 * sp.sqrt(5) == sp.sqrt(2**2 + 4**2) and min(fg(u_, w_) for u_, w_ in mallag) >= dg - 1e-12,
     "gemela: O'B' = √(4 + 16) = 2√5 y la suma nunca baja de 2√5 en la malla de [0, 2]²",
     en=("respuestas", r"\ge \mathrm{O'B'} = \sqrt{2^2 + 4^2} = 2\sqrt{5}"))
V.ok(SGm["tP"] == R(1, 4) and SGm["tQ"] == R(3, 4)
     and tuple(sp.expand(c) for c in M(SGm["Op"]) + t * SGm["L"]) == (2 * t, -1 + 4 * t, 1),
     "gemela: O' + t·O'B' = (2t, −1 + 4t, 1); y = 0 en t = 1/4 e y = 2 en t = 3/4",
     en=("respuestas", r"Puntos de $\mathrm{O'B'}$: $(2t, -1 + 4t, 1)$"))
pg, qg = SGm["pmin"], SGm["qmin"]
razg = dist(KG["D"], SGm["P0"]) / dist(KG["D"], KG["E"])
fG = OPg + PQg + QBg
critg = sp.solve([sp.diff(fG, p), sp.diff(fG, q)], [p, q], dict=True)
Hg = sp.hessian(fG, (p, q)).subs({p: pg, q: qg})
V.ok((pg, qg) == (R(1, 2), R(3, 2)) and 0 < pg < qg < gA and razg == R(1, 4)
     and critg == [{p: pg, q: qg}] and sp.simplify(Hg[0, 0]) > 0 and sp.simplify(Hg.det()) > 0,
     "gemela: P(1/2, 0, 1), Q(3/2, 2, 1), interiores; único punto crítico con hessiano definido positivo (mínimo único); "
     "DP/DE = (1/2)/2 = 1/4",
     en=("respuestas", r"\dfrac{\mathrm{DP}}{\mathrm{DE}} = \dfrac{1/2}{2} = \dfrac{1}{4}"))
gPO, gPQ = vec(SGm["P0"], KG["O"]), vec(SGm["P0"], SGm["Q0"])
V.ok(gPO == M([-R(1, 2), 0, -1]) and gPQ == M([1, 2, 0]), "gemela: PO = (−1/2, 0, −1), PQ = (1, 2, 0)",
     en=("respuestas", r"\overrightarrow{\mathrm{PO}} = \left(-\dfrac{1}{2}, 0, -1\right)"))
V.ok(gPO.dot(gPQ) == -R(1, 2) and sp.sqrt(norma2(gPO)) == sp.sqrt(5) / 2 and sp.sqrt(norma2(gPQ)) == sp.sqrt(5),
     "gemela: PO · PQ = −1/2, |PO| = √5/2, |PQ| = √5",
     en=("respuestas", r"\overrightarrow{\mathrm{PO}} \cdot \overrightarrow{\mathrm{PQ}} = -\dfrac{1}{2}"))
cosg = coseno(SGm["P0"], KG["O"], SGm["Q0"])
V.ok(cosg == -R(1, 5) and sp.simplify(cosG.subs({a: gA, b: gC, h: gD}) - cosg) == 0
     and sp.simplify(razG.subs({b: gC, h: gD}) - razg) == 0,
     "gemela: cos∠OPQ = (−1/2)/(5/2) = −1/5, de acuerdo con la generalización (a, b, h) = (2, 2, 1)",
     en=("respuestas", r"\dfrac{-1/2}{5/2} = -\dfrac{1}{5}"))
V.ok(dist(KG["D"], SGm["P0"]) == R(1, 2) != razg and coseno(SGm["P0"], SGm["Op"], SGm["Q0"]) == -1 != cosg,
     "gemela, «Si se obtuvo»: 1/2 es la longitud DP (no la razón 1/4), y −1 es el coseno en el desarrollo")
V.ok((razg, cosg) != (razon, cosv) and razg != razon and cosg != cosv,
     "gemela: ninguna casilla repite la del problema (1/4 ≠ 1/3, −1/5 ≠ −1/10)")
V.clave_ajena([razg, cosg])

# =============================================================================================
# 5. Figuras
# =============================================================================================
def proy(X):
    """Proyección oblicua de la figura del cubo: (x, y, z) -> (x + 0.42 y, z + 0.26 y)."""
    return (X[0] + R(42, 100) * X[1], X[2] + R(26, 100) * X[1])


def fmt(c):
    s = f"{float(c):.4f}".rstrip("0").rstrip(".")
    return s if s != "-0" else "0"


def par(X):
    return f"({fmt(X[0])},{fmt(X[1])})"


fig_c = leer("figuras/cubo.tex")
puntos_c = dict(K, P=P0, Q=Q0)
V.ok(all(par(proy(X)) in fig_c for X in puntos_c.values())
     and r"(0,0) -- (0.3333,1) -- (1.0867,1.26)" in fig_c and r"(1.0867,1.26) -- (1.42,0.26)" in fig_c,
     "figura cubo: los diez puntos y el camino O-P-Q-B son la proyección de las coordenadas verificadas")


def des(X):
    """Desarrollo: el punto (x, y, 1) del plano de DEFG se dibuja en (y + 1, x)."""
    assert X[2] == 1
    return (X[1] + 1, X[0])


A_ = giro(K["A"], K["D"], (1, 0, 0), S["angO"])
C_ = giro(K["C"], K["G"], (1, 0, 0), S["angB"])
fig_d = leer("figuras/desarrollo.tex")
puntos_d = {"O'": Op, "A'": A_, "D": K["D"], "E": K["E"], "G": K["G"], "F": K["F"], "C'": C_, "B'": Bp, "P": P0, "Q": Q0}
V.ok(A_ == (1, -1, 1) and C_ == (0, 2, 1) and all(par(des(X)) in fig_d for X in puntos_d.values())
     and r"(0,0) -- (3,1)" in fig_d and r"(0,0) rectangle (3,1)" in fig_d
     and r"\mathrm{O'B'} = \sqrt{10}" in fig_d and dist(Op, Bp) == sp.sqrt(10)
     and r"at (1,0.1667) {$\frac{1}{3}$}" in fig_d and dist(K["D"], P0) == R(1, 3),
     "figura desarrollo: franja 3 × 1, vértices girados A'(1, −1, 1) y C'(0, 2, 1), segmento O'B' = √10 y DP = 1/3")

V.fin()
