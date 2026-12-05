"""Verificación de MEXT 2018 · Sección 1 · Pregunta 5 (B2018-1-5).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
I = sp.I
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
T0 = sp.Rational(37, 100)


def cis(t):
    return sp.cos(t) + I * sp.sin(t)


def cero(e):
    """e = 0 con 50 cifras (comprobación numérica para valores concretos)."""
    return abs(sp.N(e, 50)) < sp.Float("1e-40")


def llano(e):
    return sp.simplify(sp.expand_complex(sp.expand(e)))


z = cis(sp.pi / 3)

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(sp.pi / 3 == 2 * sp.pi / 6 and cero(z - cis(2 * sp.pi / 6)),
     "π/3 = 2π/6: z = cos(2π/6) + i sen(2π/6), una raíz sexta de la unidad (n = 6)",
     en=("solucion", "$\\dfrac{\\pi}{3} = \\dfrac{2\\pi}{6}$"))
V.ok(cero(z**6 - 1) and sp.cos(2 * sp.pi) == 1 and sp.sin(2 * sp.pi) == 0 and sp.cos(6 * (sp.pi / 3)) == 1
     and sp.sin(6 * (sp.pi / 3)) == 0,
     "z⁶ = cos(6·π/3) + i sen(6·π/3) = cos 2π + i sen 2π = 1",
     en=[("solucion", "\\Ini{z^6}{= \\cos\\left(6\\cdot\\dfrac{\\pi}{3}\\right) + i\\sin\\left(6\\cdot\\dfrac{\\pi}{3}\\right)}"),
         ("solucion", "\\Sig{= \\cos 2\\pi + i\\sin 2\\pi = 1}")])
V.ok(sp.sin(sp.pi / 3) == sp.sqrt(3) / 2 and sp.sin(sp.pi / 3) != 0 and sp.im(sp.expand_complex(z)) != 0 and sp.im(sp.Integer(1)) == 0
     and not cero(z - 1),
     "z ≠ 1: sen(π/3) = √3/2 ≠ 0 (la parte imaginaria de z no es nula; la de 1 sí)",
     en=("solucion", "$z \\neq 1$, pues $\\sin\\dfrac{\\pi}{3}"))
zz, = V.simbolos("zz")
V.ok(sp.expand((zz - 1) * (1 + zz + zz**2 + zz**3 + zz**4 + zz**5)) == zz**6 - 1 and cero(z**6 - 1),
     "(z − 1)(1 + z + … + z⁵) = z⁶ − 1 = 0",
     en=("solucion", "\\M{(z - 1)(1 + z + z^2 + z^3 + z^4 + z^5) = z^6 - 1 = 0}"))
S_ = sum(z**k for k in range(6))
V.ok(cero(S_) and not cero(z - 1),
     "como z − 1 ≠ 0, 1 + z + z² + z³ + z⁴ + z⁵ = 0",
     en=("solucion", "Como $z - 1 \\neq 0$, el segundo factor es nulo"))
S = llano(sum(z**k for k in range(1, 6)))
V.ok(S == -1 and cero(sum(z**k for k in range(1, 6)) - (S_ - 1)) and cero(S_ - 1 + 1),
     "z + z² + z³ + z⁴ + z⁵ = (1 + z + … + z⁵) − 1 = −1",
     en=[("solucion", "\\Ini{S}{= z + z^2 + z^3 + z^4 + z^5}"),
         ("solucion", "\\Sig{= (1 + z + z^2 + z^3 + z^4 + z^5) - 1 = 0 - 1 = -1}")])
V.confirmar("solucion", "S", S)
V.clave([S])
# comprobación con De Moivre: valores de las cinco potencias, partes real e imaginaria
pot = {k: sp.expand_complex(z**k) for k in range(1, 6)}
V.ok(pot[1] == sp.Rational(1, 2) + sp.sqrt(3) / 2 * I and pot[2] == -sp.Rational(1, 2) + sp.sqrt(3) / 2 * I
     and all(cero(z**k - cis(k * sp.pi / 3)) for k in range(1, 6)),
     "z = 1/2 + (√3/2)i y z² = −1/2 + (√3/2)i, con z^k = cos(kπ/3) + i sen(kπ/3)",
     en=("solucion", "Comprobación con De Moivre"))
V.ok(pot[3] == -1 and pot[4] == -sp.Rational(1, 2) - sp.sqrt(3) / 2 * I and pot[5] == sp.Rational(1, 2) - sp.sqrt(3) / 2 * I,
     "z³ = −1, z⁴ = −1/2 − (√3/2)i y z⁵ = 1/2 − (√3/2)i",
     en=("solucion", "$z^3 = -1$, $z^4 = -\\dfrac{1}{2} - \\dfrac{\\sqrt{3}}{2}i$ y $z^5"))
V.ok(sum(sp.re(pot[k]) for k in range(1, 6)) == -1 and sum(sp.im(pot[k]) for k in range(1, 6)) == 0
     and sp.Rational(1, 2) - sp.Rational(1, 2) - 1 - sp.Rational(1, 2) + sp.Rational(1, 2) == -1
     and sp.sqrt(3) / 2 + sp.sqrt(3) / 2 + 0 - sp.sqrt(3) / 2 - sp.sqrt(3) / 2 == 0,
     "partes reales: 1/2 − 1/2 − 1 − 1/2 + 1/2 = −1; partes imaginarias: √3/2 + √3/2 + 0 − √3/2 − √3/2 = 0",
     en=("solucion", "Partes reales"))

# Figura (figuras/solucion.tex): cadena de vectores 1, z, ..., z⁵; vértices = sumas parciales
vert = [sp.expand_complex(sum(z**k for k in range(j))) for j in range(7)]
esperado = [(0, 0), (1, 0), (sp.Rational(3, 2), sp.sqrt(3) / 2), (1, sp.sqrt(3)), (0, sp.sqrt(3)), (-sp.Rational(1, 2), sp.sqrt(3) / 2), (0, 0)]
V.ok(all(sp.simplify(sp.re(v) - e[0]) == 0 and sp.simplify(sp.im(v) - e[1]) == 0 for v, e in zip(vert, esperado))
     and all(abs(float(sp.re(vert[j]) - r)) < 1e-3 and abs(float(sp.im(vert[j]) - s)) < 1e-3
             for j, (r, s) in {2: (1.5, 0.8660), 3: (1, 1.7321), 4: (0, 1.7321), 5: (-0.5, 0.8660)}.items()),
     "figura: las sumas parciales 0, 1, 1 + z, …, 1 + z + … + z⁵ son (0, 0), (1, 0), (3/2, √3/2), (1, √3), (0, √3), (−1/2, √3/2), (0, 0) (coordenadas del .tex)")
lados = [vert[j + 1] - vert[j] for j in range(6)]
V.ok(all(sp.simplify(sp.Abs(l) - 1) == 0 for l in lados) and cero(vert[6]) and cero(vert[6] - vert[0])
     and all(cero(lados[j + 1] / lados[j] - z) for j in range(5)),
     "figura: seis lados de longitud 1, cada uno girado π/3 respecto del anterior (hexágono regular), y la poligonal cierra en el origen (pie de la figura)")
V.ok(cero((vert[6] - vert[1]) - sum(z**k for k in range(1, 6))) and sp.expand_complex(vert[6] - vert[1]) == -1,
     "figura: el vector azul, del extremo del primer lado (1, 0) al origen, es z + z² + z³ + z⁴ + z⁵ = −1 (pie de la figura)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
V.ok(all(cero(sum(cis(2 * sp.pi * k / n)**j for j in range(1, n)) + 1) for n in range(2, 14) for k in range(1, n)),
     "generalización: para toda z con zⁿ = 1, z ≠ 1 (n = 2..13), z + … + z^(n−1) = −1",
     en=None)
raices6 = [cis(sp.pi * k / 3) for k in range(1, 6)]
V.ok(all(cero(r**6 - 1) and not cero(r - 1) and cero(sum(r**j for j in range(1, 6)) + 1) for r in raices6),
     "generalización: las cinco raíces sextas de la unidad distintas de 1 dan z + … + z⁵ = −1",
     en=None)
V.ok(sum((-1)**j for j in range(1, 6)) == -1 and (-1)**6 == 1,
     "generalización: con z = −1, z + z² + z³ + z⁴ + z⁵ = −1 + 1 − 1 + 1 − 1 = −1",
     en=("solucion", "Con $z = -1$"))
w = cis(2 * sp.pi / 3)
V.ok(cero(w**3 - 1) and cero(w**6 - 1) and cero(1 + w + w**2) and cero(w + w**2 + 1 + w + w**2 - (1 + 2 * (w + w**2)))
     and cero(sum(w**j for j in range(1, 6)) - (1 + 2 * (w + w**2))) and cero(w + w**2 + 1) and (1 + 2 * (-1)) == -1,
     "generalización: con z = cis(2π/3), z³ = 1 y z + z² + z³ + z⁴ + z⁵ = z + z² + 1 + z + z² = 1 + 2(z + z²) = 1 − 2 = −1",
     en=("solucion", "Con $z = \\cos\\dfrac{2\\pi}{3} + i\\sin\\dfrac{2\\pi}{3}$"))
zi = I
V.ok(zi**4 == 1 and zi**6 == -1 and sp.expand(zi + zi**2 + zi**3 + zi**4 + zi**5) == I and I != -1
     and I - 1 - I + 1 + I == I,
     "generalización: con z = i, z⁴ = 1 y z⁶ = −1; z + z² + z³ + z⁴ + z⁵ = i − 1 − i + 1 + i = i ≠ −1",
     en=("solucion", "Con $z = i$"))
# 2.2 La matemática detrás (simetría central, n par)
V.ok(sp.cos(sp.pi) == -1 and sp.sin(sp.pi) == 0 and cero(z**3 + 1),
     "z³ = cos π + i sen π = −1", en=("solucion", "$z^3 = \\cos\\pi + i\\sin\\pi = -1$"))
V.ok(cero(z**4 + z) and cero(z**5 + z**2) and all(cero(z**(k + 3) + z**k) for k in range(0, 4)),
     "z⁴ = z·z³ = −z y z⁵ = z²·z³ = −z² (en general, z^(k+3) = −z^k)",
     en=("solucion", "$z^4 = z \\cdot z^3 = -z$"))
V.ok(sp.expand_complex(z + z**2 + z**3 + z**4 + z**5) == -1 and cero(z + z**2 - 1 - z - z**2 + 1),
     "z + z² + z³ + z⁴ + z⁵ = z + z² − 1 − z − z² = −1",
     en=("solucion", "$z + z^2 + z^3 + z^4 + z^5 = z + z^2 - 1 - z - z^2 = -1$"))
# n par: z^(n/2) = −1 y los vértices opuestos se cancelan: z + … + z^(n−1) = z^(n/2) = −1
V.ok(all(cero(cis(2 * sp.pi / n)**(n // 2) + 1) and all(cero(cis(2 * sp.pi / n)**k + cis(2 * sp.pi / n)**(k + n // 2)) for k in range(n))
         for n in (2, 4, 6, 8, 10, 12)),
     "la simetría central vale para n par: z^(n/2) = −1 y z^(k + n/2) = −z^k (n = 2, 4, …, 12)", en=None)
V.ok(all(not cero(cis(2 * sp.pi / n)**k + 1) for n in (3, 5, 7, 9, 11) for k in range(1, n)),
     "con n impar (3, 5, 7, 9, 11) ninguna potencia z^k, 0 < k < n, vale −1: no hay vértices opuestos", en=None)
# 2.3 Método directo y general
V.ok(cero(z**6 - 1) and S == -1 and sp.cos(2 * sp.pi) == 1,
     "método directo: z⁶ = cos 2π + i sen 2π = 1, z ≠ 1; z + … + z⁵ = 0 − 1 = −1",
     en=[("solucion", "\\M{z^6 = \\cos 2\\pi + i\\sin 2\\pi = 1,\\quad z \\neq 1}"),
         ("solucion", "\\M{z + z^2 + z^3 + z^4 + z^5 = 0 - 1 = -1}")])
V.ok(sp.simplify(sum(zz**k for k in range(1, 6)) - (zz**6 - zz) / (zz - 1)) == 0 and sp.simplify(zz * (zz**5 - 1) - (zz**6 - zz)) == 0
     and cero(sum(z**k for k in range(1, 6)) - (z**6 - z) / (z - 1)),
     "método general: z + … + z⁵ = z(z⁵ − 1)/(z − 1) = (z⁶ − z)/(z − 1)",
     en=("solucion", "\\M{z + z^2 + z^3 + z^4 + z^5 = \\dfrac{z^6 - z}{z - 1}}"))
V.ok(cero((z**6 - z) / (z - 1) - (1 - z) / (z - 1)) and cero((1 - z) / (z - 1) + 1) and cero(z**6 - 1),
     "método general: (z⁶ − z)/(z − 1) = (1 − z)/(z − 1) = −1, con z⁶ = 1 y z ≠ 1",
     en=("solucion", "\\M{\\dfrac{z^6 - z}{z - 1} = \\dfrac{1 - z}{z - 1} = -1}"))
V.ok(sp.simplify(sum(zz**k for k in range(2, 8)) - (zz**8 - zz**2) / (zz - 1)) == 0
     and all(sp.simplify(sum(zz**k for k in range(a, b)) - (zz**b - zz**a) / (zz - 1)) == 0
             for a in range(0, 4) for b in range(a + 1, a + 8))
     and cero(sum(z**k for k in range(1, 6)) - (z**6 - z) / (z - 1)),
     "método general: z^a + z^(a+1) + … + z^(b−1) = (z^b − z^a)/(z − 1) para cualquier z ≠ 1 (a = 0..3, b = a+1..a+7); con a = 1, b = 6 es la suma pedida",
     en=("solucion", "$z^a + z^{a+1} + \\dots + z^{b-1} = \\frac{z^b - z^a}{z - 1}$"))

# =============================================================================================
# 3. Trampa
# =============================================================================================
# El razonamiento erróneo (tachado) afirma suma = 0; la suma real es −1; con n = 2 y z = −1
V.ok(S != 0 and cero(S_) and cero(S - (S_ - 1)),
     "Trampa: 1 + z + … + z⁵ = 0 (seis términos desde z⁰ = 1); los cinco últimos suman 0 − 1 = −1, no 0",
     en=None)
V.ok((-1)**2 == 1 and sp.Integer(-1) != 1 and sp.Integer(-1) != 0 and sum((-1)**j for j in range(1, 2)) == -1,
     "Trampa, comprobación: con n = 2 y z = −1 (z² = 1, z ≠ 1), la suma hasta z^(n−1) es solo z = −1, y no 0",
     en=None)

# =============================================================================================
# 4. Prácticas
# =============================================================================================
def coincide_con_alguna_clave(valores):
    """Devuelve el id del oficial cuya clave (casilla por casilla) coincide con valores, o None."""
    for fila in probs.values():
        claves = [s.strip() for s in fila["clave"].split(" | ")]
        if len(claves) == len(valores) and all(V._coincide(v, o) for v, o in zip(valores, claves)):
            return fila["id"]
    return None


# Gemela: raíz octava primitiva (π/4 = 2π/8, ángulo notable) y suma hasta z⁷ = z^(n−1): conserva la propiedad
# del problema (zⁿ = 1, z ≠ 1, exponente final n − 1); sin la constante daría −1, clave del oficial, por eso se suma 10.
zg = cis(sp.pi / 4)
sg_sin = sum(zg**k for k in range(1, 8))
sg = llano(sg_sin + 10)
V.ok(sp.Rational(1, 4) * sp.pi == 2 * sp.pi / 8 and cero(zg**8 - 1) and not cero(zg - 1) and sp.sin(sp.pi / 4) == sp.sqrt(2) / 2
     and sp.cos(2 * sp.pi) == 1 and sp.sin(2 * sp.pi) == 0 and all(not cero(zg**k - 1) for k in range(1, 8)),
     "gemela: (1/4)π = 2π/8, z⁸ = cos 2π + i sen 2π = 1 y z ≠ 1 (sen(π/4) = √2/2 ≠ 0): raíz octava primitiva",
     en=("respuestas:gemela", "$\\dfrac{1}{4}\\pi = \\dfrac{2\\pi}{8}$"))
V.ok(cero(zg**8 - 1) and not cero(zg - 1) and 8 - 1 == 7 and cero(sg_sin + 1)
     and cero(z**6 - 1) and not cero(z - 1) and cero(sum(z**k for k in range(1, 6)) + 1),
     "gemela conserva la propiedad del problema: zⁿ = 1 con z ≠ 1 (n = 8, como n = 6) y la suma termina en z^(n−1) = z⁷, "
     "de modo que z + … + z⁷ = −1 antes de sumar la constante")
V.ok(sp.expand((zz - 1) * sum(zz**k for k in range(8))) == zz**8 - 1 and cero(sum(zg**k for k in range(8))) and not cero(zg - 1),
     "gemela: (z − 1)(1 + z + … + z⁷) = z⁸ − 1 = 0 y z − 1 ≠ 0, de modo que 1 + z + … + z⁷ = 0",
     en=("respuestas:gemela", "\\M{1 + z + z^2 + \\dots + z^7 = 0}"))
V.ok(cero(sg_sin + 10 - (sum(zg**k for k in range(8)) - 1 + 10)) and 0 - 1 + 10 == 9 and sg == 9,
     "gemela: z + … + z⁷ + 10 = (1 + z + … + z⁷) − 1 + 10 = 0 − 1 + 10 = 9",
     en=[("respuestas:gemela", "\\Ini{z + z^2 + \\dots + z^7 + 10}"), ("respuestas:gemela", "\\Sig{= 0 - 1 + 10 = 9}")])
V.ok(cero(zg**4 + 1) and sp.cos(sp.pi) == -1 and sp.sin(sp.pi) == 0 and all(cero(zg**(k + 4) + zg**k) for k in (1, 2, 3)),
     "gemela: z⁴ = cos π + i sen π = −1 y z^(k+4) = z^k·z⁴ = −z^k: z⁵ = −z, z⁶ = −z², z⁷ = −z³",
     en=("respuestas:gemela", "Comprobación con $z^4 = \\cos\\pi + i\\sin\\pi = -1$"))
V.ok(cero(sg_sin + 1) and sp.expand(zz + zz**2 + zz**3 - 1 - zz - zz**2 - zz**3) == -1
     and cero(zg + zg**2 + zg**3 + zg**4 + zg**5 + zg**6 + zg**7 - (zg + zg**2 + zg**3 - 1 - zg - zg**2 - zg**3)),
     "gemela, comprobación por simetría: z + … + z⁷ = z + z² + z³ − 1 − z − z² − z³ = −1",
     en=[("respuestas:gemela", "\\Ini{z + z^2 + \\dots + z^7}{= z + z^2 + z^3 - 1 - z - z^2 - z^3}"),
         ("respuestas:gemela", "\\Sig{= -1}")])
V.ok(not cero(sg_sin) and cero(sg_sin + 1) and cero(sum(zg**k for k in range(8))) and 0 + 10 == 10 and sg != 10,
     "gemela, «Si se obtuvo 10»: z + … + z⁷ vale −1 y no 0, porque falta el término 1 del periodo; con 0 + 10 se llegaría a 10, no a 9",
     en=None)
V.ok(not clave_de_algun_oficial(sg) and not casilla_de_algun_oficial(sg) and coincide_con_alguna_clave([sg]) is None
     and sg != S and sg != 2,
     "gemela: la respuesta 9 no coincide con la clave (ni con ninguna casilla) de ningún oficial; es distinta de −1 (este problema) y de 2 (B2009-1-1)")

# Variación: z + z² + z³ + z⁴ con z = cis(π/3), forma a + bi
sv = sp.expand_complex(sum(z**k for k in range(1, 5)))
V.ok(sv == -sp.Rational(3, 2) + sp.sqrt(3) / 2 * I and cero(sv - (-1 - z**5)),
     "variación: z + z² + z³ + z⁴ = −1 − z⁵ = −3/2 + (√3/2)i",
     en=[("respuestas:variacion", "\\Ini{z + z^2 + z^3 + z^4}"), ("respuestas:variacion", "\\Sig{= -1 - z^5}"),
         ("respuestas:variacion", "\\M{z + z^2 + z^3 + z^4 = -1 - \\dfrac{1}{2}")])
V.ok(cero(z**6 - 1) and cero(S_) and not cero(z - 1),
     "variación: z⁶ = 1 y z ≠ 1, de modo que 1 + z + … + z⁵ = 0",
     en=("respuestas:variacion", "$z^6 = 1$ y $z \\neq 1$"))
V.ok(sp.expand_complex(z**5) == sp.Rational(1, 2) - sp.sqrt(3) / 2 * I and sp.cos(5 * sp.pi / 3) == sp.Rational(1, 2)
     and sp.sin(5 * sp.pi / 3) == -sp.sqrt(3) / 2 and 5 * sp.pi / 3 == 2 * sp.pi - sp.pi / 3,
     "variación: z⁵ = cos(5π/3) + i sen(5π/3) = 1/2 − (√3/2)i, con 5π/3 = 2π − π/3",
     en=("respuestas:variacion", "$z^5 = \\cos\\dfrac{5\\pi}{3}"))
V.ok(sp.Rational(1, 2) - sp.Rational(1, 2) - 1 - sp.Rational(1, 2) == -sp.Rational(3, 2)
     and sp.sqrt(3) / 2 + sp.sqrt(3) / 2 + 0 - sp.sqrt(3) / 2 == sp.sqrt(3) / 2
     and sum(sp.re(pot[k]) for k in range(1, 5)) == -sp.Rational(3, 2) and sum(sp.im(pot[k]) for k in range(1, 5)) == sp.sqrt(3) / 2,
     "variación, comprobación: partes reales 1/2 − 1/2 − 1 − 1/2 = −3/2; imaginarias √3/2 + √3/2 + 0 − √3/2 = √3/2",
     en=("respuestas:variacion", "Comprobación con las potencias"))
V.ok(not cero(z**5) and sv != -1 and (sv.as_real_imag() == (-sp.Rational(3, 2), sp.sqrt(3) / 2)),
     "variación, «Si se obtuvo −1»: z + z² + z³ + z⁴ ≠ −1 porque z⁵ ≠ 0", en=None)
V.ok(coincide_con_alguna_clave([sv]) is None and sv not in (-1, 2), "variación: el resultado −3/2 + (√3/2)i no coincide con la clave de ningún oficial")

# Transferencia: α = cis(2π/5), t = α + α⁴
al = cis(2 * sp.pi / 5)
t_ = sp.expand_complex(al + al**4)
V.ok(cero(al**5 - 1) and not cero(al - 1) and cero(1 + al + al**2 + al**3 + al**4),
     "transferencia: α⁵ = cos 2π + i sen 2π = 1, α ≠ 1 y 1 + α + α² + α³ + α⁴ = 0",
     en=("respuestas:transferencia", "$\\alpha^5 = \\cos 2\\pi + i\\sin 2\\pi = 1$"))
V.ok(cero(al**4 - cis(8 * sp.pi / 5)) and cero(cis(8 * sp.pi / 5) - (sp.cos(2 * sp.pi / 5) - I * sp.sin(2 * sp.pi / 5)))
     and 8 * sp.pi / 5 == 2 * sp.pi - 2 * sp.pi / 5,
     "transferencia: α⁴ = cos(8π/5) + i sen(8π/5) = cos(2π/5) − i sen(2π/5), con 8π/5 = 2π − 2π/5",
     en=("respuestas:transferencia", "$\\alpha^4 = \\cos\\dfrac{8\\pi}{5}"))
V.ok(cero(t_ - 2 * sp.cos(2 * sp.pi / 5)) and abs(sp.N(sp.im(t_), 40)) < sp.Float("1e-30"),
     "transferencia: t = α + α⁴ = 2 cos(2π/5), real (las partes imaginarias se cancelan)",
     en=("respuestas:transferencia", "\\M{t = \\alpha + \\alpha^4 = 2\\cos\\dfrac{2\\pi}{5}}"))
V.ok(sp.expand((al + al**4)**2 - (al**2 + 2 * al**5 + al**8)) == 0 and cero(al**8 - al**3) and cero(al**5 - 1),
     "transferencia: t² = α² + 2α⁵ + α⁸ = α² + 2 + α³ (α⁵ = 1, α⁸ = α⁵α³ = α³)",
     en=[("respuestas:transferencia", "\\Ini{t^2}{= \\alpha^2 + 2\\alpha^5 + \\alpha^8}"),
         ("respuestas:transferencia", "\\Sig{= \\alpha^2 + 2 + \\alpha^3}")])
V.ok(cero((al + al**4)**2 + (al + al**4) - ((al + al**2 + al**3 + al**4) + 2)) and cero(al + al**2 + al**3 + al**4 + 1)
     and cero((al + al**4)**2 + (al + al**4) - 1),
     "transferencia: t² + t = (α + α² + α³ + α⁴) + 2 = −1 + 2 = 1",
     en=[("respuestas:transferencia", "\\Ini{t^2 + t}"), ("respuestas:transferencia", "\\Sig{= -1 + 2 = 1}")])
tt, = V.simbolos("tt")
V.ok(set(sp.solve(tt**2 + tt - 1, tt)) == {(-1 - sp.sqrt(5)) / 2, (-1 + sp.sqrt(5)) / 2},
     "transferencia: t² + t − 1 = 0 ⇒ t = (−1 ± √5)/2",
     en=("respuestas:transferencia", "\\M{t^2 + t - 1 = 0"))
V.confirmar("respuestas:transferencia", "t", (-1 + sp.sqrt(5)) / 2)
V.ok(sp.N(2 * sp.cos(2 * sp.pi / 5)) > 0 and 0 < 2 * sp.pi / 5 < sp.pi / 2
     and sp.simplify(2 * sp.cos(2 * sp.pi / 5) - (-1 + sp.sqrt(5)) / 2) == 0,
     "transferencia: t = 2cos(2π/5) > 0 (0 < 2π/5 < π/2), luego t = (−1 + √5)/2",
     en=("respuestas:transferencia", "$t = 2\\cos\\dfrac{2\\pi}{5} > 0$"))
V.ok(sp.simplify(sp.cos(2 * sp.pi / 5) - (sp.sqrt(5) - 1) / 4) == 0 and sp.simplify((-1 + sp.sqrt(5)) / 4 - (sp.sqrt(5) - 1) / 4) == 0,
     "transferencia: cos(2π/5) = t/2 = (√5 − 1)/4",
     en=("respuestas:transferencia", "\\M{\\cos\\dfrac{2\\pi}{5} = \\dfrac{t}{2}"))
V.ok(sp.simplify(2 * sp.cos(4 * sp.pi / 5) - (-1 - sp.sqrt(5)) / 2) == 0 and cero(al**2 + al**3 - 2 * sp.cos(4 * sp.pi / 5))
     and sp.N(sp.cos(2 * sp.pi / 5)) > 0 and sp.N(-(1 + sp.sqrt(5)) / 4) < 0,
     "transferencia, «Si se obtuvo −(1 + √5)/4»: la raíz negativa es 2cos(4π/5) = α² + α³, y cos(2π/5) > 0",
     en=None)
V.ok(sp.N(sp.cos(2 * sp.pi / 5)) == sp.N((sp.sqrt(5) - 1) / 4) and (1, 5, 4) != (-1,) and
     coincide_con_alguna_clave([1, 5, 4]) is None,
     "transferencia: casillas 1, 5, 4 (cos 72° = (√5 − 1)/4 ≈ 0.309); no coinciden con la clave de ningún oficial")

# ---- d (combinada: ALG.BINOM + CPX.OPER): S = Σ_{k=0}^{12} C(12,k) z^k = (1 + z)^12 = 729, con z = cis(π/3)
plan = {f["id"]: int(f["orden_global"]) for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "plan.csv")}
V.ok(plan["ALG.BINOM"] < plan["B2018-1-5"] and plan["CPX.OPER"] <= plan["B2018-1-5"],
     "combinada: ALG.BINOM (día 2.3) es un sub-tema de un día anterior a B2018-1-5 (día 7.3); CPX.OPER es su herramienta")
terminos_c = sum(sp.binomial(12, k) * z**k for k in range(13))
sc = llano(terminos_c)
V.ok(sp.expand(sum(sp.binomial(12, k) * 1**(12 - k) * zz**k for k in range(13)) - (1 + zz)**12) == 0 and cero(terminos_c - (1 + z)**12),
     "combinada: Σ_{k=0}^{12} C(12,k)·1^(12−k)·z^k = (1 + z)^12 (teorema del binomio con a = 1 y b = z, también con z complejo)",
     en=[("respuestas:combinada", "\\Ini{S}{= \\sum_{k=0}^{12} \\binom{12}{k}"), ("respuestas:combinada", "\\Sig{= (1 + z)^{12}}")])
V.ok(sp.expand_complex(1 + z) == sp.Rational(3, 2) + sp.sqrt(3) / 2 * I and sp.expand_complex(z) == sp.Rational(1, 2) + sp.sqrt(3) / 2 * I,
     "combinada: 1 + z = 3/2 + (√3/2)i, con z = 1/2 + (√3/2)i",
     en=("respuestas:combinada", "\\M{1 + z = \\dfrac{3}{2} + \\dfrac{\\sqrt{3}}{2}\\,i}"))
V.ok(sp.sqrt(sp.Rational(9, 4) + sp.Rational(3, 4)) == sp.sqrt(3) and sp.Abs(sp.expand_complex(1 + z)) == sp.sqrt(3) and sp.sqrt(3) != 1,
     "combinada: |1 + z| = √(9/4 + 3/4) = √3, distinto de 1: De Moivre lleva el factor r^m",
     en=("respuestas:combinada", "\\M{r = \\sqrt{\\dfrac{9}{4} + \\dfrac{3}{4}} = \\sqrt{3}}"))
V.ok(sp.Rational(3, 2) / sp.sqrt(3) == sp.sqrt(3) / 2 and (sp.sqrt(3) / 2) / sp.sqrt(3) == sp.Rational(1, 2)
     and sp.cos(sp.pi / 6) == sp.sqrt(3) / 2 and sp.sin(sp.pi / 6) == sp.Rational(1, 2) and 0 < sp.pi / 6 < sp.pi / 2,
     "combinada: cos θ = (3/2)/√3 = √3/2 y sen θ = (√3/2)/√3 = 1/2, de donde θ = π/6",
     en=("respuestas:combinada", "\\M{\\cos\\theta = \\dfrac{3/2}{\\sqrt{3}}"))
V.ok(cero(1 + z - sp.sqrt(3) * cis(sp.pi / 6)),
     "combinada: 1 + z = √3 (cos π/6 + i sen π/6) (forma polar)",
     en=("respuestas:combinada", "\\M{1 + z = \\sqrt{3}\\left(\\cos\\dfrac{\\pi}{6} + i\\sin\\dfrac{\\pi}{6}\\right)}"))
V.ok(sp.sqrt(3)**12 == 3**6 == 729 and 12 * (sp.pi / 6) == 2 * sp.pi and sp.cos(2 * sp.pi) == 1 and sp.sin(2 * sp.pi) == 0
     and cero((1 + z)**12 - sp.sqrt(3)**12 * cis(12 * sp.pi / 6)) and sc == 729,
     "combinada: (1 + z)^12 = (√3)^12 (cos 12π/6 + i sen 12π/6) = 3⁶ (cos 2π + i sen 2π) = 729",
     en=[("respuestas:combinada", "\\Ini{S}{= (1 + z)^{12} = \\bigl(\\sqrt{3}\\bigr)^{12}"),
         ("respuestas:combinada", "\\Sig{= 3^6\\,(\\cos 2\\pi + i\\sin 2\\pi) = 729}")])
V.confirmar("respuestas:combinada", "S", sc)
V.ok(sp.expand_complex(z**2) == z - 1 and sp.expand_complex(z**2) == -sp.Rational(1, 2) + sp.sqrt(3) / 2 * I
     and cero(z**2 - cis(2 * sp.pi / 3)),
     "combinada, comprobación: z² = cos 2π/3 + i sen 2π/3 = −1/2 + (√3/2)i = z − 1",
     en=("respuestas:combinada", "Comprobación: $z^2 = \\cos\\dfrac{2\\pi}{3}"))
V.ok(sp.expand((1 + zz)**2 - (1 + 2 * zz + zz**2)) == 0 and cero((1 + z)**2 - 3 * z) and cero(1 + 2 * z + z**2 - 1 - 2 * z - (z - 1)),
     "combinada, comprobación: (1 + z)² = 1 + 2z + z² = 1 + 2z + (z − 1) = 3z",
     en=("respuestas:combinada", "\\M{(1 + z)^2 = 1 + 2z + z^2"))
V.ok(cero((1 + z)**12 - ((1 + z)**2)**6) and cero(((1 + z)**2)**6 - 3**6 * z**6) and cero(z**6 - 1) and 3**6 * 1 == 729,
     "combinada, comprobación: (1 + z)^12 = ((1 + z)²)⁶ = 3⁶ z⁶ = 729·1, con z⁶ = 1 (el problema)",
     en=("respuestas:combinada", "\\Ini{(1 + z)^{12}}{= \\bigl((1 + z)^2\\bigr)^6"))
V.ok(max(sp.binomial(12, k) for k in range(13)) == 924 and len(range(13)) == 13 and sum(sp.binomial(12, k) for k in range(13)) == 2**12 == 4096
     and sc != 4096 and sp.Abs(sp.expand_complex(1 + z)) != 2,
     "combinada, «Si se obtuvo 4096»: con z = 1 la suma sería 2^12 = 4096, pero z ≠ 1 y |1 + z| = √3 ≠ 2",
     en=None)
V.ok(not clave_de_algun_oficial(sc) and not casilla_de_algun_oficial(sc) and coincide_con_alguna_clave([sc]) is None,
     "combinada: la respuesta 729 no coincide con la clave ni con ninguna casilla de ningún oficial")

# ---- f (números con intención): U_k = z_k + … + z_k⁵ = −1 con z_k = cis(kπ/6) ⇔ z_k⁶ = 1 y z_k ≠ 1 ⇔ k par y k ≠ 12
def zk(k):
    return cis(k * sp.pi / 6)


def uk(k):
    return sum(zk(k)**j for j in range(1, 6))


def periodo(w):
    """Suma del periodo 1 + w + … + w⁵."""
    return sum(w**j for j in range(6))


cumple = {k: bool(cero(zk(k)**6 - 1) and not cero(zk(k) - 1)) for k in range(1, 13)}
es_menos1 = {k: bool(cero(uk(k) + 1)) for k in range(1, 13)}
solo_pares = [k for k in range(1, 13) if cumple[k]]
V.ok(all(cero(uk(k) + 1 - periodo(zk(k))) for k in range(1, 13))
     and all(es_menos1[k] == bool(cero(periodo(zk(k)))) for k in range(1, 13)),
     "intención: U_k + 1 = 1 + z + … + z⁵, de modo que U_k = −1 ⇔ 1 + z + … + z⁵ = 0 (k = 1..12)",
     en=("respuestas:intencion", "(1) Con $z = z_k$:"))
V.ok(sp.expand((zz - 1) * periodo(zz) - (zz**6 - 1)) == 0,
     "intención: (z − 1)(1 + z + z² + z³ + z⁴ + z⁵) = z⁶ − 1",
     en=("respuestas:intencion", "\\M{(z - 1)(1 + z + z^2 + z^3 + z^4 + z^5) = z^6 - 1}"))
V.ok(all(bool(cero(periodo(zk(k)))) == bool(cero(zk(k)**6 - 1)) for k in range(1, 12)) and all(not cero(zk(k) - 1) for k in range(1, 12)),
     "intención: si z ≠ 1 (k = 1..11), la suma del periodo es nula si y solo si z⁶ = 1",
     en=("respuestas:intencion", "Si $z \\neq 1$: la suma del periodo es nula"))
V.ok(sum(sp.Integer(1) for _ in range(6)) == 6 != 0 and cero(periodo(zk(12)) - 6) and cero(zk(12) - 1),
     "intención: si z = 1 (k = 12), la suma del periodo vale 6 ≠ 0",
     en=("respuestas:intencion", "Si $z = 1$: la suma del periodo vale $6"))
V.ok(es_menos1 == cumple,
     "intención: U_k = −1 ⇔ (z_k ≠ 1 y z_k⁶ = 1), comprobado para k = 1..12",
     en=("respuestas:intencion", "En conjunto, $U_k = -1$ si y solo si"))
V.ok(all(cero(zk(k)**6 - cis(k * sp.pi)) and cero(zk(k)**6 - (-1)**k) for k in range(1, 13))
     and all(sp.cos(k * sp.pi) == (-1)**k and sp.sin(k * sp.pi) == 0 for k in range(1, 13)),
     "intención: z_k⁶ = cos kπ + i sen kπ = (−1)^k (k = 1..12)",
     en=("respuestas:intencion", "\\M{z_k^6 = \\cos k\\pi + i\\sin k\\pi = (-1)^k}"))
V.ok(all(bool(cero(zk(k)**6 - 1)) == (k % 2 == 0) for k in range(1, 13)) and all((-1)**k == 1 for k in range(2, 13, 2))
     and all((-1)**k == -1 for k in range(1, 13, 2)),
     "intención: z_k⁶ = 1 si y solo si k es par (k = 1..12)",
     en=("respuestas:intencion", "\\M{z_k^6 = 1 \\iff k \\text{ es par}}"))
V.ok(cero(zk(12) - 1) and sp.cos(2 * sp.pi) == 1 and sp.sin(2 * sp.pi) == 0
     and all(not cero(zk(k) - 1) and 0 < k * sp.pi / 6 < 2 * sp.pi for k in range(1, 12)),
     "intención: z_12 = cos 2π + i sen 2π = 1 y z_k ≠ 1 para k = 1..11 (el ángulo kπ/6 está en (0, 2π))",
     en=("respuestas:intencion", "$z_{12} = \\cos 2\\pi + i\\sin 2\\pi = 1$; para $1 \\le k \\le 11$, $z_k \\neq 1$"))
V.ok(cero(zk(12)**6 - 1) and cero(zk(12) - 1) and llano(uk(12)) == 5 and 1 + 1 + 1 + 1 + 1 == 5 != -1,
     "intención: k = 12 cumple z⁶ = 1 pero no z ≠ 1: U_12 = 1 + 1 + 1 + 1 + 1 = 5 ≠ −1",
     en=("respuestas:intencion", "$k = 12$ cumple $z^6 = 1$, pero no $z \\neq 1$"))
V.ok(solo_pares == [2, 4, 6, 8, 10] and [k for k in range(1, 13) if es_menos1[k]] == [2, 4, 6, 8, 10]
     and all(llano(uk(k)) == -1 for k in solo_pares) and list(range(2, 12, 2)) == [2, 4, 6, 8, 10],
     "intención (1): U_k = −1 si y solo si k = 2, 4, 6, 8, 10 (los pares de 1 a 11), y U_k = −1 en cada uno de ellos",
     en=("respuestas:intencion", "\\M{U_k = -1 \\iff k = 2, 4, 6, 8, 10}"))
V.ok(sp.Rational(1, 6) * sp.pi == sp.pi / 6 and cero(zk(1) - cis(sp.pi / 6)) and all(cero(zk(1)**j - cis(j * sp.pi / 6)) for j in range(1, 6)),
     "intención (2): k = 1: z = cos π/6 + i sen π/6 y z^j = cos(jπ/6) + i sen(jπ/6) (j = 1..5)",
     en=("respuestas:intencion", "(2) $k = 1$: $z = \\cos\\dfrac{\\pi}{6} + i\\sin\\dfrac{\\pi}{6}$"))
re1 = sum(sp.cos(j * sp.pi / 6) for j in range(1, 6))
im1 = sum(sp.sin(j * sp.pi / 6) for j in range(1, 6))
V.ok(sp.simplify(re1) == 0 and sp.sqrt(3) / 2 + sp.Rational(1, 2) + 0 - sp.Rational(1, 2) - sp.sqrt(3) / 2 == 0
     and [sp.cos(j * sp.pi / 6) for j in range(1, 6)] == [sp.sqrt(3) / 2, sp.Rational(1, 2), 0, -sp.Rational(1, 2), -sp.sqrt(3) / 2],
     "intención (2): partes reales de z, …, z⁵ con k = 1: √3/2 + 1/2 + 0 − 1/2 − √3/2 = 0",
     en=("respuestas:intencion", "Partes reales de $z, \\dots, z^5$"))
V.ok(sp.simplify(im1 - (2 + sp.sqrt(3))) == 0 and sp.Rational(1, 2) + sp.sqrt(3) / 2 + 1 + sp.sqrt(3) / 2 + sp.Rational(1, 2) == 2 + sp.sqrt(3)
     and [sp.sin(j * sp.pi / 6) for j in range(1, 6)] == [sp.Rational(1, 2), sp.sqrt(3) / 2, 1, sp.sqrt(3) / 2, sp.Rational(1, 2)],
     "intención (2): partes imaginarias de z, …, z⁵ con k = 1: 1/2 + √3/2 + 1 + √3/2 + 1/2 = 2 + √3",
     en=("respuestas:intencion", "Partes imaginarias: \\M{\\dfrac{1}{2} + \\dfrac{\\sqrt{3}}{2} + 1"))
u1 = llano(uk(1))
V.ok(sp.expand(u1 - (2 + sp.sqrt(3)) * I) == 0 and cero(uk(1) - (2 + sp.sqrt(3)) * I),
     "intención (2): U_1 = (2 + √3) i",
     en=("respuestas:intencion", "\\M{U_1 = (2 + \\sqrt{3})\\,i}"))
raices6 = [cis(sp.pi * j / 3) for j in range(1, 6)]
V.ok(all(cero(r**6 - 1) and not cero(r - 1) for r in raices6)
     and {next(j for j, r in enumerate(raices6) if cero(zk(k) - r)) for k in solo_pares} == {0, 1, 2, 3, 4},
     "intención: los cinco z_k con k = 2, 4, 6, 8, 10 son, uno a uno, las cinco raíces sextas de la unidad distintas de 1 (cis(jπ/3), j = 1..5)")
V.ok(len({sp.N(zk(k), 20) for k in solo_pares}) == 5 and all(cumple[k] for k in solo_pares)
     and all(cero(zk(1)**6 + 1) and cero(zk(k)**6 + 1) for k in (1, 3, 5, 7, 9, 11)) and not cero(periodo(zk(1))) and cero(1 + uk(1) - periodo(zk(1)))
     and sp.expand(1 + u1) == sp.expand(1 + (2 + sp.sqrt(3)) * I),
     "intención: la propiedad (z⁶ = 1 con z ≠ 1) la cumplen los cinco k pares menores que 12; con k impar z⁶ = −1, y con k = 1 la suma del periodo "
     "1 + U_1 = 1 + (2 + √3) i no se anula",
     en=("respuestas:intencion", "La propiedad que aprovecha el problema es $z^6 = 1$"))
V.ok(not cumple[12] and cero(zk(12)**6 - 1) and llano(uk(12)) == 5 and es_menos1[12] is False,
     "intención, «Si se obtuvo k = 2, 4, 6, 8, 10 y 12»: z_12 = 1 cumple z⁶ = 1 pero no z ≠ 1, y U_12 = 5 ≠ −1",
     en=None)
V.ok(all(not cumple[k] and not es_menos1[k] for k in (1, 3, 5, 7, 9, 11, 12)),
     "intención: los contraejemplos no cumplen la propiedad: para k = 1, 3, 5, 7, 9, 11, 12 ni se cumple (z ≠ 1 y z⁶ = 1) ni U_k = −1")
V.ok(llano(uk(3)) == I and llano(uk(3)) != -1,
     "intención: con k = 3 (z = i), U_3 = i ≠ −1, como en la Discusión del problema")
V.ok(not clave_de_algun_oficial(u1) and coincide_con_alguna_clave([u1]) is None and coincide_con_alguna_clave([2, 4, 6, 8, 10]) is None
     and coincide_con_alguna_clave([2, 4, 6, 8, 10, u1]) is None,
     "intención: las respuestas (k = 2, 4, 6, 8, 10; U₁ = (2 + √3) i) no coinciden con la clave de ningún oficial")

V.fin()
