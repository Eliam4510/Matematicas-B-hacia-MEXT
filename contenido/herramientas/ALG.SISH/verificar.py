"""Verificación de la Herramienta «Sistemas lineales homogéneos y determinante» (ALG.SISH).

Los renglones de la demostración hablan de matrices genéricas de orden n: se comprueban con una
malla exhaustiva de matrices pequeñas (2×2 con entradas en {−1, 0, 1, 2}; 3×3 sobre una muestra
fija) y con identidades simbólicas para la operación de filas y las relaciones de Vieta. También
se comprueban los ejemplos de «Cuándo no sirve», incluido que de verdad no se resuelven con la
Herramienta, y la condición de hipótesis (matriz cuadrada, discriminante positivo).

Uso:  python contenido/herramientas/ALG.SISH/verificar.py
"""
import csv
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, b, c, al, be, ga, a1, a2, s = V.simbolos("a b c alpha beta gamma a_1 a_2 s")
x1, x2, x3 = V.simbolos("x1 x2 x3")
M = sp.Matrix
datos = Path(__file__).resolve().parents[3] / "datos" / "problemas.csv"
filas = {(f.get("id") or f.get("﻿id")): f for f in csv.DictReader(open(datos, encoding="utf-8"))}


def no_trivial(A):
    """¿A·x = 0 tiene alguna solución no trivial?"""
    return len(A.nullspace()) > 0


# Malla: las 256 matrices 2×2 con entradas en {−1, 0, 1, 2} y 300 matrices 3×3 con entradas en −2..2
mallas2 = [M(2, 2, list(e)) for e in itertools.product([-1, 0, 1, 2], repeat=4)]
random.seed(2024)
mallas3 = [M(3, 3, [random.randint(-2, 2) for _ in range(9)]) for _ in range(300)]
mallas3 += [M([[1, 2, 3], [2, 4, 6], [1, 0, 1]]), M([[1, 1, 0], [0, 1, 1], [1, 0, 1]])]

# =============================================================================================
# Resultado y demostración
# =============================================================================================
V.ok(all(no_trivial(A) == (A.det() == 0) for A in mallas2 + mallas3),
     "resultado: A·x = 0 tiene solución no trivial ⇔ det A = 0 (256 matrices 2×2 y 302 de 3×3)")
V.ok(all(A.det() != 0 and (A.inv() * (A * M([x1, x2, x3])) - M([x1, x2, x3])) == sp.zeros(3, 1)
         and (A.inv() * M([0, 0, 0])) == M([0, 0, 0]) for A in mallas3 if A.det() != 0),
     "si det A ≠ 0: x = A⁻¹(Ax) = A⁻¹0 = 0",
     en=("herramienta", r"\vec{x} = A^{-1}(A\vec{x}) = A^{-1}\vec{0} = \vec{0}"))
V.ok(all(A.rank() < 3 and len(A.nullspace()) == 3 - A.rank() for A in mallas3 if A.det() == 0),
     "si det A = 0, el rango es menor que n y las columnas son linealmente dependientes (dim del núcleo = n − rango)",
     en=("herramienta", r"Si $\det A = 0$, $A$ no es invertible y su rango es menor que $n$"))
V.ok(all((A * v).is_zero_matrix and any(e != 0 for e in v) and
         sum((v[i] * A.col(i) for i in range(3)), sp.zeros(3, 1)).is_zero_matrix
         for A in mallas3 if A.det() == 0 for v in A.nullspace()),
     "existe una combinación lineal no trivial de las columnas igual a 0, y es lo mismo que A·x = 0",
     en=[("herramienta", r"Existen $x_1, \dots, x_n$ no todos nulos con"),
         ("herramienta", r"A\vec{x} = x_1 c_1 + \cdots + x_n c_n = \vec{0}")])
# Sumar a una fila un múltiplo de otra: mismas soluciones y mismo determinante
ok_fila = True
for A in mallas3[:60] + mallas2:
    n = A.shape[0]
    B = A.copy()
    B[n - 1, :] = B[n - 1, :] + s * B[0, :]
    s0 = sp.Rational(3, 2)
    B0 = B.subs(s, s0)
    ok_fila = ok_fila and sp.expand(B.det() - A.det()) == 0         and all((A * v).is_zero_matrix for v in B0.nullspace())         and all((B0 * v).is_zero_matrix for v in A.nullspace())         and len(A.nullspace()) == len(B0.nullspace())
