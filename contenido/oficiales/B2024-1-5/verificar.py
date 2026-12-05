"""Verificación de MEXT 2024 · Sección 1 · Pregunta 5 (B2024-1-5).

V.fin() comprueba solo los renglones con relaciones que la máquina sabe leer; los demás
(matrices, \\det, sistemas con cases, ±, símbolos sin valor) se cubren aquí con una comprobación
explícita en=(archivo, fragmento):
  1. el oficial: sistema, matriz, determinante, discriminante, Vieta y clave;
  2. la Discusión: descomposición A(a) = aP + Q, Vieta paso a paso, rango, método directo y Sarrus;
  3. la Trampa;
  4. las tres prácticas y sus soluciones.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
datos = Path(__file__).resolve().parents[3] / "datos" / "problemas.csv"
filas = {(f.get("id") or f.get("﻿id")): f for f in csv.DictReader(open(datos, encoding="utf-8"))}
x, y, z, a, k, t = V.simbolos("x y z a k t")
a1, a2, al, be, ga = V.simbolos("a_1 a_2 alpha beta gamma")
M = sp.Matrix


def coef(eqs, vs=(x, y, z)):
    """Matriz de coeficientes de un sistema lineal homogéneo dado por expresiones = 0."""
    return M([[sp.expand(e).coeff(v) for v in vs] for e in eqs])


def no_trivial(A):
    """¿A·x = 0 tiene alguna solución no trivial?"""
    return len(A.nullspace()) > 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
orig = [a * x + y + z - 3 * x, x + a * y + 2 * z - 2 * y, a * x + a * y + 4 * z - (2 * x + y)]
mov = [(a - 3) * x + y + z, x + (a - 2) * y + 2 * z, (a - 2) * x + (a - 1) * y + 4 * z]
A = M([[a - 3, 1, 1], [1, a - 2, 2], [a - 2, a - 1, 4]])
V.ok(all(sp.expand(o - m) == 0 for o, m in zip(orig, mov)),
     "pasar todo al lado izquierdo: ax − 3x = (a − 3)x, ay − y = (a − 1)y, etc. (las tres ecuaciones)")
V.excepcion("solucion", r"(a - 3)x + y + z = 0 \\ x + (a - 2)y + 2z = 0 \\ (a - 2)x + (a - 1)y + 4z = 0",
            "sistema escrito con cases: la máquina lo lee como una cadena; se comprueba aparte")
V.ok(coef(mov) == A and coef(orig) == A, "la matriz de coeficientes del sistema ordenado es A(a)",
     en=[("solucion", r"(a - 3)x + y + z = 0 \\ x + (a - 2)y + 2z = 0 \\ (a - 2)x + (a - 1)y + 4z = 0"),
         ("solucion", r"A(a) = \begin{pmatrix} a - 3 & 1 & 1 \\ 1 & a - 2 & 2 \\ a - 2 & a - 1 & 4 \end{pmatrix}")])
detA = sp.expand(A.det())
# Criterio: solución no trivial ⇔ det = 0 (prueba con valores enteros y con las dos raíces)
raices = sp.solve(detA, a)
V.ok(all(no_trivial(A.subs(a, r)) for r in raices) and not any(no_trivial(A.subs(a, v)) for v in range(-6, 7)),
     "criterio: con a = (5 ± √5)/2 hay soluciones no triviales y con a entero entre −6 y 6 no",
     en=("solucion", r"\quad \det A(a) = 0"))
B = M([[a - 3, 1, 1], [1, a - 2, 2], [0, 0, 1]])
V.ok(sp.expand(A.det() - B.det()) == 0 and sp.simplify(A.row(2) - A.row(0) - A.row(1)) == M([[0, 0, 1]]),
     "F₃ − F₁ − F₂ = (0, 0, 1) y el determinante no cambia")
V.ok(sp.expand(1 * ((a - 3) * (a - 2) - 1 * 1) - B.det()) == 0 and sp.expand((a - 3) * (a - 2) - 1) == a**2 - 5 * a + 5,
     "desarrollo por la tercera fila: 1·[(a − 3)(a − 2) − 1·1]",
     en=("solucion", r"= 1 \cdot \bigl[(a - 3)(a - 2) - 1 \cdot 1\bigr]"))
cuad = sp.Poly(detA, a)
alfa_, beta_, gamma_ = cuad.all_coeffs()
V.ok(detA == a**2 - 5 * a + 5 and (alfa_, beta_, gamma_) == (1, -5, 5), "det A(a) = a² − 5a + 5")
Dsc = sp.discriminant(detA, a)
V.ok(Dsc == (-5)**2 - 4 * 1 * 5 == 5 and Dsc > 0 and len(set(raices)) == 2 and all(r.is_real for r in raices),
     "D = 25 − 20 = 5 > 0: dos raíces reales distintas",
     en=("solucion", r"a^2 - 5a + 5 = 0,\quad D = (-5)^2 - 4 \cdot 1 \cdot 5 = 5 > 0"))
prod = sp.simplify(raices[0] * raices[1])
V.ok(prod == sp.Rational(5, 1) == gamma_ / alfa_, "producto de raíces γ/α = 5",
     en=("solucion", r"a_1 a_2 = \dfrac{5}{1} = 5"))
V.ok(set(raices) == {(5 + sp.sqrt(5)) / 2, (5 - sp.sqrt(5)) / 2}
     and sp.simplify((5 + sp.sqrt(5)) / 2 * (5 - sp.sqrt(5)) / 2) == 5 and sp.Rational(25 - 5, 4) == 5,
     "las raíces son (5 ± √5)/2 y su producto es (25 − 5)/4 = 5")
V.clave([prod])
V.ok(float(V.fila["puntos"]) == 5 and V.fila["casillas"] == "1", "nota de la respuesta: 5 puntos, una casilla")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: A(a) = aP + Q, grado ≤ 2, γ = det Q, α = det[P₁ P₂ Q₃]
P = M([[1, 0, 0], [0, 1, 0], [1, 1, 0]])
Q = M([[-3, 1, 1], [1, -2, 2], [-2, -1, 4]])
V.ok(sp.expand(a * P + Q - A) == sp.zeros(3, 3) and Q == A.subs(a, 0) and P.col(2) == M([0, 0, 0])
     and sp.degree(detA, a) == 2,
     "A(a) = aP + Q, Q = A(0), tercera columna de P nula y det A(a) de grado 2 (no 3)")
V.ok(Q.det() == 5 == detA.subs(a, 0), "γ = det Q = det A(0) = 5")
Aq = M([[1, 0, 1], [0, 1, 2], [1, 1, 4]])
V.ok(Aq.det() == 1 == alfa_ and Aq.col(0) == P.col(0) and Aq.col(1) == P.col(1) and Aq.col(2) == Q.col(2),
     "α = det[P₁ P₂ Q₃] = 1 es el coeficiente de a²")
# el coeficiente de a² se obtiene tomando a de las columnas 1 y 2 (matriz con columnas P1, P2, Q3)
V.ok(sp.expand(sp.Matrix.hstack(a * P.col(0) + Q.col(0), a * P.col(1) + Q.col(1), Q.col(2)).det()).coeff(a, 2) == 1,
     "el coeficiente de a² de det A(a) sale de las columnas P₁, P₂ y la columna Q₃")
V.ok(sp.Rational(gamma_, alfa_) == sp.Rational(5, 1), "γ/α = 5/1 = 5")
V.ok(sp.simplify(raices[0] + raices[1]) == 5 == -beta_ / alfa_,
     "generalización: la suma de los valores es −β/α = 5")
# «si el parámetro aparece en k columnas, la ecuación es de grado ≤ k»
for kcol in (1, 2, 3):
    Gk = M(3, 3, lambda i, j: (a + i + 2 * j + 1) if j < kcol else (i + j + 1 + (i == j)))
    V.ok(sp.degree(sp.expand(Gk.det()), a) <= kcol, f"generalización: con a en {kcol} columna(s), det de grado ≤ {kcol}")
V.ok(sp.degree(sp.expand(M([[a + 1, 1, 2], [1, a + 2, 1], [2, 1, a + 3]]).det()), a) == 3,
     "generalización: con a en las tres columnas el grado puede llegar a 3")
# Hipótesis: cada elemento de grado ≤ 1 en el parámetro; también vale por filas
for kfil in (1, 2, 3):
    Gf = M(3, 3, lambda i, j: (a + i + 2 * j + 1) if i < kfil else (i + j + 1 + (i == j)))
    V.ok(sp.degree(sp.expand(Gf.det()), a) <= kfil, f"generalización: con a en {kfil} fila(s), det de grado ≤ {kfil}")
V.ok(sp.degree(sp.expand(M([[a**2, 1, 1], [1, 2, 1], [1, 1, 3]]).det()), a) == 2
     and sp.degree(sp.expand(M([[a**2, 1, 1], [1, 2, 1], [1, 1, 3]]).det()), a) > 1,
     "generalización: sin la hipótesis de grado ≤ 1 la cota falla (un elemento a² en una sola columna da grado 2 > k = 1)")
# suma y producto coinciden aquí por casualidad (5 y 5) y no en la gemela (5 y −2): −β/α ≠ γ/α en general
ag_, bg_, cg_ = sp.Poly(a**2 - 5 * a - 2, a).all_coeffs()
V.ok(-beta_ / alfa_ == gamma_ / alfa_ == 5 and (-bg_ / ag_, cg_ / ag_) == (5, -2),
     "generalización: aquí −β/α = γ/α = 5 por casualidad; en la gemela (a² − 5a − 2) son 5 y −2, distintos")
# Las remisiones a otros oficiales (B2023-1-6, B2013-1-3, B2023-1-4, B2007-1-5) viven solo en la Herramienta
# (contenido/herramientas/ALG.SISH/verificar.py las contrasta con su clave); aquí no se repiten.
texto_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok(r"\VerProblema" not in texto_sol and "en la práctica gemela ya no coinciden" in texto_sol and "$-2$" not in texto_sol,
     "la Solución no repite las remisiones de la Herramienta y no da el resultado de la práctica gemela")
# cómo se descubre F₃ − F₁ − F₂: la parte con a de F₃ es la suma de las de F₁ y F₂
pa = [A.row(i).applyfunc(lambda e: sp.expand(e).coeff(a, 1)) for i in range(3)]
V.ok(pa[0] == M([[1, 0, 0]]) and pa[1] == M([[0, 1, 0]]) and pa[2] == M([[1, 1, 0]]) and pa[2] == pa[0] + pa[1]
     and not (A.row(2) - A.row(0) - A.row(1)).has(a),
     "los coeficientes de a por fila son (1,0,0), (0,1,0) y (1,1,0); los de F₃ suman los de F₁ y F₂, y F₃ − F₁ − F₂ no tiene a",
     en=("solucion", r"Coeficientes de $a$ en cada fila: $(1, 0, 0)$, $(0, 1, 0)$ y $(1, 1, 0)$"))

# 2.2 La matemática detrás: Vieta paso a paso, rango y solución explícita
V.ok(sp.expand(al * (a - a1) * (a - a2) - (al * a**2 - al * (a1 + a2) * a + al * a1 * a2)) == 0,
     "(a − a₁)(a − a₂) = a² − (a₁ + a₂)a + a₁a₂ (factorización de Vieta)")
V.ok(sp.expand((a - a1) * (a - a2) - (a**2 - (a1 + a2) * a + a1 * a2)) == 0
     and sp.expand(detA - (a - raices[0]) * (a - raices[1])) == 0,
     "a² − 5a + 5 = (a − a₁)(a − a₂) = a² − (a₁ + a₂)a + a₁a₂ (la demostración está en la Herramienta; aquí solo se aplica)")
V.ok(sp.simplify(raices[0] + raices[1]) == 5 and sp.simplify(raices[0] * raices[1]) == 5
     and "con $a_1 + a_2 = 5$ y $a_1 a_2 = 5$:" in texto_sol,
     "a₁ + a₂ = 5 y a₁a₂ = 5 (los datos con que se calcula el discriminante en la Discusión)")
V.ok(sp.simplify((raices[0] - raices[1])**2) == 5 and 25 - 20 == 5 and 5 > 0,
     "(a₁ − a₂)² = (a₁ + a₂)² − 4a₁a₂ = 25 − 20 = 5 > 0",
     en=("solucion", r"(a_1 - a_2)^2 = (a_1 + a_2)^2 - 4 a_1 a_2 = 25 - 20 = 5 > 0"))
V.ok(sp.expand((a1 - a2)**2 - ((a1 + a2)**2 - 4 * a1 * a2)) == 0, "identidad (a₁ − a₂)² = (a₁ + a₂)² − 4a₁a₂")
ok_rango = True
for r in raices:
    Ar = A.subs(a, r)
    menor = sp.simplify(Ar[0, 1] * Ar[1, 2] - Ar[0, 2] * Ar[1, 1])
    v = M([1, 3 - r, 0])
    ok_rango = ok_rango and Ar.rank() == 2 and sp.simplify(menor - (4 - r)) == 0 and sp.simplify(menor) != 0 \
        and sp.simplify(Ar * v) == M([0, 0, 0]) and len(Ar.nullspace()) == 1
V.ok(ok_rango, "con a = (5 ± √5)/2: rango 2, menor de columnas 2 y 3 igual a 4 − a ≠ 0 y solución t(1, 3 − a, 0)")

# 2.3 Método directo y método general
V.ok(sp.simplify(A.row(2) - A.row(0) - A.row(1)) == M([[0, 0, 1]]),
     "F₃ − F₁ − F₂ = (0, 0, 1): la ecuación obtenida es z = 0")
Asub = M([[a - 3, 1], [1, a - 2]])
V.ok(Asub.det() == sp.expand((a - 3) * (a - 2) - 1) == detA and mov[0].subs(z, 0) == (a - 3) * x + y
     and mov[1].subs(z, 0) == x + (a - 2) * y,
     "con z = 0 quedan (a − 3)x + y = 0 y x + (a − 2)y = 0, de determinante a² − 5a + 5",
     en=[("solucion", r"(a - 3)x + y = 0,\quad x + (a - 2)y = 0"),
         ("solucion", r"(a - 3)(a - 2) - 1 \cdot 1 = a^2 - 5a + 5 = 0")])
pos = (a - 3) * (a - 2) * 4 + 2 * (a - 2) + (a - 1)
neg = (a - 2)**2 + 2 * (a - 3) * (a - 1) + 4
sarrus = ((A[0, 0] * A[1, 1] * A[2, 2] + A[0, 1] * A[1, 2] * A[2, 0] + A[0, 2] * A[1, 0] * A[2, 1])
          - (A[0, 2] * A[1, 1] * A[2, 0] + A[0, 0] * A[1, 2] * A[2, 1] + A[0, 1] * A[1, 0] * A[2, 2]))
V.ok(sp.expand(pos) == 4 * a**2 - 17 * a + 19 and sp.expand((a - 3) * (a - 2) * 4 + 2 * (a - 2) + (a - 1)) == sp.expand(pos)
     and sp.expand(4 * a**2 - 20 * a + 24 + 2 * a - 4 + a - 1) == 4 * a**2 - 17 * a + 19
     and sp.expand(A[0, 0] * A[1, 1] * A[2, 2] + A[0, 1] * A[1, 2] * A[2, 0] + A[0, 2] * A[1, 0] * A[2, 1]) == sp.expand(pos),
     "Sarrus: diagonales positivas 4a² − 17a + 19 (coinciden con los tres productos de la matriz)",
     en=("solucion", r"4(a - 3)(a - 2) + 2(a - 2) + (a - 1) = 4a^2 - 17a + 19"))
V.ok(sp.expand(neg) == 3 * a**2 - 12 * a + 14
     and sp.expand(a**2 - 4 * a + 4 + 2 * a**2 - 8 * a + 6 + 4) == 3 * a**2 - 12 * a + 14
     and sp.expand(A[0, 2] * A[1, 1] * A[2, 0] + A[0, 0] * A[1, 2] * A[2, 1] + A[0, 1] * A[1, 0] * A[2, 2]) == sp.expand(neg),
     "Sarrus: diagonales negativas 3a² − 12a + 14 (coinciden con los tres productos de la matriz)",
     en=("solucion", r"(a - 2)^2 + 2(a - 3)(a - 1) + 4 = 3a^2 - 12a + 14"))
V.ok(sp.expand(pos - neg) == detA == sp.expand(sarrus) == A.det(method="berkowitz").expand()
     and sp.expand((4 * a**2 - 17 * a + 19) - (3 * a**2 - 12 * a + 14)) == a**2 - 5 * a + 5,
     "Sarrus: diferencia (4a² − 17a + 19) − (3a² − 12a + 14) = a² − 5a + 5 = det A(a)",
     en=("solucion", r"\Ini{\det A(a)}{= (4a^2 - 17a + 19) - (3a^2 - 12a + 14)}"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
W = M([[a, 1, 1], [1, a, 2], [a, a, 4]])
Wd = sp.expand(W.det())
V.ok(Wd == a**2 + 3 * a - 4 and sp.solve(Wd, a) == [-4, 1] and sp.Rational(-4, 1) == -4 and -4 != 5,
     "Trampa: la matriz sin trasladar da a² + 3a − 4, de raíces −4 y 1 y producto −4 ≠ 5")
V.ok(A.det().subs(a, 1) == 1 and A.det().subs(a, -4) == 41 and not no_trivial(A.subs(a, 1)) and not no_trivial(A.subs(a, -4)),
     "Trampa: con a = 1 y con a = −4 los determinantes correctos valen 1 y 41 y el sistema original solo tiene la solución trivial")
# Comprobación (5 s): los lados derechos del sistema original no son 0; son exactamente 3x, 2y y 2x + y.
# Detecta el error declarado: moverlos cambia la matriz de W a A(a), y con W se leería otro polinomio.
lados_der = [sp.expand(i_ - o) for i_, o in zip([a * x + y + z, x + a * y + 2 * z, a * x + a * y + 4 * z], orig)]
V.ok(lados_der == [3 * x, 2 * y, 2 * x + y] and all(r != 0 for r in lados_der) and W != A
     and coef([a * x + y + z, x + a * y + 2 * z, a * x + a * y + 4 * z]) == W and coef(orig) == A
     and r"quedaban $3x$, $2y$ y $2x + y$ en el lado derecho" in (V.carpeta / "solucion.tex").read_text(encoding="utf-8"),
     "Trampa, comprobación de 5 s: los lados derechos son 3x, 2y y 2x + y (no cero); sin trasladarlos la matriz es W, y con ellos A(a)")
# la matriz mal leída, escrita en la Trampa, es la del lado izquierdo sin trasladar
V.ok(M([[1, 1, 1], [1, 1, 2], [1, 1, 4]]).det() == 0 and W.subs(a, 1) == M([[1, 1, 1], [1, 1, 2], [1, 1, 4]])
     and no_trivial(W.subs(a, 1)),
     "Trampa: con la matriz mal leída a = 1 daría soluciones no triviales (columnas 1 y 2 iguales), que el sistema original no tiene")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela
g_orig = [a * x + 2 * y + z - 4 * x, 3 * x + a * y + z - y, a * x + a * y + 3 * z - (x - y)]
g_mov = [(a - 4) * x + 2 * y + z, 3 * x + (a - 1) * y + z, (a - 1) * x + (a + 1) * y + 3 * z]
G = M([[a - 4, 2, 1], [3, a - 1, 1], [a - 1, a + 1, 3]])
V.ok(all(sp.expand(o - m) == 0 for o, m in zip(g_orig, g_mov)) and coef(g_orig) == G,
     "gemela: pasar todo al lado izquierdo da la matriz A(a) = [[a−4, 2, 1], [3, a−1, 1], [a−1, a+1, 3]]")
V.excepcion("respuestas", r"(a - 4)x + 2y + z = 0 \\ 3x + (a - 1)y + z = 0 \\ (a - 1)x + (a + 1)y + 3z = 0",
            "sistema escrito con cases: la máquina lo lee como una cadena; se comprueba aparte")
V.ok(coef(g_mov) == G, "gemela: el sistema ordenado tiene la matriz de coeficientes A(a)",
     en=("respuestas", r"(a - 4)x + 2y + z = 0 \\ 3x + (a - 1)y + z = 0 \\ (a - 1)x + (a + 1)y + 3z = 0"))
detG = sp.expand(G.det())
gr = sp.solve(detG, a)
V.ok(all(no_trivial(G.subs(a, r)) for r in gr) and not any(no_trivial(G.subs(a, v)) for v in range(-6, 8)),
     "gemela: soluciones no triviales solo con las raíces de det A(a) (y no con a entero entre −6 y 7)",
     en=("respuestas", r"\det A(a) = \det \begin{pmatrix} a - 4 & 2 & 1 \\ 3 & a - 1 & 1 \\ a - 1 & a + 1 & 3 \end{pmatrix} = 0"))
V.ok(sp.simplify(G.row(2) - G.row(0) - G.row(1)) == M([[0, 0, 1]]) and sp.expand(G.det() - M([[a - 4, 2, 1], [3, a - 1, 1], [0, 0, 1]]).det()) == 0
     and sp.expand(((a - 4) * (a - 1) - 2 * 3) - detG) == 0 and sp.expand((a - 4) * (a - 1)) == a**2 - 5 * a + 4,
     "gemela: F₃ − F₁ − F₂ = (0, 0, 1); det = (a − 4)(a − 1) − 6 = a² − 5a − 2",
     en=("respuestas", r"= 1 \cdot \bigl[(a - 4)(a - 1) - 2 \cdot 3\bigr]"))
V.ok(detG == a**2 - 5 * a - 2 and sp.discriminant(detG, a) == 33 == (-5)**2 - 4 * 1 * (-2) and len(gr) == 2
     and all(r.is_real for r in gr),
     "gemela: D = 25 + 8 = 33 > 0, dos raíces reales",
     en=("respuestas", r"D = (-5)^2 - 4 \cdot 1 \cdot (-2) = 33 > 0"))
V.ok(sp.simplify(gr[0] * gr[1]) == -2, "gemela: producto de raíces −2/1 = −2",
     en=("respuestas", r"a_1 a_2 = \dfrac{-2}{1} = -2"))
Wg = M([[a, 2, 1], [3, a, 1], [a, a, 3]])
V.ok(sp.expand(Wg.det()) == a**2 + 5 * a - 18 and sp.simplify(sp.prod(sp.solve(Wg.det(), a))) == -18 and -2 != 5 and -2 != -18,
     "gemela, «Si se obtuvo −18»: sin trasladar da a² + 5a − 18, producto −18")
V.ok(sp.simplify(gr[0] * gr[1]) == -2 and -2 != 5, "gemela: la respuesta −2 es distinta de la del oficial (5)")

# Variación
tt = sp.Symbol("t", real=True)
Bk = M([[2 - k, -1, 0], [-1, 2 - k, -1], [0, -1, 2 - k]])
orig_v = [2 * x - y - k * x, -x + 2 * y - z - k * y, -y + 2 * z - k * z]
mov_v = [(2 - k) * x - y, -x + (2 - k) * y - z, -y + (2 - k) * z]
V.ok(all(sp.expand(o - m) == 0 for o, m in zip(orig_v, mov_v)) and coef(orig_v) == Bk,
     "variación: pasar kx, ky, kz al lado izquierdo da B(k) tridiagonal con 2 − k en la diagonal")
V.excepcion("respuestas", r"(2 - k)x - y = 0 \\ -x + (2 - k)y - z = 0 \\ -y + (2 - k)z = 0",
            "sistema escrito con cases: la máquina lo lee como una cadena; se comprueba aparte")
V.ok(coef(mov_v) == Bk, "variación: el sistema ordenado tiene la matriz B(k)",
     en=("respuestas", r"(2 - k)x - y = 0 \\ -x + (2 - k)y - z = 0 \\ -y + (2 - k)z = 0"))
Bt = M([[tt, -1, 0], [-1, tt, -1], [0, -1, tt]])
detB = sp.expand(Bt.det())
ks = sp.solve(sp.expand(Bk.det()), k)
V.ok(sp.expand(Bk.det() - detB.subs(tt, 2 - k)) == 0 and detB == tt**3 - 2 * tt
     and sorted(ks, key=lambda v: float(v)) == [2 - sp.sqrt(2), 2, 2 + sp.sqrt(2)]
     and all(no_trivial(Bk.subs(k, r)) for r in ks) and not any(no_trivial(Bk.subs(k, v)) for v in (-1, 0, 1, 3, 4)),
     "variación: det = t³ − 2t con t = 2 − k; k = 2, 2 ± √2 y solo esos",
     en=[("respuestas", r"\det \begin{pmatrix} t & -1 & 0 \\ -1 & t & -1 \\ 0 & -1 & t \end{pmatrix} = 0,\quad t = 2 - k"),
         ("respuestas", r"= t^3 - t - t = t\,(t^2 - 2)")])
V.ok(sp.expand(tt * (tt**2 - 1) - (-1) * (-tt) - detB) == 0,
     "variación: desarrollo por la fila 1: t(t² − 1) − (−1)(−t)",
     en=("respuestas", r"= t\,(t^2 - 1) - (-1)\,(-t)"))
V.ok(set(sp.solve(tt * (tt**2 - 2), tt)) == {-sp.sqrt(2), 0, sp.sqrt(2)} and {2 - r for r in (0, sp.sqrt(2), -sp.sqrt(2))} == {2, 2 - sp.sqrt(2), 2 + sp.sqrt(2)},
     "variación: t = 0 o t = ±√2 ⇒ k = 2, 2 − √2, 2 + √2",
     en=[("respuestas", r"t = 0 \ \text{o}\ t = \pm\sqrt{2}"),
         ("respuestas", r"k = 2 - t \in \{2,\ 2 - \sqrt{2},\ 2 + \sqrt{2}\}")])
kmax = max(ks, key=lambda v: float(v))
tmax = 2 - kmax
V.ok(kmax == 2 + sp.sqrt(2) and tmax == -sp.sqrt(2) and sp.sqrt(2) > 0,
     "variación: el mayor es k = 2 + √2, es decir, t = −√2",
     en=("respuestas", r"Mayor: $k = 2 + \sqrt{2}$, es decir, $t = -\sqrt{2}$"))
yy = tmax * 1
zz = sp.solve(sp.Eq(-yy + tmax * z, 0), z)[0]
V.ok(yy == -sp.sqrt(2) and sp.simplify(-yy + tmax * zz) == 0 and zz == 1 and sp.simplify(-1 + tmax * yy - zz) == 0
     and sp.simplify(Bk.subs(k, kmax) * M([1, yy, zz])) == M([0, 0, 0]) and (-sp.sqrt(2)) * (-sp.sqrt(2)) == 2,
     "variación: con x = 1, y = −√2, z = 1; la fila 2 da −1 + 2 − 1 = 0",
     en=[("respuestas", r"Con $x = 1$: $y = t\,x = -\sqrt{2}$"),
         ("respuestas", r"-y + t z = \sqrt{2} - \sqrt{2}\,z = 0 \iff z = 1"),
         ("respuestas", r"Fila 2: $-1 + t\,y - z = -1 + 2 - 1 = 0$")])
Bm = Bk.subs(k, kmax)
V.ok(Bm.rank() == 2 and len(Bm.nullspace()) == 1 and M([[-1, 0], [tmax, -1]]).det() == 1
     and Bm[0, 1] == -1 and Bm[0, 2] == 0 and Bm[1, 1] == tmax and Bm[1, 2] == -1,
     "variación: rango 2 (menor de filas 1 y 2, columnas 2 y 3, igual a 1): solución con x = 1 única",
     en=("respuestas", r"El rango es 2: el menor de las filas 1 y 2, columnas 2 y 3, vale"))
V.ok(Bk.det().subs(k, 0) == 4 and (tt * (tt**2 - 2)).subs(tt, 2) == 2 * 2 == 4 and 4 != 0
     and not no_trivial(Bk.subs(k, 0)) and not no_trivial(Bk.subs(k, sp.sqrt(2))) and not no_trivial(Bk.subs(k, -sp.sqrt(2))),
     "variación, «Si se obtuvo»: con k = 0, ±√2 el determinante no se anula (en k = 0 vale 4)")
V.ok(set(ks) != {5} and kmax != 5, "variación: ninguna respuesta coincide con la del oficial")

# Transferencia
U = M([[a, 1, 1], [4, a - 1, 1], [a + 8, 2 * a - 1, 6]])
V.ok(sp.simplify(U.row(2) - U.row(0) - 2 * U.row(1)) == M([[0, 0, 3]]),
     "transferencia: w = u + 2v + (0, 0, 3)")
V.ok(sp.expand(U.det()) == 3 * (a**2 - a - 4) and sp.expand(M([[a, 1, 1], [4, a - 1, 1], [0, 0, 3]]).det() - U.det()) == 0
     and sp.expand(3 * (a * (a - 1) - 1 * 4) - U.det()) == 0,
     "transferencia: det = 3[a(a − 1) − 1·4] = 3(a² − a − 4)",
     en=[("respuestas", r"= 3 \cdot \bigl[a(a - 1) - 1 \cdot 4\bigr]"), ("respuestas", r"= 3\,(a^2 - a - 4)")])
V.ok(len([r for r in range(-6, 7) if U.subs(a, r).rank() < 3]) == 0
     and all(U.subs(a, r).rank() < 3 for r in sp.solve(a**2 - a - 4, a)),
     "transferencia: las filas son dependientes solo con las raíces de a² − a − 4",
     en=("respuestas", r"\det \begin{pmatrix} a & 1 & 1 \\ 4 & a - 1 & 1 \\ a + 8 & 2a - 1 & 6 \end{pmatrix} = 0"))
V.ok(sp.discriminant(a**2 - a - 4, a) == (-1)**2 - 4 * 1 * (-4) == 17 and 17 > 0,
     "transferencia: D = 1 + 16 = 17 > 0",
     en=("respuestas", r"a^2 - a - 4 = 0,\quad D = (-1)^2 - 4 \cdot 1 \cdot (-4) = 17 > 0"))
tr = sp.solve(a**2 - a - 4, a)
V.ok(sp.simplify(sum(tr)) == 1 == -sp.Rational(-1, 1) / 1 and set(tr) == {(1 + sp.sqrt(17)) / 2, (1 - sp.sqrt(17)) / 2},
     "transferencia: la suma de raíces es 1; raíces (1 ± √17)/2",
     en=[("respuestas", r"a_1 + a_2 = -\dfrac{-1}{1} = 1"),
         ("respuestas", r"a = \dfrac{1 \pm \sqrt{17}}{2}")])
V.ok(sp.simplify((1 + sp.sqrt(17)) / 2 + (1 - sp.sqrt(17)) / 2) == 1 and sum(tr) != -1 and sum(tr) != 5,
     "transferencia: suma 1, distinta de −1 («Si se obtuvo») y de la respuesta del oficial")

# =============================================================================================
# 4 bis. Prácticas adicionales (practica.tex, tras la transferencia): combinada (d) e inversa (e).
# Las respuestas no coinciden con la clave de ningún oficial; cada cifra se contrasta con SymPy.
# =============================================================================================
R_ = sp.Rational
cc_, = V.simbolos("cc")


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(datos, encoding="utf-8-sig"))}


def sin_coincidencia(nombre, resp):
    """Ninguna clave oficial es igual al conjunto de respuestas, ni está contenida en él (si tiene varias
    casillas), ni, si la práctica tiene una sola respuesta, es esa respuesta."""
    resp = {_norm_clave(t_) for t_ in resp}
    iguales = [i for i, cl in _claves.items() if set(cl) == resp]
    contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= resp]
    unica = [i for i, cl in _claves.items() if len(resp) == 1 and cl == tuple(resp)]
    V.ok(not iguales and not contenidas and not unica,
         f"práctica {nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")


# ---- Combinada (d): sistema 2×2 con parámetros a y k; determinante a² − ka − k y su discriminante en a
sis_c = [a * x + k * y, x + a * y - k * y]
Mc = coef(sis_c, (x, y))
V.ok(Mc == M([[a, k], [1, a - k]]),
     "combinada: pasar ky al lado izquierdo en la segunda ecuación da la matriz [[a, k], [1, a − k]]",
     en=("respuestas:combinada", r"\begin{cases} ax + ky = 0 \\ x + (a - k)\,y = 0 \end{cases}"))
det_c = sp.expand(Mc.det())
V.ok(det_c == a**2 - k * a - k and sp.expand(a * (a - k) - k * 1) == det_c,
     "combinada: det = a(a − k) − k·1 = a² − ka − k",
     en=("respuestas:combinada", r"\det = a\,(a - k) - k \cdot 1 = a^2 - ka - k = 0"))
# Soluciones no triviales ⇔ det = 0 (muestras)
V.ok(all(no_trivial(Mc.subs({a: av, k: kv})) == (det_c.subs({a: av, k: kv}) == 0)
         for av in (-3, -2, -1, 0, 1, 2, 3) for kv in (-5, -4, -2, 0, 1, 3)),
     "combinada: el sistema tiene soluciones no triviales exactamente cuando det = 0 (42 pares (a, k))")
disc_k = sp.discriminant(det_c, a)
V.ok(sp.expand(disc_k) == k**2 + 4 * k and sp.expand((-k)**2 - 4 * 1 * (-k)) == k**2 + 4 * k == sp.expand(k * (k + 4)),
     "combinada: D = (−k)² − 4·1·(−k) = k² + 4k = k(k + 4)",
     en=("respuestas:combinada", r"D = (-k)^2 - 4 \cdot 1 \cdot (-k) = k^2 + 4k = k\,(k + 4)"))
V.ok(sp.solve(disc_k, k) == [-4, 0] and all(len(sp.solve(det_c.subs(k, kv), a)) == 1 for kv in (-4, 0))
     and all(len(sp.solve(det_c.subs(k, kv), a)) == 2 for kv in (-6, -5, 1, 3)),
     "combinada (1): con exactamente un valor de a solo cuando D = 0, es decir, k = 0 o k = −4; con otros k hay 0 o 2",
     en=("respuestas:combinada", r"D = 0 \iff k = 0 \ \text{o}\ k = -4"))
V.ok(sp.solve(det_c.subs(k, 0), a) == [0] and det_c.subs(k, 0) == a**2 and no_trivial(Mc.subs({a: 0, k: 0})),
     "combinada: con k = 0, a² = 0 ⇒ a = 0, y con a = 0 el sistema es 0 = 0, x = 0: solución (0, t) no trivial",
     en=("respuestas:combinada", r"a^2 = 0"))
V.ok(sp.expand(det_c.subs(k, -4)) == a**2 + 4 * a + 4 == sp.expand((a + 2)**2) and sp.solve(det_c.subs(k, -4), a) == [-2]
     and no_trivial(Mc.subs({a: -2, k: -4})),
     "combinada: con k = −4, a² + 4a + 4 = (a + 2)² = 0 ⇒ a = −2, y el sistema es no trivial",
     en=("respuestas:combinada", r"a^2 + 4a + 4 = (a + 2)^2 = 0"))
V.ok(sp.solveset(sp.expand(k * (k + 4)) < 0, k, sp.S.Reals) == sp.Interval.open(-4, 0)
     and all(sp.solveset(det_c.subs(k, kv), a, sp.S.Reals) == sp.S.EmptySet for kv in (R_(-39, 10), -3, -2, -1, R_(-1, 10)))
     and all(sp.solveset(det_c.subs(k, kv), a, sp.S.Reals) != sp.S.EmptySet for kv in (-4, -5, 0, 1)),
     "combinada (2): D < 0 ⇔ −4 < k < 0, y ahí la ecuación en a no tiene raíces reales (muestras); fuera, sí",
     en=("respuestas:combinada", r"D < 0 \iff k\,(k + 4) < 0 \iff -4 < k < 0"))
V.ok(sp.expand((-2) * x - 4 * y).subs({x: -2 * t, y: t}) == 0 and sp.expand(x + 2 * y).subs({x: -2 * t, y: t}) == 0
     and Mc.subs({a: -2, k: -4}).nullspace()[0].T.tolist()[0] == [-2, 1],
     "combinada: con k = −4 y a = −2, las dos ecuaciones son la misma y las soluciones son (−2t, t)",
     en=("respuestas:combinada", r"-2x - 4y = 0"))
V.ok(sp.expand(det_c.subs(k, -2)) == a**2 + 2 * a + 2 and sp.discriminant(a**2 + 2 * a + 2, a) == 4 - 8 == -4,
     "combinada: con k = −2 la ecuación es a² + 2a + 2 = 0 y D = 4 − 8 = −4 < 0",
     en=("respuestas:combinada", r"a^2 + 2a + 2 = 0"))
V.ok(all(len(sp.solve(det_c.subs(k, kv), a)) == 1 for kv in (-4, 0)) and disc_k.subs(k, 0) == disc_k.subs(k, -4) == 0,
     "combinada, «Si se obtuvo −4 ≤ k ≤ 0»: en los extremos D = 0 y hay exactamente un valor de a, no ninguno")
# La combinada usa los dos sub-temas: sin el discriminante no se decide; sin el determinante no hay ecuación
V.ok(sp.Poly(det_c, a).degree() == 2 and sp.Poly(det_c, a).all_coeffs() == [1, -k, -k],
     "combinada: la condición det = 0 es cuadrática en a con coeficientes −k y −k (ALG.SISH y CUA.DISC)")
sin_coincidencia("combinada", {"0", "-4", "(-4,0)"})

# ---- Inversa (e): el sistema oficial con 3x → cx; determinante a² + (1 − 2c)a + 6c − 13
sis_e = [a * x + y + z - cc_ * x, x + a * y + 2 * z - 2 * y, a * x + a * y + 4 * z - (2 * x + y)]
Me = coef(sis_e)
V.ok(Me == M([[a - cc_, 1, 1], [1, a - 2, 2], [a - 2, a - 1, 4]]),
     "inversa: con todo a la izquierda, la matriz es [[a − c, 1, 1], [1, a − 2, 2], [a − 2, a − 1, 4]]",
     en=("respuestas:inversa", r"A = \begin{pmatrix} a - c & 1 & 1 \\ 1 & a - 2 & 2 \\ a - 2 & a - 1 & 4 \end{pmatrix}"))
V.ok(sp.simplify(Me.row(2) - Me.row(0) - Me.row(1)) == M([[cc_ - 3, 0, 1]])
     and sp.expand(Me.det() - M([[a - cc_, 1, 1], [1, a - 2, 2], [cc_ - 3, 0, 1]]).det()) == 0,
     "inversa: F₃ − F₁ − F₂ = (c − 3, 0, 1) y el determinante no cambia",
     en=("respuestas:inversa", r"F_3 - F_1 - F_2 = (c - 3,\ 0,\ 1)"))
det_e = sp.expand(Me.det())
V.ok(sp.expand(det_e - (a**2 + (1 - 2 * cc_) * a + 6 * cc_ - 13)) == 0
     and sp.expand((cc_ - 3) * (4 - a) + ((a - cc_) * (a - 2) - 1) - det_e) == 0
     and sp.expand(2 - (a - 2)) == 4 - a,
     "inversa: det A = (c − 3)(4 − a) + [(a − c)(a − 2) − 1] = a² + (1 − 2c)a + 6c − 13",
     en=[("respuestas:inversa", r"\Ini[Por la fila 3:]{\det A}{= (c - 3)(4 - a) + \bigl[(a - c)(a - 2) - 1\bigr]}"),
         ("respuestas:inversa", r"\Sig{= a^2 + (1 - 2c)\,a + 6c - 13}")])
V.ok(det_e.subs(cc_, 3) == a**2 - 5 * a + 5, "inversa: con c = 3 se recupera el determinante del oficial, a² − 5a + 5")
c1 = sp.solve(sp.Eq(6 * cc_ - 13, 11), cc_)
V.ok(c1 == [4] and sp.Poly(det_e, a).all_coeffs()[2] == 6 * cc_ - 13,
     "inversa (1): el producto de las raíces es 6c − 13 = 11 ⇔ c = 4",
     en=("respuestas:inversa", r"a_1 a_2 = 6c - 13 = 11 \iff c = 4"))
disc_e = sp.expand(sp.discriminant(det_e, a))
V.ok(disc_e == 4 * cc_**2 - 28 * cc_ + 53 == sp.expand((2 * cc_ - 7)**2 + 4) and disc_e.subs(cc_, 4) == 5
     and sp.expand((1 - 2 * cc_)**2 - 4 * (6 * cc_ - 13)) == disc_e,
     "inversa: D = (1 − 2c)² − 4(6c − 13) = (2c − 7)² + 4 > 0 para todo c; con c = 4, D = 5",
     en=("respuestas:inversa", r"D = (1 - 2c)^2 - 4\,(6c - 13) = (2c - 7)^2 + 4 > 0"))
r4 = sorted(sp.solve(det_e.subs(cc_, 4), a))
V.ok(sp.simplify(r4[0] * r4[1]) == 11 and r4 == [(7 - sp.sqrt(5)) / 2, (7 + sp.sqrt(5)) / 2]
     and all(no_trivial(Me.subs({cc_: 4, a: rr})) for rr in r4),
     "inversa (1): con c = 4 las raíces son (7 ± √5)/2, reales, de producto 11, y con ellas el sistema es no trivial")
c2 = sp.solve(det_e.subs(a, 1), cc_)
V.ok(sp.expand(det_e.subs(a, 1)) == 4 * cc_ - 11 and sp.expand(1 + (1 - 2 * cc_) + 6 * cc_ - 13) == 4 * cc_ - 11 and c2 == [R_(11, 4)],
     "inversa (2): det A(1) = 1 + (1 − 2c) + 6c − 13 = 4c − 11 = 0 ⇔ c = 11/4",
     en=("respuestas:inversa", r"1 + (1 - 2c) + 6c - 13 = 4c - 11 = 0"))
r2 = sorted(sp.solve(det_e.subs(cc_, R_(11, 4)), a))
V.ok(r2 == [1, R_(7, 2)] and sp.Poly(det_e, a).all_coeffs()[1].subs(cc_, R_(11, 4)) == R_(-9, 2)
     and 2 * R_(11, 4) - 1 == R_(9, 2) and R_(9, 2) - 1 == R_(7, 2),
     "inversa (2): con c = 11/4 las raíces son 1 y 7/2; suma 2c − 1 = 9/2, y el otro valor es 9/2 − 1 = 7/2",
     en=("respuestas:inversa", r"a_1 + a_2 = 2c - 1 = \dfrac{9}{2}"))
V.ok(6 * R_(11, 4) - 13 == R_(7, 2) == 1 * R_(7, 2) and all(no_trivial(Me.subs({cc_: R_(11, 4), a: rr})) for rr in r2),
     "inversa (2): producto 6c − 13 = 7/2 = 1·7/2, y con a = 1 y a = 7/2 el sistema es no trivial",
     en=("respuestas:inversa", r"a_1 a_2 = 6c - 13 = \dfrac{7}{2} = 1 \cdot \dfrac{7}{2}"))
V.ok(sp.solve(sp.Eq(2 * cc_ - 1, 11), cc_) == [6] and 6 * 6 - 13 == 23 != 11,
     "inversa, «Si se obtuvo c = 6»: la suma 2c − 1 = 11 da c = 6, y con él el producto es 6·6 − 13 = 23")
V.ok(c1 != c2 and R_(11, 4) != 4,
     "inversa: la respuesta de (1) (c = 4) y la de (2) (c = 11/4) son distintas")
sin_coincidencia("inversa (1)", {"4"})
sin_coincidencia("inversa (2)", {r"\frac{11}{4}", r"\frac{7}{2}"})

V.fin()
