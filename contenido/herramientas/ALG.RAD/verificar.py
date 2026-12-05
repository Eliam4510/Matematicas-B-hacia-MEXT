"""Verificación de la Herramienta «Ecuaciones con radicales y raíces extrañas» (ALG.RAD).

Los renglones de la demostración son equivalencias con letras (A, B): se cubren con símbolos de
signo conocido (B ≥ 0 / B < 0), con una malla exhaustiva de valores y con la identidad del cuadrado
de una suma de radicales para A, B ≥ 0. También se comprueban los ejemplos de «Cuándo no sirve»,
incluido que en el ejemplo elegido elevar al cuadrado NO elimina los radicales.

Uso:  python contenido/herramientas/ALG.RAD/verificar.py
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t, m, a = V.simbolos("x t m a")
Ap, Bp = sp.symbols("Ap Bp", nonnegative=True)
Bn = sp.Symbol("Bn", negative=True)
Br = sp.Symbol("Br", real=True)

# Malla: A ∈ [−2, 4] y B ∈ [−2, 2] en pasos de 1/4 (todas las combinaciones de signo y los casos A = B²)
mallaA = [Fr(k, 4) for k in range(-8, 17)]
mallaB = [Fr(k, 4) for k in range(-8, 9)]


def raiz(q):
    """√q exacto (SymPy) para q ≥ 0."""
    return sp.sqrt(sp.Rational(q.numerator, q.denominator))


def eq_raiz(A, B):
    """¿√A = B? (falso si A < 0: la raíz no es real)."""
    return A >= 0 and raiz(A) == sp.Rational(B.numerator, B.denominator)


# =============================================================================================
# Resultado y demostración
# =============================================================================================
V.ok(all(eq_raiz(A, B) == (A == B * B and B >= 0) for A in mallaA for B in mallaB),
     "√A = B ⇔ A = B² y B ≥ 0 (malla de 425 pares, con B negativo, nulo y positivo)")
V.ok(all(A >= 0 for A in mallaA for B in mallaB if A == B * B), "resultado: A = B² ya garantiza A ≥ 0")
V.ok(sp.sqrt(Ap)**2 == Ap and sp.sqrt(Ap) >= 0 and all(eq_raiz(A, B) <= (B >= 0 and A == B * B) for A in mallaA for B in mallaB),
     "si √A = B: B ≥ 0 (la raíz es no negativa) y A = (√A)² = B²",
     en=("herramienta", "Si $\\sqrt{A} = B$, entonces $B \\ge 0$"))
V.ok(sp.sqrt(Br**2) == sp.Abs(Br) and sp.Abs(Bp) == Bp and sp.sqrt(Bp**2) == Bp,
     "si A = B² y B ≥ 0: √A = √(B²) = |B| = B", en=("herramienta", "Si $A = B^2$ y $B \\ge 0$"))
V.ok(sp.sqrt(Bn**2) == -Bn
     and all((A == B * B) == (eq_raiz(A, B) or eq_raiz(A, -B)) for A in mallaA for B in mallaB),
     "sin la condición: A = B² ⇔ √A = |B| ⇔ √A = B o √A = −B (la raíz extraña resuelve √A = −B)",
     en=("herramienta", "Sin la condición: $A = B^2"))
V.ok(sp.expand((sp.sqrt(Ap) + sp.sqrt(Bp))**2 - (Ap + 2 * sp.sqrt(Ap) * sp.sqrt(Bp) + Bp)) == 0
     and sp.sqrt(Ap) * sp.sqrt(Bp) == sp.sqrt(Ap * Bp),
     "(√P + √Q)² = P + 2√P√Q + Q = P + Q + 2√(PQ) para P, Q ≥ 0 (las letras son P y Q, no A y B: B ya designa el miembro sin radical)",
     en=[("herramienta", "\\Ini{\\bigl(\\sqrt{P} + \\sqrt{Q}\\bigr)^2}"),
         ("herramienta", "\\Sig{= P + Q + 2\\sqrt{PQ}}")])
# Lema de reversibilidad con los dos miembros no negativos: U = V ⇔ U² = V² y U ≤ V ⇔ U² ≤ V²
mallaN = [Fr(k, 4) for k in range(0, 17)]  # 0, 1/4, ..., 4
Un, Vn = sp.symbols("Un Vn", nonnegative=True)
V.ok(sp.expand((Un - Vn) * (Un + Vn) - (Un**2 - Vn**2)) == 0 and (Un + Vn).is_nonnegative
     and all((u + v == 0) <= (u == 0 and v == 0) for u in mallaN for v in mallaN),
     "lema: U² − V² = (U − V)(U + V), U + V ≥ 0 y U + V = 0 solo si U = V = 0 (malla de 289 pares)",
     en=("herramienta", "$U^2 - V^2 = (U - V)(U + V)$, con $U + V \\ge 0$"))
V.ok(all(((u == v) == (u * u == v * v)) and ((u <= v) == (u * u <= v * v)) for u in mallaN for v in mallaN)
     and all(((u < v) == (u * u < v * v)) for u in mallaN for v in mallaN),
     "lema: para U, V ≥ 0, U = V ⇔ U² = V² y U ≤ V ⇔ U² ≤ V² (malla exhaustiva; con un signo negativo falla: (−2)² = 2²)",
     en=("herramienta", "Por tanto, $U^2 = V^2 \\iff U = V$"))
V.ok(not all(((u == v) == (u * u == v * v)) for u in (-2, 2) for v in (-2, 2)),
     "lema: sin U, V ≥ 0 falla: (−2)² = 2² pero −2 ≠ 2")
# Suma de raíces igualada a C: √P + √Q = C ⇔ P, Q ≥ 0, C ≥ 0 y (√P + √Q)² = C² (se ensaya con enteros 0..9)
def suma_igual(P, Q, C):
    return P >= 0 and Q >= 0 and sp.sqrt(P) + sp.sqrt(Q) == C


def suma_cuadrado(P, Q, C):
    return P >= 0 and Q >= 0 and C >= 0 and P + Q + 2 * sp.sqrt(P * Q) == C**2


V.ok(all(suma_igual(P, Q, C) == suma_cuadrado(P, Q, C)
         for P in range(0, 10) for Q in range(0, 10) for C in range(-3, 6)),
     "resultado: √P + √Q = C ⇔ P, Q ≥ 0, C ≥ 0 y P + Q + 2√(PQ) = C² (la suma de raíces ya es no negativa; el dominio se impone aparte)")
V.ok(sp.sqrt(-1) * sp.sqrt(-1) != sp.sqrt((-1) * (-1)), "la hipótesis P, Q ≥ 0 hace falta: √(−1)·√(−1) = −1 ≠ 1 = √1")
# Con radicales anidados (o dos radicales) la condición de signo en cada paso NO basta:
# ejemplo: √(6 + √a) + √(6 − √a) = √26 → 12 + 2√(36 − a) = 26 → √(36 − a) = 7 > 0 → a = −13,
# que cumple el signo intermedio pero deja fuera del dominio el radicando interior a ≥ 0.
sol_anid = sp.solve(sp.Eq(12 + 2 * sp.sqrt(36 - a), 26), a)
V.ok(sol_anid == [-13] and 36 - (-13) == 49 > 0 and (26 - 12) / 2 == 7 > 0 and (-13) < 0,
     "resultado: con radicales anidados (√(6+√a)+√(6−√a)=√26), a = −13 pasa los signos pero viola el dominio a ≥ 0")
sol_dos = sp.solve(sp.Eq((x - 1) * (x - 2), 2), x)
V.ok(sorted(sol_dos) == [0, 3] and (0 - 1) * (0 - 2) == 2 > 0 and (0 - 1) < 0 and (0 - 2) < 0,
     "resultado: con dos radicales (√(x−1)·√(x−2)=√2), x = 0 da producto positivo pero viola x − 1 ≥ 0 y x − 2 ≥ 0")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
mp = sp.Symbol("mp", positive=True)
ap = sp.Symbol("ap", nonnegative=True)
V.ok(sp.expand((mp + sp.sqrt(ap)) * (mp - sp.sqrt(ap))) == mp**2 - ap,
     "cuándo sirve: (m + √a)(m − √a) = m² − a; el doble producto es 2√(m² − a)")

# Segundo uso del orden: remisiones a MEXT 2020 · Sección 2 (1) y MEXT 2025 · Sección 1 · Pregunta 1
import csv  # noqa: E402

filas = {r["id"]: r for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
e20, e25 = filas["B2020-2"], filas["B2025-1-1"]
V.ok("\\sqrt{a}" in e20["enunciado"] and "\\sqrt{b}" in e20["enunciado"] and "\\sqrt{c}" in e20["enunciado"]
     and "(1)" in e20["enunciado"] and "a≥b+c+2√(bc)" in e20["metodo"],
     "cuándo sirve: MEXT 2020 · Sección 2 (1) pide un triángulo de lados √a, √b, √c, y se resuelve con √a ≥ √b + √c ⇔ a ≥ b + c + 2√(bc)")
caras = [1, 2, 3, 4, 5, 6]
V.ok(all((sp.sqrt(a_) >= sp.sqrt(b_) + sp.sqrt(c_)) == (a_ >= b_ + c_ + 2 * sp.sqrt(b_ * c_))
         for a_ in caras for b_ in caras for c_ in caras),
     "cuándo sirve: con a, b, c ∈ {1, …, 6}, √a ≥ √b + √c ⇔ a ≥ b + c + 2√(bc) (216 ternas, igualdades incluidas)")
V.ok("\\sqrt[4]{10}" in e25["enunciado"] and "elevar a la 4" in e25["metodo"]
     and (sp.Rational(7, 8) < sp.root(10, 4) / 2) == (sp.Rational(7, 8)**4 < sp.Rational(10, 16))
     and sp.Rational(7, 8)**4 == sp.Rational(2401, 4096) < sp.Rational(10, 16),
     "cuándo sirve: MEXT 2025 · Sección 1 · Pregunta 1 compara números con radicales y se decide elevando a una potencia (positivos)")
texto_c = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok("\\VerProblema{B2020-2}" in texto_c and "\\VerProblema{B2025-1-1}" in texto_c
     and "$\\sqrt{2x + 1} - \\sqrt{x + 4} = 1$" in texto_c and "$x - 4 = 2\\sqrt{x + 4}$" in texto_c
     and "$x = 0$ o $x = 12$" in texto_c
     and "mirar el dominio de la ecuación original no basta" in texto_c
     and "no siempre la delata" not in texto_c
     and "(al sustituir, $1 - 2 = -1 \\neq 1$)" in texto_c
     and "$\\sqrt{a} \\ge \\sqrt{b} + \\sqrt{c} \\iff a \\ge b + c + 2\\sqrt{bc}$" in texto_c
     and "convierte condiciones con raíces en condiciones sin ellas" not in texto_c,
     "cuándo sirve: el texto remite a MEXT 2020 · Sección 2 y MEXT 2025 · Sección 1 · Pregunta 1 y trae el ejemplo de dos radicales comprobado abajo")
# Comprobación con varios radicales: √(2x + 1) − √(x + 4) = 1
sol_dos_rad = sp.solveset(sp.sqrt(2 * x + 1) - sp.sqrt(x + 4) - 1, x, sp.S.Reals)
V.ok(sp.expand((1 + sp.sqrt(x + 4))**2 - (2 * x + 1) + (x - 4) - 2 * sp.sqrt(x + 4)) == 0
     and sorted(sp.solve((x - 4)**2 - 4 * (x + 4), x)) == [0, 12]
     and [r for r in (0, 12) if r - 4 >= 0] == [12]
     and sol_dos_rad == sp.FiniteSet(12)
     and 2 * 0 + 1 > 0 and 0 + 4 > 0 and sp.sqrt(1) - sp.sqrt(4) == -1 != 1
     and sp.sqrt(25) - sp.sqrt(16) == 1,
     "cuándo sirve: √(2x + 1) − √(x + 4) = 1 da x − 4 = 2√(x + 4), x = 0 o 12; x = 0 deja positivos los radicandos, "
     "y de las condiciones de signo y dominio solo x − 4 ≥ 0 lo descarta; la sustitución también (1 − 2 = −1 ≠ 1); queda x = 12")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
# El ejemplo debe ser uno en que elevar al cuadrado NO quite los radicales (con x − 3√x − 4 = 0
# no sirve: x − 4 = 3√x ⇔ (x − 4)² = 9x y x ≥ 4 ya es polinómica). Se comprueban las dos maneras de
# elevar al cuadrado: el cuadrado de la suma y el de la ecuación con un radical aislado.
xp = sp.Symbol("xp", positive=True)
r2, r4 = sp.sqrt(xp), xp**sp.Rational(1, 4)
cuadrado = sp.expand((r2 + r4)**2)
aislado = sp.expand((6 - r4)**2)
V.ok(cuadrado == xp + 2 * xp**sp.Rational(3, 4) + r2 and not cuadrado.is_polynomial(xp)
     and not (aislado - xp).is_polynomial(xp),
     "cuándo no sirve: el cuadrado de √x + ⁴√x es x + 2⁴√(x³) + √x, con radicales; aislando √x = 6 − ⁴√x "
     "y elevando, x = 36 − 12⁴√x + √x, también con radicales")
x_viejo = [r for r in sp.solve((x - 4)**2 - 9 * x, x) if r >= 4]
V.ok(sp.expand((x - 4)**2 - 9 * x) == x**2 - 17 * x + 16 and x_viejo == [16],
     "cuándo no sirve: x − 3√x − 4 = 0 SÍ se resuelve con la Herramienta, (x − 4)² = 9x y x ≥ 4 da "
     "x = 16; por eso no sirve de ejemplo")
tt = sp.solve(t**2 + t - 6, t)
V.ok(r4**2 == r2 and r4 >= 0 and sp.expand((t + 3) * (t - 2)) == t**2 + t - 6
     and sorted(tt) == [-3, 2] and [r for r in tt if r >= 0] == [2] and 2**4 == 16
     and sp.solveset(sp.sqrt(x) + sp.root(x, 4) - 6, x, sp.S.Reals) == sp.FiniteSet(16)
     and sp.sqrt(16) + sp.root(16, 4) == 6,
     "cuándo no sirve: √x + ⁴√x = 6 con t = ⁴√x ≥ 0 y √x = t²: t² + t − 6 = 0, t = 2 o t = −3; solo t = 2, "
     "x = 2⁴ = 16 (√16 + ⁴√16 = 4 + 2 = 6)")
# «Cuándo no sirve» no es un renglón \F (no admite en=): se comprueba que el texto trae este ejemplo
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f in texto for f in ("$\\sqrt{x} + \\sqrt[4]{x} = 6$", "$x + 2\\sqrt[4]{x^3} + \\sqrt{x} = 36$",
                              "$t^2 + t - 6 = 0$, de raíces $t = 2$ y $t = -3$", "$x = 2^4 = 16$"))
     and "3\\sqrt{x}" not in texto,
     "cuándo no sirve: el texto usa √x + ⁴√x = 6, con las cifras comprobadas arriba, y no x − 3√x − 4 = 0")
V.ok(all(sp.real_root(sp.Rational(q), 3) ** 3 == sp.Rational(q) for q in (-8, -1, 0, 2, 27))
     and all(((u**3 == w**3) == (u == w)) for u in range(-5, 6) for w in range(-5, 6)),
     "cuándo no sirve: elevar al cubo es inyectivo en ℝ: ∛A = B ⇔ A = B³")
# Desigualdades: √A ≤ B ⇔ A ≥ 0, B ≥ 0 y A ≤ B²; la condición A ≥ 0 no es gratuita
V.ok(all((A >= 0 and raiz(A) <= sp.Rational(B.numerator, B.denominator)) == (A >= 0 and B >= 0 and A <= B * B)
         for A in mallaA for B in mallaB)
     and all(not (A >= 0) and B >= 0 and A <= B * B for A, B in ((Fr(-1), Fr(0)), (Fr(-1), Fr(1)), (Fr(-2), Fr(1, 2))))
     and not all((B >= 0 and A <= B * B) == (A >= 0 and raiz(A) <= sp.Rational(B.numerator, B.denominator))
                 for A in mallaA for B in mallaB),
     "cuándo no sirve: √A ≤ B ⇔ A ≥ 0, B ≥ 0 y A ≤ B² (malla de 425 pares); sin A ≥ 0 falla, p. ej. A = −1, B = 0")

V.fin()