V.ok(ok_fila, "sumar a una fila un múltiplo de otra no cambia det A ni las soluciones (malla de matrices)")
V.ok(sp.expand(al * (a - a1) * (a - a2) - (al * a**2 - al * (a1 + a2) * a + al * a1 * a2)) == 0,
     "α(a − a₁)(a − a₂) = αa² − α(a₁ + a₂)a + αa₁a₂",
     en=("herramienta", r"\alpha(a - a_1)(a - a_2) = \alpha a^2 - \alpha(a_1 + a_2)\,a + \alpha a_1 a_2"))
V.ok(sp.solve([sp.Eq(-al * (a1 + a2), be), sp.Eq(al * a1 * a2, ga)], [a1 + a2, a1 * a2], dict=True) != []
     and sp.simplify(-be / al - (a1 + a2)).subs(be, -al * (a1 + a2)) == 0
     and sp.simplify(ga / al - a1 * a2).subs(ga, al * a1 * a2) == 0,
     "comparando coeficientes: a₁ + a₂ = −β/α y a₁a₂ = γ/α",
     en=("herramienta", r"a_1 + a_2 = -\dfrac{\beta}{\alpha},\quad a_1 a_2 = \dfrac{\gamma}{\alpha}"))
# Hipótesis del Resultado: con α ≠ 0 y D > 0 hay dos reales y Vieta se cumple; con D < 0 no hay reales
casos = [(1, -5, 5), (2, -3, -1), (3, 1, -4), (1, 0, -7), (-2, 5, 1)]
ok_viet = True
for A_, B_, C_ in casos:
    rs = sp.solve(A_ * a**2 + B_ * a + C_, a)
    ok_viet = ok_viet and (B_**2 - 4 * A_ * C_ > 0) and len(rs) == 2 and all(r.is_real for r in rs) \
        and sp.simplify(sum(rs) + sp.Rational(B_, A_)) == 0 and sp.simplify(rs[0] * rs[1] - sp.Rational(C_, A_)) == 0
V.ok(ok_viet, "Vieta con D > 0: dos reales, suma −β/α y producto γ/α (cinco casos)")
w = sp.Symbol("w")
sin_reales = sp.solve(w**2 + w + 1, w)
V.ok(sp.discriminant(w**2 + w + 1, w) < 0 and not any(r.is_real for r in sin_reales) and len(sin_reales) == 2
     and sp.simplify(sin_reales[0] * sin_reales[1]) == 1,
     "hipótesis: con D < 0 no hay valores reales, aunque γ/α exista (a² + a + 1: producto 1, sin raíces reales)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# El caso del propio Resultado: ax + y + z = 3x, ... (primer oficial): det = a² − 5a + 5
A5 = M([[a - 3, 1, 1], [1, a - 2, 2], [a - 2, a - 1, 4]])
V.ok(sp.expand(A5.det()) == a**2 - 5 * a + 5,
     "cuándo sirve: pasar todo a la izquierda en ax + y + z = 3x, … da det A(a) = a² − 5a + 5")
V.ok(sp.expand(M([[a - 3, 1, 1], [1, a - 2, 2], [a - 2, a - 1, 4]]).row(2) - A5.row(0) - A5.row(1)) == M([[0, 0, 1]]),
     "cuándo sirve: una combinación de filas (F₃ − F₁ − F₂) deja ceros y el determinante baja a un menor de 2×2")
V.ok(sp.expand(M([[a - 3, 1, 1], [1, a - 2, 2], [0, 0, 1]]).det() - A5.det()) == 0,
     "cuándo sirve: con los ceros, det de orden 3 = det de orden 2")
Ev = M([[2, 1], [1, 2]])
lam = sp.Symbol("lambda", real=True)
V.ok(sp.expand((Ev - lam * sp.eye(2)).det()) == lam**2 - 4 * lam + 3 and sorted(sp.solve((Ev - lam * sp.eye(2)).det(), lam)) == [1, 3]
     and all(no_trivial(Ev - r * sp.eye(2)) for r in (1, 3)),
     "cuándo sirve: A·x = λx ⇔ (A − λI)x = 0 ⇒ det(A − λI) = 0 (ejemplo [[2,1],[1,2]]: λ = 1, 3)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
Nh = M([[1, 1], [2, 2]])
bn = M([1, 3])
V.ok(Nh.det() == 0 and sp.linsolve((Nh, bn), x1, x2) == sp.EmptySet,
     "cuándo no sirve: x + y = 1, 2x + 2y = 3 tiene det = 0 y ninguna solución",
     en=None)
Nc = M([[1, 1, 1], [1, -1, 1]])
sol = sp.linsolve((Nc, M([0, 0])), x1, x2, x3)
V.ok(Nc.shape == (2, 3) and no_trivial(Nc) and Nc * M([1, 0, -1]) == M([0, 0]) and (1, 0, -1) != (0, 0, 0),
     "cuándo no sirve: x + y + z = 0 y x − y + z = 0 (2×3, sin determinante) tienen la solución no trivial (1, 0, −1)")
J = M([[1, 1], [1, 1]])
Zc = sp.zeros(2, 2)
V.ok(J.det() == 0 and Zc.det() == 0 and len(J.nullspace()) == 1 and len(Zc.nullspace()) == 2
     and J.rank() == 1 and Zc.rank() == 0,
     "cuándo no sirve: [[1,1],[1,1]] y [[0,0],[0,0]] tienen det = 0; soluciones: una recta (dim 1) y todo el plano (dim 2)")
# El texto trae estos ejemplos (el «Cuándo no sirve» no es un renglón \F: no admite en=)
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in ("$x + y = 1$ y $2x + 2y = 3$", "$x + y + z = 0$ y $x - y + z = 0$", "$(1, 0, -1)$",
                              r"\begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}", r"\begin{pmatrix} 0 & 0 \\ 0 & 0 \end{pmatrix}")),
     "cuándo no sirve: el texto usa los ejemplos comprobados arriba")

