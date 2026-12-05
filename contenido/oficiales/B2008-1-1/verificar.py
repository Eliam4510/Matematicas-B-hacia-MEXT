"""Verificación de MEXT 2008 · Sección 1 · Pregunta 1 (B2008-1-1).

La Solución declara a = 35 («% verif»): sus renglones se comprueban solos con ese valor, y aquí se
confirma a = 35 de forma independiente (solveset) y se comprueban además, como identidades en a,
el desarrollo del cuadrado y el dominio. La generalización (m, k), los radicales dobles, las
prácticas y la cita a otro oficial se cubren con comprobaciones explícitas.

Uso:  python contenido/oficiales/B2008-1-1/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
a, x, X, m, k, p, q, S = V.simbolos("a x X m k p q S")
R = sp.S.Reals
an = sp.Symbol("an", nonnegative=True)


def suma(mv, av, signo=1):
    """√(m + √a) + signo·√(m − √a)."""
    return sp.sqrt(mv + sp.sqrt(av)) + signo * sp.sqrt(mv - sp.sqrt(av))


def cero(expr):
    """expr = 0 exactamente (simplificación o 40 cifras)."""
    e = sp.simplify(expr)
    return e == 0 or abs(sp.N(e, 40)) < sp.Float("1e-30")


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
dominio = sp.solveset(an >= 0, an, R) & sp.solveset(6 - sp.sqrt(a) >= 0, a, R) & sp.Interval(0, sp.oo)
V.ok(dominio == sp.Interval(0, 36), "dominio: a ≥ 0 y 6 − √a ≥ 0 ⇔ 0 ≤ a ≤ 36",
     en=("solucion", "Dominio: $a \\ge 0$ y $6 - \\sqrt{a} \\ge 0$"))
muestras = [0, 1, sp.Rational(9, 4), 10, 35, 36]
V.ok(all(cero(suma(6, av)**2 - (12 + 2 * sp.sqrt((6 + sp.sqrt(av)) * (6 - sp.sqrt(av))))) for av in muestras)
     and sp.expand((6 + sp.sqrt(an)) * (6 - sp.sqrt(an))) == 36 - an,
     "(√(6 + √a) + √(6 − √a))² = 12 + 2√((6 + √a)(6 − √a)) = 12 + 2√(36 − a) en todo el dominio",
     en=[("solucion", "\\M{\\left(\\sqrt{6 + \\sqrt{a}} + \\sqrt{6 - \\sqrt{a}}\\right)^2}"),
         ("solucion", "\\SigA{= 12 + 2\\sqrt{(6 + \\sqrt{a})(6 - \\sqrt{a})}}"),
         ("solucion", "\\SigA{= 12 + 2\\sqrt{36 - a}}")])
sol = sp.solveset(sp.Eq(12 + 2 * sp.sqrt(36 - a), 14), a, R)
V.ok(sol == sp.FiniteSet(35) and sp.solveset(sp.sqrt(36 - a) - 1, a, R) == sp.FiniteSet(35),
     "12 + 2√(36 − a) = 14 ⇔ √(36 − a) = 1 ⇔ a = 35 (solución única)")
V.confirmar("solucion", "a", list(sol)[0])
V.ok(cero(suma(6, 35) - sp.sqrt(14)), "comprobación exacta: √(6 + √35) + √(6 − √35) = √14")
V.clave([35])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
mm = [(2, 0), (2, 3), (6, 35), (6, 10), (5, 24), (sp.Rational(7, 2), 1)]
V.ok(all(cero(suma(mv, av)**2 - (2 * mv + 2 * sp.sqrt(mv**2 - av))) for mv, av in mm)
     and sp.expand((m + sp.sqrt(an)) * (m - sp.sqrt(an))) == m**2 - an,
     "generalización: (√(m + √a) + √(m − √a))² = 2m + 2√(m² − a)",
     en=("solucion", "\\M{2m + 2\\sqrt{m^2 - a} = k}"))
V.ok(sp.solve(sp.Eq(2 * m + 2 * sp.Symbol("r"), k), sp.Symbol("r")) == [(k - 2 * m) / 2],
     "generalización: √(m² − a) = (k − 2m)/2, que exige k ≥ 2m",
     en=("solucion", "\\M{\\sqrt{m^2 - a} = \\dfrac{k - 2m}{2}}"))
agen = m**2 - (k - 2 * m)**2 / 4
V.ok(all(cero(sp.sqrt(mv**2 - agen.subs({m: mv, k: kv})) - (kv - 2 * mv) / 2)
         for mv, kv in [(6, 14), (6, 12), (6, 24), (3, 7), (5, 13)]),
     "generalización: a = m² − (k − 2m)²/4 cumple √(m² − a) = (k − 2m)/2 cuando k ≥ 2m",
     en=("solucion", "\\M{a = m^2 - \\dfrac{(k - 2m)^2}{4}}"))
ok_rango = True
for mv in (1, 2, 6):
    for kv in [sp.Rational(j, 2) for j in range(4 * mv, 8 * mv + 1)]:        # k de 2m a 4m
        ok_rango &= (agen.subs({m: mv, k: kv}) >= 0) == ((kv - 2 * mv)**2 <= 4 * mv**2) == (kv <= 4 * mv)
    for kv in (4 * mv + 1, 5 * mv):
        ok_rango &= agen.subs({m: mv, k: kv}) < 0 and not (kv <= 4 * mv)
V.ok(ok_rango, "generalización: con k ≥ 2m > 0, a ≥ 0 ⇔ (k − 2m)² ≤ 4m² ⇔ k ≤ 4m",
     en=("solucion", "$a \\ge 0 \\iff (k - 2m)^2 \\le 4m^2 \\iff k \\le 4m$"))
# Regla 2: fuera del dominio, elevar al cuadrado puede producir un valor que cumple los signos pero viola a ≥ 0
a_fuera = agen.subs({m: 6, k: 26})
V.ok(a_fuera == -13 and 12 + 2 * sp.sqrt(36 - a_fuera) == 26 and sp.sqrt(36 - a_fuera) == 7 > 0 and a_fuera < 0,
     "regla 2: con m = 6 y k = 26 > 24, a = −13 satisface 12 + 2√(36 − a) = 26 y √(36 − a) = 7 > 0, pero viola a ≥ 0")
V.ok(agen.subs({m: 6, k: 14}) == 35 == 36 - sp.Rational((14 - 12)**2, 4), "generalización: con m = 6 y k = 14, a = 35",
     en=("solucion", "Con $m = 6$ y $k = 14$"))
V.ok(cero(suma(m, 0).subs(m, 6) - 2 * sp.sqrt(6)) and cero(suma(6, 36) - sp.sqrt(12)) and 2 * sp.sqrt(6) == sp.sqrt(24)
     and sp.sqrt(12) < sp.sqrt(14) < sp.sqrt(24)
     and all(sp.N(suma(6, av1)) > sp.N(suma(6, av2)) for av1, av2 in [(0, 5), (5, 20), (20, 35), (35, 36)]),
     "generalización: con m = 6 la suma decrece de √24 (a = 0) a √12 (a = 36); √14 está entre ambos")
V.ok(all(cero(suma(mv, 0) - sp.sqrt(4 * mv)) and cero(suma(mv, mv**2) - sp.sqrt(2 * mv)) for mv in (1, 2, 5)),
     "generalización: con a = 0 la suma vale 2√m = √(4m); con a = m², √(2m)")

# 2.2 Radicales dobles
V.ok(sp.solve(X**2 - 12 * X + 35, X) == [5, 7] and sp.expand((X - 7) * (X - 5)) == X**2 - 12 * X + 35,
     "radicales dobles: p + q = 12 y pq = 35 ⇒ p = 7, q = 5 (raíces de X² − 12X + 35)")
V.confirmar("solucion", "p", 7)
V.confirmar("solucion", "q", 5)
V.ok(all(cero(sp.sqrt(pv + qv + 2 * sp.sqrt(pv * qv)) - (sp.sqrt(pv) + sp.sqrt(qv)))
         and cero(sp.sqrt(pv + qv - 2 * sp.sqrt(pv * qv)) - (sp.sqrt(pv) - sp.sqrt(qv)))
         for pv in range(0, 9) for qv in range(0, pv + 1)),
     "radicales dobles: √(p + q ± 2√(pq)) = √p ± √q para p ≥ q ≥ 0 (todos los enteros 0 ≤ q ≤ p ≤ 8)")
V.ok(cero(sp.sqrt(1 + 3 - 2 * sp.sqrt(3)) - (1 - sp.sqrt(3)).__abs__()) and not cero(sp.sqrt(4 - 2 * sp.sqrt(3)) - (1 - sp.sqrt(3))),
     "radicales dobles: con p < q el signo menos da |√p − √q|, no √p − √q (de ahí p ≥ q)")
V.ok(sp.discriminant(X**2 - 12 * X + 35, X) == 4 and sp.sqrt(4) == 2,
     "radicales dobles: s² − 4t = 144 − 140 = 4 es un cuadrado: p y q racionales")
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(sp.expand((sp.sqrt(3) - 1)**2) == 4 - 2 * sp.sqrt(3) and 3 + 1 == 4 and 3 * 1 == 3
     and "\\sqrt{3} - 1" in probs["B2017-1-3"]["respuesta_oficial"],
     "cita: en MEXT 2017 · Sección 1 · Pregunta 3, 4 − 2√3 = (√3 − 1)² con p = 3, q = 1 (clave oficial √3 − 1)")

r7, r5, r2 = sp.sqrt(7), sp.sqrt(5), sp.sqrt(2)
V.ok(all(sp.expand((r7 + sg * r5)**2) == 12 + sg * 2 * sp.sqrt(35) for sg in (1, -1)) and r7 > r5
     and cero(sp.sqrt(6 + sp.sqrt(35)) - (r7 + r5) / r2) and cero(sp.sqrt(6 - sp.sqrt(35)) - (r7 - r5) / r2)
     and cero((r7 + r5) / r2 + (r7 - r5) / r2 - sp.sqrt(14)),
     "radicales dobles: 12 ± 2√35 = (√7 ± √5)² (√7 > √5), luego √(6 ± √35) = (√7 ± √5)/√2 y su suma es √14",
     en=("solucion", "\\Ini{\\sqrt{6 + \\sqrt{35}} + \\sqrt{6 - \\sqrt{35}}}"))

# 2.3 Método directo y método general (+ remisiones a otros oficiales, contra su clave)
V.ok(sol == sp.FiniteSet(35) and sp.solveset(sp.Eq(12 + 2 * sp.sqrt(36 - a), 14), a, R) == sp.FiniteSet(35),
     "método directo (en prosa: la cuenta de la Solución): 12 + 2√(36 − a) = 14 ⇔ a = 35")
texto_s = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
V.ok("MetodoDirecto" not in texto_s and "\\TituloMetodo" not in texto_s
     and "El método directo es la cuenta de la Solución" in texto_s
     and sp.Rational(1, 2) * (12 + 2 * sp.sqrt(35)) == 6 + sp.sqrt(35),
     "texto: el método directo se nombra en prosa, sin recuadro que repita la Solución; 6 + √35 = (12 + 2√35)/2")
# Método general: aislar un radical y elevar al cuadrado dos veces (con las condiciones de signo)
ru, rv = sp.sqrt(6 + sp.sqrt(an)), sp.sqrt(6 - sp.sqrt(an))
V.ok(sp.expand((sp.sqrt(14) - rv)**2 - (20 - sp.sqrt(an) - 2 * sp.sqrt(14) * rv)) == 0 and ru**2 == 6 + sp.sqrt(an)
     and sp.sqrt(14) > sp.sqrt(6) >= sp.sqrt(6 - sp.sqrt(0)) and all(sp.sqrt(14) - sp.sqrt(6 - sp.sqrt(av)) > 0 for av in (0, 10, 35, 36)),
     "método general: u = √14 − v, con √14 − v > 0 (v ≤ √6), elevado al cuadrado da 6 + √a = 20 − √a − 2√14·v")
V.ok(sp.expand((sp.sqrt(14) - rv)**2 - ru**2 - (20 - sp.sqrt(an) - 2 * sp.sqrt(14) * rv - 6 - sp.sqrt(an))) == 0
     and sp.expand((20 - sp.sqrt(an) - 2 * sp.sqrt(14) * rv - 6 - sp.sqrt(an)) / 2 - (7 - sp.sqrt(an) - sp.sqrt(14) * rv)) == 0,
     "método general: 6 + √a = 20 − √a − 2√14·v ⇔ 7 − √a = √14·√(6 − √a) (2√a − 14 = −2√14·v)")
ccond = sp.solveset(7 - sp.sqrt(a) >= 0, a, R) & sp.Interval(0, sp.oo)
V.ok(ccond == sp.Interval(0, 49) and sp.sqrt(14) > sp.sqrt(6)
     and sp.expand((7 - sp.sqrt(an))**2 - 14 * (6 - sp.sqrt(an))) == an - 35
     and sp.solveset(sp.Eq(49 - 14 * sp.sqrt(a) + a, 84 - 14 * sp.sqrt(a)), a, R) == sp.FiniteSet(35)
     and 35 in ccond and cero(7 - sp.sqrt(35) - sp.sqrt(14) * sp.sqrt(6 - sp.sqrt(35))),
     "método general: (7 − √a)² = 14(6 − √a) ⇔ a = 35 (los 14√a se cancelan; 7 − √35 ≥ 0 y √14 > √6 mantienen los signos)")
# Lectura simétrica: u² + v² = 12 y (u + v)² = 14 ⇒ uv = 1 = √(36 − 35)
uu, vv = ru.subs(an, 35), rv.subs(an, 35)
V.ok(cero(uu**2 + vv**2 - 12) and cero((uu + vv)**2 - 14) and cero(uu * vv - 1) and sp.sqrt(36 - 35) == 1
     and cero((uu + vv)**2 - (uu**2 + vv**2 + 2 * uu * vv)),
     "lectura simétrica: con u = √(6 + √a), v = √(6 − √a) y a = 35, u² + v² = 12, (u + v)² = 14 y uv = 1")
# Remisiones: contra la clave oficial de cada problema citado
V.ok(probs["B2014-1-1"]["clave"] == "\\dfrac{\\sqrt{2}}{4}" and "\\sin\\theta" in probs["B2014-1-1"]["enunciado"]
     and "\\cos\\theta" in probs["B2014-1-1"]["enunciado"]
     and sp.simplify((sp.sqrt(3) / sp.sqrt(2))**2 - 1 - 2 * (sp.sqrt(2) / 4) / sp.sqrt(2)) == 0,
     "remisión: MEXT 2014 · Sección 1 · Pregunta 1 (sen θ y cos θ raíces de √2x² − √3x + k, clave √2/4): s² = 1 + 2p con u² + v² = 1")
aa = sp.Symbol("aa", real=True, nonzero=True)
V.ok(probs["B2007-1-2"]["clave"] == "2" and "a - \\dfrac{1}{a}" in probs["B2007-1-2"]["enunciado"]
     and sp.expand((aa - 1 / aa)**2 - (aa**2 + 1 / aa**2 - 2)) == 0
     and sp.solve(sp.Eq(aa - 1 / aa, 2), aa) and all(cero((s - 1 / s)**2 + 2 - (s**2 + 1 / s**2)) for s in sp.solve(sp.Eq(aa - 1 / aa, 2), aa))
     and all(cero(s**2 + 1 / s**2 - 6) for s in sp.solve(sp.Eq(aa - 1 / aa, 2), aa)),
     "remisión: MEXT 2007 · Sección 1 · Pregunta 2 (a − 1/a = 2, clave 2): (a − 1/a)² = a² + 1/a² − 2, de modo que a² + 1/a² = 6")
V.ok(probs["B2013-1-4"]["clave"] == "49 | 20" and "\\sqrt{3}-\\sqrt{2}" in probs["B2013-1-4"]["enunciado"]
     and sp.expand((sp.sqrt(3) + sp.sqrt(2)) * (sp.sqrt(3) - sp.sqrt(2))) == 1,
     "remisión: MEXT 2013 · Sección 1 · Pregunta 4: (√3 + √2)(√3 − √2) = 1 elimina el denominador (clave 49 y 20)")
xr = sp.Symbol("xr", real=True)
V.ok(probs["B2015-1-3"]["clave"] == "2" and "\\sqrt{x^{2} + 1}" in probs["B2015-1-3"]["enunciado"]
     and sp.expand((xr + sp.sqrt(xr**2 + 1)) * (sp.sqrt(xr**2 + 1) - xr)) == 1,
     "remisión: MEXT 2015 · Sección 1 · Pregunta 3: (x + √(x² + 1))(√(x² + 1) − x) = 1 elimina el radical (clave 2)")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.expand((6 + sp.sqrt(a)) + (6 - sp.sqrt(a))) == 12 and 12 != 14, "Trampa: sin el doble producto queda 12 = 14, imposible")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela
G = sp.solveset(sp.Eq(16 + 2 * sp.sqrt(64 - a), 20), a, R)
V.ok(G == sp.FiniteSet(60) and cero(suma(8, 60) - sp.sqrt(20))
     and all(cero(suma(8, av)**2 - (16 + 2 * sp.sqrt(64 - av))) for av in (0, 7, 60, 64)),
     "gemela: (√(8 + √a) + √(8 − √a))² = 16 + 2√(64 − a) = 20 ⇔ a = 60; comprobación exacta")
V.confirmar("respuestas", "a", 60)
V.ok(sp.solveset(8 - sp.sqrt(a) >= 0, a, R) & sp.Interval(0, sp.oo) == sp.Interval(0, 64), "gemela: dominio 0 ≤ a ≤ 64")
V.ok(sp.sqrt(60) == 2 * sp.sqrt(15) and sp.expand((sp.sqrt(5) + sp.sqrt(3))**2) == 8 + 2 * sp.sqrt(15)
     and sp.expand((sp.sqrt(5) - sp.sqrt(3))**2) == 8 - 2 * sp.sqrt(15) and sp.sqrt(5) > sp.sqrt(3),
     "gemela: 8 ± √60 = (√5 ± √3)², y la suma es 2√5 = √20")
V.ok(60 != 35 and sp.solve(64 - a - 2, a) == [62], "gemela: respuesta 60 ≠ 35 (oficial); «Si se obtuvo 62»: 64 − a = 2")

# Variación
D = lambda av: suma(6, av, -1)  # noqa: E731
Vv = sp.solveset(sp.Eq(12 - 2 * sp.sqrt(36 - a), 2), a, R)
V.ok(Vv == sp.FiniteSet(11) and cero(D(11) - sp.sqrt(2))
     and all(cero(D(av)**2 - (12 - 2 * sp.sqrt(36 - av))) for av in (0, 11, 20, 36)),
     "variación: (√(6 + √a) − √(6 − √a))² = 12 − 2√(36 − a) = 2 ⇔ a = 11; comprobación exacta")
V.confirmar("respuestas", "a", 11)
V.ok(sp.expand((sp.sqrt(11) + 1)**2) == 12 + 2 * sp.sqrt(11) and sp.expand((sp.sqrt(11) - 1)**2) == 12 - 2 * sp.sqrt(11)
     and cero(sp.sqrt(6 + sp.sqrt(11)) - (sp.sqrt(11) + 1) / sp.sqrt(2)) and cero(sp.sqrt(6 - sp.sqrt(11)) - (sp.sqrt(11) - 1) / sp.sqrt(2))
     and cero(2 / sp.sqrt(2) - sp.sqrt(2)),
     "variación: √(6 ± √11) = (√11 ± 1)/√2 y la diferencia es 2/√2 = √2",
     en=("respuestas", "Comprobación: $\\sqrt{6 \\pm \\sqrt{11}}"))
V.ok(sp.sqrt(36 - a).subs(a, 0) == 6 and sp.sqrt(36 - a).subs(a, 36) == 0 and sp.diff(sp.sqrt(36 - a), a).subs(a, 11) < 0,
     "variación: √(36 − a) va de 6 (a = 0) a 0 (a = 36), continua y decreciente",
     en=("respuestas", "Para $0 \\le a \\le 36$, $\\sqrt{36 - a}$ toma"))
V.ok((12 - 2 * sp.sqrt(36 - a)).subs(a, 0) == 0 and (12 - 2 * sp.sqrt(36 - a)).subs(a, 36) == 12,
     "variación: el cuadrado de la diferencia va de 0 a 12",
     en=("respuestas", "El cuadrado de la diferencia"))
V.ok(cero(D(0)) and cero(D(36) - 2 * sp.sqrt(3)) and sp.sqrt(12) == 2 * sp.sqrt(3)
     and all(sp.N(D(av)) >= 0 for av in (0, 1, 11, 30, 36)),
     "variación: la diferencia es ≥ 0 y va de 0 a √12 = 2√3: hay solución ⇔ 0 ≤ c ≤ 2√3",
     en=("respuestas", "La diferencia es $\\ge 0$: toma"))
V.ok(sp.solveset(sp.Eq(12 + 2 * sp.sqrt(36 - a), 2), a, R) == sp.S.EmptySet,
     "variación, «Si se obtuvo: no tiene solución»: con +2√(36 − a) queda √(36 − a) = −5")

# Transferencia
S1 = sp.sqrtdenest(sp.sqrt(7 + 4 * sp.sqrt(3))) + sp.sqrtdenest(sp.sqrt(7 - 4 * sp.sqrt(3)))
V.ok(sp.simplify(S1) == 4 and sp.expand((7 + 4 * sp.sqrt(3)) * (7 - 4 * sp.sqrt(3))) == 1,
     "transferencia (1): S = √(7 + 4√3) + √(7 − 4√3) = 4; (7 + 4√3)(7 − 4√3) = 49 − 48 = 1")
V.confirmar("respuestas", "S", sp.simplify(S1))
V.ok(sp.expand((2 + sp.sqrt(3))**2) == 7 + 4 * sp.sqrt(3) and sp.expand((2 - sp.sqrt(3))**2) == 7 - 4 * sp.sqrt(3)
     and 2 > sp.sqrt(3) and 4 + 3 == 7 and 4 * 3 == 12,
     "transferencia (1): 7 ± 4√3 = (2 ± √3)² (radical doble con p = 4, q = 3)",
     en=("respuestas", "Otra vía: $7 \\pm 4\\sqrt{3}"))
T2 = sp.solveset(sp.sqrt(x + 5) + sp.sqrt(x - 3) - 4, x, R)
V.ok(T2 == sp.FiniteSet(4), "transferencia (2): √(x + 5) + √(x − 3) = 4 ⇔ x = 4")
V.confirmar("respuestas", "x", list(T2)[0])
V.ok(sp.solveset(x - 3 >= 0, x, R) & sp.solveset(x + 5 >= 0, x, R) == sp.Interval(3, sp.oo), "transferencia (2): dominio x ≥ 3")
V.ok(sp.expand((x + 5) + (x - 3) - (2 * x + 2)) == 0 and sp.expand((x + 5) * (x - 3)) == x**2 + 2 * x - 15
     and sp.expand((7 - x)**2) == 49 - 14 * x + x**2 and sp.solve(sp.Eq(x**2 + 2 * x - 15, 49 - 14 * x + x**2), x) == [4],
     "transferencia (2): 2x + 2 + 2√(x² + 2x − 15) = 16 ⇒ √(x² + 2x − 15) = 7 − x ⇒ 16x = 64")
V.ok(sp.solveset(sp.sqrt(x**2 + 2 * x - 15) - (7 - x), x, R)
     == sp.solveset(x**2 + 2 * x - 15 - (7 - x)**2, x, R) & sp.Interval(-sp.oo, 7) == sp.FiniteSet(4),
     "transferencia (2): √(x² + 2x − 15) = 7 − x ⇔ x² + 2x − 15 = (7 − x)² y 7 − x ≥ 0",
     en=("respuestas", "\\M{\\sqrt{x^2 + 2x - 15} = 7 - x}"))
xs = sp.Symbol("xs", real=True)
V.ok(sp.expand((sp.sqrt(xs + 5) + sp.sqrt(xs - 3)) * (sp.sqrt(xs + 5) - sp.sqrt(xs - 3)) - 8) == 0
     and sp.expand(sp.sqrt(xs + 5)**2 - sp.sqrt(xs - 3)**2) == 8 and sp.Rational(8, 4) == 2
     and sp.solve(sp.Eq(2 * sp.sqrt(x + 5), 6), x) == [4] and sp.sqrt(4 + 5) - sp.sqrt(4 - 3) == 2,
     "transferencia (2), otra vía: (√(x + 5) + √(x − 3))(√(x + 5) − √(x − 3)) = 8; con la suma 4 la diferencia es 2; sumando, 2√(x + 5) = 6 y x = 4",
     en=("respuestas", "Otra vía: $\\bigl(\\sqrt{x + 5}"))
V.ok(all(sol_ != 35 for sol_ in (60, 11, 4)), "prácticas: ninguna respuesta coincide con la del oficial")

# La gemela conserva la propiedad de los números del oficial (ESTANDAR §4.5): m² − a es cuadrado perfecto y m ± √a se desanida
V.ok(8**2 - 60 == 4 == 2**2 and 6**2 - 35 == 1 == 1**2
     and sp.expand((sp.sqrt(5) + sp.sqrt(3))**2) == 8 + sp.sqrt(60) and sp.expand((sp.sqrt(5) - sp.sqrt(3))**2) == 8 - sp.sqrt(60)
     and sp.sqrt(60) == 2 * sp.sqrt(15) and 5 + 3 == 8 and 5 * 3 == 15,
     "gemela: conserva la propiedad del oficial, 64 − 60 = 4 es cuadrado perfecto (como 36 − 35 = 1) y 8 ± √60 = (√5 ± √3)²")
V.ok(sp.sqrtdenest(sp.sqrt(8 + sp.sqrt(60))) == sp.sqrt(5) + sp.sqrt(3) and sp.sqrtdenest(sp.sqrt(8 - sp.sqrt(60))) == sp.sqrt(5) - sp.sqrt(3),
     "gemela: SymPy desanida √(8 ± √60) = √5 ± √3")

# Inversa (e): el tipo de resultado (natural) pasa a dato y el parámetro a es la incógnita
V.ok(all(cero(suma(6, av)**2 - 12 - 2 * sp.sqrt(36 - av)) for av in map(sp.Integer, (0, 1, 4, 9, 16, 25, 32, 35, 36))),
     "inversa: (√(6 + √a) + √(6 − √a))² = 12 + 2√(36 − a) (nueve valores de a en [0, 36])",
     en=("respuestas:inversa", r"\left(\sqrt{6 + \sqrt{a}} + \sqrt{6 - \sqrt{a}}\right)^2 = 12 + 2\sqrt{36 - a}"))
V.ok(sp.sqrt(36 - 0) == 6 and sp.sqrt(36 - 36) == 0 and sp.solveset(sp.sqrt(36 - a) - 6, a, sp.Interval(0, 36)) == sp.FiniteSet(0)
     and sp.solveset(sp.sqrt(36 - a), a, sp.Interval(0, 36)) == sp.FiniteSet(36),
     "inversa: √(36 − a) vale 6 en a = 0 y 0 en a = 36 (y es continua y decreciente)",
     en=("respuestas:inversa", "toma todos los valores de 0 a 6"))
V.ok(12 + 2 * 0 == 12 and 12 + 2 * 6 == 24,
     "inversa: el cuadrado de la suma va de 12 a 24", en=("respuestas:inversa", "toma todos los valores de 12 a 24"))
V.ok(sp.sqrt(12) == 2 * sp.sqrt(3) and sp.sqrt(24) == 2 * sp.sqrt(6)
     and abs(float(2 * sp.sqrt(3)) - 3.46) < 0.005 and abs(float(2 * sp.sqrt(6)) - 4.90) < 0.005
     and cero(suma(6, 0) - 2 * sp.sqrt(6)) and cero(suma(6, 36) - 2 * sp.sqrt(3)),
     "inversa: la suma va de √12 = 2√3 ≈ 3.46 (a = 36) a √24 = 2√6 ≈ 4.90 (a = 0)",
     en=("respuestas:inversa", "va de"))
V.ok([n_ for n_ in range(0, 12) if sp.sqrt(12) <= n_ <= sp.sqrt(24)] == [4] and 3 < 3.46 and 4.90 < 5,
     "inversa: el único natural entre √12 y √24 es 4 (3 < 3.46 y 4.90 < 5)",
     en=("respuestas:inversa", "El único natural entre"))
V.ok(sp.solveset(12 + 2 * sp.sqrt(36 - a) - 4**2, a, sp.Interval(0, 36)) == sp.FiniteSet(32)
     and sp.solveset(sp.sqrt(36 - a) - 2, a, sp.Interval(0, 36)) == sp.FiniteSet(32) and 36 - 32 == 4 and sp.sqrt(4) == 2,
     "inversa: 12 + 2√(36 − a) = 16 ⇔ √(36 − a) = 2 ⇔ 36 − a = 4 ⇔ a = 32",
     en=("respuestas:inversa", r"\M{12 + 2\sqrt{36 - a} = 4^2"))
V.ok(sp.solveset(36 - a - 4, a, R) == sp.FiniteSet(32) and sp.solveset(sp.sqrt(an) - 2, an, R) == sp.FiniteSet(4),
     "inversa: 36 − a = 4 ⇔ a = 32, y √A = 2 ⇔ A = 4",
     en=("respuestas:inversa", r"$36 - a = 4$"))
V.confirmar("respuestas:inversa", "a", sp.solveset(12 + 2 * sp.sqrt(36 - a) - 16, a, sp.Interval(0, 36)).args[0])
V.ok(sp.sqrt(32) == 4 * sp.sqrt(2) and sp.expand((2 + sp.sqrt(2))**2) == 6 + 4 * sp.sqrt(2)
     and sp.expand((2 - sp.sqrt(2))**2) == 6 - 4 * sp.sqrt(2) and 4 + 2 == 6 and 4 * 2 == 8 and 2 > sp.sqrt(2),
     "inversa: 6 ± √32 = 6 ± 4√2 = (2 ± √2)² (radical doble con p = 4, q = 2)",
     en=("respuestas:inversa", r"\M{6 \pm \sqrt{32}"))
V.ok(sp.simplify((2 + sp.sqrt(2)) + (2 - sp.sqrt(2))) == 4 and cero(suma(6, 32) - 4),
     "inversa: la suma con a = 32 vale (2 + √2) + (2 − √2) = 4",
     en=("respuestas:inversa", r"\M{\bigl(2 + \sqrt{2}\bigr) + \bigl(2 - \sqrt{2}\bigr) = 4}"))
V.ok(0 <= 32 <= 36, "inversa: a = 32 está en el dominio", en=("respuestas:inversa", "Dominio"))
# Para cada natural c, S(a) = c tiene solución en [0, 36] solo con c = 4 (c² − 12 = 2√(36 − a) con √(36 − a) ∈ [0, 6])
naturales_ok = {}
for cn in range(1, 12):
    raiz = sp.Rational(cn**2 - 12, 2)  # √(36 − a)
    if 0 <= raiz <= 6:
        naturales_ok[cn] = 36 - raiz**2
V.ok(naturales_ok == {4: 32} and all(cero(suma(6, av) - cn) for cn, av in naturales_ok.items()),
     "inversa: de los naturales 1, …, 11 solo c = 4 es valor de S(a), con a = 32 (c² − 12 = 2√(36 − a) exige 12 ≤ c² ≤ 24)")
mallaa = [sp.Integer(i) for i in range(0, 37)]
V.ok(all(suma(6, u) > suma(6, w) for u, w in zip(mallaa, mallaa[1:])) and cero(suma(6, 0) - 2 * sp.sqrt(6)),
     "inversa: S(a) es estrictamente decreciente (a = 0, 1, …, 36), de 2√6 a 2√3; vale 4 una sola vez")
V.ok(sp.solveset(12 + 2 * sp.sqrt(36 - a) - 4, a, sp.Interval(0, 36)) == sp.S.EmptySet and sp.solve(sp.Eq(sp.sqrt(36 - a), -4), a) == [],
     "inversa, «Si se obtuvo ningún valor de a»: 12 + 2√(36 − a) = 4 da √(36 − a) = −4, imposible")

# Intención (f): m² − n cuadrado perfecto permite que la suma al cuadrado sea entera
r2 = sp.sqrt(2)
V.ok(81 - 77 == 4 == 2**2 and 49 - 30 == 19 and sp.sqrt(19).is_rational is False and sp.sqrt(4).is_rational,
     "intención: 81 − 77 = 4 es cuadrado perfecto; 49 − 30 = 19 no lo es (propiedad y contraejemplo)")
S1 = suma(9, 77)
V.ok(cero(S1**2 - 22) and cero(S1 - sp.sqrt(22)),
     "intención (1): √(9 + √77) + √(9 − √77) = √22",
     en=("respuestas:intencion", r"\Ini{S^2}{= \left(\sqrt{9 + \sqrt{77}}"))
V.ok(cero(S1**2 - (18 + 2 * sp.sqrt((9 + sp.sqrt(77)) * (9 - sp.sqrt(77)))))
     and sp.expand((9 + sp.sqrt(77)) * (9 - sp.sqrt(77))) == 4 and sp.sqrt(4) == 2 and 18 + 2 * 2 == 22,
     "intención (1): S² = 18 + 2√((9 + √77)(9 − √77)) = 18 + 2√4 = 22",
     en=("respuestas:intencion", r"\SigA{= 18 + 2\sqrt{(9"))
V.ok(sp.sqrt(22) > 0 and S1 > 0, "intención (1): S > 0, de donde S = √22", en=("respuestas:intencion", r"\M{S > 0}"))
V.ok(sp.expand((sp.sqrt(11) + sp.sqrt(7))**2 / 2) == 9 + sp.sqrt(77) and sp.expand((sp.sqrt(11) - sp.sqrt(7))**2 / 2) == 9 - sp.sqrt(77)
     and 11 + 7 == 18 and 11 * 7 == 77
     and cero(sp.sqrt(9 + sp.sqrt(77)) - (sp.sqrt(11) + sp.sqrt(7)) / r2) and cero(sp.sqrt(9 - sp.sqrt(77)) - (sp.sqrt(11) - sp.sqrt(7)) / r2),
     "intención (1): 9 ± √77 = (√11 ± √7)²/2 (radical doble con p = 11, q = 7), de modo que √(9 ± √77) = (√11 ± √7)/√2",
     en=("respuestas:intencion", r"\M{9 \pm \sqrt{77}"))
V.ok(sp.simplify((sp.sqrt(11) + sp.sqrt(7)) / r2 + (sp.sqrt(11) - sp.sqrt(7)) / r2 - sp.sqrt(22)) == 0 and sp.simplify(2 / r2 - r2) == 0,
     "intención (1): la suma por el radical doble vale 2√11/√2 = √22 (2/√2 = √2)",
     en=("respuestas:intencion", r"\Ini{S}{= \dfrac{\sqrt{11}"))
U2 = suma(7, 30)
V.ok(cero(U2**2 - (14 + 2 * sp.sqrt(19))) and sp.expand((7 + sp.sqrt(30)) * (7 - sp.sqrt(30))) == 19
     and cero(U2**2 - (14 + 2 * sp.sqrt(49 - 30))),
     "intención (2): U² = 14 + 2√(49 − 30) = 14 + 2√19 (con U la suma)",
     en=("respuestas:intencion", r"\Ini{U^2}{= \left(\sqrt{7 + \sqrt{30}}"))
V.ok(cero(U2**2 - (14 + 2 * sp.sqrt(19))) and 49 - 30 == 19, "intención (2): U² = 14 + 2√19, y 49 − 30 = 19 no es cuadrado perfecto",
     en=("respuestas:intencion", r"\SigA{= 14 + 2\sqrt{49 - 30}"))
V.ok(U2 > 0 and cero(U2 - sp.sqrt(14 + 2 * sp.sqrt(19))) and abs(float(U2) - 4.77) < 0.005,
     "intención (2): U = √(14 + 2√19) ≈ 4.77", en=("respuestas:intencion", r"$U = \sqrt{14 + 2\sqrt{19}}"))
V.confirmar("respuestas:intencion", "S", sp.sqrt(22))
V.confirmar("respuestas:intencion", "U", sp.sqrt(14 + 2 * sp.sqrt(19)))
V.ok((14 + 2 * sp.sqrt(19)).is_rational is False and not sp.nsimplify(float(U2**2), tolerance=1e-12).is_Integer
     and all(abs(float(U2) - float(sp.sqrt(nn))) > 1e-3 for nn in range(1, 40)),
     "intención (2): U² = 14 + 2√19 no es entero (√19 es irracional): U no es √N con N entero (N = 1, …, 39 no coincide)",
     en=("respuestas:intencion", "no es entero, porque"))
Xs = sp.Symbol("Xs")
V.ok(sp.solve(Xs**2 - 14 * Xs + 30, Xs) == [7 - sp.sqrt(19), 7 + sp.sqrt(19)] and 14**2 - 4 * 30 == 76 == 196 - 120
     and sp.sqrt(76) == 2 * sp.sqrt(19) and sp.sqrt(19).is_rational is False and 14 / 2 == 7 and 30 == 2 * 15,
     "intención (2): p + q = 14 y pq = 30 dan X² − 14X + 30 = 0, de discriminante 76 y raíces 7 ± √19, irracionales",
     en=("respuestas:intencion", "Un radical doble pediría"))


def S_9(nn):
    return suma(9, sp.Integer(nn))


V.ok(all(cero(S_9(nn)**2 - 18 - 2 * sp.sqrt(81 - nn)) for nn in range(1, 82)),
     "intención (3): (√(9 + √n) + √(9 − √n))² = 18 + 2√(81 − n) para n = 1, …, 81",
     en=("respuestas:intencion", r"$18 + 2\sqrt{81 - n}$"))
enteros_n = [nn for nn in range(1, 82) if (18 + 2 * sp.sqrt(81 - nn)).is_Integer]
V.ok(enteros_n == sorted(81 - r_**2 for r_ in range(0, 9)) and all(sp.sqrt(81 - nn).is_Integer for nn in enteros_n)
     and 81 - 9**2 == 0 and all(not sp.sqrt(81 - nn).is_Integer for nn in range(1, 82) if nn not in enteros_n),
     "intención (3): S² es entero ⇔ 81 − n es cuadrado perfecto; los n de 1 a 81 son 81 − r², r = 0, …, 8 (nueve valores)",
     en=("respuestas:intencion", "Ese cuadrado es entero"))
V.ok(4 * (81 - 32) == 196 == 14**2 and all(((jj * jj) % 4 == 0) == (jj % 2 == 0) for jj in range(0, 40)),
     "intención (3): 4(81 − n) = j² con j entero exige j par (el cuadrado de un impar no es múltiplo de 4)",
     en=("respuestas:intencion", "$4(81 - n) = j^2$"))
V.ok(81 - 9**2 == 0 and sorted(81 - r_**2 for r_ in range(0, 9))[0] == 17 and 8**2 <= 80 < 9**2,
     "intención (3): n ≥ 1 da r² ≤ 80, de modo que r ≤ 8; r = 9 daría n = 0",
     en=("respuestas:intencion", "$n \\ge 1$ da"))
V.ok([81 - r_**2 for r_ in range(0, 9)] == [81, 80, 77, 72, 65, 56, 45, 32, 17]
     and set(enteros_n) == {81, 80, 77, 72, 65, 56, 45, 32, 17} and 77 in enteros_n and 32 in enteros_n,
     "intención (3): n ∈ {81, 80, 77, 72, 65, 56, 45, 32, 17}",
     en=("respuestas:intencion", r"$n = 81 - r^2 \in"))
V.ok(18 + 2 * sp.sqrt(49) == 32 and 81 - 32 == 49 == 7**2 and cero(S_9(32) - sp.sqrt(32)) and cero(S_9(32)**2 - 32),
     "intención (3): con n = 32, S² = 18 + 2·7 = 32 y la suma es √32",
     en=("respuestas:intencion", "Por ejemplo, con $n = 32$"))
cuadrados_n = [i_**2 for i_ in range(1, 10)]
V.ok(set(cuadrados_n) & set(enteros_n) == {81} and all((18 + 2 * sp.sqrt(81 - nn)).is_Integer is False for nn in cuadrados_n if nn != 81)
     and cero(S_9(4)**2 - (18 + 2 * sp.sqrt(77))) and (18 + 2 * sp.sqrt(77)).is_rational is False and 81 - 4 == 77,
     "intención, «Si se obtuvo n = 1, 4, 9, …, 81»: de los cuadrados perfectos solo n = 81 da un cuadrado entero; con n = 4 es 18 + 2√77, irracional")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm_clave(tk) for tk in r["clave"].split("|")) for i, r in probs.items()}
_nuevas = {
    "inversa": {"32", "4"},
    "intención (1)": {r"\sqrt{22}"},
    "intención (2)": {r"\sqrt{14+2\sqrt{19}}"},
    "intención (3)": {"81", "80", "77", "72", "65", "56", "45", "32", "17"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
