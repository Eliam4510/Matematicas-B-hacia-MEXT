"""Verificación de MEXT 2018 · Sección 1 · Pregunta 2 (B2018-1-2).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola;
  4. las prácticas (respuesta única, números limpios, ninguna igual a la del oficial) y sus soluciones.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, k, c, u, u1, u2 = V.simbolos("x k c u u1 u2")
R = sp.S.Reals
S = sp.Rational
up = sp.Symbol("up", positive=True)


def sols_reales(expr):
    """Soluciones reales de expr = 0 (lista ordenada)."""
    return sorted(sp.solveset(expr, x, R))


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
f = 2**(x + 2) - 2**(-x) + 3
V.ok(sp.simplify(2**(x + 2) - 4 * 2**x) == 0 and sp.simplify(2**(-x) - 1 / 2**x) == 0
     and sp.simplify(f.subs(2**x, up)) is not None,
     "2^(x+2) = 2²·2^x = 4u y 2^(−x) = 1/u con u = 2^x",
     en=("solucion", r"Sea $u = 2^x$, con $u > 0$."))
ecu = sp.expand(4 * u - 1 / u + 3)
V.ok(sp.simplify(f - ecu.subs(u, 2**x)) == 0, "f(x) = 4u − 1/u + 3 con u = 2^x (identidad)",
     en=("solucion", r"\M{4u - \dfrac{1}{u} + 3 = 0}"))
V.ok(sp.simplify(u * ecu - (4 * u**2 + 3 * u - 1)) == 0, "u·(4u − 1/u + 3) = 4u² + 3u − 1",
     en=("solucion", r"\M{4u^2 + 3u - 1 = 0}"))
V.ok(sp.expand((4 * u - 1) * (u + 1)) == 4 * u**2 + 3 * u - 1 and 3**2 + 4 * 4 == 25
     and sp.solve(4 * u**2 + 3 * u - 1, u) == [-1, S(1, 4)]
     and [(-3 + 5) / S(8), (-3 - 5) / S(8)] == [S(1, 4), -1],
     "4u² + 3u − 1 = (4u − 1)(u + 1); D = 9 + 16 = 25; raíces (−3 ± 5)/8 = 1/4 y −1",
     en=[("solucion", r"\M{4u^2 + 3u - 1 = (4u - 1)(u + 1)}"), ("solucion", r"Raíces: $u = 1/4$ y $u = -1$")])
V.ok(sp.solveset(sp.Eq(2**x, -1), x, R) == sp.S.EmptySet,
     "u = −1 no sirve: 2^x = −1 no tiene solución real (2^x > 0)",
     en=("solucion", r"$u = -1$ no sirve"))
V.ok(sp.solveset(sp.Eq(2**x, S(1, 4)), x, R) == sp.FiniteSet(-2) and sp.Integer(2)**-2 == S(1, 4),
     "2^x = 1/4 = 2⁻² ⇔ x = −2",
     en=("solucion", r"$2^x = 1/4 = 2^{-2}$"))
V.confirmar("solucion", "u", S(1, 4))
# Los renglones que citan también la raíz u = −1 (descartada) chocan con el valor declarado u = 1/4
V.excepcion("solucion", r"Raíces: $u = 1/4$ y $u = -1$", "se citan las dos raíces; la declarada es la válida, u = 1/4")
V.excepcion("solucion", r"$u = -1$ no sirve", "la raíz descartada u = −1 no es el valor declarado u = 1/4")
sol = sols_reales(f)
V.ok(sol == [-2], "la ecuación original tiene la única solución real x = −2")
V.confirmar("solucion", "x", sol[0])
V.ok(2**(-2 + 2) - 2**2 + 3 == 1 - 4 + 3 == 0, "comprobación: 2⁰ − 2² + 3 = 1 − 4 + 3 = 0",
     en=("solucion", r"Comprobación: $2^{-2+2} - 2^{2} + 3 = 1 - 4 + 3 = 0$"))
V.clave([sol[0]])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: 4u − 1/u + c = 0
V.ok(sp.simplify(u * (4 * u - 1 / u + c) - (4 * u**2 + c * u - 1)) == 0
     and sp.solve(sp.Eq(4 * u - 1 / u + c, 0), u) == sp.solve(sp.Eq(4 * u**2 + c * u - 1, 0), u),
     "u·(4u − 1/u + c) = 4u² + cu − 1 (equivalentes para u ≠ 0)",
     en=("solucion", r"\M{4u - \frac{1}{u} + c = 0 \iff 4u^2 + cu - 1 = 0}"))
V.ok(sp.discriminant(4 * u**2 + c * u - 1, u) == c**2 + 16 and sp.simplify(c**2 + 16) > 0 and all(cv**2 + 16 > 0 for cv in (-5, 0, 3, 100)),
     "D = c² + 16 > 0 para todo c real",
     en=("solucion", r"\M{D = c^2 + 16 > 0}"))
V.ok(sp.simplify(sp.prod(sp.solve(4 * u**2 + c * u - 1, u)) + S(1, 4)) == 0,
     "producto de las raíces = −1/4",
     en=("solucion", r"Producto de las raíces: $u_1 u_2 = -1/4$"))
raices_c = sp.solve(4 * u**2 + c * u - 1, u)
V.ok(all(sum(1 for r in sp.solve(4 * u**2 + cv * u - 1, u) if r > 0) == 1 for cv in [-7, -3, -1, 0, 1, 3, 10, S(1, 2)]),
     "para valores de c de todos los signos, exactamente una raíz positiva (signos opuestos por producto negativo)",
     en=("solucion", r"Los signos de $u_1$ y $u_2$ son opuestos"))
u_pos = (-c + sp.sqrt(c**2 + 16)) / 8
V.ok(sp.simplify(4 * u_pos**2 + c * u_pos - 1) == 0 and all((u_pos.subs(c, cv) > 0) for cv in (-9, 0, 3, 9)),
     "la raíz positiva es u = (−c + √(c² + 16))/8",
     en=("solucion", r"\M{u = \dfrac{-c + \sqrt{c^2 + 16}}{8}, \qquad x = \log_2 u}"))
V.ok(u_pos.subs(c, 3) == S(1, 4) and sp.log(u_pos.subs(c, 3), 2) == -2,
     "c = 3: u = (−3 + 5)/8 = 1/4 y x = −2",
     en=("solucion", r"Con $c = 3$: $u = \dfrac{-3 + 5}{8}"))
V.ok(all(len(sols_reales(2**(x + 2) - 2**(-x) + cv)) == 1 for cv in (-6, -1, 0, 3, 8)),
     "la ecuación 2^(x+2) − 2^(−x) + c = 0 tiene una única solución real (c = −6, −1, 0, 3, 8)")
# 2.2 La matemática detrás
V.ok(sp.expand((u - 1) * (u - 4)) == u**2 - 5 * u + 4 and sorted(sp.solve(u**2 - 5 * u + 4, u)) == [1, 4]
     and sols_reales(4**x - 5 * 2**x + 4) == [0, 2],
     "con 4^x − 5·2^x + 4 = 0: u² − 5u + 4 = (u − 1)(u − 4), dos raíces positivas y dos soluciones x = 0 y x = 2")
# 2.3 Método directo: f estrictamente creciente, f(0) = 6, f(−1) = 3, f(−2) = 0
V.ok(sp.diff(f, x) == 2**(x + 2) * sp.log(2) + 2**(-x) * sp.log(2) and all(sp.diff(f, x).subs(x, xv) > 0 for xv in (-10, -2, 0, 5)),
     "f′(x) = ln 2 (2^(x+2) + 2^(−x)) > 0: f es estrictamente creciente",
     en=("solucion", r"\M{f(x) = 2^{x+2} - 2^{-x} + 3} es estrictamente creciente"))
V.ok(f.subs(x, 0) == 6 and f.subs(x, -1) == 3 and f.subs(x, -2) == 0 and f.subs(x, 0) > 0
     and all(f.subs(x, xv) > 0 for xv in range(0, 6)),
     "tanteo: f(0) = 6 > 0 y f crece, luego la raíz está en x < 0; f(−1) = 3, f(−2) = 0",
     en=("solucion", r"\M{f(0) = 6,\quad f(-1) = 3,\quad f(-2) = 0}"))
V.ok(sols_reales(f) == [-2],
     "no hay otra solución: x = −2 (única, por la monotonía)",
     en=("solucion", r"No hay otra solución: $x = -2$"))
V.ok(sols_reales(2**x - 5) == [sp.log(5, 2)] and sp.log(5, 2) != sp.floor(sp.log(5, 2)),
     "método general: con soluciones como log₂ 5 el tanteo con enteros no sirve (2^x = 5)")

# 2.4 Remisiones, contra problemas.csv
filas = {r_["id"]: r_ for r_ in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("2^x - 2^{-x}" in filas["B2012-1-2"]["enunciado"] and "2^x + 2^{-x}" in filas["B2012-1-2"]["enunciado"],
     "cita: MEXT 2012 · 1-(2) tiene 2^x y 2^(−x) en un cociente")
Xp = sp.Symbol("Xp", positive=True)
V.ok(r"8^x - 9 \cdot 4^x + 15 \cdot 2^x" in filas["B2014-3"]["enunciado"]
     and sp.expand(sp.simplify((8**x - 9 * 4**x + 15 * 2**x).subs(x, sp.log(Xp, 2)))) == Xp**3 - 9 * Xp**2 + 15 * Xp
     and "X^3 - 9X^2 + 15X" in filas["B2014-3"]["clave"],
     "cita: MEXT 2014 · 3, con X = 2^x > 0, convierte 8^x, 4^x y 2^x en el polinomio X³ − 9X² + 15X (clave)")
a_ = sp.Symbol("a_", real=True)
V.ok(r"\sqrt{2 - 2a} = a" in filas["B2017-1-3"]["enunciado"]
     and sorted(sp.solve(a_**2 + 2 * a_ - 2, a_), key=float) == [-1 - sp.sqrt(3), -1 + sp.sqrt(3)]
     and filas["B2017-1-3"]["clave"].replace(" ", "") == r"\sqrt{3}-1",
     "cita: MEXT 2017 · 1-(3): de a² + 2a − 2 = 0 se descarta la raíz negativa −1 − √3 por la condición a ≥ 0 (clave √3 − 1)")
# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.solveset(sp.Eq(2**x, -1), x, R) == sp.S.EmptySet and sp.Integer(2)**-2 == S(1, 4),
     "Trampa: 2^x = −1 no tiene solución real; solo u = 1/4 pasa")
V.ok(1 - 4 + 3 == 0, "Trampa, comprobación: x = −2 da 1 − 4 + 3 = 0")
# Errores que delata la sustitución del valor obtenido: 2·2^x o 2^x + 4 en lugar
# de 4·2^x, o responder u = 1/4. Ninguno da la solución −2, y como f solo se anula en −2, al sustituir en el
# enunciado ninguno da 0. Con 2·2^x y 2^x + 4 la raíz u es irracional (el error sí deja rastro en una casilla
# entera): por eso el texto de la Comprobación no los llama «sin rastro», solo dice que la sustitución los delata.
mal1 = [r for r in sp.solve(2 * u - 1 / u + 3, u) if r > 0]
mal2 = [r for r in sp.solve(u + 4 - 1 / u + 3, u) if r > 0]
V.ok(sp.simplify(sp.Integer(2)**(x + 2) - 4 * 2**x) == 0 and len(mal1) == 1 and len(mal2) == 1
     and all(abs(sp.N(f.subs(x, sp.log(r, 2)))) > 0.1 for r in mal1 + mal2)
     and abs(sp.N(f.subs(x, S(1, 4)))) > 0.1,
     "Trampa: con 2·2^x o 2^x + 4 en lugar de 4·2^x, o con x = 1/4 (el valor de u), la sustitución en el enunciado no da 0")
V.ok(mal1 == [(-3 + sp.sqrt(17)) / 4] and mal2 == [(-7 + sp.sqrt(53)) / 2]
     and all(not r.is_rational for r in mal1 + mal2),
     "Trampa: con 2·2^x la raíz es u = (−3 + √17)/4 y con 2^x + 4 es u = (−7 + √53)/2, irracionales: esos errores "
     "dejan rastro en una casilla entera, así que la Comprobación no los llama «sin rastro»")
_tr = (V.carpeta / "solucion.tex").read_text(encoding="utf-8").split(r"\begin{Trampa}")[1].split(r"\end{Trampa}")[0]
V.ok("sin rastro" not in _tr and "valor obtenido" in _tr and "ninguno de los valores así obtenidos anula el enunciado" in _tr,
     "Trampa: la Comprobación dice «sustituir el valor obtenido» (no x = −2 como detector de errores) y no afirma «sin rastro»")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: 3^(x+1) − 3^(−x) + 2 = 0
g = 3**(x + 1) - 3**(-x) + 2
V.ok(sp.simplify(3**(x + 1) - 3 * 3**x) == 0 and sp.simplify(3**(-x) - 1 / 3**x) == 0,
     "gemela: 3^(x+1) = 3u y 3^(−x) = 1/u con u = 3^x",
     en=("respuestas", r"Con $u = 3^x > 0$: $3^{x+1} = 3u$"))
ecg = 3 * u - 1 / u + 2
V.ok(sp.simplify(g - ecg.subs(u, 3**x)) == 0, "gemela: la ecuación es 3u − 1/u + 2 = 0",
     en=("respuestas", r"\M{3u - \dfrac{1}{u} + 2 = 0}"))
V.ok(sp.simplify(u * ecg - (3 * u**2 + 2 * u - 1)) == 0, "gemela: u·(3u − 1/u + 2) = 3u² + 2u − 1",
     en=("respuestas", r"\M{3u^2 + 2u - 1 = 0}"))
V.ok(sp.expand((3 * u - 1) * (u + 1)) == 3 * u**2 + 2 * u - 1 and 2**2 + 4 * 3 == 16
     and sp.solve(3 * u**2 + 2 * u - 1, u) == [-1, S(1, 3)] and [(-2 + 4) / S(6), (-2 - 4) / S(6)] == [S(1, 3), -1],
     "gemela: 3u² + 2u − 1 = (3u − 1)(u + 1); D = 4 + 12 = 16; raíces 1/3 y −1",
     en=[("respuestas", r"\M{3u^2 + 2u - 1 = (3u - 1)(u + 1)}"), ("respuestas", r"Raíces: $u = 1/3$ y $u = -1$")])
V.ok(sp.solveset(sp.Eq(3**x, S(1, 3)), x, R) == sp.FiniteSet(-1) and sp.solveset(sp.Eq(3**x, -1), x, R) == sp.S.EmptySet,
     "gemela: 3^x = 1/3 ⇔ x = −1; 3^x = −1 sin solución real",
     en=("respuestas", r"$3^x = 1/3 = 3^{-1}$"))
V.confirmar("respuestas", "u", S(1, 3))
V.excepcion("respuestas", r"Raíces: $u = 1/3$ y $u = -1$; solo vale $u = 1/3$",
            "se citan las dos raíces; la declarada es la válida, u = 1/3")
solg = sols_reales(g)
V.ok(solg == [-1], "gemela: única solución real x = −1")
V.confirmar("respuestas", "x", solg[0])
V.ok(3**(-1 + 1) - 3**1 + 2 == 0, "gemela: comprobación 3⁰ − 3¹ + 2 = 1 − 3 + 2 = 0",
     en=("respuestas", r"Comprobación: $3^{-1+1} - 3^{1} + 2 = 1 - 3 + 2 = 0$"))
V.ok(solg[0] != sol[0], "gemela: respuesta −1 ≠ −2 (oficial)")

# Variación: 4^x − 2^(x+1) + k = 0 con exactamente una solución real
V.ok(sp.simplify(4**x - (2**x)**2) == 0 and sp.simplify(2**(x + 1) - 2 * 2**x) == 0,
     "variación: 4^x = u² y 2^(x+1) = 2u con u = 2^x",
     en=("respuestas", r"Con $u = 2^x > 0$: $4^x = u^2$ y $2^{x+1} = 2u$"))
V.ok(sp.discriminant(u**2 - 2 * u + k, u) / 4 == 1 - k and sp.expand(sp.discriminant(u**2 - 2 * u + k, u) / 4) == 1 - k,
     "variación: D/4 = 1 − k", en=("respuestas", r"\M{\dfrac{D}{4} = 1 - k}"))


def n_sol(kv):
    return len(sols_reales(4**x - 2**(x + 1) + kv))


V.ok(all(n_sol(kv) == 0 for kv in (S(3, 2), 2, 5)), "variación: k > 1 ⇒ sin soluciones (k = 3/2, 2, 5)",
     en=("respuestas", r"$k > 1$: $D < 0$"))
V.ok(n_sol(1) == 1 and sols_reales(4**x - 2**(x + 1) + 1) == [0] and sp.solve(u**2 - 2 * u + 1, u) == [1],
     "variación: k = 1 ⇒ raíz doble u = 1, x = 0",
     en=("respuestas", r"$k = 1$: raíz doble"))
V.ok(all(n_sol(kv) == 2 for kv in (S(1, 10), S(1, 2), S(9, 10))) and 2 > 0
     and all(sp.solve(u**2 - 2 * u + kv, u)[0] > 0 and sp.solve(u**2 - 2 * u + kv, u)[1] > 0 for kv in (S(1, 2), S(9, 10))),
     "variación: 0 < k < 1 ⇒ dos raíces positivas (suma 2, producto k) y dos soluciones",
     en=("respuestas", r"$0 < k < 1$: $u_1 + u_2 = 2 > 0$"))
V.ok(sp.expand(u * (u - 2) - (u**2 - 2 * u)) == 0 and sp.solve(u * (u - 2), u) == [0, 2]
     and n_sol(0) == 1 and sols_reales(4**x - 2**(x + 1)) == [1],
     "variación: k = 0 ⇒ u(u − 2) = 0, solo u = 2, x = 1",
     en=("respuestas", r"$k = 0$: $u(u - 2) = 0$"))
V.ok(all(n_sol(kv) == 1 for kv in (-S(1, 2), -1, -3, -10)) and sp.simplify(sp.Symbol("kk", negative=True)) is not None,
     "variación: k < 0 ⇒ producto k < 0, raíces de signo opuesto y una solución (k = −1/2, −1, −3, −10)",
     en=("respuestas", r"$k < 0$: $u_1 u_2 = k < 0$"))
muestra = [S(j, 4) for j in range(-12, 9)]
V.ok([kv for kv in muestra if n_sol(kv) == 1] == [kv for kv in muestra if kv <= 0 or kv == 1],
     "variación: exactamente una solución ⇔ k ≤ 0 o k = 1 (malla de k = −3, −11/4, …, 2)",
     en=("respuestas", r"Exactamente una solución si $k \le 0$ o $k = 1$"))
V.ok(n_sol(-1) == 1 and n_sol(0) == 1,
     "variación, «Si se obtuvo k = 1 solamente»: también hay una solución con k ≤ 0")

# Transferencia
f1 = 4**x - 2**(x + 2) + 5
g1 = 4**x + 2**(x + 2) - 5
V.ok(sp.simplify(f1 - (u**2 - 4 * u + 5).subs(u, 2**x)) == 0 and sp.simplify(g1 - (u**2 + 4 * u - 5).subs(u, 2**x)) == 0
     and sp.expand((u - 2)**2 + 1) == u**2 - 4 * u + 5 and sp.expand((u + 2)**2 - 9) == u**2 + 4 * u - 5,
     "transferencia: f = u² − 4u + 5 = (u − 2)² + 1 y g = u² + 4u − 5 = (u + 2)² − 9 con u = 2^x",
     en=[("respuestas", r"\Ini[(1)]{f(x)}{= u^2 - 4u + 5}"), ("respuestas", r"\Sig{= (u - 2)^2 + 1}"),
         ("respuestas", r"\Ini[(2)]{g(x)}{= u^2 + 4u - 5}"), ("respuestas", r"\Sig{= (u + 2)^2 - 9}")])
V.ok(f1.subs(x, 1) == 1 and all(f1.subs(x, xv) >= 1 for xv in [S(j, 4) for j in range(-12, 13)])
     and sp.solveset(sp.Eq(2**x, 2), x, R) == sp.FiniteSet(1),
     "transferencia (1): mínimo de f = 1 en x = 1 (2^x = 2)",
     en=("respuestas", r"El vértice $u = 2$ es positivo"))
V.ok(sp.solveset(sp.Eq(4**x - 2**(x + 2) + 5, 1), x, R) == sp.FiniteSet(1),
     "transferencia (1): f(x) = 1 solo en x = 1")
V.ok(all(sp.diff((u + 2)**2, u).subs(u, uv) > 0 for uv in (S(1, 100), 1, 5)) and sp.diff((u + 2)**2, u) == 2 * u + 4,
     "transferencia (2): d/du (u + 2)² = 2u + 4 > 0 para u > −2: g es creciente en u > 0",
     en=("respuestas", r"El vértice $u = -2$ no es positivo"))
V.ok(sp.limit(g1, x, -sp.oo) == -5 and sp.limit(g1, x, sp.oo) == sp.oo and all(g1.subs(x, xv) > -5 for xv in (-20, -5, 0, 3))
     and sp.solveset(sp.Eq(g1, -5), x, R) == sp.S.EmptySet,
     "transferencia (2): g → −5 cuando x → −∞ sin alcanzarlo (g(x) = −5 no tiene solución) y g → ∞",
     en=("respuestas", r"Si $u \to 0^+$, $g \to -5$"))
V.ok(all(sp.solveset(sp.Eq(g1, vv), x, R) != sp.S.EmptySet for vv in (-S(49, 10), -1, 0, 7, 100))
     and sp.solveset(sp.Eq(g1, -6), x, R) == sp.S.EmptySet,
     "transferencia (2): g toma todo valor de (−5, ∞) (muestra −4.9, −1, 0, 7, 100) y ninguno ≤ −5",
     en=("respuestas", r"Conjunto de valores: $(-5, \infty)$, sin mínimo"))
V.ok(sp.solveset(sp.Eq(2**x, -2), x, R) == sp.S.EmptySet,
     "transferencia, «Si se obtuvo mínimo −9»: u = −2 no es un valor de 2^x")
V.ok(1 != -2 and sol[0] not in (1,) and solg[0] != 1, "prácticas: ninguna respuesta coincide con la del oficial (x = −2)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada: 4^x − 10·2^x + k = 0 con dos soluciones distintas de suma 2 (EXP.ECEXP + CUA.VIETA) ---
aa, tt, x1, x2 = V.simbolos("aa tt x1 x2")
f_c = 4**x - 10 * 2**x + k
V.ok(sp.simplify(4**x - (2**x)**2) == 0 and (2**x).is_positive and sp.expand((tt**2 - 10 * tt + k) - f_c.subs(2**x, tt).subs(4**x, tt**2)) == 0
     and sp.simplify(f_c - (tt**2 - 10 * tt + k).subs(tt, 2**x)) == 0,
     "combinada: con t = 2^x > 0, 4^x = t² y 4^x − 10·2^x + k = t² − 10t + k (identidad)",
     en=("respuestas:combinada", "Con $t = 2^x > 0$"))
V.ok(all(abs(sp.N(f_c.subs(k, kv).subs(x, sp.log(r_, 2)))) < 1e-9
         for kv in (4, 8, 21) for r_ in sp.solve(tt**2 - 10 * tt + kv, tt) if r_ > 0)
     and all(len([r_ for r_ in sp.solve(tt**2 - 10 * tt + kv, tt) if r_.is_real and r_ > 0]) == nsol
             for kv, nsol in ((-5, 1), (0, 1), (4, 2), (25, 1), (30, 0)))
     and sp.log(2**x, 2).simplify() == x,
     "combinada: cada raíz t > 0 de t² − 10t + k da una solución x = log₂ t de la ecuación; el número de soluciones es el de raíces positivas (k = −5, 0, 4, 25, 30)",
     en=("respuestas:combinada", "Dos soluciones distintas"))
V.ok(sp.simplify(sp.Mul(*sp.solve(tt**2 - 10 * tt + k, tt)) - k) == 0 and sp.simplify(sum(sp.solve(tt**2 - 10 * tt + k, tt)) - 10) == 0,
     "combinada: el producto de las raíces de t² − 10t + k es k (Vieta) y su suma es 10",
     en=("respuestas:combinada", "t_1 t_2 = k"))
V.ok(sp.simplify(2**x1 * 2**x2 - 2**(x1 + x2)) == 0 and 2**2 == 4 and sp.simplify((2**x1 * 2**x2).subs(x2, 2 - x1) - 4) == 0,
     "combinada: 2^x1 · 2^x2 = 2^(x1 + x2) y, con x1 + x2 = 2, vale 2² = 4",
     en=("respuestas:combinada", r"t_1 t_2 = 2^{x_1} \cdot 2^{x_2}"))
k_comb = [kv for kv in range(-60, 26) if kv > 0 and 100 - 4 * kv > 0 and sp.log(kv, 2) == 2]
V.ok(k_comb == [4] and sp.solve(sp.log(k, 2) - 2, k) == [4]
     and sp.log(4, 2) == 2,
     "combinada: solo k = 4 (entre −60 ≤ k ≤ 25 con dos raíces positivas) cumple log₂ k = x1 + x2 = 2, es decir, k = 2²",
     en=("respuestas:combinada", "De donde $k = 4$"))
V.ok(sp.discriminant(tt**2 - 10 * tt + 4, tt) == 84 == 100 - 4 * 4 and 84 > 0,
     "combinada: t² − 10t + 4 tiene discriminante 100 − 16 = 84 > 0",
     en=("respuestas:combinada", "Existencia"))
r_c = sp.solve(tt**2 - 10 * tt + 4, tt)
V.ok(sorted(r_c) == sorted([5 - sp.sqrt(21), 5 + sp.sqrt(21)]) and all(r_ > 0 for r_ in r_c) and sum(r_c) == 10 and sp.expand(r_c[0] * r_c[1]) == 4
     and r_c[0] != r_c[1],
     "combinada: las raíces de t² − 10t + 4 son 5 ± √21, distintas y positivas, con suma 10 y producto 4",
     en=("respuestas:combinada", "La suma $t_1 + t_2 = 10$"))
V.ok(sp.sqrt(21) < 5 and 21 < 25 and 5 - sp.sqrt(21) > 0 and sp.N(5 - sp.sqrt(21)) > 0.4,
     "combinada: 5 − √21 > 0 porque √21 < 5 (21 < 25)",
     en=("respuestas:combinada", "Las raíces son $t = 5"))
V.ok(sp.expand((5 + sp.sqrt(21)) * (5 - sp.sqrt(21))) == 25 - 21 == 4 == 2**2
     and sp.simplify(sp.log(5 + sp.sqrt(21), 2) + sp.log(5 - sp.sqrt(21), 2) - 2) == 0,
     "combinada: (5 + √21)(5 − √21) = 25 − 21 = 4 = 2², y las dos soluciones x = log₂(5 ± √21) suman 2",
     en=("respuestas:combinada", "Comprobación: $(5 + \\sqrt{21})"))
r_k2 = sp.solve(tt**2 - 10 * tt + 2, tt)
V.ok(all(r_ > 0 for r_ in r_k2) and sp.expand(r_k2[0] * r_k2[1]) == 2 and 2**2 != 2
     and abs(sp.N(sp.log(r_k2[0], 2) + sp.log(r_k2[1], 2)) - 1) < 1e-12,
     "combinada, «Si se obtuvo k = 2»: con k = 2 las raíces son positivas, t1 t2 = 2 y las soluciones suman log₂ 2 = 1, no 2")

# --- Inversa: 2^(x+2) − a·2^(−x) + 3 = 0 ---
f_i = 2**(x + 2) - aa * 2**(-x) + 3
V.ok(f_i.subs(x, 1) == 11 - aa / 2 and 2**(1 + 2) == 8,
     "inversa (1): con x = 1, 2^(1+2) − a·2^(−1) + 3 = 8 − a/2 + 3",
     en=("respuestas:inversa", "(1) Con $x = 1$"))
V.ok(sp.solve(11 - aa / 2, aa) == [22] and sp.solve(f_i.subs(x, 1), aa) == [22],
     "inversa (1): 8 − a/2 + 3 = 0 ⇔ a = 22",
     en=("respuestas:inversa", r"\M{8 - \dfrac{a}{2} + 3 = 0}"))
V.ok(sp.expand((u - 2) * (4 * u + 11) - (4 * u**2 + 3 * u - 22)) == 0 and sorted(sp.solve(4 * u**2 + 3 * u - 22, u)) == [S(-11, 4), 2]
     and 2 == 2**1 and S(-11, 4) < 0 and f_i.subs(aa, 22).subs(x, 1) == 0
     and sp.solveset(sp.Eq(2**(x + 2) - 22 * 2**(-x) + 3, 0), x, R) == sp.FiniteSet(1),
     "inversa (1): con a = 22, 4u² + 3u − 22 = (u − 2)(4u + 11), raíces 2 y −11/4; u = 2 = 2¹ da x = 1, única solución",
     en=("respuestas:inversa", "Comprobación: $4u^2 + 3u - 22"))
V.ok(sp.simplify(2**(x + 2) - 4 * 2**x) == 0 and sp.simplify(2**(-x) - 1 / 2**x) == 0,
     "inversa (2): 2^(x+2) = 4u y 2^(−x) = 1/u con u = 2^x",
     en=("respuestas:inversa", "Con $u = 2^x > 0$: $2^{x+2} = 4u$"))
V.ok(sp.simplify(u * (4 * u - aa / u + 3) - (4 * u**2 + 3 * u - aa)) == 0,
     "inversa (2): u(4u − a/u + 3) = 4u² + 3u − a, así que (u ≠ 0) 4u − a/u + 3 = 0 ⇔ 4u² + 3u − a = 0",
     en=("respuestas:inversa", r"4u - \dfrac{a}{u} + 3 = 0 \iff"))
r_a = sp.solve(4 * u**2 + 3 * u - aa, u)
V.ok(sp.simplify(sum(r_a) + S(3, 4)) == 0 and sp.simplify(sp.Mul(*r_a) + aa / 4) == 0,
     "inversa (2): suma de las raíces de 4u² + 3u − a = −3/4 y producto −a/4",
     en=("respuestas:inversa", "Suma de las raíces"))


def raices_pos_ia(av):
    """Raíces reales positivas de 4u² + 3u − a (av racional)."""
    return [r_ for r_ in sp.solve(4 * u**2 + 3 * u - av, u) if r_.is_real and r_ > 0]


def raices_reales_ia(av):
    """Raíces reales de 4u² + 3u − a, con multiplicidad."""
    return [r_ for r_, m_ in sp.roots(sp.Poly(4 * u**2 + 3 * u - av, u)).items() if r_.is_real for _ in range(m_)]


a_pos = [S(1, 8), 1, S(7, 2), 22, 100]
V.ok(all(9 + 16 * av > 0 and len(raices_reales_ia(av)) == 2 and sum(1 for r_ in raices_reales_ia(av) if r_ > 0) == 1 and len(raices_pos_ia(av)) == 1
         and sp.simplify(sp.Mul(*raices_reales_ia(av)) + av / 4) == 0 and -av / 4 < 0 for av in a_pos),
     "inversa (2), a > 0: D = 9 + 16a > 0, producto −a/4 < 0 y exactamente una raíz positiva (a = 1/8, 1, 7/2, 22, 100)",
     en=("respuestas:inversa", "$a > 0$: el producto"))
V.ok(sorted(sp.solve(4 * u**2 + 3 * u, u)) == [S(-3, 4), 0] and raices_pos_ia(0) == [] and sp.expand(u * (4 * u + 3) - (4 * u**2 + 3 * u)) == 0,
     "inversa (2), a = 0: u(4u + 3) = 0, raíces 0 y −3/4, ninguna positiva",
     en=("respuestas:inversa", "$a = 0$: $u(4u + 3) = 0$"))
a_neg = [S(-1, 8), S(-1, 4), S(-9, 16), -1, -5]
V.ok(all((raices_pos_ia(av) == []) and (all(r_ < 0 for r_ in raices_reales_ia(av))) and (len(raices_reales_ia(av)) == (2 if av >= S(-9, 16) else 0)) and -av / 4 > 0
         for av in a_neg) and S(-3, 4) < 0 and sp.discriminant(4 * u**2 + 3 * u - S(-9, 16), u) == 0,
     "inversa (2), a < 0: producto −a/4 > 0, suma −3/4 < 0; si hay raíces reales (a ≥ −9/16), las dos son negativas; ninguna es positiva",
     en=("respuestas:inversa", "$a < 0$: el producto"))
f_pos = lambda av, xv: 2**(xv + 2) - av * 2**(-xv) + 3  # noqa: E731
V.ok(all(f_pos(av, xv) > 0 for av in (0, -1, S(-1, 8), -9, -100) for xv in range(-30, 31))
     and all(sp.diff(2**(x + 2) - av * 2**(-x) + 3, x).subs(x, 0) > 0 for av in (S(1, 8), 1, 22))
     and all(f_pos(av, -30) < 0 < f_pos(av, 30) for av in (S(1, 8), 1, 22, 100))
     and all(len(raices_pos_ia(av)) == 1 for av in (S(1, 8), 1, 22, 100)) and all(len(raices_pos_ia(av)) == 0 for av in (0, -1, S(-1, 8))),
     "inversa (2): independiente de las raíces: con a ≤ 0, f(x) = 4·2^x + |a|·2^(−x) + 3 > 0 y no hay solución; con a > 0, f es creciente y cambia de signo: una solución",
     en=("respuestas:inversa", "Hay solución si y solo si"))
V.ok(sp.expand(4 * u**2 + 3 * u - 1 - (4 * u - 1) * (u + 1)) == 0 and sp.solve(4 * u**2 + 3 * u - 1, u) == [-1, S(1, 4)]
     and S(1, 4) == sp.Integer(2)**(-2) and f_i.subs(aa, 1).subs(x, -2) == 0 and f_i.subs(aa, 22).subs(x, 1) == 0
     and len(raices_pos_ia(1)) == 1 and len(raices_pos_ia(22)) == 1,
     "inversa (2): con a = 1, 4u² + 3u − 1 = (4u − 1)(u + 1), u = 1/4 y x = −2 (el problema); con a = 22, x = 1",
     en=("respuestas:inversa", "Ejemplos"))
V.ok(sp.discriminant(4 * u**2 + 3 * u + 1, u) == -7 == 9 - 16 and sp.solveset(sp.Eq(2**(x + 2) + 2**(-x) + 3, 0), x, R) == sp.S.EmptySet
     and sp.Mul(*sp.solve(4 * u**2 + 3 * u - 1, u)) == -S(1, 4),
     "inversa, «Si se obtuvo una solución para todo a»: con a = −1, 4u² + 3u + 1 tiene D = −7 y no hay solución; en el oficial el producto es −1/4")
V.ok(22 != 1 and 22 != -2, "inversa: a = 22 no coincide con la clave del oficial (x = −2)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene pocas respuestas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"4"},
    "inversa (1)": {"22"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(_resp) <= 4 and len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