# =============================================================================================
# Operaciones de fila, grado, no homogéneo, más ecuaciones y remisiones
# =============================================================================================
# (1) Sumar un múltiplo de una fila conserva det A (linealidad en cada fila + dos filas iguales dan 0);
#     multiplicar una fila por una expresión en a también se deshace, pero multiplica det A y añade raíces falsas.
G3 = sp.Matrix(3, 3, lambda i, j: sp.Symbol(f"g{i}{j}"))
Gl = G3.copy()
Gl[2, :] = G3[2, :] + s * G3[0, :]
Gdup = G3.copy()
Gdup[2, :] = G3[0, :]
Gsplit = G3.copy()
Gsplit[2, :] = s * G3[0, :]
V.ok(sp.expand(Gl.det() - G3.det()) == 0 and sp.expand(Gdup.det()) == 0
     and sp.expand(Gl.det() - (G3.det() + sp.Matrix.vstack(G3[0, :], G3[1, :], s * G3[0, :]).det())) == 0
     and sp.expand(Gsplit.det()) == 0,
     "det A es lineal en cada fila y vale 0 con dos filas iguales: det(F₃ + sF₁) = det A + s·det(F₁, F₂, F₁) = det A (matriz 3×3 genérica)")
A_dem = M([[a - 3, 1, 1], [1, a - 2, 2], [a - 2, a - 1, 4]])
Amul = A_dem.copy()
Amul[0, :] = (a - 1) * Amul[0, :]
V.ok(sp.expand(Amul.det() - (a - 1) * A_dem.det()) == 0 and A_dem.det().subs(a, 1) != 0 and Amul.det().subs(a, 1) == 0
     and not no_trivial(A_dem.subs(a, 1)) and no_trivial(Amul.subs(a, 1)),
     "multiplicar una fila por (a − 1) multiplica det A por (a − 1) y añade la raíz falsa a = 1 (ejemplo con la matriz del primer oficial)")
V.ok(sp.expand(M([[2 * 1, 2 * 2], [3, 4]]).det() - 2 * M([[1, 2], [3, 4]]).det()) == 0
     and M([[1, 2], [3, 4]]).det() != M([[2, 4], [3, 4]]).det(),
     "multiplicar una fila por 2 multiplica det A por 2: la operación se deshace, pero cambia det A")
