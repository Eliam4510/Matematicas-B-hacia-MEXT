"""Verificación de MEXT 2013 · Sección 1 · Pregunta 4 (B2013-1-4).

Los renglones numéricos de la Solución (con √2, √3, √6) los comprueba la máquina sola. Aquí:
  1. la clave oficial y el resultado, con un cálculo independiente (racionalización directa y
     comparación de coeficientes con SymPy);
  2. la Discusión (generalización con A y B, norma de Q(√6), ecuación de Pell, método general);
  3. la Trampa;
  4. las tres prácticas y sus soluciones, con la comprobación de que ninguna da 49 y 20.

Uso:  python contenido/oficiales/B2013-1-4/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
k, = V.simbolos("k")
Ap, Bp = sp.symbols("Ap Bp", positive=True)
p, q, r, t = sp.symbols("p q r t", real=True)
r2, r3, r5, r6 = sp.sqrt(2), sp.sqrt(3), sp.sqrt(5), sp.sqrt(6)


def cero(expr):
    """expr = 0 exactamente (simplificación o 40 cifras)."""
    e = sp.simplify(expr)
    return e == 0 or abs(sp.N(e, 40)) < sp.Float("1e-30")


def coefs(expr, raiz):
    """(a, b) con expr = a + b·raiz, a y b racionales."""
    e = sp.expand(sp.radsimp(expr))
    b = e.coeff(raiz)
    return sp.simplify(e - b * raiz), b


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
E = (r3 + r2)**3 / (r3 - r2)
cociente = sp.radsimp(E)                       # racionalización independiente, sin la idea del inverso
a_ind, b_ind = coefs(cociente, r6)
V.ok(a_ind == 49 and b_ind == 20 and sp.simplify(E - (49 + 20 * r6)) == 0,
     "racionalización directa independiente: (√3 + √2)³/(√3 − √2) = 49 + 20√6")
V.ok(sp.simplify(1 / (r3 - r2) - (r3 + r2)) == 0 and sp.simplify(E - (r3 + r2)**4) == 0,
     "1/(√3 − √2) = √3 + √2 y el cociente es (√3 + √2)⁴",
     en=("solucion", r"\Ini{\dfrac{(\sqrt{3} + \sqrt{2})^3}{\sqrt{3} - \sqrt{2}}}{= (\sqrt{3} + \sqrt{2})^3\,(\sqrt{3} + \sqrt{2})}"))
V.ok(r6.is_irrational and sp.sqrt(6) == r3 * r2,
     "√6 irracional (6 no es cuadrado) y √3·√2 = √6: la forma a + b√6 es única",
     en=("solucion", r"$a = 49$ y $b = 20$"))
V.clave([49, 20])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
V.ok(sp.simplify((sp.sqrt(Ap) + sp.sqrt(Bp))**3 / (sp.sqrt(Ap) - sp.sqrt(Bp)) - (sp.sqrt(Ap) + sp.sqrt(Bp))**4 / (Ap - Bp)) == 0,
     "(√A + √B)³/(√A − √B) = (√A + √B)⁴/(A − B)",
     en=("solucion", r"\dfrac{(\sqrt{A} + \sqrt{B})^3}{\sqrt{A} - \sqrt{B}} = \dfrac{(\sqrt{A} + \sqrt{B})^4}{A - B}"))
s = sp.Symbol("s", positive=True)
V.ok(sp.expand((sp.sqrt(Ap) + sp.sqrt(Bp))**2 - (Ap + Bp + 2 * sp.sqrt(Ap * Bp))) == 0,
     "(√A + √B)² = A + B + 2s con s = √(AB)", en=("solucion", r"(\sqrt{A} + \sqrt{B})^2 = A + B + 2s"))
V.ok(sp.expand((Ap + Bp + 2 * s)**2 - ((Ap + Bp)**2 + 4 * s**2 + 4 * (Ap + Bp) * s)) == 0,
     "(u + 2s)² = u² + 4s² + 4us con u = A + B", en=("solucion", r"(\sqrt{A} + \sqrt{B})^4 = (A + B)^2 + 4s^2 + 4(A + B)s"))
V.ok(sp.expand((sp.sqrt(Ap) + sp.sqrt(Bp))**4 - ((Ap + Bp)**2 + 4 * Ap * Bp + 4 * (Ap + Bp) * sp.sqrt(Ap * Bp))) == 0,
     "(√A + √B)⁴ = (A + B)² + 4AB + 4(A + B)√(AB) (s² = AB)",
     en=("solucion", r"(\sqrt{A} + \sqrt{B})^4 = (A + B)^2 + 4AB + 4(A + B)\sqrt{AB}"))
V.ok((3 + 2)**2 + 4 * 3 * 2 == 49 and 4 * (3 + 2) == 20 and 3 - 2 == 1,
     "generalización con A = 3, B = 2: a = 49, b = 20 y A − B = 1",
     en=("solucion", r"Con $A = 3$ y $B = 2$"))

# 2.2 La matemática detrás: norma
u_, v_ = p + q * r6, r + t * r6
V.ok(sp.expand(u_ * v_ - ((p * r + 6 * q * t) + (p * t + q * r) * r6)) == 0,
     "uv = (pr + 6qt) + (pt + qr)√6 para u = p + q√6, v = r + t√6",
     en=("solucion", r"uv = (pr + 6qt) + (pt + qr)\sqrt{6}"))
V.ok(sp.expand((p - q * r6) * (r - t * r6) - ((p * r + 6 * q * t) - (p * t + q * r) * r6)) == 0,
     "ū·v̄ = (pr + 6qt) − (pt + qr)√6, que es el conjugado de uv",
     en=("solucion", r"$\overline{uv} = \overline{u}\,\overline{v}$: el mismo producto con $-\sqrt{6}$"))
N = lambda w: sp.expand(w * w.subs(r6, -r6))  # noqa: E731  (w·w̄ con √6 → −√6)
nu, nv, nuv = sp.expand(u_ * (p - q * r6)), sp.expand(v_ * (r - t * r6)), sp.expand(u_ * v_ * ((p - q * r6) * (r - t * r6)))
V.ok(sp.expand(nu - (p**2 - 6 * q**2)) == 0 and sp.expand(nuv - nu * nv) == 0,
     "N(u) = u·ū = p² − 6q² y N(uv) = uv·ūv̄ = N(u)N(v)",
     en=("solucion", r"N(uv) = uv\,\overline{uv} = u\,\overline{u}\,v\,\overline{v} = N(u)\,N(v)"))
V.ok(sp.expand((5 + 2 * r6) * (5 - 2 * r6)) == 1 and 25 - 24 == 1 and 1 * 1 == 1
     and sp.expand((5 + 2 * r6)**2) == 49 + 20 * r6,
     "N(5 + 2√6) = 25 − 24 = 1 y N((5 + 2√6)²) = 1·1 = 1",
     en=("solucion", r"$N(5 + 2\sqrt{6}) = 25 - 24 = 1$"))
V.ok(49**2 - 6 * 20**2 == 1 and sp.expand((49 + 20 * r6) * (49 - 20 * r6)) == 1,
     "49² − 6·20² = 2401 − 2400 = 1: la norma de 49 + 20√6", en=("solucion", r"\Ini[Comprobación:]{49^2 - 6 \cdot 20^2}{= 2401 - 2400 = 1}"))
V.ok(sp.expand(((r3 + r2) * (r3 - r2))**4) == 1 and sp.expand((49 + 20 * r6) * (49 - 20 * r6)) == 1
     and sp.expand((r3 + r2)**4 * (r3 - r2)**4 - (49 + 20 * r6) * (49 - 20 * r6)) == 0,
     "comprobación de la Solución: (49 + 20√6)(49 − 20√6) = [(√3 + √2)(√3 − √2)]⁴ = 1⁴ = 1 (norma de 49 + 20√6, sin calculadora)",
     en=("solucion", r"\M{(49 + 20\sqrt{6})(49 - 20\sqrt{6}) = 1^4 = 1}"))
V.ok(sp.expand((r3 + r2)**4 - (49 + 20 * r6)) == 0 and sp.expand((r3 - r2)**4 - (49 - 20 * r6)) == 0,
     "justificación de la comprobación: 49 ± 20√6 = (√3 ± √2)⁴",
     en=("solucion", r"$49 \pm 20\sqrt{6} = (\sqrt{3} \pm \sqrt{2})^4$ y $(\sqrt{3} + \sqrt{2})(\sqrt{3} - \sqrt{2}) = 1$"))
# N(uⁿ) = N(u)ⁿ para u = p + q√d (regla 3): a² − d·b² = (p² − d·q²)ⁿ, con p, q simbólicos y varios d
def _ab(dd, n):
    w = sp.expand((pq + qq_ * sp.sqrt(dd))**n)
    return w.coeff(sp.sqrt(dd), 0), w.coeff(sp.sqrt(dd), 1)


pq, qq_ = sp.symbols("pq qq_", real=True)
V.ok(all(sp.expand(_ab(dd, n)[0]**2 - dd * _ab(dd, n)[1]**2 - (pq**2 - dd * qq_**2)**n) == 0
         for dd in (2, 3, 6, 10, 15, 30) for n in range(1, 6))
     and all(sp.expand((5 + 2 * r6)**n * (5 - 2 * r6)**n) == 1 for n in range(1, 6)),
     "regla 3: si u = p + q√d y uⁿ = a + b√d, entonces a² − d·b² = (p² − d·q²)ⁿ (n = 1…5; d = 2, 3, 6, 10, 15, 30); con u = 5 + 2√6, norma 1")
# Las hipótesis de la regla 3 (p, q, a, b racionales; d no cuadrado perfecto) son necesarias:
#   p = √2, q = 1, d = 2: u = 2√2 = 0 + 2√2, a² − 2b² = −8 ≠ (2 − 2)¹ = 0;
#   d = 4: u = 1 + √4 = 3 + 0·√4, 9 ≠ 1 − 4 = −3.
# Con ellas, la escritura a + b√d es única y la conjugación está bien definida: se prueba con racionales concretos.
V.ok(0**2 - 2 * 2**2 == -8 and (sp.sqrt(2)**2 - 2 * 1**2) == 0 and sp.sqrt(2) + sp.sqrt(2) == 0 + 2 * sp.sqrt(2)
     and 3**2 - 4 * 0**2 == 9 and 1**2 - 4 * 1**2 == -3 and 1 + sp.sqrt(4) == 3 + 0 * sp.sqrt(4)
     and all(sp.expand(_ab(dd, n)[0]**2 - dd * _ab(dd, n)[1]**2 - (pq**2 - dd * qq_**2)**n).subs({pq: P, qq_: Q}) == 0
             for dd in (2, 6, 15) for n in (2, 3) for P in (sp.Rational(-3, 2), 0, sp.Rational(5, 7)) for Q in (sp.Rational(1, 3), 2)),
     "regla 3: las hipótesis (racionales, d no cuadrado perfecto) son necesarias: p = √2, q = 1, d = 2 da −8 ≠ 0; d = 4 da 9 ≠ −3",
     en=("solucion", r"$a^2 - d\,b^2 = (p^2 - d\,q^2)^n$"))
V.ok(r"\Regla Comprobación por la norma: con $p, q, a, b$ racionales y $d$ entero positivo que no es cuadrado perfecto"
     in (V.carpeta / "solucion.tex").read_text(encoding="utf-8"),
     "regla 3 enuncia sus hipótesis: p, q, a, b racionales y d entero positivo no cuadrado perfecto")
# Potencias pares de √3 + √2 y ecuación de Pell
pot = [sp.expand((5 + 2 * r6)**j) for j in (1, 2, 3)]
pares = [(P.coeff(r6, 0), P.coeff(r6, 1)) for P in pot]
V.ok(pares == [(5, 2), (49, 20), (485, 198)] and all(a**2 - 6 * b**2 == 1 for a, b in pares)
     and all(sp.expand((r3 + r2)**(2 * j)) == pot[j - 1] for j in (1, 2, 3)),
     "potencias de exponente par de √3 + √2: (5, 2), (49, 20), (485, 198), todas con a² − 6b² = 1 (Pell)")
V.ok(sp.expand((r3 + r2)**2 - (5 + 2 * r6)) == 0 and sp.expand((r3 + r2)**4 - (49 + 20 * r6)) == 0,
     "(√3 + √2)² = 5 + 2√6 y (√3 + √2)⁴ = 49 + 20√6 (potencias pares)")

# 2.3 Método directo y general
V.ok(sp.simplify(E - (r3 + r2)**4) == 0 and sp.expand((5 + 2 * r6)**2) == 49 + 20 * r6,
     "método directo: el cociente es (√3 + √2)⁴ = (5 + 2√6)² = 49 + 20√6",
     en=("solucion", r"\Sig{= (5 + 2\sqrt{6})^2 = 49 + 20\sqrt{6}}"))
V.ok(sp.expand((r3 + r2)**3 - (9 * r3 + 11 * r2)) == 0,
     "método general: (√3 + √2)³ = 9√3 + 11√2", en=("solucion", r"\Ini{(\sqrt{3} + \sqrt{2})^3}{= 3\sqrt{3} + 9\sqrt{2}"))
V.ok(sp.simplify((9 * r3 + 11 * r2) / (r3 - r2) - (9 * r3 + 11 * r2) * (r3 + r2) / (3 - 2)) == 0
     and sp.expand((9 * r3 + 11 * r2) * (r3 + r2)) == 49 + 20 * r6,
     "método general: racionalizar con el conjugado da 49 + 20√6",
     en=("solucion", r"\dfrac{9\sqrt{3} + 11\sqrt{2}}{\sqrt{3} - \sqrt{2}}"))

# 2.4 Lo que te llevas, regla 1: si A − B = 1, (√A + √B)ⁿ/(√A − √B) = (√A + √B)ⁿ⁺¹
V.ok(all(sp.simplify((sp.sqrt(Bp + 1) + sp.sqrt(Bp))**n / (sp.sqrt(Bp + 1) - sp.sqrt(Bp))
                     - (sp.sqrt(Bp + 1) + sp.sqrt(Bp))**(n + 1)) == 0 for n in range(1, 6))
     and sp.expand((sp.sqrt(Ap) + sp.sqrt(Bp)) * (sp.sqrt(Ap) - sp.sqrt(Bp))) == Ap - Bp,
     "regla 1: (√A + √B)(√A − √B) = A − B y, con A − B = 1, (√A + √B)ⁿ/(√A − √B) = (√A + √B)ⁿ⁺¹ (n = 1…5)",
     en=("solucion", r"(\sqrt{A} + \sqrt{B})^n/(\sqrt{A} - \sqrt{B}) = (\sqrt{A} + \sqrt{B})^{n + 1}"))

# =============================================================================================
# 2.5 Registro (ESTANDAR §11): \dfrac solo en una Cuenta o en una fórmula en display; en la
#     prosa, la fracción va con barra o \frac (el \dfrac en línea separa los renglones).
# =============================================================================================
def dfrac_en_prosa(nombre):
    r"""Fórmulas en línea ($…$ o \(…\)) con \dfrac fuera de los entornos Cuenta de un archivo."""
    texto = re.sub(r"(?<!\\)%.*", "", (V.carpeta / f"{nombre}.tex").read_text(encoding="utf-8"))
    texto = re.sub(r"\\begin\{Cuenta\}.*?\\end\{Cuenta\}", "", texto, flags=re.S)
    texto = re.sub(r"\\\[.*?\\\]", "", texto, flags=re.S)
    enlinea = (re.findall(r"(?<!\\)\$(?!\$)(.+?)(?<!\\)\$", texto, flags=re.S)
               + re.findall(r"\\\((.+?)\\\)", texto, flags=re.S))
    return [f for f in enlinea if r"\dfrac" in f]


for nombre in ("solucion", "respuestas"):
    malas = dfrac_en_prosa(nombre)
    V.ok(not malas, f"{nombre}.tex: ningún \\dfrac en una fórmula en línea de la prosa (ESTANDAR §11)"
         + (f" — encontrado: {malas}" if malas else ""))

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok((2 * r6)**2 == 2**2 * 6 == 24 and 2 * 6 == 12 and 24 != 12
     and 25 + 12 == 37 and 25 + 24 == 49
     and sp.expand((5 + 2 * r6)**2) == 49 + 20 * r6 and (37 + 20 * r6) != sp.expand((5 + 2 * r6)**2)
     and 37**2 == 1369 and 6 * 20**2 == 2400 and 37**2 - 6 * 20**2 == -1031 != 1
     and 49**2 - 6 * 20**2 == 1,
     "Trampa: (2√6)² = 2²·6 = 24 ≠ 12; tomar 12 da 37 + 20√6 (a = 37, b = 20), cuya norma es 37² − 6·20² = 1369 − 2400 = −1031 ≠ 1")

# La norma 1 no detecta un error de exponente: (5, 2), el cuadrado, también la cumple
V.ok(5**2 - 6 * 2**2 == 1 and sp.expand((r3 + r2)**2) == 5 + 2 * r6 and (5, 2) != (49, 20),
     "Trampa: el par (5, 2), de quedarse en el cuadrado, también tiene norma 5² − 6·2² = 1: la norma no detecta el error de exponente")

# Generalización: para leer a y b se exige A, B racionales y √(AB) irracional (A = 4, B = 1 no lo cumple)
V.ok(sp.sqrt(4 * 1) == 2 and sp.sqrt(4 * 1).is_rational and sp.sqrt(6).is_irrational
     and sp.expand((sp.sqrt(4) + sp.sqrt(1))**4 / (4 - 1)) == 27
     and sp.expand((4 + 1)**2 + 4 * 4 * 1 + 4 * (4 + 1) * sp.sqrt(4 * 1)) / 3 == 27 + 0 * sp.sqrt(4),
     "Generalización: con A = 4 y B = 1, √(AB) = 2 es racional y la escritura a + b√(AB) no es única (27 = 27 + 0·2 = 1 + 13·2)")

# Remisiones de la Discusión: cada problema citado contiene lo que se dice de él (datos/problemas.csv)
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
quitar = lambda s: s.replace(" ", "")  # noqa: E731
V.ok(r"\sqrt{2}+\sqrt{3}" in quitar(filas["B2024-1-2"]["enunciado"]) and r"5+2\sqrt{6}" in quitar(filas["B2024-1-2"]["respuesta_oficial"])
     and (r3 + r2) == (r2 + r3) and sp.expand((r2 + r3)**2) == 5 + 2 * r6
     and sp.expand((5 + 2 * r6) * (5 - 2 * r6)) == 1
     and sp.expand((r2 + r3)**4 - 10 * (r2 + r3)**2 + 1) == 0,
     "remisión: MEXT 2024 · S1 · P2 usa √2 + √3, su cuadrado 5 + 2√6 y una ecuación con término constante 1 (la norma)")
V.ok(r"x+\sqrt{x^{2}+1}" in quitar(filas["B2015-1-3"]["enunciado"])
     and all(sp.simplify((sp.sqrt(v**2 + 1) + v) * (sp.sqrt(v**2 + 1) - v)) == 1 for v in (-2, 0, 3)),
     "remisión: MEXT 2015 · S1 · P3 contiene x + √(x² + 1), cuyo conjugado √(x² + 1) − x es su inverso")
V.ok("rational" in filas["B2010-2"]["enunciado"] and r"x^2+2x-2=0" in quitar(filas["B2010-2"]["enunciado"]),
     "remisión: MEXT 2010 · P2 pide un valor racional con x raíz irracional de x² + 2x − 2 = 0 (argumento análogo de unicidad)")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: (√6 + √5)³/(√6 − √5) = 241 + 44√30
r30 = sp.sqrt(30)
G = (r6 + r5)**3 / (r6 - r5)
V.ok(sp.simplify(G - (241 + 44 * r30)) == 0,
     "gemela: (√6 + √5)³/(√6 − √5) = 241 + 44√30 (racionalización directa)")
V.ok(sp.simplify(1 / (r6 - r5) - (r6 + r5)) == 0 and sp.simplify(G - (r6 + r5)**4) == 0,
     "gemela: 6 − 5 = 1, el conjugado es el inverso y el cociente es (√6 + √5)⁴",
     en=("respuestas", r"\Ini{\dfrac{(\sqrt{6} + \sqrt{5})^3}{\sqrt{6} - \sqrt{5}}}{= (\sqrt{6} + \sqrt{5})^3"))
V.ok(sp.expand((r6 + r5)**2 - (11 + 2 * r30)) == 0 and sp.sqrt(6) * sp.sqrt(5) == r30,
     "gemela: (√6 + √5)² = 11 + 2√30", en=("respuestas", r"(\sqrt{6} + \sqrt{5})^2 = 6 + 2\sqrt{6}\sqrt{5} + 5"))
V.ok(sp.expand((11 + 2 * r30)**2 - (241 + 44 * r30)) == 0 and 121 + 4 * 30 == 241,
     "gemela: (11 + 2√30)² = 121 + 44√30 + 4·30 = 241 + 44√30", en=("respuestas", r"\Ini{(\sqrt{6} + \sqrt{5})^4}"))
V.ok(241**2 - 30 * 44**2 == 58081 - 58080 == 1, "gemela: 241² − 30·44² = 58081 − 58080 = 1",
     en=("respuestas", r"241^2 - 30 \cdot 44^2"))
V.ok(r30.is_irrational and (241, 44) != (49, 20), "gemela: √30 irracional; la respuesta no es la del oficial")
V.ok((11**2, 44) == (121, 44) and 11**2 + 4 * 30 == 241 and 121 != 241,
     "gemela, «Si se obtuvo»: sin el cuadrado de 2√30 queda 121 + 44√30")

# Variación: (√5 + √3)³/(√5 − √3) = 62 + 16√15
r15 = sp.sqrt(15)
W = (r5 + r3)**3 / (r5 - r3)
V.ok(sp.simplify(W - (62 + 16 * r15)) == 0,
     "variación: (√5 + √3)³/(√5 − √3) = 62 + 16√15 (racionalización directa)")
V.ok(sp.simplify(1 / (r5 - r3) - (r5 + r3) / 2) == 0 and sp.simplify(W - (r5 + r3)**4 / 2) == 0,
     "variación: 1/(√5 − √3) = (√5 + √3)/2 y el cociente es (√5 + √3)⁴/2",
     en=("respuestas", r"\dfrac{(\sqrt{5} + \sqrt{3})^3}{\sqrt{5} - \sqrt{3}} = \dfrac{(\sqrt{5} + \sqrt{3})^4}{2}"))
V.ok(sp.expand((r5 + r3)**2 - (8 + 2 * r15)) == 0 and sp.sqrt(5) * sp.sqrt(3) == r15,
     "variación: (√5 + √3)² = 8 + 2√15", en=("respuestas", r"(\sqrt{5} + \sqrt{3})^2 = 5 + 2\sqrt{15} + 3"))
V.ok(sp.expand((8 + 2 * r15)**2 - (124 + 32 * r15)) == 0 and sp.expand((r5 + r3)**4 - (124 + 32 * r15)) == 0,
     "variación: (√5 + √3)⁴ = (8 + 2√15)² = 64 + 32√15 + 60 = 124 + 32√15",
     en=("respuestas", r"\Ini{(\sqrt{5} + \sqrt{3})^4}{= (8 + 2\sqrt{15})^2}"))
V.ok(sp.simplify((124 + 32 * r15) / 2 - (62 + 16 * r15)) == 0, "variación: (124 + 32√15)/2 = 62 + 16√15",
     en=("respuestas", r"\dfrac{124 + 32\sqrt{15}}{2}"))
V.ok(62**2 - 15 * 16**2 == 3844 - 3840 == 4 and sp.Rational(8**2 - 15 * 2**2, 1)**2 / 2**2 == 4
     and sp.simplify(sp.expand((62 + 16 * r15) * (62 - 16 * r15)) - 4) == 0,
     "variación: 62² − 15·16² = 3844 − 3840 = 4; la norma de (8 + 2√15)²/2 es (64 − 60)²/4 = 4",
     en=("respuestas", r"62^2 - 15 \cdot 16^2"))
V.ok(124**2 - 15 * 32**2 == 15376 - 15360 == 16 and (8**2 - 15 * 2**2)**2 == 4**2 == 16
     and sp.expand((124 + 32 * r15) * (124 - 32 * r15)) == 16 and sp.expand((8 + 2 * r15)**2) == 124 + 32 * r15,
     "variación: norma de 124 + 32√15 = 124² − 15·32² = 15376 − 15360 = 16 = (8² − 15·2²)²",
     en=("respuestas", r"\Ini[Norma de $124 + 32\sqrt{15}$:]{124^2 - 15 \cdot 32^2}{= 15376 - 15360 = 16}"))
V.ok(sp.Rational(16, 2**2) == 4 and 62**2 - 15 * 16**2 == 4
     and sp.expand((sp.Rational(1, 2) * (124 + 32 * r15)) * (sp.Rational(1, 2) * (124 - 32 * r15))) == 4,
     "variación: dividir entre 2 divide la norma entre 2²: 16/4 = 4 = 62² − 15·16²")
V.ok(r15.is_irrational and (62, 16) != (49, 20) and 5 - 3 == 2,
     "variación: √15 irracional; los radicandos difieren en 2; la respuesta no es la del oficial")
V.ok(124 / 2 == 62 and 32 / 2 == 16 and 5 - 3 == 2,
     "variación, «Si se obtuvo 124 y 32»: falta dividir entre 5 − 3 = 2")

# Transferencia: Σ_{k=1}^{24} 1/(√k + √(k+1)) = 4
kp = sp.Symbol("kp", positive=True)
V.ok(sp.simplify(1 / (sp.sqrt(kp) + sp.sqrt(kp + 1)) - (sp.sqrt(kp + 1) - sp.sqrt(kp))) == 0
     and sp.expand((sp.sqrt(kp) + sp.sqrt(kp + 1)) * (sp.sqrt(kp + 1) - sp.sqrt(kp)) - ((kp + 1) - kp)) == 0,
     "transferencia: 1/(√k + √(k+1)) = (√(k+1) − √k)/((k+1) − k) = √(k+1) − √k",
     en=("respuestas", r"\dfrac{1}{\sqrt{k} + \sqrt{k + 1}} = \dfrac{\sqrt{k + 1} - \sqrt{k}}{(k + 1) - k}"))
suma = sum(1 / (sp.sqrt(j) + sp.sqrt(j + 1)) for j in range(1, 25))
V.ok(abs(sp.N(suma - 4, 60)) < sp.Float('1e-50') and sp.sqrt(25) - sp.sqrt(1) == 4,
     "transferencia: la suma de k = 1 a 24 vale √25 − √1 = 4", en=("respuestas", r"S = \sqrt{25} - \sqrt{1} = 5 - 1 = 4"))
V.ok(sum(sp.sqrt(j + 1) - sp.sqrt(j) for j in range(1, 25)) == 4 and sp.sqrt(25) == 5,
     "transferencia: S = (√2 − √1) + (√3 − √2) + … + (√25 − √24)",
     en=("respuestas", r"Desarrollada, la suma es $(\sqrt{2} - \sqrt{1}) + (\sqrt{3} - \sqrt{2})"))
coef_ = {m: (1 if 2 <= m <= 25 else 0) - (1 if 1 <= m <= 24 else 0) for m in range(1, 26)}  # coeficiente de raiz(m) en la suma de (raiz(k+1) - raiz(k)), k = 1..24
V.ok(all(coef_[m] == 0 for m in range(2, 25)) and coef_[25] == 1 and coef_[1] == -1,
     "transferencia: cada √k con 2 ≤ k ≤ 24 aparece una vez con + (en el término k) y una vez con − (en el k − 1)",
     en=("respuestas", r"Desarrollada, la suma es"))
V.ok(sum(sp.sqrt(j + 1) - sp.sqrt(j) for j in range(1, 25)) == 4,
     "transferencia: S = suma de (raiz(k+1) - raiz(k)), k de 1 a 24, es 4", en=("respuestas", r"\Ini{S}{= \sum_{k=1}^{24}"))
V.ok(sp.sqrt(25) == 5 and 5 != 4, "transferencia, «Si se obtuvo 5»: sin el −√1 queda √25 = 5")
V.ok(4 not in (49, 20), "transferencia: la respuesta 4 no es la del oficial")

# =============================================================================================
# 5. Prácticas adicionales: d (combinada), e (inversa) y f (números con intención)
# =============================================================================================
import latexsym as _L  # noqa: E402

_RAIZ = Path(__file__).resolve().parents[3]


def _num_clave(s):
    try:
        return _L.a_sympy(s.strip(), {})
    except Exception:
        return None


CLAVES_OFICIALES = {f_["id"]: [_num_clave(c_) for c_ in f_["clave"].split(" | ")]
                    for f_ in __import__("comun").leer_csv(_RAIZ / "datos" / "problemas.csv")}


def claves_que_coinciden(respuesta):
    """Ids de los oficiales cuya clave completa (mismos valores, en el mismo orden) es `respuesta`."""
    return [ident for ident, clave in CLAVES_OFICIALES.items()
            if len(clave) == len(respuesta)
            and all(c_ is not None and not (c_ - sp.sympify(r_)).free_symbols and cero(c_ - sp.sympify(r_))
                   for c_, r_ in zip(clave, respuesta))]


V.ok(len(CLAVES_OFICIALES) == 125 and all(all(c_ is not None for c_ in cl_) for i_, cl_ in CLAVES_OFICIALES.items()
                                          if i_ in ("B2013-1-4", "B2007-1-2", "B2018-1-1", "B2024-1-2")),
     "claves de los 125 oficiales cargadas para comparar con ellas las respuestas de las prácticas nuevas")

xx = sp.Symbol("xx", real=True)
xp = sp.Symbol("xp", positive=True)
A_, B_ = sp.symbols("A_ B_", real=True)

# ---- d (combinada): √(x + 7) − √x = 7/(√x + x − 5): conjugado (ALG.RACI) y raíz extraña (ALG.RAD)
den_ = sp.sqrt(xx) + xx - 5
ec_ = sp.sqrt(xx + 7) - sp.sqrt(xx) - 7 / den_
sol_c = sp.solveset(ec_, xx, sp.S.Reals)
V.ok(sol_c == sp.FiniteSet(9) and ec_.subs(xx, 9) == 0 and ec_.subs(xx, 2) != 0,
     "combinada: la ecuación tiene como única solución real x = 9 (SymPy); x = 2 no la cumple")
V.confirmar("respuestas:combinada", "x", sol_c.args[0])
# Dominio: x ≥ 0 (que da x + 7 > 0) y denominador no nulo; el denominador se anula en un único x ≥ 0, que no es 9
t_ = sp.Symbol("t_", nonnegative=True)
V.ok(sp.solveset(xx + 7 > 0, xx, sp.Interval(0, sp.oo)) == sp.Interval(0, sp.oo)
     and sp.solve(t_**2 + t_ - 5, t_) == [-sp.Rational(1, 2) + sp.sqrt(21) / 2] and den_.subs(xx, 9) == 7,
     "combinada: x ≥ 0 implica x + 7 > 0; √x + x − 5 = 0 solo en √x = (√21 − 1)/2 (x ≠ 9), y en x = 9 el denominador vale 7",
     en=("respuestas:combinada", r"Dominio: $x \ge 0$ y $\sqrt{x} + x - 5 \neq 0$"))
# Por qué el conjugado: elevar al cuadrado tal cual, con t = √x, multiplica polinomios de grado 6
lhs6 = sp.expand((t_**2 + 7) * (t_**2 + t_ - 5)**2)
rhs6 = sp.expand((t_ * (t_**2 + t_ - 5) + 7)**2)
V.ok(sp.degree(lhs6, t_) == 6 and sp.degree(rhs6, t_) == 6
     and sp.expand(sp.factor(rhs6 - lhs6) + 7 * (t_ - 3) * (t_ + 3) * (t_**2 - 2)) == 0
     and sp.expand((xp + 7) - xp) == 7,
     "combinada, pista 1: elevar al cuadrado √(t² + 7) = t + 7/(t² + t − 5) (t = √x) lleva a productos de grado 6 en t; 7 = (x + 7) − x")
V.ok(sp.simplify(sp.sqrt(xp + 7) - sp.sqrt(xp) - 7 / (sp.sqrt(xp + 7) + sp.sqrt(xp))) == 0
     and sp.expand((sp.sqrt(xp + 7) - sp.sqrt(xp)) * (sp.sqrt(xp + 7) + sp.sqrt(xp))) == 7,
     "combinada: √(x + 7) − √x = ((x + 7) − x)/(√(x + 7) + √x) = 7/(√(x + 7) + √x) para todo x ≥ 0 (identidad)",
     en=[("respuestas:combinada", r"\M{\sqrt{x + 7} - \sqrt{x} = \dfrac{(x + 7) - x}{\sqrt{x + 7} + \sqrt{x}}")])
# Equivalencias: 7/U = 7/D ⇔ U = D (U, D ≠ 0); U = D ⇔ √(x + 7) = x − 5; √(x + 7) = x − 5 ⇔ x + 7 = (x − 5)² y x ≥ 5
U_, D_ = sp.symbols("U_ D_", nonzero=True)
V.ok(sp.solve(sp.Eq(7 / U_, 7 / D_), U_) == [D_]
     and sp.simplify((sp.sqrt(xx + 7) + sp.sqrt(xx)) - den_ - (sp.sqrt(xx + 7) - (xx - 5))) == 0,
     "combinada: 7/U = 7/D ⇔ U = D (U, D no nulos); restar √x deja √(x + 7) = x − 5",
     en=[("respuestas:combinada", r"numeradores iguales y no nulos"), ("respuestas:combinada", r"restar $\sqrt{x}$ a ambos miembros")])
V.ok(sp.solveset(sp.sqrt(xx + 7) - (xx - 5), xx, sp.S.Reals) == sp.FiniteSet(9)
     and sp.solveset(sp.Eq(xx + 7, (xx - 5)**2), xx, sp.S.Reals) == sp.FiniteSet(2, 9),
     "combinada: √(x + 7) = x − 5 ⇔ x + 7 = (x − 5)² y x − 5 ≥ 0; la ecuación al cuadrado tiene las raíces 2 y 9, y solo 9 cumple la condición",
     en=[("respuestas:combinada", r"con la condición \M{x - 5 \ge 0}"),
         ("respuestas:combinada", r"la raíz 9 es solución")])
V.ok(sp.expand(xx + 7 - (xx - 5)**2 + (xx**2 - 11 * xx + 18)) == 0 and sp.expand((xx - 5)**2) == xx**2 - 10 * xx + 25
     and sp.expand((xx - 2) * (xx - 9)) == xx**2 - 11 * xx + 18,
     "combinada: x + 7 = x² − 10x + 25 ⇔ x² − 11x + 18 = (x − 2)(x − 9) = 0",
     en=[("respuestas:combinada", r"\M{x + 7 = x^2 - 10x + 25 \iff x^2 - 11x + 18 = 0}"),
         ("respuestas:combinada", r"las raíces son 2 y 9")])
V.ok(sp.sqrt(16) - sp.sqrt(9) == 1 and sp.Rational(7, 3 + 9 - 5) == 1,
     "combinada, comprobación: √16 − √9 = 1 = 7/7 = 7/(√9 + 9 − 5)",
     en=("respuestas:combinada", r"\Ini[Comprobación:]{\sqrt{9 + 7} - \sqrt{9}}"))
V.ok(sol_c == sp.FiniteSet(9) and den_.subs(xx, 9) > 0,
     "combinada: cada paso es una equivalencia dentro del dominio (denominadores iguales y positivos): 9 es la única solución",
     en=("respuestas:combinada", r"Cada paso es una equivalencia dentro del dominio"))
V.ok(sp.sqrt(2 + 7) - sp.sqrt(2) == 3 - r2 and 3 - r2 > 0 and r2 + 2 - 5 == r2 - 3 and 7 / (r2 - 3) < 0,
     "combinada, «Si se obtuvo x = 2»: con x = 2 el primer miembro vale 3 − √2 > 0 y el segundo 7/(√2 − 3) < 0")
# Los dos sub-temas son necesarios: sin el conjugado, grado 6 (arriba); sin la condición B ≥ 0, sobra x = 2
V.ok(2 in sp.solveset(sp.Eq(xx + 7, (xx - 5)**2), xx, sp.S.Reals) and 2 not in sol_c,
     "combinada: sin la condición de ALG.RAD (x − 5 ≥ 0) se cuela la raíz extraña x = 2")
V.ok(claves_que_coinciden([9]) == [], "combinada: la respuesta (x = 9) no coincide con la clave de ningún oficial")

# ---- e (inversa): (√n + 1)/(√n − 1) = 2 + √3, n = 3
s_ = sp.Symbol("s_", real=True)
n_ = sp.Symbol("n_", positive=True)
sol_s = sp.solve(sp.Eq((s_ + 1) / (s_ - 1), 2 + sp.sqrt(3)), s_)
V.ok(sol_s == [sp.sqrt(3)] and sp.solveset(sp.Eq((sp.sqrt(n_) + 1) / (sp.sqrt(n_) - 1), 2 + sp.sqrt(3)), n_, sp.S.Reals) == sp.FiniteSet(3),
     "inversa: la ecuación (√n + 1)/(√n − 1) = 2 + √3 tiene como única solución real n = 3 (SymPy)")
V.confirmar("respuestas:inversa", "s", sol_s[0])
V.confirmar("respuestas:inversa", "n", sol_s[0]**2)
V.ok(sp.simplify((sp.sqrt(3) + 1) / (sp.sqrt(3) - 1) - (2 + sp.sqrt(3))) == 0
     and sp.expand((sp.sqrt(3) + 1)**2) == 4 + 2 * sp.sqrt(3),
     "inversa: con n = 3, (√3 + 1)/(√3 − 1) = (√3 + 1)²/(3 − 1) = (4 + 2√3)/2 = 2 + √3",
     en=("respuestas:inversa", r"\Ini[Comprobación:]{\dfrac{\sqrt{3} + 1}{\sqrt{3} - 1}}"))
g_ = (s_ + 1) / (s_ - 1)
V.ok(sp.simplify(sp.diff(g_, s_) + 2 / (s_ - 1)**2) == 0 and sp.expand((2 + sp.sqrt(3)) - 1) == 1 + sp.sqrt(3)
     and sp.solve(sp.Eq(s_ + 1, (2 + sp.sqrt(3)) * (s_ - 1)), s_) == [sp.sqrt(3)],
     "inversa: s + 1 = (2 + √3)(s − 1) es lineal en s con coeficiente 1 + √3 ≠ 0 (y g′(s) = −2/(s − 1)² < 0): una sola solución, s = √3",
     en=("respuestas:inversa", r"Cualquier $n$ con esa propiedad da una $s$"))
V.ok(sp.expand((3 + sp.sqrt(3)) * (sp.sqrt(3) - 1)) == 2 * sp.sqrt(3) and sp.expand((sp.sqrt(3) + 1) * (sp.sqrt(3) - 1)) == 2
     and sp.simplify((3 + sp.sqrt(3)) / (1 + sp.sqrt(3)) - sp.sqrt(3)) == 0,
     "inversa: (3 + √3)(√3 − 1) = 3√3 − 3 + 3 − √3 = 2√3, (√3 + 1)(√3 − 1) = 2 y el cociente vale √3",
     en=("respuestas:inversa", r"\Sig{= \dfrac{3\sqrt{3} - 3 + 3 - \sqrt{3}}{3 - 1}}"))
V.ok(sp.sqrt(3)**2 == 3 and sp.sqrt(3) != 3 and sp.simplify((sp.sqrt(sp.sqrt(3)) + 1) / (sp.sqrt(sp.sqrt(3)) - 1) - (2 + sp.sqrt(3))) != 0,
     "inversa, «Si se obtuvo n = √3»: es el valor de s = √n; con n = √3 la fracción no vale 2 + √3")
V.ok(claves_que_coinciden([3]) == [], "inversa: la respuesta (n = 3) no coincide con la clave de ningún oficial")

# ---- f (números con intención): P = (√p + √q)^m (√p − √q)^k = (p − q)^k (√p + √q)^(m − k); la propiedad es p − q = 1
pp, qq = sp.symbols("pp qq", positive=True)
Pf = lambda p_, q_, m_, k_: (sp.sqrt(p_) + sp.sqrt(q_))**m_ * (sp.sqrt(p_) - sp.sqrt(q_))**k_  # noqa: E731
V.ok(sp.expand((sp.sqrt(pp) + sp.sqrt(qq)) * (sp.sqrt(pp) - sp.sqrt(qq))) == pp - qq
     and all(sp.expand(Pf(pp, qq, m_, k_) - (pp - qq)**k_ * (sp.sqrt(pp) + sp.sqrt(qq))**(m_ - k_)) == 0
             for m_ in range(2, 8) for k_ in range(1, m_)),
     "intención: P = [(√p + √q)(√p − √q)]^k (√p + √q)^(m − k) = (p − q)^k (√p + √q)^(m − k) (p, q simbólicos; 1 ≤ k < m ≤ 7)",
     en=[("respuestas:intencion", r"\Ini{P}{= \bigl[(\sqrt{p} + \sqrt{q})(\sqrt{p} - \sqrt{q})\bigr]^k"),
         ("respuestas:intencion", r"\Sig{= (p - q)^k (\sqrt{p} + \sqrt{q})^{m - k}}")])
E_ = Pf(5, 4, 5, 3)
F_ = Pf(7, 4, 5, 3)
V.ok(sp.sqrt(4) == 2 and sp.expand(E_) == 9 + 4 * r5 and sp.expand((r5 + 2)**2) == 9 + 4 * r5
     and sp.expand((r5 + 2) * (r5 - 2)) == 1,
     "intención (1): con 2 = √4, (√5 + 2)(√5 − 2) = 5 − 4 = 1 y E = 1³(√5 + 2)² = 9 + 4√5 (desarrollo completo con SymPy)",
     en=[("respuestas:intencion", r"(1) \Ini{E}{= \bigl[(\sqrt{5} + 2)(\sqrt{5} - 2)\bigr]^3"),
         ("respuestas:intencion", r"\Ini{E}{= 1^3 (\sqrt{5} + 2)^2")])
V.ok(sp.expand(F_) == 297 + 108 * sp.sqrt(7) and sp.expand((sp.sqrt(7) + 2) * (sp.sqrt(7) - 2)) == 3
     and sp.expand((sp.sqrt(7) + 2)**2) == 11 + 4 * sp.sqrt(7) and 3**3 == 27 and 27 * 11 == 297 and 27 * 4 == 108,
     "intención (1): (√7 + 2)(√7 − 2) = 3, (√7 + 2)² = 11 + 4√7 y F = 27(11 + 4√7) = 297 + 108√7 (desarrollo completo con SymPy)",
     en=[("respuestas:intencion", r"\Ini{F}{= \bigl[(\sqrt{7} + 2)(\sqrt{7} - 2)\bigr]^3"),
         ("respuestas:intencion", r"\Ini{F}{= 3^3 (11 + 4\sqrt{7})")])
# La propiedad: E la cumple (5 − 4 = 1) y F no (7 − 4 = 3)
V.ok(5 - 4 == 1 and 7 - 4 == 3 and sp.simplify(E_ - (r5 + 2)**(5 - 3)) == 0 and sp.simplify(F_ - (sp.sqrt(7) + 2)**(5 - 3)) != 0
     and sp.simplify(F_ - 27 * (sp.sqrt(7) + 2)**2) == 0,
     "intención: la propiedad es p − q = 1; E la cumple y vale (√5 + 2)²; F no la cumple y vale 3³(√7 + 2)²",
     en=[("respuestas:intencion", r"La propiedad que se aprovecha es la del problema"),
         ("respuestas:intencion", r"$E$ cumple la condición")])
# (2) P = (√p + √q)^(m − k) ⇔ p − q = 1: simbólico y por casos
dd_ = sp.Symbol("dd_", positive=True)
V.ok(sp.solve(sp.Eq(pp - qq, 1), pp) == [qq + 1]
     and all(sp.solve(sp.Eq(dd_**k_, 1), dd_) == [1] for k_ in range(1, 6))
     and all((sp.simplify(Pf(p_, q_, 3, 1) - (sp.sqrt(p_) + sp.sqrt(q_))**2) == 0) == (p_ - q_ == 1)
             for p_ in range(2, 16) for q_ in range(1, p_)),
     "intención (2): con d = p − q > 0 y k ≥ 1, d^k = 1 ⇔ d = 1; P = (√p + √q)^(m − k) ⇔ p − q = 1 (los 105 pares 1 ≤ q < p ≤ 15 con m = 3, k = 1)",
     en=[("respuestas:intencion", r"(2) \M{P = (\sqrt{p} + \sqrt{q})^{m - k} \iff (p - q)^k = 1}"),
         ("respuestas:intencion", r"\M{(p - q)^k = 1 \iff p - q = 1}")])
V.ok(sp.expand(27 * (11 + 4 * sp.sqrt(7))) != 11 + 4 * sp.sqrt(7),
     "intención, «Si se obtuvo F = 11 + 4√7»: falta el factor 3³ = 27")
V.ok(claves_que_coinciden([9 + 4 * r5, 297 + 108 * sp.sqrt(7)]) == [] and claves_que_coinciden([9 + 4 * r5]) == []
     and claves_que_coinciden([297 + 108 * sp.sqrt(7)]) == [] and not cero(9 + 4 * r5 - (49 + 20 * r6)),
     "intención: las respuestas no coinciden con la clave de ningún oficial ni dan 49 + 20√6")

# ---- la gemela conserva la propiedad del oficial (radicandos que difieren en 1)
V.ok(6 - 5 == 1 and 3 - 2 == 1 and sp.expand((r6 - r5) * (r6 + r5)) == 1 and sp.simplify(1 / (r6 - r5) - (r6 + r5)) == 0,
     "gemela: conserva la propiedad del oficial, radicandos que difieren en 1 (6 − 5 = 3 − 2 = 1): el conjugado de √6 − √5 es su inverso")

V.fin()
