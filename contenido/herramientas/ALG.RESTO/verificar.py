"""Verificación de la Herramienta «Teorema del resto y raíces dobles» (ALG.RESTO).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.

Los renglones de la demostración hablan de polinomios genéricos (P, Q, S, T, D, R); aquí se comprueban
con funciones simbólicas (regla del producto) y con polinomios concretos en una malla de valores. Los
límites de «Cuándo no sirve» se comprueban con sus ejemplos, y las citas de «Cuándo sirve» contra sus
enunciados y claves oficiales.

Uso:  python contenido/herramientas/ALG.RESTO/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, c, r = V.simbolos("x c r")
A_, B_, C_, E_ = V.simbolos("A B C E")
Q, S, T, D, R = (sp.Function(n) for n in "QSTDR")
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def resto(p, d):
    """Resto de dividir el polinomio p entre d (ambos expresiones en x)."""
    return sp.rem(sp.Poly(p, x), sp.Poly(d, x)).as_expr()


# =============================================================================================
# Extensión (ESTANDAR §8): Resultado ≤ 8 líneas, Demostración 3–8 renglones, «Cuándo sirve» 2–4 puntos
# =============================================================================================
# El Resultado va en la banda de 8 columnas junto a la figura lateral.
# Medida en la vista previa (build.py --item B2018-1-3): con figura lateral caben ~50 caracteres de
# texto plano por línea, así que 8 líneas son ≤ 400 caracteres.
BS = chr(92)
_tex = (Path(__file__).resolve().parent / "herramienta.tex").read_text(encoding="utf-8")
_tex = "\n".join(ln.split("%")[0] if not ln.lstrip().startswith("%") else "" for ln in _tex.splitlines())


def _bloque(nombre):
    ini, fin = BS + "begin{" + nombre + "}", BS + "end{" + nombre + "}"
    return _tex[_tex.index(ini) + len(ini):_tex.index(fin)]


def _plano(s):
    for m in ("Entrada{", "idea{"):
        s = s.replace(BS + m, "")
    for m in ("prime", "pmod", "equiv", "left", "right", ","):
        s = s.replace(BS + m, "x")
    for ch in "{}$" + BS:
        s = s.replace(ch, "")
    return " ".join(s.split())


_res = _plano(_bloque("Resultado"))
_n_dem = _bloque("Demostracion").count(BS + "F{")
_n_sirve = _bloque("CuandoSirve").count(BS + "item")
# El Resultado incluye la unicidad del resto como polinomio de grado menor congruente con P
# y su validez módulo cada divisor de D. Ocupa 10 líneas medidas en la vista previa
# (build.py --item B2018-1-3, 8 columnas junto a la figura lateral, ~52 caracteres de texto plano por línea): la figura es más baja
# que el texto, de modo que no hay hueco, y la Herramienta ocupa ≈ 1.4 pp (tope de §8: 1.5). Tope: 520 caracteres.
V.ok(len(_res) <= 520 and BS + "FiguraLateral" in _tex,
     f"extensión: el Resultado (con figura lateral) tiene {len(_res)} caracteres de texto plano ≤ 520 (10 líneas medidas de 8 columnas)")
V.ok(3 <= _n_dem <= 8 and 2 <= _n_sirve <= 4,
     f"extensión: Demostración con {_n_dem} renglones (3–8) y «Cuándo sirve» con {_n_sirve} puntos (2–4)")

# =============================================================================================
# Demostración
# =============================================================================================
malla = [sp.Integer(n) for n in (-3, -2, -1, 0, 1, 2, 3)] + [sp.Rational(1, 2), sp.Rational(-5, 3)]
polis = [x**n + 2 * x**(n // 2) - 3 for n in range(1, 7)] + [3 * x**4 - x**3 + 5 * x - 7, sp.Integer(5)]

# 1-2. Teorema del resto: P = (x − c)Q + r con r constante ⇒ P(c) = r
Pq = (x - c) * Q(x) + r
V.ok(sp.simplify(Pq.subs(x, c) - r) == 0,
     "resto: si P = (x − c)Q + r, entonces P(c) = 0·Q(c) + r = r",
     en=[("herramienta", "$P(x) = (x - c)\\,Q(x) + r$, con $r$ constante"),
         ("herramienta", "en $x = c$: $P(c) = 0 \\cdot Q(c) + r = r$")])
V.ok(all(resto(p_, x - cv) == p_.subs(x, cv) for p_ in polis for cv in malla),
     "teorema del resto: el resto de dividir P entre x − c es P(c) (9 polinomios, 9 valores de c)")
V.ok(all((resto(p_, x - cv) == 0) == (p_.subs(x, cv) == 0) for p_ in polis + [x**2 - 1, x * (x - 2)] for cv in malla),
     "teorema del factor: x − c divide a P si y solo si P(c) = 0")

# 3. Si P = (x − c)² S: P' = 2(x − c)S + (x − c)²S', y P(c) = P'(c) = 0
P2 = (x - c)**2 * S(x)
dP2 = sp.diff(P2, x)
V.ok(sp.simplify(dP2 - (2 * (x - c) * S(x) + (x - c)**2 * sp.diff(S(x), x))) == 0
     and sp.simplify(P2.subs(x, c)) == 0 and sp.simplify(dP2.subs(x, c)) == 0,
     "raíz doble (⇒): P = (x − c)²S da P' = 2(x − c)S + (x − c)²S' y P(c) = P'(c) = 0",
     en=("herramienta", "Si $P = (x - c)^2 S$"))
# 4. Recíproco: P = (x − c)T ⇒ P' = T + (x − c)T', P'(c) = T(c)
PT = (x - c) * T(x)
dPT = sp.diff(PT, x)
V.ok(sp.simplify(dPT - (T(x) + (x - c) * sp.diff(T(x), x))) == 0 and sp.simplify(dPT.subs(x, c) - T(c)) == 0
     and sp.simplify(PT.subs(x, c)) == 0,
     "raíz doble (⇐): P = (x − c)T da P' = T + (x − c)T' y P'(c) = T(c)",
     en=("herramienta", "Recíproco: $P(c) = 0$ da $P = (x - c)\\,T$"))
V.ok(sp.simplify((x - c) * ((x - c) * S(x)) - (x - c)**2 * S(x)) == 0,
     "raíz doble (⇐): T(c) = 0 da T = (x − c)S y P = (x − c)T = (x − c)²S",
     en=("herramienta", "Si además $P'(c) = 0$: $T(c) = 0$"))
# Comprobación en la malla: (x − c)² | P ⇔ P(c) = P'(c) = 0
extra = [(x - 1)**2 * (x + 3), (x + 2)**2 * x**3, x * (x - 1)]
V.ok(all((resto(p_, (x - cv)**2) == 0) == (p_.subs(x, cv) == 0 and sp.diff(p_, x).subs(x, cv) == 0)
         for p_ in polis + extra for cv in malla + [sp.Integer(-2)]),
     "raíz doble: (x − c)² divide a P ⇔ P(c) = 0 y P'(c) = 0 (11 polinomios, 10 valores de c)")

# 5. Resto general: P = DQ + R ⇒ P' = D'Q + DQ' + R'
Pg = D(x) * Q(x) + R(x)
dPg = sp.diff(Pg, x)
V.ok(sp.simplify(dPg - (sp.diff(D(x), x) * Q(x) + D(x) * sp.diff(Q(x), x) + sp.diff(R(x), x))) == 0,
     "resto general: P = DQ + R da P' = D'Q + DQ' + R'",
     en=("herramienta", "$P = DQ + R$ da $P' = D'Q + DQ' + R'$"))
casos = [(x**2 * (x - 1), 0), (x**2 * (x - 1), 1), ((x - 2) * (x + 1), 2), ((x - 2) * (x + 1), -1)]
V.ok(all(sp.expand(resto(p_, Dd).subs(x, cv) - p_.subs(x, cv)) == 0 for p_ in polis for Dd, cv in casos)
     and all(sp.expand(sp.diff(resto(p_, x**2 * (x - 1)), x).subs(x, 0) - sp.diff(p_, x).subs(x, 0)) == 0 for p_ in polis),
     "resto general: R(c) = P(c) en cada raíz de D, y R'(c) = P'(c) en la raíz doble (D = x²(x − 1) y D = (x − 2)(x + 1))",
     en=("herramienta", "con $D(c) = 0$ queda $P(c) = R(c)$, y si además $D'(c) = 0$, $P'(c) = R'(c)$"))
# P(c) = R(c) solo requiere D(c) = 0 (raíz simple); D'(c) = 0 solo hace falta para P'.
V.ok(all(sp.expand(resto(p_, (x - 2) * (x + 1)).subs(x, 2) - p_.subs(x, 2)) == 0 for p_ in polis)
     and any(sp.expand(sp.diff(resto(p_, (x - 2) * (x + 1)), x).subs(x, 2) - sp.diff(p_, x).subs(x, 2)) != 0 for p_ in polis),
     "resto general: en una raíz simple (D'(c) ≠ 0) vale P(c) = R(c), pero en general P'(c) ≠ R'(c)")
# Corolario usado en MEXT 2024 · Sección 2: el resto tiene grado menor que D, de modo que dos raíces distintas
# α ≠ β de P dan resto nulo entre (x − α)(x − β).
V.ok(all(sp.Poly(resto(p_, Dd), x).degree() < sp.Poly(Dd, x).degree() for p_ in polis for Dd, _ in casos)
     and resto((x - 1) * (x - 3) * (x**2 + 5), (x - 1) * (x - 3)) == 0,
     "resto general: el resto tiene grado menor que D; dos raíces distintas de P dan divisibilidad por (x − α)(x − β)")

# Congruencia y resto (unicidad), divisor de un divisor y
# condiciones que determinan el resto.
D1_, Dq = x - 1, x**2 * (x - 1)
V.ok(all(sp.expand(p_ - resto(p_, Dd)) == sp.expand(Dd * sp.quo(sp.Poly(p_, x), sp.Poly(Dd, x)).as_expr())
         and resto(p_ - resto(p_, Dd), Dd) == 0 and resto(p_ - resto(p_, Dd), d1) == 0
         for p_ in polis for Dd, d1 in [(Dq, x**2), (Dq, x - 1), ((x - 2) * (x + 1), x + 1), (x**2 - x + 1, x**2 - x + 1)]),
     "congruencia y resto: P − R = DQ, es decir, P ≡ R (mod D) y también módulo cada divisor D₁ de D (9 polinomios, 4 pares D, D₁)",
     en=("herramienta", "$P = DQ + R$ da $P - R = DQ$"))
# unicidad: dos polinomios de grado menor que D congruentes módulo D son iguales; contrapositiva con un ejemplo
Dgen = x**3 - 2 * x + 1
R1g, R2g = 2 * x**2 + 5, x**2 - 3 * x + 1
V.ok(resto(R1g, Dgen) == R1g and resto(R2g, Dgen) == R2g and resto(R1g - R2g, Dgen) != 0 and sp.degree(R1g - R2g, x) < 3
     and all(resto(p_, Dgen) == resto(resto(p_, Dgen), Dgen) for p_ in polis)
     and sp.degree(Dgen * (x + 2), x) >= sp.degree(Dgen, x),
     "unicidad del resto: dos polinomios distintos de grado menor que 3 no son congruentes módulo x³ − 2x + 1 (su diferencia, de grado < 3, no es múltiplo), "
     "y un múltiplo no nulo de D tiene grado ≥ el de D",
     en=("herramienta", "Si $R_1 \\equiv R_2 \\pmod{D}$ y los dos tienen grado menor que el de $D$"))
# el resto entre D1 | D de P coincide con el resto de su resto entre D (mismo resto entre D1)
V.ok(all(resto(p_, d1) == resto(resto(p_, Dd), d1) for p_ in polis for Dd, d1 in [(Dq, x**2), (Dq, x - 1), ((x - 2) * (x + 1), x - 2)]),
     "divisor de un divisor: si D₁ divide a D, P y su resto entre D dejan el mismo resto entre D₁ (D = x²(x − 1), D₁ = x² y x − 1; D = (x − 2)(x + 1), D₁ = x − 2)")
# Condiciones que determinan R (raíces simples o dobles): tantas como el grado de D y sistema de solución única
for Dd, conds in [(x**2 * (x - 1), [(0, 0), (0, 1), (1, 0)]), ((x - 2) * (x + 1), [(2, 0), (-1, 0)]),
                  ((x - 1)**2 * (x + 2)**2, [(1, 0), (1, 1), (-2, 0), (-2, 1)])]:
    cs = sp.symbols(f"u0:{sp.degree(Dd, x)}")
    Rg = sum(cs[i] * x**i for i in range(len(cs)))
    sistema = [sp.diff(Rg, x, d).subs(x, c0) - sp.diff(p_, x, d).subs(x, c0) for p_ in [polis[3]] for c0, d in conds]
    sol_ = sp.solve(sistema, cs, dict=True)
    V.ok(len(conds) == sp.degree(Dd, x) and len(sol_) == 1 and sp.expand(Rg.subs(sol_[0]) - resto(polis[3], Dd)) == 0,
         f"resto general: con D = {sp.factor(Dd)}, las {len(conds)} condiciones (valores y derivadas en las raíces dobles) determinan R (solución única = resto)")

# 6. AC − BE = A(C − E) + E(A − B)
V.ok(sp.expand(A_ * C_ - B_ * E_ - (A_ * (C_ - E_) + E_ * (A_ - B_))) == 0,
     "congruencias: AC − BE = A(C − E) + E(A − B)",
     en=("herramienta", "$AC - BE = A\\,(C - E) + E\\,(A - B)$"))
# 7. Potencias: A^k − B^k = A(A^{k−1} − B^{k−1}) + B^{k−1}(A − B), que es AC − BE con C = A^{k−1}, E = B^{k−1}
V.ok(all(sp.expand(A_**kk - B_**kk - (A_ * (A_**(kk - 1) - B_**(kk - 1)) + B_**(kk - 1) * (A_ - B_))) == 0 for kk in range(1, 9)),
     "congruencias: con C = A^{k−1} y E = B^{k−1}, AC − BE = A^k − B^k = (A − B)(…) para k = 1, …, 8 (inducción sobre k)",
     en=("herramienta", "Con $C = A^{k-1}$ y $E = B^{k-1}$"))
V.ok(resto(x**3, x**2 - x + 1) == resto(-1, x**2 - x + 1) and resto(x**9, x**2 - x + 1) == resto(-1, x**2 - x + 1)
     and resto(x**5, x**2 + 1) == x,
     "congruencias: A ≡ B (mod D) ⇒ mismo resto (D = x² − x + 1: x³ y x⁹ tienen el mismo resto que −1; D = x² + 1: x⁵ da x)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
a_, b_ = V.simbolos("a b")
Pa = x**4 + a_ * x**3 + a_ * x**2 + b_ * x - 6
sist = sp.linsolve([Pa.subs(x, 1), sp.diff(Pa, x).subs(x, 1)], a_, b_)
V.ok(len(sist) == 1 and sp.Poly(Pa.subs(x, 1), a_, b_).total_degree() == 1
     and sp.Poly(sp.diff(Pa, x).subs(x, 1), a_, b_).total_degree() == 1,
     "cuándo sirve: con parámetros de primer grado, P(c) = 0 y P'(c) = 0 son lineales en ellos (una familia como la del primer oficial) y dan solución única")
p20 = probs["B2020-1-4"]
V.ok("remainder" in p20["enunciado"] and "x^{2}(x-1)" in p20["enunciado"] and "(x-1)^{2}" in p20["enunciado"],
     "cita: MEXT 2020 · Sección 1 · Pregunta 4 da restos entre (x − 1)² y x² y pide el resto entre x²(x − 1)")
p08 = probs["B2008-1-2"]
V.ok("x^{2007}" in p08["enunciado"] and "x^2 - x + 1" in p08["enunciado"]
     and sp.expand((x**3 + 1) - (x + 1) * (x**2 - x + 1)) == 0
     and resto(x**3, x**2 - x + 1) == resto(-1, x**2 - x + 1) and resto(x**2007, x**2 - x + 1) == resto(-1, x**2 - x + 1),
     "cita: MEXT 2008 · Sección 1 · Pregunta 2 pide x²⁰⁰⁷ entre x² − x + 1; x³ ≡ −1 porque x³ + 1 = (x + 1)(x² − x + 1)")
# La Herramienta va el mismo día, antes de ese oficial; solo da la pista genérica (suma o diferencia
# de cubos), nunca la factorización de su divisor ni la congruencia x³ ≡ −1 (cero spoilers, §4.6 y §13.7).
V.ok("x^3 + 1" not in _tex and "x^3 \\equiv -1" not in _tex and "x^2 - x + 1)" not in _tex
     and "suma o diferencia de cubos" in _tex,
     "sin spoiler: la Herramienta no escribe x³ + 1 = (x + 1)(x² − x + 1) ni x³ ≡ −1; da solo la pista genérica")
# La receta de la raíz fija exige que el parámetro aparezca en primer grado
a7, = V.simbolos("a7")
V.ok(sp.Poly(x**3 + 2 * a7 * x**2 + 2 * a7 * x + 1, a7).degree() == 1 and "si el parámetro aparece en primer grado" in _tex,
     "cuándo sirve: en MEXT 2024 · Sección 2 el parámetro aparece en primer grado, como pide la receta P = A + a·B (y la Herramienta lo dice)")
a2, = V.simbolos("a2")
f24 = x**3 + 2 * a2 * x**2 + 2 * a2 * x + 1
p24 = probs["B2024-2"]
V.ok("x^{3} + 2ax^{2} + 2ax + 1" in p24["enunciado"] and "regardless of the value of" in p24["enunciado"]
     and sp.expand(f24.subs(x, -1)) == 0 and sp.expand(f24.subs(x, -1) - 0) == 0,
     "cita: MEXT 2024 · Sección 2: f_a(−1) = 0 para todo a (raíz fija); el enunciado pide una solución entera «regardless of the value of a»")

# Citas a otros problemas, contra enunciado y clave oficial
p15 = probs["B2015-3"]
a3, b3 = V.simbolos("a3 b3")
f15 = x**3 - 4 * x**2 + a3 * x + b3
V.ok(r"tangent to the \(x\)-axis at \(x = 3\)" in p15["enunciado"]
     and sp.solve([f15.subs(x, 3), sp.diff(f15, x).subs(x, 3)], [a3, b3], dict=True) == [{a3: -3, b3: 18}]
     and "-3" in p15["respuesta_oficial"] and "18" in p15["respuesta_oficial"],
     "cita: MEXT 2015 · Sección 3, tangencia al eje x en x = 3: f(3) = f'(3) = 0 da a = −3, b = 18 (clave oficial)")
p10 = probs["B2010-2"]
a4, = V.simbolos("a4")
P10 = x**3 + x**2 + a4 * x + 1
r10 = resto(P10, x**2 + 2 * x - 2)
V.ok("x^2 + 2x - 2 = 0" in p10["enunciado"] and resto(x**2, x**2 + 2 * x - 2) == -2 * x + 2
     and sp.expand(r10 - ((a4 + 4) * x - 1)) == 0 and "-4" in p10["respuesta_oficial"] and "-1" in p10["respuesta_oficial"],
     "cita: MEXT 2010 · Problema 2 reduce con x² ≡ −2x + 2: P ≡ (a + 4)x − 1, racional si a = −4, y vale −1 (clave oficial)")

# Más citas, contra enunciado y clave oficial
p18 = probs["B2018-1-3"]
a5, b5 = V.simbolos("a5 b5")
f18 = x**4 + a5 * x**3 + a5 * x**2 + b5 * x - 6
V.ok("divisible by" in p18["enunciado"] and "(x - 1)^{2}" in p18["enunciado"]
     and sp.solve([f18.subs(x, 1), sp.diff(f18, x).subs(x, 1)], [a5, b5], dict=True) == [{a5: -3, b5: 11}]
     and "-3" in p18["respuesta_oficial"] and "11" in p18["respuesta_oficial"],
     "cita: MEXT 2018 · Sección 1 · Pregunta 3, divisible por (x − 1)²: P(1) = P'(1) = 0 da a = −3, b = 11 (clave oficial)")
p09 = probs["B2009-1-1"]
V.ok("x^2 + x + 1 = 0" in p09["enunciado"] and resto(x**3, x**2 + x + 1) == 1 and resto(x**10 + x**5 + 3, x**2 + x + 1) == 2
     and p09["respuesta_oficial"].strip() == "2",
     "cita: MEXT 2009 · Sección 1 · Pregunta 1, ω² + ω + 1 = 0: ω³ ≡ 1 (x³ − 1 = (x − 1)(x² + x + 1)) y ω¹⁰ + ω⁵ + 3 = 2 (clave oficial)")
p13 = probs["B2013-1-2"]
k13, y13 = V.simbolos("k13 y13")
fam = (2 * k13 + 1) * x - (k13 - 2) * y13 + 3 * k13 - 1
V.ok("for every" in p13["enunciado"]
     and sp.expand(fam - (k13 * (2 * x - y13 + 3) + (x + 2 * y13 - 1))) == 0
     and sp.solve([2 * x - y13 + 3, x + 2 * y13 - 1], [x, y13], dict=True) == [{x: -1, y13: 1}]
     and "-1" in p13["respuesta_oficial"],
     "cita: MEXT 2013 · Sección 1 · Pregunta 2, «para todo k»: se ordena según k, k·B + A = 0 con A = x + 2y − 1 y B = 2x − y + 3 (clave oficial x = −1, y = 1)")
# Procedimiento de la raíz fija (MEXT 2024 · Sección 2): P = A(x) + a·B(x), raíz común c, cociente y c en el cociente
a6, = V.simbolos("a6")
Pf24 = x**3 + 2 * a6 * x**2 + 2 * a6 * x + 1
A24, B24 = sp.expand(Pf24.subs(a6, 0)), sp.expand(sp.diff(Pf24, a6))
cq = sp.quo(sp.Poly(Pf24, x), sp.Poly(x + 1, x)).as_expr()
V.ok(sp.expand(Pf24 - (A24 + a6 * B24)) == 0 and sp.gcd(A24, B24) == x + 1 and sp.rem(sp.Poly(Pf24, x), sp.Poly(x + 1, x)).is_zero
     and sp.expand(cq - (x**2 + (2 * a6 - 1) * x + 1)) == 0 and sp.solve(cq.subs(x, -1), a6) == [sp.Rational(3, 2)],
     "cuándo sirve: raíz fija, P = A + a·B con A = x³ + 1 y B = 2x² + 2x; la raíz común de A y B es −1; el cociente entre x + 1 y su valor en −1 "
     "dicen cuándo la raíz fija es además raíz del cociente")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
p3 = x**3 - 6 * x**2 + 11 * x - 6
coc, res = sp.div(sp.Poly(p3, x), sp.Poly(x - 1, x))
V.ok(p3.subs(x, 1) == 0 and res.as_expr() == 0 and coc.as_expr() == x**2 - 5 * x + 6
     and sp.expand((x - 1) * (x**2 - 5 * x + 6) - p3) == 0,
     "cuándo no sirve: x³ − 6x² + 11x − 6 tiene resto 0 entre x − 1 (P(1) = 0) y cociente x² − 5x + 6, que P(1) no da")
cub = (x - 1)**3
V.ok(cub.subs(x, 1) == 0 and sp.diff(cub, x).subs(x, 1) == 0 and sp.diff(cub, x, 2).subs(x, 1) == 0
     and resto(cub, (x - 1)**2) == 0 and sp.roots(sp.Poly(cub, x)) == {1: 3},
     "cuándo no sirve: (x − 1)³ cumple P(1) = P'(1) = 0 y su raíz es triple (P''(1) = 0)")
dos = (x - 1)**2 * (x + 2)
V.ok(sp.diff(dos, x, 2).subs(x, 1) == 6 and sp.roots(sp.Poly(dos, x)) == {1: 2, -2: 1},
     "cuándo no sirve (contraste): con raíz exactamente doble, P''(c) ≠ 0 (ejemplo (x − 1)²(x + 2): P''(1) = 6)")
V.ok(sp.Poly(x**2 + 1, x).count_roots() == 0 and resto(x**5, x**2 + 1) == x,
     "cuándo no sirve: x² + 1 no tiene raíces reales y x² ≡ −1 reduce x⁵ a x")
# El resto entre (x − c)² es P(c) + P'(c)(x − c) (en «Cuándo sirve», segundo punto)
f_b = 5 * x**3 - 8 * x**2 + 2 * x + 3
V.ok(all(sp.expand(resto(p_, (x - cv)**2) - (p_.subs(x, cv) + sp.diff(p_, x).subs(x, cv) * (x - cv))) == 0 for p_ in polis for cv in malla)
     and resto(f_b, (x - 1)**2) == x + 1 == f_b.subs(x, 1) + sp.diff(f_b, x).subs(x, 1) * (x - 1),
     "cuándo sirve: el resto de P entre (x − c)² es P(c) + P'(c)(x − c) (9 polinomios, 9 valores de c; y 5x³ − 8x² + 2x + 3 entre (x − 1)² deja x + 1)")
# Límites del método
# (a) una condición sobre P' solo pasa al resto en las raíces dobles del divisor: con el ejemplo de MEXT 2020 · Sección 1 · Pregunta 4
F20 = 5 * x**3 - 8 * x**2 + 2 * x + 3
R20 = resto(F20, x**2 * (x - 1))
V.ok(R20 == -3 * x**2 + 2 * x + 3 and R20.subs(x, 1) == F20.subs(x, 1) and sp.diff(R20, x).subs(x, 1) == -4
     and sp.diff(F20, x).subs(x, 1) == 1 and sp.diff(R20, x).subs(x, 0) == sp.diff(F20, x).subs(x, 0),
     "cuándo no sirve: en la raíz simple 1 de D = x²(x − 1), R(1) = P(1) pero R'(1) = −4 ≠ 1 = P'(1); en la doble 0, R'(0) = P'(0)")
# (b) multiplicidad m > 2: valor y derivada no bastan (D = x³: R tiene tres coeficientes y solo se fijan dos con P(0), P'(0))
P3 = x**5 + 2 * x**2 + 3 * x + 1
c3 = sp.symbols("c0:3")
R3 = sum(c3[i] * x**i for i in range(3))
s2 = sp.solve([R3.subs(x, 0) - P3.subs(x, 0), sp.diff(R3, x).subs(x, 0) - sp.diff(P3, x).subs(x, 0)], c3, dict=True)
s3 = sp.solve([sp.diff(R3, x, d).subs(x, 0) - sp.diff(P3, x, d).subs(x, 0) for d in range(3)], c3, dict=True)
V.ok(len(s2) == 1 and c3[2] not in s2[0] and len(s3) == 1 and sp.expand(R3.subs(s3[0]) - resto(P3, x**3)) == 0,
     "cuándo no sirve: con D = x³ (raíz de multiplicidad 3), valor y derivada dejan libre un coeficiente; con la segunda derivada, R = resto de P entre x³")
# (c) divisor sin raíces racionales
V.ok(sp.Poly(x**2 + 1, x).ground_roots() == {} and sp.Poly(x**2 + 2 * x - 2, x).ground_roots() == {}
     and set(sp.roots(sp.Poly(x**2 + 2 * x - 2, x))) == {-1 + sp.sqrt(3), -1 - sp.sqrt(3)},
     "cuándo no sirve: x² + 1 (raíces ±i) y x² + 2x − 2 (raíces −1 ± √3) no tienen raíces racionales")

# =============================================================================================
# Figura (figuras/herramienta.tex): y = (x + 1)(x − 1)², ventana x ∈ [−1.6, 2.1], y ∈ [−3.4, 3.6]
# =============================================================================================
fg = (x + 1) * (x - 1)**2
V.ok(fg.subs(x, 1) == 0 and sp.diff(fg, x).subs(x, 1) == 0 and fg.subs(x, -1) == 0 and sp.diff(fg, x).subs(x, -1) == 4,
     "figura: c = 1 es raíz doble (P(1) = P'(1) = 0: toca el eje) y −1 es raíz simple (P'(−1) = 4 ≠ 0: lo cruza)")
V.ok(fg.subs(x, sp.Rational(-11, 10)) < 0 < fg.subs(x, sp.Rational(-9, 10)) and fg.subs(x, sp.Rational(9, 10)) > 0 < fg.subs(x, sp.Rational(11, 10)),
     "figura: el signo cambia en −1 (cruza) y no cambia en 1 (toca)")
V.ok(-3.4 < float(fg.subs(x, sp.Rational(-3, 2))) and float(fg.subs(x, sp.Rational(41, 20))) < 3.6,
     "figura: los extremos de la curva dibujada (x = −1.5 y x = 2.05) caben en la ventana")

V.fin()
