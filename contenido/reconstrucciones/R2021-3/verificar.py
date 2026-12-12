"""Verificación de R6 · MEXT 2021 · Sección 3 (R2021-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv (V.clave), con todos los valores
     calculados por integración directa de cos^n x en [0, π], sin usar la fórmula de reducción;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no interpreta (integrales con exponente simbólico, «n ≥ 2», derivadas con prima,
     cadenas de productos): la relación I_n = (n − 1)(I_{n−2} − I_n), su unicidad, los índices impares, la
     cadena hasta I_0 y la forma bπ/2^c con b impar y su unicidad;
  3. la Discusión (fórmula cerrada y su exponente de 2, simetría x ↦ π − x, integrales en [0, π/2], método directo),
     con un contraejemplo de cada hipótesis de «Lo que te llevas»; la Trampa y la cita a otro problema;
  4. la práctica gemela: misma estructura (reducción por partes con término evaluado nulo, índices impares nulos,
     índice par con b impar), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor de respuestas.tex;
  5. las coordenadas de la figura, leídas de figuras/solucion.tex.

Uso:  python contenido/reconstrucciones/R2021-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
x, n, t, a = V.simbolos("x n t a")
R = sp.Rational
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# El enunciado de la gemela se lee del texto impreso (practica.tex): el límite de integración, el coeficiente de la
# relación del inciso (1), el índice del inciso (2) y el del inciso (3) salen de ahí, no están escritos aquí.
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")


def forma_gemela(tex):
    """(límite de integración, coeficiente de la relación, índice del inciso 2, índice del inciso 3) del enunciado
    de la gemela, o None si el enunciado no tiene la forma esperada (cuatro incisos con sus casillas 1–4)."""
    m_def = re.search(r"For any positive integer \$n\$, let\s*\\\[ K_n = \\int_0\^\{([^{}]+)\} \\cos\^n x\\,dx = "
                      r"\\int_0\^\{\1\} \\cos\^\{n-1\} x \\cos x\\,dx\. \\\]", tex)
    m_rel = re.search(r"Find the integer \$a\$ such that \$K_n = \((n [+-] a)\)\(K_\{n-2\} - K_n\)\$\.\s*"
                      r"\$a = \\casilla\{1\}\$", tex)
    m_val = re.search(r"Find the value of \$K_\{(\d+)\}\$\.\s*\$K_\{\1\} = \\casilla\{2\}\$", tex)
    m_bpi = re.search(r"Find the natural numbers \$b\$ and \$c\$ such that \$K_\{(\d+)\} = \\dfrac\{b\\pi\}\{2\^c\}\$, "
                      r"where \$b\$ is an odd number\.\s*\$b = \\casilla\{3\}\\qquad c = \\casilla\{4\}\$", tex)
    if not (m_def and m_rel and m_val and m_bpi):
        return None
    return (L.a_sympy(m_def.group(1), {}), sp.sympify(m_rel.group(1), locals={"n": n, "a": a}),
            int(m_val.group(1)), int(m_bpi.group(1)))


FORMA = forma_gemela(PRACTICA)
FORMA_OK = V.ok(FORMA is not None and FORMA[0] == 2 * sp.pi and FORMA[1] == n + a and FORMA[2] % 2 == 1 and FORMA[3] % 2 == 0
     and FORMA[3] >= 4,
     "gemela: el enunciado impreso (practica.tex) tiene la forma esperada: K_n = ∫_0^{2π} cos^n x dx, relación "
     "K_n = (n + a)(K_{n−2} − K_n), K_m con m impar en el inciso (2) y K_m = bπ/2^c con m par y m ≥ 4 en el inciso (3), "
     "con las casillas 1 a 4")
if not FORMA_OK:
    V.fin()                                             # termina con falla: sin la forma no hay datos que usar
LIM, REL, IDX_IMPAR, IDX_BPI = FORMA                    # límite superior, coeficiente (n + a), m del inciso 2, m del inciso 3


def integral(k, lo=0, hi=sp.pi):
    """∫ cos^k x dx entre lo y hi, por integración directa (k entero ≥ 0)."""
    return sp.simplify(sp.integrate(sp.cos(x)**k, (x, lo, hi)))


def I(k):
    return integral(k)                      # I_k, en [0, π]


def K(k):
    return integral(k, 0, LIM)              # K_k, en [0, LIM] (LIM = 2π, leído del enunciado de la gemela)


def W(k):
    return integral(k, 0, sp.pi / 2)        # W_k, en [0, π/2]


def s2(k):
    """Número de cifras 1 de k en base 2."""
    return bin(k).count("1")


TOPE_C = 60                                 # formas_bpi prueba c = 1, …, TOPE_C − 1


def formas_bpi(valor, tope=TOPE_C, impar=True):
    """Pares (b, c) con b entero positivo (impar si impar=True), c natural y b·π/2^c = valor."""
    r = sp.nsimplify(sp.simplify(valor / sp.pi))
    return [(r * 2**c, c) for c in range(1, tope)
            if (r * 2**c).is_integer and r * 2**c > 0 and (not impar or int(r * 2**c) % 2 == 1)]


# =============================================================================================
# 1. Solución · inciso (1): la relación entre I_n e I_{n-2}
# =============================================================================================
I0, I1, I2 = I(0), I(1), I(2)
V.ok(I0 == sp.pi and I2 == sp.pi / 2 and I1 == 0, "valores de arranque por integración directa: I_0 = π, I_1 = 0, I_2 = π/2")
u, v = sp.cos(x)**(n - 1), sp.sin(x)
V.ok(sp.simplify(sp.diff(u, x) + (n - 1) * sp.cos(x)**(n - 2) * sp.sin(x)) == 0 and sp.diff(v, x) == sp.cos(x)
     and sp.simplify(u * sp.diff(v, x) - sp.cos(x)**n) == 0,
     "u = cos^{n−1}x tiene u' = −(n − 1)cos^{n−2}x·sin x, v = sin x tiene v' = cos x, y u·v' = cos^n x",
     en=("solucion", "Se toma $u = \\cos^{n-1}x$ y $v' = \\cos x$"))
# fórmula de partes con el signo menos de u': u'·v = −(n − 1)cos^{n−2}x·sin²x
V.ok(sp.simplify(sp.diff(u, x) * v + (n - 1) * sp.cos(x)**(n - 2) * sp.sin(x)**2) == 0
     and all(sp.simplify(I(k) - ((sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, sp.pi) - (sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, 0)
                                 + (k - 1) * sp.integrate(sp.cos(x)**(k - 2) * sp.sin(x)**2, (x, 0, sp.pi)))) == 0
             for k in range(2, 13)),
     "partes: I_n = [cos^{n−1}x sin x]_0^π + (n − 1)∫cos^{n−2}x sin²x dx, comprobado para n = 2, …, 12 por integración directa",
     en=("solucion", "\\bigl[\\cos^{n-1}x\\sin x\\bigr]_0^{\\pi} + (n - 1)\\int_0^{\\pi}"))
V.ok(all(((sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, sp.pi) - (sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, 0)) == 0
         for k in range(2, 13)),
     "el término evaluado cos^{n−1}π sin π − cos^{n−1}0 sin 0 vale 0 para n = 2, …, 12",
     en=("solucion", "Término evaluado"))
V.ok(all(sp.simplify(sp.integrate(sp.cos(x)**(k - 2) * sp.sin(x)**2, (x, 0, sp.pi))
                     - sp.integrate(sp.cos(x)**(k - 2) * (1 - sp.cos(x)**2), (x, 0, sp.pi))) == 0 for k in range(2, 13))
     and sp.simplify(sp.sin(x)**2 - (1 - sp.cos(x)**2)) == 0,
     "sin²x = 1 − cos²x en el integrando: las dos integrales coinciden para n = 2, …, 12",
     en=("solucion", "\\Ini{I_n}{= (n - 1)\\int_0^{\\pi}\\operatorname{cos}^{n-2}x\\,(1 - \\cos^2 x)"))
V.ok(sp.simplify(sp.cos(x)**(n - 2) * (1 - sp.cos(x)**2) - (sp.cos(x)**(n - 2) - sp.cos(x)**n)) == 0
     and all(sp.simplify(sp.integrate(sp.cos(x)**(k - 2) * (1 - sp.cos(x)**2), (x, 0, sp.pi))
                         - (I(k - 2) - I(k))) == 0 for k in range(2, 13)),
     "cos^{n−2}x(1 − cos²x) = cos^{n−2}x − cos^n x, y la integral es I_{n−2} − I_n (n = 2, …, 12)",
     en=[("solucion", "\\Bigl(\\int_0^{\\pi}\\operatorname{cos}^{n-2}x\\,dx"),
         ("solucion", "\\Sig{= (n - 1)\\,(I_{n-2} - I_n)}")])
rel = all(sp.simplify((k - 1) * (I(k - 2) - I(k)) - I(k)) == 0 for k in range(2, 21))
V.ok(rel, "relación I_n = (n − 1)(I_{n−2} − I_n) comprobada por integración directa para n = 2, …, 20")
# Prueba general (n entero positivo simbólico): con F = cos^{n−1}x·sin x se tiene
#   F' = cos^n x − (n − 1)cos^{n−2}x(1 − cos²x) = n·cos^n x − (n − 1)cos^{n−2}x,
# y F(π) − F(0) = 0 porque sin 0 = sin π = 0. Integrando F' en [0, π] (linealidad de la integral):
#   0 = n·I_n − (n − 1)·I_{n−2}, es decir, I_n = (n − 1)(I_{n−2} − I_n), para todo n ≥ 2.
ng = sp.Symbol("n", integer=True, positive=True)
mg = sp.Symbol("m", integer=True, positive=True)
Fg = sp.cos(x)**(ng - 1) * sp.sin(x)
der_g = sp.cos(x)**ng - (ng - 1) * sp.cos(x)**(ng - 2) * (1 - sp.cos(x)**2)
V.ok(sp.simplify(sp.diff(Fg, x) - der_g) == 0
     and sp.simplify(der_g - (ng * sp.cos(x)**ng - (ng - 1) * sp.cos(x)**(ng - 2))) == 0
     and Fg.subs(x, sp.pi) - Fg.subs(x, 0) == 0,
     "prueba general (n simbólico): (cos^{n−1}x sin x)' = n cos^n x − (n − 1)cos^{n−2}x y "
     "[cos^{n−1}x sin x]_0^π = 0; integrando, n·I_n = (n − 1)I_{n−2}, o sea, I_n = (n − 1)(I_{n−2} − I_n), para todo n ≥ 2")
# Unicidad de a para todo n par (n simbólico): con I_n = ((n − 1)/n)P y P = I_{n−2} ≠ 0, I_n = (n + a)(I_{n−2} − I_n) da a = −1
Pg = sp.Symbol("P", nonzero=True)
V.ok(sp.solve(sp.Eq((ng - 1) / ng * Pg, (ng + a) * (Pg - (ng - 1) / ng * Pg)), a) == [-1],
     "prueba general: si I_{n−2} = P ≠ 0 e I_n = ((n − 1)/n)P, la igualdad I_n = (n + a)(I_{n−2} − I_n) da a = −1 "
     "para todo n ≥ 2 (n simbólico)")
# a: se fija con n = 2 y es única entre las soluciones de la relación para todo n ≥ 2
sol_a = sp.solve(sp.Eq(I2, (2 + a) * (I0 - I2)), a)
SOL_A_OK = V.ok(sol_a == [-1] and I2 == sp.pi / 2 and I0 - I2 == sp.pi / 2 != 0,
                "para n = 2: I_2 = π/2, I_0 − I_2 = π/2 ≠ 0 y I_2 = (2 + a)(I_0 − I_2) da 2 + a = 1, a = −1",
                en=[("solucion", "Para $n = 2$: $I_2 ="), ("solucion", "2 + a = \\dfrac{I_2}{I_0 - I_2} = 1")])
if not SOL_A_OK:
    V.fin()                                             # sin a = −1 no hay valor que confirmar ni clave que comparar
V.confirmar("solucion", "a", sol_a[0])
V.ok(all(sp.solve(sp.Eq(I(k), (k + a) * (I(k - 2) - I(k))), a) == [-1] for k in range(2, 21, 2)),
     "los n pares de 2 a 20 fijan el mismo a = −1 (I_{n−2} ≠ I_n en cada uno)")
# extensión a n = 0: la definición del enunciado con n = 0 es la integral de cos^0 x = 1
prim0 = sp.integrate(sp.cos(x)**0, x)                  # primitiva de cos^0 x = 1
V.ok(sp.diff(prim0, x) == 1 and prim0.subs(x, sp.pi) - prim0.subs(x, 0) == I0 == sp.pi
     and sp.simplify((2 - 1) * (I0 - I2) - I2) == 0,
     "extensión a n = 0: x es primitiva de cos^0 x = 1, [x]_0^π = π coincide con I_0 integrado, "
     "y con ese valor la relación vale ya en n = 2: I_2 = (2 − 1)(I_0 − I_2)")
# sin I_0: n = 4 usa solo I_2 e I_4, ambos definidos por el enunciado (n ≥ 1)
I4 = I(4)
sol_a4 = sp.solve(sp.Eq(I4, (4 + a) * (I2 - I4)), a)
V.ok(sp.simplify(sp.cos(x)**4 - (3 + 4 * sp.cos(2 * x) + sp.cos(4 * x)) / 8) == 0
     and I4 == sp.integrate((3 + 4 * sp.cos(2 * x) + sp.cos(4 * x)) / 8, (x, 0, sp.pi)) == 3 * sp.pi / 8
     and I2 - I4 == sp.pi / 8 and sp.solve(sp.Eq(I4 / (I2 - I4), 4 + a), a) == [-1] and sol_a4 == sol_a,
     "sin I_0, n = 4: cos^4 x = (3 + 4cos 2x + cos 4x)/8, I_4 = 3π/8, I_2 − I_4 = π/8, 4 + a = 3 y a = −1, el mismo que con n = 2")
V.ok(all(I(k) == 0 == I(k - 2) for k in range(3, 22, 2)),
     "para n impar (3, …, 21) I_n = I_{n−2} = 0: la relación es 0 = 0 y vale con cualquier a")
V.ok(sp.simplify(sp.diff(sp.log(sp.sec(t) + sp.tan(t)), t) - 1 / sp.cos(t)) == 0
     and sp.limit(sp.log(sp.sec(t) + sp.tan(t)), t, sp.pi / 2, "-") == sp.oo,
     "con n = 1 aparecería I_{−1} = ∫ 1/cos x dx, que diverge en π/2: una primitiva es ln(sec + tan), que tiende a ∞")

# =============================================================================================
# 2. Solución · inciso (2): I_13 = 0
# =============================================================================================
V.ok(all(sp.simplify(k * I(k) - (k - 1) * I(k - 2)) == 0 for k in range(2, 21))
     and sp.expand((sp.Symbol("Q") - (n - 1) * (sp.Symbol("P") - sp.Symbol("Q")))
                   - (n * sp.Symbol("Q") - (n - 1) * sp.Symbol("P"))) == 0,
     "Q = (n − 1)(P − Q) ⇔ nQ = (n − 1)P, con Q = I_n y P = I_{n−2}; y n·I_n = (n − 1)I_{n−2} por integración directa para n = 2, …, 20",
     en=("solucion", "De $I_n = (n - 1)(I_{n-2} - I_n)$ se pasa"))
V.ok(I1 == 0 and sp.diff(sp.sin(x), x) == sp.cos(x) and sp.sin(sp.pi) - sp.sin(0) == 0,
     "I_1 = [sin x]_0^π = 0 − 0 = 0, con (sin x)' = cos x",
     en=("solucion", "$I_1 = \\displaystyle\\int_0^{\\pi}\\cos x\\,dx"))
V.ok(all(sp.Mul(*[R(k - 1, k) for k in range(m, 1, -2)]) * I1 == I(m) == 0 for m in range(1, 22, 2)),
     "para cada n impar (1, 3, …, 21), la cadena ∏((k − 1)/k)·I_1 desde I_1 da el valor de la integral directa I_n, que es 0",
     en=("solucion", "Si $I_{n-2} = 0$, entonces"))
pasos13 = [R(k - 1, k) for k in range(13, 1, -2)]
cadena13 = sp.Mul(*pasos13) * I1
V.ok(pasos13 == [R(12, 13), R(10, 11), R(8, 9), R(6, 7), R(4, 5), R(2, 3)] and cadena13 == 0 and I(13) == 0,
     "I_13 = (12/13)(10/11)(8/9)(6/7)(4/5)(2/3)·I_1 = 0: seis pasos desde I_1, y la integral directa de cos^13 x en [0, π] es 0",
     en=("solucion", "I_{13} = \\dfrac{12}{13}"))

# =============================================================================================
# 3. Solución · inciso (3): I_14 = bπ/2^c con b impar
# =============================================================================================
cadena14 = sp.Mul(*[R(k - 1, k) for k in range(14, 0, -2)]) * I0
num14, den14 = sp.Mul(*range(13, 0, -2)), sp.Mul(*range(14, 0, -2))
V.ok(len(range(14, 0, -2)) == 7 and num14 == 135135 and den14 == 645120 and cadena14 == R(135135, 645120) * sp.pi
     and all(sp.simplify(I(k) - R(k - 1, k) * I(k - 2)) == 0 for k in range(2, 15, 2)),
     "siete pasos de I_n = ((n − 1)/n)I_{n−2} desde I_0 = π: I_14 = 135135π/645120",
     en=("solucion", "{135135}{645120}"))
V.ok(sp.factorint(135135) == {3: 3, 5: 1, 7: 1, 11: 1, 13: 1} and 135135 == 13 * 11 * 9 * 7 * 5 * 3
     and 645120 == 2**7 * sp.factorial(7) == 2**7 * 2**4 * 3**2 * 5 * 7 and sp.factorint(645120) == {2: 11, 3: 2, 5: 1, 7: 1},
     "135135 = 3³·5·7·11·13 y 645120 = 2⁷·7! = 2¹¹·3²·5·7")
I14 = I(14)
V.confirmar("solucion", "I_14", I14)
V.ok(I14 == 429 * sp.pi / 2**11 == R(3 * 11 * 13, 2**11) * sp.pi == cadena14,
     "I_14 = 429π/2^11 (integral directa y cadena de la fórmula), con 429 = 3·11·13")
bc = formas_bpi(I14)
B14, C14 = 429, 11                          # pareja de la solución: I_14 = 429π/2^11
BC_OK = V.ok(bc == [(B14, C14)],
             f"b impar y c natural con bπ/2^c = I_14: la única pareja es b = {B14}, c = {C14} (se prueban c = 1, …, {TOPE_C - 1})",
             en=("solucion", "Si $\\dfrac{b\\pi}{2^c} = \\dfrac{429\\pi}{2^{11}}$"))
if not BC_OK:
    V.fin()                                             # sin la pareja única no hay b ni c que confirmar
todas14 = formas_bpi(I14, impar=False)
ej14 = " y ".join(str(p) for p in todas14[:2])
V.ok(len(todas14) >= 2 and [p for p in todas14 if p[0] % 2 == 1] == bc
     and all(sp.simplify(bb * sp.pi / 2**cc - I14) == 0 for bb, cc in todas14),
     f"hipótesis «b impar», contraejemplo: sin ella, bπ/2^c = I_14 admite {len(todas14)} parejas con c = 1, …, {TOPE_C - 1}, "
     f"entre ellas {ej14}; solo una tiene b impar")
V.confirmar("solucion", "b", bc[0][0])
V.confirmar("solucion", "c", bc[0][1])
V.clave([sol_a[0], I(13), bc[0][0], bc[0][1]])

# =============================================================================================
# 4. Discusión
# =============================================================================================
# 4.1 Generalización
V.ok(all(I(2 * m + 1) == 0 for m in range(0, 11)), "I_{2m+1} = 0 por integración directa, m = 0, …, 10",
     en=("solucion", "\\M{I_{2m+1} = 0}"))
fact = sp.factorial
V.ok(all(I(2 * m) == sp.Mul(*range(2 * m - 1, 0, -2)) / sp.Mul(*range(2 * m, 0, -2)) * sp.pi
         == fact(2 * m) / (2**m * fact(m))**2 * sp.pi == sp.binomial(2 * m, m) * sp.pi / 4**m for m in range(1, 13))
     and all(sp.Mul(*range(2 * m, 0, -2)) == 2**m * fact(m) for m in range(1, 13)),
     "I_{2m} = (2m−1)(2m−3)…1/(2m(2m−2)…2)·π = (2m)!/(2^m m!)²·π = C(2m, m)π/4^m, m = 1, …, 12 (integral directa)",
     en=[("solucion", "\\Ini{I_{2m}}{= \\dfrac{(2m - 1)(2m - 3)"), ("solucion", "\\Sig{= \\dfrac{(2m)!}"),
         ("solucion", "\\Sig{= \\binom{2m}{m}\\dfrac{\\pi}{4^m}}")])
# Prueba general por inducción (m simbólico): G(m) = C(2m, m)π/4^m cumple G(0) = π = I_0 y
# G(m)/G(m − 1) = (2m − 1)/(2m), el mismo cociente que da I_{2m} = ((2m − 1)/(2m))I_{2m−2}; luego I_{2m} = G(m) para todo m ≥ 1.
# El mismo cociente, positivo, da I_{2m} > 0 para todo m a partir de I_0 = π > 0.
Gm = sp.binomial(2 * mg, mg) * sp.pi / 4**mg
cociente = sp.combsimp(Gm / Gm.subs(mg, mg - 1))
V.ok(Gm.subs(mg, 0) == I0 and sp.simplify(cociente - (2 * mg - 1) / (2 * mg)) == 0
     and ((2 * mg - 1) / (2 * mg)).is_positive and I0.is_positive,
     "prueba general (m simbólico): C(2m, m)π/4^m vale π = I_0 con m = 0 y su cociente entre m y m − 1 es (2m − 1)/(2m), "
     "el de la fórmula de reducción con n = 2m; por inducción, I_{2m} = C(2m, m)π/4^m > 0 para todo m ≥ 1")
j_ = sp.Symbol("j", integer=True, positive=True)
V.ok(sp.simplify(sp.factorial(2 * mg) - 2**mg * sp.factorial(mg) * sp.product(2 * j_ - 1, (j_, 1, mg))) == 0,
     "prueba general (m simbólico): (2m)! = 2^m·m!·(1·3·…·(2m − 1)), el paso de la primera a la segunda forma de I_{2m}")
# Teorema de Legendre: el exponente de 2 en k! es k − s(k); s(2m) = s(m) porque 2m se escribe en base 2
# como m seguido de un 0. Con eso, el exponente en C(2m, m) es (2m − s(m)) − 2(m − s(m)) = s(m). Barrido de confirmación:
V.ok(all(sp.multiplicity(2, fact(k)) == k - s2(k) for k in range(1, 400))
     and all(bin(2 * m) == bin(m) + "0" and s2(2 * m) == s2(m) and sp.multiplicity(2, sp.binomial(2 * m, m)) == (2 * m - s2(2 * m)) - 2 * (m - s2(m)) == s2(m)
             for m in range(1, 300)),
     "Legendre: el exponente de 2 en k! es k − s(k) (k < 400), s(2m) = s(m) y el exponente de 2 en C(2m, m) es s(m) (m < 300)",
     en=("solucion", "Exponente de $2$ en $\\binom{2m}{m}$"))
ok_bc = True
for m in range(1, 41):
    b_m, c_m = sp.binomial(2 * m, m) / 2**s2(m), 2 * m - s2(m)
    ok_bc &= b_m.is_integer and int(b_m) % 2 == 1 and c_m >= 1 and R(b_m, 2**c_m) == sp.binomial(2 * m, m) / 4**m
    if m <= 12:
        ok_bc &= I(2 * m) == b_m * sp.pi / 2**c_m and formas_bpi(I(2 * m)) == [(b_m, c_m)]
V.ok(ok_bc, "I_{2m} = bπ/2^c con b = C(2m, m)/2^{s(m)} impar y c = 2m − s(m) ≥ 1, para m = 1, …, 40 (con integral directa y pareja única hasta m = 12)",
     en=("solucion", "$I_{2m} = \\dfrac{b\\pi}{2^c}$, con $b ="))
V.ok(bin(7) == "0b111" and s2(7) == 3 and sp.binomial(14, 7) == 3432 == 2**3 * 429 and 2 * 7 - s2(7) == 11
     and sp.binomial(14, 7) // 2**3 == bc[0][0],
     "m = 7 = 111_2: s(7) = 3, C(14, 7) = 3432 = 2³·429, c = 14 − 3 = 11, y b = 429 como en la Solución",
     en=("solucion", "$m = 7 = 111_2$"))
V.ok(I0 == sp.pi and 2 * 0 - s2(0) == 0 and formas_bpi(I0) == [],
     f"hipótesis m ≥ 1: con m = 0, I_0 = π da c = 2·0 − s(0) = 0, que no es natural, y ninguna pareja con b impar "
     f"y c = 1, …, {TOPE_C - 1} cumple bπ/2^c = π")

# 4.2 La matemática detrás: simetría respecto de π/2
V.ok(all(sp.simplify(sp.integrate(sp.cos(sp.pi - t)**k, (t, 0, sp.pi)) - I(k)) == 0 for k in range(0, 15)),
     "la sustitución x = π − t conserva la integral: ∫_0^π cos^n(π − t) dt = I_n, n = 0, …, 14",
     en=("solucion", "\\M{I_n = \\int_0^{\\pi}\\operatorname{cos}^n(\\pi - t)\\,dt}"))
V.ok(sp.simplify(sp.expand_trig(sp.cos(sp.pi - t)) + sp.cos(t)) == 0
     and all(sp.simplify(sp.cos(sp.pi - t)**k - (-1)**k * sp.cos(t)**k) == 0 for k in range(1, 15)),
     "cos(π − t) = −cos t y cos^n(π − t) = (−1)^n cos^n t, n = 1, …, 14",
     en=("solucion", "\\cos(\\pi - t) = -\\cos t"))
# Prueba general (n, m simbólicos): la reflexión x = π − t y la traslación x = t + π cambian cos^n por (−1)^n cos^n;
# con n = 2m − 1 el factor es −1 (I_n = −I_n, luego I_n = 0) y con n = 2m es 1 (la igualdad no informa).
yr_ = sp.Symbol("y", real=True)
V.ok(sp.simplify(sp.cos(sp.pi - t)**ng - (-1)**ng * sp.cos(t)**ng) == 0
     and sp.simplify(sp.cos(t + sp.pi)**ng - (-1)**ng * sp.cos(t)**ng) == 0
     and (-1)**(2 * mg - 1) == -1 and (-1)**(2 * mg) == 1 and (yr_**(2 * mg)).is_nonnegative,
     "prueba general (n, m simbólicos): cos^n(π − t) = cos^n(t + π) = (−1)^n cos^n t; el factor es −1 con n = 2m − 1 "
     "(I_n = −I_n da I_n = 0, y en [π, 2π] la integral es (−1)^n I_n = 0) y 1 con n = 2m, donde cos^{2m}x ≥ 0 por ser potencia par")
V.ok(all(I(k) == (-1)**k * I(k) for k in range(0, 21)) and all(I(k) == 0 for k in range(1, 21, 2))
     and all(I(k) != 0 for k in range(0, 21, 2)),
     "I_n = (−1)^n I_n se cumple para n = 0, …, 20 (integral directa): da I_n = 0 con n impar y no informa con n par",
     en=("solucion", "\\M{I_n = (-1)^n\\,I_n}"))
V.ok(all(I(k) > 0 for k in range(0, 21, 2)) and sp.solveset(sp.cos(x), x, sp.Interval(0, sp.pi)) == {sp.pi / 2},
     "para n par, cos^n x solo se anula en π/2 dentro de [0, π] y I_n > 0 (n = 0, …, 20, integral directa)",
     en=("solucion", "Si $n$ es par, la igualdad es"))
Wlist = {k: W(k) for k in range(0, 16)}
V.ok(Wlist[0] == sp.pi / 2 and Wlist[1] == 1
     and all(sp.simplify(Wlist[k] - R(k - 1, k) * Wlist[k - 2]) == 0 for k in range(2, 16))
     and all(((sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, sp.pi / 2) - (sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, 0)) == 0
             for k in range(2, 16)),
     "en [0, π/2] el término evaluado también se anula y W_n = ((n − 1)/n)W_{n−2}, con W_0 = π/2 y W_1 = 1 (n = 2, …, 15)")
V.ok(sp.Mul(*[R(k - 1, k) for k in range(13, 1, -2)]) * Wlist[1] == R(46080, 135135) == R(1024, 3003) == Wlist[13]
     and sp.Mul(*range(12, 0, -2)) == 46080 and sp.Mul(*range(13, 0, -2)) == 135135 and Wlist[13] != 0,
     "W_13 = (12·10·8·6·4·2)/(13·11·9·7·5·3) = 46080/135135 = 1024/3003 ≠ 0 (integral directa en [0, π/2])",
     en=("solucion", "\\M{W_{13} ="))
from sympy.calculus.util import function_range  # noqa: E402
V.ok(function_range(sp.cos(x), x, sp.Interval.Ropen(0, sp.pi / 2)) == sp.Interval.Lopen(0, 1)
     and all(Wlist[k] > 0 for k in range(0, 16)) and I1 == 0 and Wlist[1] == 1
     and all(sp.simplify(I(k) - R(k - 1, k) * I(k - 2)) == 0 for k in range(2, 16)),
     "en [0, π/2) el recorrido de cos x es (0, 1], luego cos^n x > 0 y W_n > 0 (n = 0, …, 15): ningún cambio de "
     "variable anula las impares; la fórmula es la misma que en [0, π] y solo cambia el arranque, I_1 = 0 frente a W_1 = 1")
V.ok(all(sp.simplify(I(k) - 2 * Wlist[k]) == 0 for k in range(0, 16, 2))
     and all(sp.simplify(sp.cos(sp.pi - x)**k - sp.cos(x)**k) == 0 for k in range(0, 16, 2)),
     "I_{2m} = 2 W_{2m}, pues cos^{2m}(π − x) = cos^{2m}x (m = 0, …, 7)")
ej = OFICIALES.get("B2006-1-5")
if not V.ok(ej is not None, "cita B2006-1-5: el problema existe en datos/problemas.csv"):
    V.fin()                                             # sin el problema citado no hay enunciado ni clave que comparar
V.ok("x \\sin x" in ej["enunciado"] and ej["clave"].strip() == "1"
     and sp.integrate(x * sp.sin(x), (x, 0, sp.pi / 2)) == 1
     and (-x * sp.cos(x)).subs(x, sp.pi / 2) - (-x * sp.cos(x)).subs(x, 0) == 0,
     "cita B2006-1-5: ∫_0^{π/2} x sin x dx = 1 (clave oficial) por partes, con término evaluado [−x cos x]_0^{π/2} = 0")

# 4.3 Método directo
V.ok(I2 == sp.pi / 2 and I0 == sp.pi and sp.solve(sp.Eq(sp.pi / 2, (2 + a) * sp.pi / 2), a) == [-1],
     "método directo: n = 2 con I_2 = π/2, I_0 = π: π/2 = (2 + a)π/2 da a = −1",
     en=("solucion", "n = 2\\colon\\ I_2"))
V.ok(sp.simplify(sp.cos(sp.pi - x)**13 + sp.cos(x)**13) == 0 and I(13) == 0,
     "método directo: cos^13(π − x) = −cos^13 x (integrando impar respecto de π/2) y I_13 = 0",
     en=("solucion", "\\M{I_{13} = 0}"))
V.ok(sp.binomial(14, 7) * sp.pi / 2**14 == R(3432, 2**14) * sp.pi == R(429, 2**11) * sp.pi == I14 and 3432 == 8 * 429,
     "método directo: I_14 = C(14, 7)π/2^14 = 3432π/2^14 = 429π/2^11",
     en=("solucion", "I_{14} = \\dbinom{14}{7}"))

# =============================================================================================
# 5. Trampa y «Lo que te llevas»
# =============================================================================================
# la u' errónea, sin el signo menos, y lo que produce la fórmula de partes [uv] − ∫u'v con ella
u_mal_p = (n - 1) * sp.cos(x)**(n - 2) * sp.sin(x)
coef_mal = sp.simplify(-(u_mal_p * v) / (sp.cos(x)**(n - 2) * sp.sin(x)**2))
der_mal = {}
for k in range(2, 13, 2):
    uk = sp.cos(x)**(k - 1)
    der_mal[k] = ((uk * v).subs(x, sp.pi) - (uk * v).subs(x, 0)
                  - sp.integrate(u_mal_p.subs(n, k) * v, (x, 0, sp.pi)))
V.ok(sp.simplify(u_mal_p - sp.diff(u, x)) != 0 and sp.simplify(u_mal_p + sp.diff(u, x)) == 0
     and sp.simplify(coef_mal + (n - 1)) == 0
     and all(sp.simplify(der_mal[k] + (k - 1) * (I(k - 2) - I(k))) == 0 for k in der_mal),
     "Trampa: con u' = +(n − 1)cos^{n−2}x sin x (sin el signo menos), [uv]_0^π − ∫u'v da −(n − 1)(I_{n−2} − I_n) "
     "para n = 2, 4, …, 12 (integral directa)")
V.ok(all(sp.simplify(der_mal[k] - I(k)) != 0 for k in der_mal),
     "Trampa: la relación errónea I_n = −(n − 1)(I_{n−2} − I_n) es falsa en los n pares (n = 2, …, 12)")
a_mal = sp.solve(sp.Eq(n + a, coef_mal), a)
errores = {k: sp.solve(sp.Eq(der_mal[k], (k + a) * (I(k - 2) - I(k))), a) for k in (2, 4)}
V.ok(a_mal == [1 - 2 * n] and errores == {k: [a_mal[0].subs(n, k)] for k in (2, 4)} and errores[2] != errores[4]
     and errores == {2: [-3], 4: [-7]},
     f"Trampa: n + a = −(n − 1) da a = 1 − 2n, que depende de n: "
     f"{', '.join(map(str, errores[2]))} con n = 2 y {', '.join(map(str, errores[4]))} con n = 4")
V.ok(I2 == sp.pi / 2 and I0 - I2 == sp.pi / 2 and sp.Eq(I2, -(2 - 1) * (I0 - I2)) == False and (-(2 - 1)) * (I0 - I2) == -sp.pi / 2,
     "Trampa, comprobación: con n = 2, I_2 = π/2 > 0 e I_0 − I_2 = π/2 > 0; el resultado erróneo da 2 + a = −1 e I_2 = −π/2 < 0")
# Lo que te llevas, regla 1: la hipótesis es que el término evaluado se anule (intervalo)
def J(k, hi):
    return sp.integrate(sp.cos(x)**k, (x, 0, hi))
hi = sp.pi / 3
borde = (sp.cos(hi)**1 * sp.sin(hi)) - 0
V.ok(borde != 0 and sp.simplify(J(2, hi) - (2 - 1) * (J(0, hi) - J(2, hi))) != 0
     and sp.simplify(J(2, sp.pi) - (2 - 1) * (J(0, sp.pi) - J(2, sp.pi))) == 0,
     "regla 1, contraejemplo: en [0, π/3] el término evaluado es cos(π/3)sin(π/3) ≠ 0 y la fórmula falla para n = 2; en [0, π] vale")
# regla 2: en [0, π] las impares valen 0 y las pares son positivas; en [0, π/2] las impares no se anulan
V.ok(all(I(k) == 0 for k in range(1, 16, 2)) and all(I(k) > 0 for k in range(0, 16, 2)) and all(Wlist[k] != 0 for k in range(1, 16, 2)),
     "regla 2: I_n = 0 con n impar e I_n > 0 con n par en [0, π]; en [0, π/2] las impares no se anulan (contraejemplo W_13 = 1024/3003)")
# [π, 2π]: la traslación x ↦ x + π cambia el signo de cos x y lleva [0, π] a [π, 2π]
V.ok(sp.simplify(sp.expand_trig(sp.cos(t + sp.pi)) + sp.cos(t)) == 0
     and all(sp.simplify(sp.integrate(sp.cos(t + sp.pi)**k, (t, 0, sp.pi)) - integral(k, sp.pi, 2 * sp.pi)) == 0
             for k in range(0, 16))
     and all(sp.simplify(integral(k, sp.pi, 2 * sp.pi) - (-1)**k * I(k)) == 0 for k in range(0, 16))
     and all(integral(k, sp.pi, 2 * sp.pi) == 0 for k in range(1, 16, 2))
     and all(integral(k, sp.pi, 2 * sp.pi) > 0 for k in range(0, 16, 2)),
     "regla 2 y Discusión, [π, 2π]: cos(t + π) = −cos t, ∫_π^{2π} cos^n x dx = ∫_0^π cos^n(t + π) dt = (−1)^n I_n, "
     "nula con n impar y positiva con n par (n = 0, …, 15)")

# =============================================================================================
# 6. Figura (figuras/solucion.tex)
# =============================================================================================
FIG = (Path(__file__).resolve().parent / "figuras" / "solucion.tex").read_text(encoding="utf-8")
ROT_CURVA = "$y = \\cos^{13}x$"              # rótulo de la curva
ROT_AREA = "$A$"                             # rótulo de cada región
ROT_PI = "$\\pi$"                            # rótulo de la marca x = π, por encima del eje


def leer_figura(fig):
    """Datos de la figura (opciones de la ventana, escala, marcas, rótulos, puntos y curvas), o None si falta
    alguno: ventana xmin/xmax/ymin/ymax, escala x en mm, dos marcas en x y dos en y, los dos rótulos «A» y el
    rótulo de la curva."""
    num = r"(-?[\d.]+)"
    d = {"opc": {}}
    try:
        for k in ("xmin", "xmax", "ymin", "ymax"):
            d["opc"][k] = float(re.search(rf"\b{k}={num}", fig).group(1))
        d["esc_x"] = float(re.search(rf"\bx={num}mm", fig).group(1))                # mm por unidad en x
        d["ticks"] = [float(v) for v in re.search(r"xtick=\{([^}]*)\}", fig).group(1).split(",")]
        d["yticks"] = [float(v) for v in re.search(r"ytick=\{([^}]*)\}", fig).group(1).split(",")]
    except (AttributeError, ValueError):
        return None
    d["nodos"] = [(m.group(3).strip(), float(m.group(1)), float(m.group(2)))
                  for m in re.finditer(rf"\\node\[[^\]]*\] at \(axis cs:{num},{num}\) \{{(.*?)\}};", fig)]
    d["puntos"] = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(rf"\(axis cs:{num},{num}\) circle", fig)]
    d["curvas"] = re.findall(r"domain=([\d.]+):([\d.]+)[^\]]*\] \{cos\(deg\(x\)\)\^(\d+)\}", fig)
    if (len(d["ticks"]) != 2 or len(d["yticks"]) != 2 or sum(1 for t_, _, _ in d["nodos"] if t_ == ROT_AREA) != 2
            or sum(1 for t_, _, _ in d["nodos"] if t_ == ROT_CURVA) != 1):
        return None
    return d


DATOS_FIG = leer_figura(FIG)
FIG_OK = V.ok(DATOS_FIG is not None,
              "figura: figuras/solucion.tex tiene la forma esperada: ventana (xmin, xmax, ymin, ymax), escala x en mm, "
              "dos marcas en cada eje, los dos rótulos «A» y el rótulo de la curva")
if not FIG_OK:
    V.fin()                                             # sin esos datos no hay coordenadas que comprobar
opc, esc_x, ticks, yticks = DATOS_FIG["opc"], DATOS_FIG["esc_x"], DATOS_FIG["ticks"], DATOS_FIG["yticks"]
nodos, puntos, curvas = DATOS_FIG["nodos"], DATOS_FIG["puntos"], DATOS_FIG["curvas"]
f13 = sp.cos(x)**13
V.ok(len(curvas) == 3 and all(int(e) == 13 for _, _, e in curvas)
     and {(float(d0), float(d1)) for d0, d1, _ in curvas} == {(0.0, ticks[0]), (ticks[0], ticks[1]), (0.0, ticks[1])},
     "figura: las tres curvas trazadas son y = cos^13 x en [0, π/2], [π/2, π] y [0, π] (dominios leídos del archivo)")
V.ok(abs(ticks[0] - float(sp.pi / 2)) < 1e-4 and abs(ticks[1] - float(sp.pi)) < 1e-5 and yticks == [-1.0, 1.0]
     and float(f13.subs(x, 0)) in yticks and float(f13.subs(x, sp.pi)) in yticks,
     "figura: las marcas del eje x son π/2 y π, y las del eje y, −1 y 1, los valores de cos^13 x en 0 y en π")
V.ok(len(puntos) == 1 and abs(puntos[0][0] - float(sp.pi / 2)) < 1e-4 and puntos[0][1] == 0 and f13.subs(x, sp.pi / 2) == 0,
     "figura: el único punto marcado es el centro de simetría (π/2, 0), que está en la curva")
A1, A2 = integral(13, 0, sp.pi / 2), integral(13, sp.pi / 2, sp.pi)
V.ok(A1 == -A2 == R(1024, 3003) and all(f13.subs(x, R(k, 100)) >= 0 for k in range(0, 157, 4))
     and all(f13.subs(x, sp.pi - R(k, 100)) <= 0 for k in range(0, 157, 4)),
     "figura y pie: las dos regiones tienen la misma área A = 1024/3003; la integral vale A en [0, π/2] (curva sobre el eje) "
     "y −A en [π/2, π] (curva bajo el eje)")
# rótulos: dentro de la ventana; los dos «A» caben dentro de su región; el de la curva, sobre ella
rot = {txt: (px, py) for txt, px, py in nodos if txt != ROT_AREA}
(xA, yA), (xB, yB) = sorted((px, py) for txt, px, py in nodos if txt == ROT_AREA)   # región izquierda y derecha
xr, yr = rot[ROT_CURVA]
hx, hy = 0.17, 0.10        # semicaja del rótulo $A$ (8.5 pt, con su margen) en unidades de la ventana
# región izquierda: entre el eje y (x = 0), el eje x y la curva (decreciente); basta la esquina superior derecha
caja_A = (xA - hx >= 0.05 and yA - hy >= 0.01 and float(f13.subs(x, xA + hx)) >= yA + hy)
# región derecha: la simétrica respecto de (π/2, 0), a la derecha de la curva y hasta x = π
caja_B = (abs(xB - (float(sp.pi) - xA)) < 0.01 and yB == -yA and xB + hx <= float(sp.pi) - 0.1
          and float(f13.subs(x, xB - hx)) <= yB - hy)
dentro = all(opc["xmin"] <= px <= opc["xmax"] and opc["ymin"] <= py <= opc["ymax"]
             for px, py in [(px, py) for _, px, py in nodos] + puntos + [(t0, 0) for t0 in ticks] + [(0, t1) for t1 in yticks])
# ancho: ejes (xmax − xmin)·escala, más una holgura para la punta del eje y el rótulo x
HOLGURA_MM, COLUMNA_MM = 6.9, 41.9
ancho = (opc["xmax"] - opc["xmin"]) * esc_x + HOLGURA_MM
V.ok(dentro and len(nodos) == 5 and caja_A and caja_B and float(f13.subs(x, xr)) < yr - 0.2
     and sp.simplify(f13.subs(x, sp.pi - x) + f13) == 0,
     "figura: rótulos y marcas dentro de la ventana; cada «A» cabe entera dentro de su región (la derecha es la simétrica "
     "respecto de (π/2, 0), donde la curva también es simétrica); rótulo de la curva sobre ella")
# rótulo de x = π: la marca del eje no lleva etiqueta propia (la segunda de xticklabels está vacía) y el rótulo
# va en un nodo anclado por debajo (anchor=south, desplazado hacia arriba) en (π, 0), es decir, sobre el eje;
# la «A» derecha queda entera bajo el eje (su caja no llega a y = 0) y la curva, en (π/2, π], también, así que
# el rótulo no toca ni la «A» ni la región sombreada
m_pi = re.search(r"\\node\[([^\]]*)\] at \(axis cs:(-?[\d.]+),(-?[\d.]+)\) \{\$\\pi\$\};", FIG)
m_xtl = re.search(r"xticklabels=\{(.*?)\}, yticklabels", FIG)
opc_pi = m_pi.group(1) if m_pi else ""
m_ysh = re.search(r"yshift=([\d.]+)mm", opc_pi)
V.ok(m_pi is not None and m_xtl is not None and m_xtl.group(1).split(",")[1].strip() == "{}"
     and abs(float(m_pi.group(2)) - ticks[1]) < 1e-9 and float(m_pi.group(3)) == 0
     and "anchor=south" in opc_pi and m_ysh is not None and float(m_ysh.group(1)) > 0
     and sum(1 for t_, _, _ in nodos if t_ == ROT_PI) == 1
     and yB + hy < 0 and all(f13.subs(x, sp.pi / 2 + R(k, 100)) <= 0 for k in range(1, 158)),
     "figura: el rótulo π va sobre el eje en x = π (la marca no lleva etiqueta bajo el eje) y la «A» derecha, con su "
     "caja, queda entera bajo el eje: no se juntan")
V.ok(ancho <= COLUMNA_MM,
     f"figura: ejes de {(opc['xmax'] - opc['xmin']) * esc_x:.1f} mm más {HOLGURA_MM} mm de rótulos = {ancho:.1f} mm "
     f"≤ {COLUMNA_MM} mm de la columna lateral")

# =============================================================================================
# 7. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
NMAX_K = 20                                 # barridos de la gemela: n = 2, …, NMAX_K
NUM12, DEN12 = 10395, 46080                 # K_12 = (NUM12/DEN12)·K_0
H12 = 6                                     # DEN12 = 2^H12·H12!
B12, C12 = 231, 9                           # K_12 = B12·π/2^C12
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def descomp(m):
    """Descomposición en primos de m con exponentes en superíndice, por ejemplo 10395 → «3³·5·7·11»."""
    return "·".join(f"{p}{str(e).translate(SUP) if e > 1 else ''}" for p, e in sorted(sp.factorint(m).items()))


K0, K1, K2 = K(0), K(1), K(2)
V.ok(K0 == 2 * sp.pi and K1 == 0 and K2 == sp.pi, "gemela: K_0 = 2π, K_1 = 0, K_2 = π por integración directa en [0, 2π]")
V.ok(all(sp.simplify((k - 1) * (K(k - 2) - K(k)) - K(k)) == 0 for k in range(2, NMAX_K + 1)),
     f"gemela: K_n = (n − 1)(K_{{n−2}} − K_n) para n = 2, …, {NMAX_K} (el término evaluado sin 0 = sin 2π = 0 se anula)",
     en=[("respuestas", "Con $u = \\cos^{n-1}x$ y $v' = \\cos x$: $K_n ="),
         ("respuestas", "El término evaluado vale $0$")])
V.ok(sp.sin(LIM) == 0 and all((sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, LIM)
                                    - (sp.cos(x)**(k - 1) * sp.sin(x)).subs(x, 0) == 0 for k in range(2, NMAX_K + 1)),
     f"gemela: el término evaluado cos^{{n−1}}x sin x entre 0 y 2π vale 0 (n = 2, …, {NMAX_K})")
sol_ag = sp.solve(sp.Eq(K2, REL.subs(n, 2) * (K0 - K2)), a)
SOL_AG_OK = V.ok(sol_ag == [-1] and K2 == sp.pi and K0 - K2 == sp.pi != 0,
                 "gemela, n = 2: K_2 = π y K_0 = 2π dan π = (2 + a)π, a = −1",
                 en=("respuestas", "Para $n = 2$: $K_2 ="))
if not SOL_AG_OK:
    V.fin()                                             # sin a = −1 no hay respuesta que comparar con respuestas.tex
V.ok(sp.diff(prim0, x) == 1 and prim0.subs(x, LIM) - prim0.subs(x, 0) == K0 == 2 * sp.pi
     and sp.simplify((2 - 1) * (K0 - K2) - K2) == 0,
     "gemela, extensión a n = 0: x es primitiva de cos^0 x = 1, [x]_0^{2π} = 2π coincide con K_0 integrado, "
     "y con ese valor la relación vale ya en n = 2: K_2 = (2 − 1)(K_0 − K_2)",
     en=("respuestas", "El enunciado define $K_n$ para $n \\ge 1$"))
K4 = K(4)
V.ok(K4 == sp.integrate((3 + 4 * sp.cos(2 * x) + sp.cos(4 * x)) / 8, (x, 0, LIM)) == 3 * sp.pi / 4
     and K2 - K4 == sp.pi / 4 and sp.solve(sp.Eq(K4, REL.subs(n, 4) * (K2 - K4)), a) == [-1] == sol_ag
     and sp.simplify(sp.cos(x)**4 - (3 + 4 * sp.cos(2 * x) + sp.cos(4 * x)) / 8) == 0,
     "gemela, sin K_0: n = 4 con K_4 = 3π/4 y K_2 − K_4 = π/4 da 4 + a = 3, el mismo a = −1",
     en=("respuestas", "Sin $K_0$, $n = 4$ da lo mismo"))
V.ok(all(sp.solve(sp.Eq(K(k), REL.subs(n, k) * (K(k - 2) - K(k))), a) == [-1] for k in range(2, NMAX_K + 1, 2)),
     f"gemela: todos los n pares de 2 a {NMAX_K} dan a = −1 (respuesta única)")
V.ok(all(sp.simplify(k * K(k) - (k - 1) * K(k - 2)) == 0 for k in range(2, NMAX_K + 1)),
     f"gemela: n·K_n = (n − 1)K_{{n−2}} (n = 2, …, {NMAX_K})",
     en=("respuestas", "$n\\,K_n = (n - 1)\\,K_{n-2}$"))
V.ok(K1 == 0 and sp.sin(LIM) - sp.sin(0) == 0 and all(K(k) == 0 for k in (3, 5, 7, 9)) and K(IDX_IMPAR) == 0,
     f"gemela: K_1 = [sin x]_0^{{2π}} = 0, K_3 = K_5 = K_7 = K_9 = 0 y también K_{IDX_IMPAR} = 0, "
     f"el del inciso (2), por integral directa",
     en=("respuestas", "$K_1 = \\displaystyle\\int_0^{2\\pi}\\cos x\\,dx"))
pasos12 = [R(k - 1, k) for k in range(IDX_BPI, 0, -2)]
cad12 = sp.Mul(*pasos12) * K0
num12_txt = "·".join(str(k) for k in range(IDX_BPI - 1, 0, -2))
den12_txt = "·".join(str(k) for k in range(IDX_BPI, 0, -2))
V.ok(sp.Mul(*range(IDX_BPI - 1, 0, -2)) == NUM12 and sp.Mul(*range(IDX_BPI, 0, -2)) == DEN12
     and cad12 == R(NUM12, DEN12) * 2 * sp.pi and cad12 == K(IDX_BPI),
     f"gemela: K_{IDX_BPI} = ({num12_txt})/({den12_txt})·K_0 = ({NUM12}/{DEN12})·2π, {len(pasos12)} pasos, "
     f"y coincide con la integral directa",
     en=("respuestas", "\\dfrac{10395}{46080}"))
V.ok(sp.factorint(NUM12) == {3: 3, 5: 1, 7: 1, 11: 1} and DEN12 == 2**H12 * sp.factorial(H12)
     and sp.factorint(sp.factorial(H12)) == {2: 4, 3: 2, 5: 1} and sp.factorint(DEN12) == {2: 10, 3: 2, 5: 1},
     f"gemela: {NUM12} = {descomp(NUM12)} y {DEN12} = 2{str(H12).translate(SUP)}·{H12}! = {descomp(DEN12)}",
     en=("respuestas", "$10395 = 3^3"))
K12 = K(IDX_BPI)
V.ok(K12 == R(B12, 2**(C12 + 1)) * 2 * sp.pi == B12 * sp.pi / 2**C12 and sp.factorint(B12) == {3: 1, 7: 1, 11: 1},
     f"gemela: K_{IDX_BPI} = ({descomp(B12)}/2^{C12 + 1})·2π = {B12}π/2^{C12}",
     en=("respuestas", "K_{12} = \\dfrac{3 \\cdot 7 \\cdot 11}{2^{10}}"))
bcg = formas_bpi(K12)
BCG_OK = V.ok(bcg == [(B12, C12)],
              f"gemela: b impar y c natural con bπ/2^c = K_{IDX_BPI}: la única pareja es b = {B12}, c = {C12}",
              en=("respuestas", "$231$ es impar, luego"))
if not BCG_OK:
    V.fin()                                             # sin la pareja única no hay respuesta que comparar con respuestas.tex
todas12 = formas_bpi(K12, impar=False)
ej12 = " y ".join(str(p) for p in todas12[:2])
V.ok(len(todas12) >= 2 and [p for p in todas12 if p[0] % 2 == 1] == bcg,
     f"gemela, hipótesis «b impar»: sin ella, bπ/2^c = K_{IDX_BPI} admite {len(todas12)} parejas, entre ellas "
     f"{ej12}; solo una tiene b impar")
# propiedad conservada y diferencias con el problema
V.ok(bcg[0][0] % 2 == 1 and bcg[0][1] != bc[0][1] and bcg[0][0] != bc[0][0] and K(IDX_IMPAR) == 0 and K0 == 2 * I0,
     "gemela: misma estructura (K_impar = 0, K_par = bπ/2^c con b impar) con otros valores; arranque K_0 = 2π = 2·I_0")
# «Si se obtuvo c = C12 + 1»: partir de K_0 = π en lugar de 2π
K12_mal = sp.Mul(*pasos12) * sp.pi
V.ok(K12_mal == B12 * sp.pi / 2**(C12 + 1) and formas_bpi(K12_mal) == [(B12, C12 + 1)] and K12_mal != K12
     and sp.integrate(1, (x, 0, sp.pi)) == sp.pi and sp.integrate(1, (x, 0, LIM)) == LIM,
     f"gemela, «Si se obtuvo c = {C12 + 1}»: con K_0 = π (la integral de 1 en [0, π]) sale {B12}π/2^{C12 + 1}, "
     f"es decir, c = {C12 + 1}")
V.clave_ajena([sol_ag[0], K(IDX_IMPAR), bcg[0][0], bcg[0][1]])

V.fin()