# (2) Fila con dos ceros: el determinante baja a un solo menor de 2×2; det(A − λI) de orden 3 es de grado 3
p_, q_, r_, s_, t_, u_, w_ = sp.symbols("p q r s t u w")
V.ok(sp.expand(M([[p_, q_, r_], [s_, t_, u_], [0, 0, w_]]).det() - w_ * (p_ * t_ - q_ * s_)) == 0,
     "una fila (0, 0, w) reduce el determinante de orden 3 a w por un menor de 2×2")
Gl3 = sp.Matrix(3, 3, lambda i, j: sp.Symbol(f"h{i}{j}"))
lam3 = sp.Symbol("lam3")
cp = sp.Poly(sp.expand((Gl3 - lam3 * sp.eye(3)).det()), lam3)
V.ok(cp.degree() == 3 and cp.LC() == -1,
     "det(A − λI) de orden 3 es siempre de grado 3 en λ (coeficiente principal −1, matriz genérica)")
# (3) No homogéneo: det ≠ 0 ⇒ solución única A⁻¹b; det = 0 ⇒ ninguna o infinitas (y las dos cosas ocurren)
random.seed(7)
ok_nh = True
n_unica = n_vacio = n_inf = 0
bs = [M([1, 3, 2]), M([0, 0, 0]), M([2, -1, 1])]
for A_ in mallas3[:120]:
    for bb in bs:
        sol_ = sp.linsolve((A_, bb), x1, x2, x3)
        if A_.det() != 0:
            n_unica += 1
            ok_nh = ok_nh and len(sol_) == 1 and list(sol_)[0] == tuple(A_.inv() * bb)
        elif sol_ == sp.EmptySet:
            n_vacio += 1
        else:
            # hay solución con det = 0: x0 + t·v (v del núcleo) también lo es, para todo t, y son distintas
            x0 = M(list(sol_)[0]).subs({x1: 0, x2: 0, x3: 0})
            nulo = A_.nullspace()
            sols = [x0 + tt_ * nulo[0] for tt_ in (0, 1, 2)] if nulo else []
            n_inf += 1
            ok_nh = (ok_nh and (A_ * x0 - bb).is_zero_matrix and len(nulo) >= 1
                     and all((A_ * sv - bb).is_zero_matrix for sv in sols)
                     and len({tuple(sv) for sv in sols}) == 3
                     and any(e.free_symbols for e in list(sol_)[0]))
V.ok(ok_nh and n_unica > 0 and n_vacio > 0 and n_inf > 0,
     f"no homogéneo: det A ≠ 0 ⇒ una sola solución x = A⁻¹b ({n_unica} casos); det A = 0 ⇒ ninguna ({n_vacio} casos) "
     f"o infinitas: con una solución x₀ y v del núcleo, x₀ + tv lo es para todo t ({n_inf} casos)")
# (4) Más ecuaciones que incógnitas: solución no trivial ⇔ rango menor que el número de incógnitas
mallas32 = [M(3, 2, [random.randint(-2, 2) for _ in range(6)]) for _ in range(300)]
V.ok(all(no_trivial(A_) == (A_.rank() < 2) for A_ in mallas32)
     and not no_trivial(M([[1, 1], [1, -1], [2, 1]])) and no_trivial(M([[1, 1], [2, 2], [3, 3]])),
     "más ecuaciones que incógnitas (3×2): solución no trivial ⇔ rango < 2 (300 matrices y dos ejemplos)")
# (5) Otras formas de la misma condición: vectores coplanares y rectas concurrentes
V.ok(all((A_.rank() < 3) == (A_.det() == 0) for A_ in mallas3),
     "tres vectores de R³ (filas) linealmente dependientes (coplanares) ⇔ det = 0")
ok_conc = True
for _ in range(300):
    r1 = [random.randint(-3, 3) for _ in range(3)]
    r2 = [random.randint(-3, 3) for _ in range(3)]
    r3 = [random.randint(-3, 3) for _ in range(3)]
    if r1[0] * r2[1] - r1[1] * r2[0] == 0:      # las dos primeras rectas deben cortarse en un punto
        continue
    xs, ys = sp.symbols("xs ys")
    pt = sp.solve([r1[0] * xs + r1[1] * ys + r1[2], r2[0] * xs + r2[1] * ys + r2[2]], [xs, ys])
    pasa = r3[0] * pt[xs] + r3[1] * pt[ys] + r3[2] == 0
    ok_conc = ok_conc and (pasa == (M([r1, r2, r3]).det() == 0))
V.ok(ok_conc, "tres rectas con las dos primeras secantes: la tercera pasa por el punto de corte ⇔ det de los coeficientes = 0")
# (6) Remisiones: comparten la idea y están en el corpus (se contrastan con su clave, sin dar su resultado)
V.ok(sp.simplify(M([[x1, -4], [9, x1 - 12]]).det() - (x1 * (x1 - 12) + 36)) == 0 and sp.solve(x1 * (x1 - 12) + 36, x1) == [6]
     and "parallel" in filas["B2023-1-6"]["enunciado"] and filas["B2023-1-6"]["clave"].split("|")[0].strip() == "6",
     "remisión: B2023-1-6, vectores paralelos ⇔ determinante 2×2 nulo, concuerda con su clave")
rec = M([[1, 2, -1], [1, -1, 2], [a, -1, 3]])
V.ok(sp.expand(rec.det()) == 3 * a - 6 and sp.solve(rec.det(), a) == [2] and "meet at one point" in filas["B2013-1-3"]["enunciado"]
     and filas["B2013-1-3"]["clave"].strip() == "2"
     and sp.solve([x1 + 2 * x2 - 1, x1 - x2 + 2], [x1, x2]) == {x1: -1, x2: 1}
     and (a * (-1) - 1 + 3).subs(a, 2) == 0,
     "remisión: B2013-1-3, rectas concurrentes: det = 3a − 6 y también cortar dos rectas y sustituir, ambos con su clave")
# Hipótesis «no nulos»: con un vector nulo det = 0 aunque no haya dirección que comparar (contraejemplo);
# en B2023-1-6 los vectores (x, −4) y (9, x − 12) nunca son nulos, sea cual sea x
V.ok(M([[0, 0], [1, 2]]).det() == 0 and M([[0, 0], [1, 2]]).row(0).is_zero_matrix
     and all(M([[v, -4], [9, v - 12]]).row(i).is_zero_matrix is False for v in range(-20, 21) for i in (0, 1)),
     "hipótesis: «paralelos» ⇔ det = 0 solo con vectores no nulos (contraejemplo (0, 0), (1, 2)); en B2023-1-6 nunca son nulos")
al_, be_ = sp.symbols("al_ be_")
V.ok(sp.expand((2 * al_ - be_) * (2 * be_ - al_) - (5 * al_ * be_ - 2 * (al_**2 + be_**2))) == 0
     and sp.expand(9 * al_ * be_ - 2 * (al_ + be_)**2 - (5 * al_ * be_ - 2 * (al_**2 + be_**2))) == 0
     and sp.Rational(9 * 7, 3) - 2 * (-2)**2 == 13 and filas["B2007-1-5"]["clave"].strip() == "13"
     and "quadratic" in filas["B2007-1-5"]["enunciado"],
     "remisión: B2007-1-5 usa suma y producto de las raíces (Vieta) sin resolver; concuerda con su clave")
xc =sp.Symbol("xc")
V.ok(sp.expand((xc - 3) * (xc + 1) * (xc - 1)) == xc**3 - 3 * xc**2 - xc + 3
     and sp.expand(xc**3 - 3 * xc**2 + 1 - (xc - 2)) == xc**3 - 3 * xc**2 - xc + 3
     and 3 - (3 + (-1)) == 1 and (1 - 2) == -1
     and "other intersection" in filas["B2023-1-4"]["enunciado"] and filas["B2023-1-4"]["clave"].strip() == "(1, -1)",
     "remisión: B2023-1-4 usa la suma de las tres raíces de una cúbica (Vieta) para la tercera intersección; concuerda con su clave")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in (r"\VerProblema{B2007-1-5}", r"\VerProblema{B2023-1-4}", r"\VerProblema{B2023-1-6}", r"\VerProblema{B2013-1-3}"))
     and "las de la cuadrática, como en" in texto and "las análogas de la cúbica, como en" in texto
     and "dos vectores no nulos del plano" in texto
     and "Si el sistema es homogéneo pero el número de ecuaciones no es igual al de incógnitas" in texto,
     "el texto remite a los cuatro oficiales contrastados arriba (Vieta de la cuadrática y de la cúbica), exige vectores no nulos y precisa que el caso de más incógnitas o ecuaciones es el homogéneo")

V.fin()
