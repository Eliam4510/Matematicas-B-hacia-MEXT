"""Contrasta la periodicidad y la evaluación por restos con las raíces explícitas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import casilla_de_algun_oficial, clave_de_algun_oficial  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x = sp.Symbol("x")
divisor = x**2 + x + 1
polinomio = x**10 + x**5 + 3
raices = sp.solve(divisor, x)
resto = sp.rem(polinomio, divisor, x)
valor = [sp.simplify(polinomio.subs(x, w)) for w in raices]
V.clave([resto])
V.confirmar("solucion", "S", resto)


def cubre(condicion, mensaje, *fragmentos, archivo="solucion"):
    V.ok(condicion, mensaje, en=[(archivo, fragmento) for fragmento in fragmentos])


cubre(sp.expand((x - 1) * divisor - (x**3 - 1)) == 0 and all(sp.simplify(w**3) == 1 for w in raices),
      "el factor cúbico se anula en ambas raíces del divisor", r"(\omega - 1)(\omega^2")
cubre(sp.rem(x**10, divisor, x) == x and sp.rem(x**5, divisor, x) == -x - 1 and valor == [2, 2],
      "reducción de ambos exponentes y sustitución en las dos raíces", r"(\omega^3)^3", r"$\omega^5 = \omega^3",
      r"\Ini{S}{= \omega^{10}", "exponentes reducidos", r"$3 = 1 + 2$")
w = (-1 + sp.sqrt(3)*sp.I) / 2
cubre(set(raices) == {w, sp.conjugate(w)} and sp.expand(w**2) == sp.conjugate(w)
      and sp.expand(w**3) == 1 and sp.expand(w**10 + w**5) == -1,
      "raíces conjugadas, cuadrados y cancelación de partes imaginarias", "Comprobación con", "las partes imaginarias son opuestas")
cubre(all(sp.expand(w**n - w**(n % 3)) == 0 for n in range(12))
      and sp.expand(w + w**2) == -1 and w != sp.conjugate(w),
      "los restos 1 y 2 cancelan la parte imaginaria y los restos iguales pueden conservarla",
      r"Si $m = 3q + r$", "Restos $1$ y $2$", "Restos $0$ y $0$")
cociente, resto_calculado = sp.div(polinomio, divisor, x)
cubre(resto_calculado == 2 and sp.expand(polinomio - (divisor*cociente + resto_calculado)) == 0
      and all(sp.rem(x**n, divisor, x) == sp.rem(x**(n % 3), divisor, x) for n in (3, 5, 10)),
      "la división polinómica produce exactamente el resto constante 2", "división con resto", r"P(\omega) = (", r"$x^3 - 1$ es múltiplo",
      r"$P(x) \equiv", r"$P(\omega) = r(\omega) = 2$")
cubre(sp.expand(w**10) == w and sp.expand(w**5) == sp.conjugate(w) and valor == [2, 2],
      "el método directo y el trigonométrico coinciden", r"\omega^3 = 1,\quad", r"\M{\omega + \omega^2 + 3", "fórmula de segundo grado",
      r"\dfrac{20\pi}{3}", r"\dfrac{10\pi}{3}", "las partes imaginarias se cancelan")
V.ok(divisor.subs(x, 1) == 3 and polinomio.subs(x, 1) == 5,
     "la raíz 1 del cúbico no pertenece al divisor y daría el distractor 5")

resultado_g = sp.rem(x**23 + x**16 + 8, divisor, x)
wb_ = sp.conjugate(w)  # la otra solución de x² + x + 1 = 0 (las dos se prueban en cada renglón de las respuestas)
dos = (w, wb_)
cubre(sp.expand((w - 1) * (w**2 + w + 1) - (w**3 - 1)) == 0 and all(sp.expand(r**2 + r + 1) == 0 and sp.expand(r**3) == 1 for r in dos),
      "gemela: (ω − 1)(ω² + ω + 1) = ω³ − 1 = 0, de donde ω³ = 1 (con las dos soluciones)",
      r"\M{(\omega - 1)(\omega^2 + \omega + 1) = \omega^3 - 1 = 0}", archivo="respuestas:gemela")
cubre(23 == 7 * 3 + 2 and all(sp.expand(r**23 - (r**3)**7 * r**2) == 0 and sp.expand(r**23 - r**2) == 0 for r in dos),
      "gemela: ω^23 = (ω³)^7 ω² = ω² (23 = 7·3 + 2)", r"$\omega^{23} = (\omega^3)^7\,\omega^2 = \omega^2$", archivo="respuestas:gemela")
cubre(16 == 5 * 3 + 1 and all(sp.expand(r**16 - (r**3)**5 * r) == 0 and sp.expand(r**16 - r) == 0 for r in dos),
      "gemela: ω^16 = (ω³)^5 ω = ω (16 = 5·3 + 1)", r"$\omega^{16} = (\omega^3)^5\,\omega = \omega$", archivo="respuestas:gemela")
cubre(all(sp.expand(r**23 + r**16 + 8 - (r**2 + r + 8)) == 0 for r in dos),
      "gemela: ω^23 + ω^16 + 8 = ω² + ω + 8 (exponentes reducidos)", r"\Ini{\omega^{23} + \omega^{16} + 8}{= \omega^2 + \omega + 8}",
      archivo="respuestas:gemela")
cubre(all(sp.expand((r**2 + r + 1) + 7 - (r**2 + r + 8)) == 0 and sp.expand(r**2 + r + 1) == 0 for r in dos) and 8 == 1 + 7 and 0 + 7 == 7 == resultado_g,
      "gemela: ω² + ω + 8 = (ω² + ω + 1) + 7 = 0 + 7 = 7 (8 = 1 + 7)", r"\Sig{= (\omega^2 + \omega + 1) + 7 = 0 + 7 = 7}",
      archivo="respuestas:gemela")
medio = sp.Rational(1, 2)
cubre(sp.expand_complex(w) == -medio + sp.sqrt(3) / 2 * sp.I and sp.expand_complex(w**2) == -medio - sp.sqrt(3) / 2 * sp.I
      and sp.expand(w**2 + w) == -1 and -1 + 8 == 7 == resultado_g and sp.expand(wb_**2 + wb_ + 8) == 7,
      "gemela, comprobación con ω = −1/2 + (√3/2)i: ω² = −1/2 − (√3/2)i, ω² + ω + 8 = −1 + 8 = 7 (y lo mismo con la conjugada)",
      r"Comprobación con $\omega = -\dfrac{1}{2} + \dfrac{\sqrt{3}}{2}i$: $\omega^2 = ", archivo="respuestas:gemela")
V.ok(not clave_de_algun_oficial(resultado_g),
     "gemela: la respuesta 7 no es la clave de ningún oficial")
V.ok(23 % 3 == 2 and 16 % 3 == 1 and 10 % 3 == 1 and 5 % 3 == 2 and sp.rem(x**23 + x**16, divisor, x) == -1
     and sp.rem(x**10 + x**5, divisor, x) == -1 and sp.expand(w**23 + w**16) == -1,
     "gemela conserva la propiedad del problema: los exponentes 23 y 16 dejan restos complementarios 2 y 1 (como 10 y 5, restos 1 y 2), "
     "de modo que ω^23 + ω^16 = ω² + ω = −1 sin la constante")
resultado_v = sp.rem(x**14 + 2*x**8 + x**9, divisor, x)
da_, db_, a1_, b1_ = sp.symbols("da db a1 b1", real=True)
cubre(sp.expand((w - 1) * (w**2 + w + 1) - (w**3 - 1)) == 0 and all(sp.expand(r**2 + r + 1) == 0 and sp.expand(r**3) == 1 for r in dos),
      "variación: (ω − 1)(ω² + ω + 1) = ω³ − 1 = 0, de donde ω³ = 1 (con las dos soluciones)",
      r"\M{(\omega - 1)(\omega^2 + \omega + 1) = \omega^3 - 1 = 0}", archivo="respuestas:variacion")
cubre(14 == 4 * 3 + 2 and all(sp.expand(r**14 - (r**3)**4 * r**2) == 0 and sp.expand(r**14 - r**2) == 0 for r in dos),
      "variación: ω^14 = (ω³)^4 ω² = ω² (14 = 4·3 + 2)", r"$\omega^{14} = (\omega^3)^4\,\omega^2 = \omega^2$", archivo="respuestas:variacion")
cubre(8 == 2 * 3 + 2 and all(sp.expand(r**8 - (r**3)**2 * r**2) == 0 and sp.expand(r**8 - r**2) == 0 for r in dos),
      "variación: ω^8 = (ω³)^2 ω² = ω² (8 = 2·3 + 2)", r"$\omega^8 = (\omega^3)^2\,\omega^2 = \omega^2$", archivo="respuestas:variacion")
cubre(9 == 3 * 3 and all(sp.expand(r**9 - (r**3)**3) == 0 and sp.expand(r**9) == 1 for r in dos),
      "variación: ω^9 = (ω³)^3 = 1 (9 = 3·3)", r"$\omega^9 = (\omega^3)^3 = 1$", archivo="respuestas:variacion")
cubre(all(sp.expand(r**14 + 2 * r**8 + r**9 - (r**2 + 2 * r**2 + 1)) == 0 and sp.expand(r**2 + 2 * r**2 + 1 - (3 * r**2 + 1)) == 0 for r in dos),
      "variación: ω^14 + 2ω^8 + ω^9 = ω² + 2ω² + 1 = 3ω² + 1 (restos 2, 2 y 0)",
      r"\M{\omega^{14} + 2\omega^8 + \omega^9 = \omega^2 + 2\omega^2 + 1 = 3\omega^2 + 1}", archivo="respuestas:variacion")
cubre(resultado_v == -2 - 3*x and all(sp.expand(r**2 + r + 1) == 0 and sp.expand(3 * r**2 + 1 - (3 * (-r - 1) + 1)) == 0
                                      and sp.expand(3 * (-r - 1) + 1 - (-2 - 3 * r)) == 0 for r in dos),
      "variación: 3ω² + 1 = 3(−ω − 1) + 1 = −2 − 3ω, es decir, a = −2 y b = −3 (ω² = −ω − 1)",
      r"\M{3\omega^2 + 1 = 3(-\omega - 1) + 1 = -2 - 3\omega}, es decir, $a = -2$ y $b = -3$", archivo="respuestas:variacion")
cubre(sp.expand((a1_ + b1_ * w) - (a1_ + da_ + (b1_ + db_) * w) + (da_ + db_ * w)) == 0,
      "variación: si a + bω = a' + b'ω, pasando todo a un miembro, Δa + Δb ω = 0 con Δa = a − a' y Δb = b − b' (identidad con a, b, a', b' simbólicos)",
      r"Si $a + b\,\omega = a' + b'\,\omega$, con $a$, $b$, $a'$ y $b'$ reales", archivo="respuestas:variacion")
cubre(sp.discriminant(divisor, x) == 1 - 4 == -3 < 0 and all(sp.im(r) != 0 for r in dos),
      "variación: x² + x + 1 tiene discriminante 1 − 4 = −3 < 0, de modo que ω no es real (Im ω ≠ 0) con las dos soluciones",
      r"El discriminante de $x^2 + x + 1$ es $1 - 4 = -3 < 0$", archivo="respuestas:variacion")
cubre(sp.simplify(sp.im(da_ + db_ * w) - db_ * sp.im(w)) == 0 and sp.im(w) != 0 and sp.solve(db_ * sp.im(w), db_) == [0],
      "variación: Im(Δa + Δb ω) = Δb Im ω con Δa y Δb reales, y Δb Im ω = 0 da Δb = 0 porque Im ω ≠ 0",
      r"La parte imaginaria de $\Delta a + \Delta b\,\omega$ es $\Delta b\,\operatorname{Im}\omega = 0$", archivo="respuestas:variacion")
cubre(sp.solve([sp.re(da_ + db_ * w), sp.im(da_ + db_ * w)], [da_, db_], dict=True) == [{da_: 0, db_: 0}]
      and sp.expand((da_ + db_ * w).subs(db_, 0) - da_) == 0,
      "variación: Δa + Δb ω = 0 con Δa y Δb reales solo se cumple con Δa = Δb = 0, de modo que a y b son únicos",
      r"Con $\Delta b = 0$ queda $\Delta a = 0$", archivo="respuestas:variacion")
cubre(sp.expand_complex(-2 - 3 * w) == -sp.Rational(1, 2) - 3 * sp.sqrt(3) / 2 * sp.I
      and sp.expand_complex(3 * w**2 + 1) == -sp.Rational(1, 2) - 3 * sp.sqrt(3) / 2 * sp.I
      and sp.expand(sp.conjugate(-2 - 3 * w) - (-2 - 3 * wb_)) == 0 and sp.expand(-2 - 3 * wb_ - (3 * wb_**2 + 1)) == 0,
      "variación, comprobación con ω = −1/2 + (√3/2)i: −2 − 3ω = −1/2 − (3√3/2)i = 3ω² + 1 (y lo mismo con la conjugada)",
      r"Comprobación con $\omega = -\dfrac{1}{2} + \dfrac{\sqrt{3}}{2}i$: $-2 - 3\omega", archivo="respuestas:variacion")
orden = [n for n in range(1, 15)
         if sp.cos(n*sp.pi/7) == 1 and sp.sin(n*sp.pi/7) == 0]
divisor_14 = sp.cyclotomic_poly(14, x)
suma = sp.rem(x**30 + x**37 + sp.Rational(17, 5), divisor_14, x)
z7 = sp.cos(sp.pi / 7) + sp.I * sp.sin(sp.pi / 7)


def casi_cero(e):
    """Cero numérico con 40 cifras (z^n con cos(π/7) no se simplifica a un entero exacto)."""
    return abs(complex(sp.N(e, 40))) < 1e-30


m_ = sp.Symbol("m", integer=True)
n_ = sp.Symbol("n", positive=True)
cubre(all(casi_cero(z7**n - (sp.cos(n * sp.pi / 7) + sp.I * sp.sin(n * sp.pi / 7))) for n in range(1, 45)),
      "transferencia: De Moivre, z^n = cos(nπ/7) + i sen(nπ/7) (n = 1..44)",
      r"$z^n = \cos\dfrac{n}{7}\pi + i\sin\dfrac{n}{7}\pi$", archivo="respuestas:transferencia")
cubre([n for n in range(1, 85) if casi_cero(z7**n - 1)] == [14, 28, 42, 56, 70, 84]
      and all(casi_cero(sp.cos(n * sp.pi / 7) - 1) and casi_cero(sp.sin(n * sp.pi / 7)) for n in (14, 28, 42))
      and all(not casi_cero(sp.cos(n * sp.pi / 7) - 1) for n in range(1, 85) if n % 14),
      "transferencia: z^n = 1 exige cos(nπ/7) = 1 y sen(nπ/7) = 0 (n = 1..84: solo los múltiplos de 14)",
      r"$z^n = 1$ exige $\cos\dfrac{n}{7}\pi = 1$ y $\sin\dfrac{n}{7}\pi = 0$", archivo="respuestas:transferencia")
cubre(all(casi_cero(sp.cos(2 * sp.pi * m) - 1) and casi_cero(sp.sin(2 * sp.pi * m)) for m in range(-3, 4))
      and all((casi_cero(sp.cos(n * sp.pi / 7) - 1)) == (n % 14 == 0) for n in range(-42, 43))
      and all(not casi_cero(sp.cos(t * sp.pi / 7) - 1) for t in (1, 13, 15, 27, 29)),
      "transferencia: cos(nπ/7) = 1 si y solo si nπ/7 = 2πm con m entero, y entonces sen(nπ/7) = 0 (n = −42..42)",
      r"$\cos\dfrac{n}{7}\pi = 1 \iff \dfrac{n}{7}\pi = 2\pi m$", archivo="respuestas:transferencia")
cubre(sp.solve(sp.Eq(n_ * sp.pi / 7, 2 * sp.pi * m_), n_) == [14 * m_]
      and all(bool(sp.simplify((n * sp.pi / 7) / (2 * sp.pi)).is_integer) == (n % 14 == 0) for n in range(1, 60)),
      "transferencia: nπ/7 = 2πm con m entero equivale a n = 14m (n = 1..59: nπ/7 es múltiplo entero de 2π solo si 14 | n)",
      r"$\dfrac{n}{7}\pi = 2\pi m \iff n = 14m$", archivo="respuestas:transferencia")
cubre(orden == [14] and min(n for n in range(1, 200) if n % 14 == 0) == 14 and 14 * 0 == 0 and 14 * 1 == 14
      and [n for n in range(1, 15) if casi_cero(z7**n - 1)] == [14],
      "transferencia: el menor entero positivo de la forma 14m es 14 (m = 1; con m = 0 sale n = 0)",
      r"El menor entero positivo de la forma $14m$ es $14$, con $m = 1$", archivo="respuestas:transferencia")
cubre(sp.cos(14 * sp.pi / 7) == 1 and sp.sin(14 * sp.pi / 7) == 0 and 14 / 7 == 2 and casi_cero(z7**14 - 1),
      "transferencia, comprobación: z^14 = cos 2π + i sen 2π = 1",
      r"Comprobación: $z^{14} = \cos 2\pi + i\sin 2\pi = 1$", archivo="respuestas:transferencia")
cubre(sp.cos(7 * sp.pi / 7) == -1 and sp.sin(7 * sp.pi / 7) == 0 and casi_cero(z7**7 + 1) and sp.rem(x**7, divisor_14, x) == -1,
      "transferencia: z^7 = cos π + i sen π = −1 (7π/7 = π)",
      r"$z^7 = \cos\pi + i\sin\pi = -1$", archivo="respuestas:transferencia")
cubre(37 == 30 + 7 and casi_cero(z7**37 - z7**30 * z7**7) and casi_cero(z7**37 + z7**30) and not casi_cero(z7**30),
      "transferencia: z^37 = z^30 z^7 = −z^30 (37 = 30 + 7), con z^30 ≠ 0",
      r"$z^{37} = z^{30}\,z^7 = -z^{30}$", archivo="respuestas:transferencia")
cubre(casi_cero(z7**30 + z7**37) and sp.rem(x**30 + x**37, divisor_14, x) == 0,
      "transferencia: z^30 + z^37 = z^30 − z^30 = 0",
      r"$z^{30} + z^{37} = z^{30} - z^{30} = 0$", archivo="respuestas:transferencia")
cubre(suma == sp.Rational(17, 5) and 0 + sp.Rational(17, 5) == sp.Rational(17, 5)
      and casi_cero(z7**30 + z7**37 + sp.Rational(17, 5) - sp.Rational(17, 5))
      and all(not casilla_de_algun_oficial(valor) for valor in (14, suma)),
      "transferencia: z^30 + z^37 + 17/5 = 0 + 17/5 = 17/5; las respuestas 14 y 17/5 no son casilla de ningún oficial",
      r"$z^{30} + z^{37} + \dfrac{17}{5} = 0 + \dfrac{17}{5} = \dfrac{17}{5}$", archivo="respuestas:transferencia")

# =============================================================================================
# Prácticas adicionales: d (combinada) y f (números con intención)
# =============================================================================================
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
plan = {f["id"]: int(f["orden_global"]) for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "plan.csv")}


def coincide_con_alguna_clave(valores):
    """Id del oficial cuya clave (casilla por casilla) coincide con valores, o None."""
    for fila in probs.values():
        claves = [s.strip() for s in fila["clave"].split(" | ")]
        if len(claves) == len(valores) and all(V._coincide(v, o) for v, o in zip(valores, claves)):
            return fila["id"]
    return None


wb = sp.conjugate(w)  # la otra solución de la ecuación


def pn(n):
    return x**(2 * n) + x**n + 1


# ---- d (combinada: CPX.OPER + ALG.RESTO): x^(2n) + x^n + 1 es divisible entre x² + x + 1 si y solo si 3 ∤ n
cubre(plan["ALG.RESTO"] < plan["B2009-1-1"] and plan["CPX.OPER"] <= plan["B2009-1-1"],
      "combinada: ALG.RESTO (día 2.1) es un sub-tema de un día anterior a B2009-1-1 (día 7.3); CPX.OPER es su herramienta", archivo="respuestas:combinada")
cubre(sp.discriminant(divisor, x) == -3 and w != wb and sp.expand(divisor - (x - w) * (x - wb)) == 0 and set(raices) == {w, wb},
      "combinada: x² + x + 1 tiene discriminante −3 < 0 y dos raíces complejas conjugadas distintas, ω y ω̄",
      r"(1) $D(x) = x^2 + x + 1$ tiene discriminante", archivo="respuestas:combinada")
cociente_resto = {n: sp.div(pn(n), divisor, x) for n in range(1, 13)}
cubre(all(sp.expand(pn(n) - (divisor * q_ + r_)) == 0 and sp.degree(r_, x) < 2 for n, (q_, r_) in cociente_resto.items()),
      "combinada: P_n = D·Q + R con R de grado menor que 2 (n = 1..12)", r"$P_n = D\,Q + R$", archivo="respuestas:combinada")
cubre(all(sp.simplify(pn(n).subs(x, r) - cociente_resto[n][1].subs(x, r)) == 0 for n in range(1, 13) for r in (w, wb)),
      "combinada: P_n(ω) = R(ω) y P_n(ω̄) = R(ω̄), porque D(ω) = D(ω̄) = 0 (n = 1..12)",
      r"$P_n(\omega) = a\omega + b$ y $P_n(\bar\omega)", archivo="respuestas:combinada")
a_, b_ = sp.symbols("a b")
cubre(sp.solve([a_ * w + b_, a_ * wb + b_], [a_, b_], dict=True) == [{a_: 0, b_: 0}] and w - wb != 0
      and all((sp.rem(pn(n), divisor, x) == 0) == (sp.simplify(pn(n).subs(x, w)) == 0 and sp.simplify(pn(n).subs(x, wb)) == 0)
              for n in range(1, 25)),
      "combinada: D | P_n ⇔ R = 0 ⇔ P_n(ω) = P_n(ω̄) = 0 (a(ω − ω̄) = 0 da a = 0 y b = 0; comprobado con n = 1..24)",
      r"$D \mid P_n \iff R = 0 \iff P_n(\omega) = P_n(\bar\omega) = 0$", archivo="respuestas:combinada")
cubre(all(sp.simplify(pn(n).subs(x, wb) - sp.conjugate(pn(n).subs(x, w))) == 0 for n in range(1, 25)),
      "combinada: P_n tiene coeficientes reales, de modo que P_n(ω̄) = conjugado de P_n(ω) (n = 1..24)",
      r"$P_n$ tiene coeficientes reales", archivo="respuestas:combinada")
cubre(sp.expand((w - 1) * (w**2 + w + 1) - (w**3 - 1)) == 0 and sp.expand(w**3) == 1 and sp.expand(w**2 + w + 1) == 0,
      "combinada: (ω − 1)(ω² + ω + 1) = ω³ − 1 = 0, de donde ω³ = 1",
      r"\M{(\omega - 1)(\omega^2 + \omega + 1) = \omega^3 - 1 = 0}", archivo="respuestas:combinada")


def valor_pn(n):
    return sp.simplify(sp.expand_complex(pn(n).subs(x, w)))


cubre(all(sp.expand(w**(3 * q_)) == 1 and sp.expand(w**(2 * 3 * q_)) == 1 and valor_pn(3 * q_) == 3 for q_ in range(1, 9)),
      "combinada: n = 3q: ω^n = (ω³)^q = 1, ω^(2n) = 1 y P_n(ω) = 1 + 1 + 1 = 3 ≠ 0 (q = 1..8)",
      r"$n = 3q$: $\omega^n = (\omega^3)^q = 1$", archivo="respuestas:combinada")
cubre(all(sp.expand(w**(3 * q_ + 1) - w) == 0 and sp.expand(w**(6 * q_ + 2) - w**2) == 0 and 6 * q_ + 2 == 3 * (2 * q_) + 2
          and valor_pn(3 * q_ + 1) == 0 for q_ in range(0, 9)) and sp.expand(w**2 + w + 1) == 0,
      "combinada: n = 3q + 1: ω^n = ω, ω^(2n) = ω^(6q+2) = ω² y P_n(ω) = ω² + ω + 1 = 0 (q = 0..8)",
      r"$n = 3q + 1$: $\omega^n = \omega$", archivo="respuestas:combinada")
cubre(all(sp.expand(w**(3 * q_ + 2) - w**2) == 0 and sp.expand(w**(6 * q_ + 4) - w) == 0 and 6 * q_ + 4 == 3 * (2 * q_ + 1) + 1
          and valor_pn(3 * q_ + 2) == 0 for q_ in range(0, 9)) and sp.expand(w + w**2 + 1) == 0,
      "combinada: n = 3q + 2: ω^n = ω², ω^(2n) = ω^(6q+4) = ω y P_n(ω) = ω + ω² + 1 = 0 (q = 0..8)",
      r"$n = 3q + 2$: $\omega^n = \omega^2$", archivo="respuestas:combinada")
divisibles = {n for n in range(1, 61) if sp.rem(pn(n), divisor, x) == 0}
cubre(divisibles == {n for n in range(1, 61) if n % 3 != 0} and all(sp.rem(pn(n), divisor, x) == 3 for n in range(3, 61, 3)),
      "combinada (1): D | P_n si y solo si 3 no divide a n (división con resto, n = 1..60); con n múltiplo de 3 el resto es 3",
      r"\M{D \mid P_n \iff n \text{ no es múltiplo de } 3}", archivo="respuestas:combinada")
cubre(pn(1) == divisor and sp.expand(pn(2) - divisor * (x**2 - x + 1)) == 0 and sp.rem(pn(3), divisor, x) == 3
      and sp.rem(x**3, divisor, x) == 1 and sp.rem(x**6 + x**3 + 1, divisor, x) == 3,
      "combinada, comprobación: P_1 = D, P_2 = D·(x² − x + 1) y P_3 deja resto 3 entre D (x³ ≡ 1)",
      r"Comprobación: $P_1 = x^2 + x + 1 = D$", archivo="respuestas:combinada")
cuenta_cb = sum(1 for n in range(1, 101) if sp.rem(pn(n), divisor, x) == 0)
multiplos = sum(1 for n in range(1, 101) if n % 3 == 0)
cubre(cuenta_cb == 67 and multiplos == 33 and 3 * 33 == 99 <= 100 < 102 == 3 * 34 and 100 - 33 == 67,
      "combinada (2): entre 1 y 100 hay 33 múltiplos de 3 y 100 − 33 = 67 valores de n con P_n divisible entre x² + x + 1 (recuento directo con restos)",
      r"(2) Entre $1$ y $100$ hay $33$ múltiplos de $3$", archivo="respuestas:combinada")
V.ok(multiplos == 33 and cuenta_cb != 33 and all(sp.rem(pn(n), divisor, x) == 3 for n in range(3, 100, 3)),
     "combinada, «Si se obtuvo 33»: son los múltiplos de 3, justo los n para los que el resto es 3 y P_n no es divisible")
V.ok(not clave_de_algun_oficial(cuenta_cb) and not casilla_de_algun_oficial(cuenta_cb) and coincide_con_alguna_clave([cuenta_cb]) is None,
     "combinada: la respuesta 67 no coincide con la clave ni con ninguna casilla de ningún oficial")

# ---- f (números con intención): ω^a + ω^b es real ⇔ los restos de a y b entre 3 son (0, 0) o {1, 2}
E_ = sp.expand(w**31 + w**20 + 4)
F_ = sp.expand(w**31 + w**25 + 4)
cubre(all(sp.expand(w**(3 * q_ + r_) - w**r_) == 0 for q_ in range(0, 10) for r_ in range(3)) and sp.expand(w**3) == 1,
      "intención: ω³ = 1, de modo que ω^(3q + r) = ω^r (q = 0..9, r = 0, 1, 2)",
      r"(1) $\omega^3 = 1$ (se multiplica la ecuación por $\omega - 1$)", archivo="respuestas:intencion")
cubre(31 == 3 * 10 + 1 and 20 == 3 * 6 + 2 and 25 == 3 * 8 + 1 and sp.expand(w**31 - w) == 0 and sp.expand(w**20 - w**2) == 0
      and sp.expand(w**25 - w) == 0,
      "intención: 31 = 3·10 + 1, 20 = 3·6 + 2 y 25 = 3·8 + 1, de modo que ω^31 = ω, ω^20 = ω² y ω^25 = ω",
      r"$31 = 3 \cdot 10 + 1$", archivo="respuestas:intencion")
cubre(sp.expand(w + w**2 + 4 - (w**31 + w**20 + 4)) == 0 and sp.expand(w**2 + w + 1) == 0 and 4 == 1 + 3 and 0 + 3 == 3 and E_ == 3,
      "intención: E = ω + ω² + 4 = (ω² + ω + 1) + 3 = 0 + 3 = 3",
      r"\Ini{E}{= \omega + \omega^2 + 4}", r"\Sig{= (\omega^2 + \omega + 1) + 3 = 0 + 3 = 3}", archivo="respuestas:intencion")
cubre(sp.expand(w + w + 4 - (w**31 + w**25 + 4)) == 0 and F_ == 4 + 2 * w and sp.im(w) != 0,
      "intención: F = ω + ω + 4 = 4 + 2ω (restos 1 y 1; u = 4 y v = 2 son únicos porque ω no es real)",
      r"\Ini{F}{= \omega + \omega + 4 = 4 + 2\omega}", archivo="respuestas:intencion")
cubre(all(sp.expand(sp.conjugate(w**a_ + w**b_) - (wb**a_ + wb**b_)) == 0 for a_ in range(1, 13) for b_ in range(1, 13))
      and all((sp.expand(w**a_ + w**b_ - (wb**a_ + wb**b_)) == 0) == (sp.im(sp.expand_complex(w**a_ + w**b_)) == 0)
              for a_ in range(1, 13) for b_ in range(1, 13)),
      "intención (2): el valor con ω̄ es el conjugado del valor con ω, y los dos coinciden si y solo si ω^a + ω^b es real (a, b = 1..12)",
      r"(2) Con la otra solución, $\bar\omega$", archivo="respuestas:intencion")
cubre(sp.expand(w - (sp.cos(2 * sp.pi / 3) + sp.I * sp.sin(2 * sp.pi / 3))) == 0 and sp.expand_complex(w) == -sp.Rational(1, 2) + sp.sqrt(3) / 2 * sp.I
      and sp.expand(w**2 + w + 1) == 0,
      "intención: ω = cos 2π/3 + i sen 2π/3 = −1/2 + (√3/2)i, solución de x² + x + 1 = 0",
      r"$\omega = \cos\dfrac{2\pi}{3} + i\sin\dfrac{2\pi}{3}", archivo="respuestas:intencion")
cubre(sp.expand_complex(w**2) == -sp.Rational(1, 2) - sp.sqrt(3) / 2 * sp.I and sp.expand(w**2 - (sp.cos(4 * sp.pi / 3) + sp.I * sp.sin(4 * sp.pi / 3))) == 0
      and sp.expand(w**2 - wb) == 0,
      "intención: ω² = cos 4π/3 + i sen 4π/3 = −1/2 − (√3/2)i = ω̄",
      r"$\omega^2 = \cos\dfrac{4\pi}{3} + i\sin\dfrac{4\pi}{3}", archivo="respuestas:intencion")
im_r = [sp.im(sp.expand_complex(w**r_)) for r_ in range(3)]
cubre(im_r == [0, sp.sqrt(3) / 2, -sp.sqrt(3) / 2],
      "intención: partes imaginarias de ω⁰, ω¹ y ω²: 0, √3/2 y −√3/2",
      r"Partes imaginarias de $\omega^r$, con $r = 0, 1, 2$", archivo="respuestas:intencion")
pares = [(r_, s_) for r_ in range(3) for s_ in range(r_, 3)]
sumas_im = {p: im_r[p[0]] + im_r[p[1]] for p in pares}
cubre([p for p in pares if sumas_im[p] == 0] == [(0, 0), (1, 2)]
      and sorted(abs(v) for p, v in sumas_im.items() if p not in ((0, 0), (1, 2))) == sorted([sp.sqrt(3) / 2, sp.sqrt(3) / 2, sp.sqrt(3), sp.sqrt(3)]),
      "intención: de las seis parejas (r, s), la suma de partes imaginarias solo se anula con (0, 0) y (1, 2); las otras cuatro valen ±√3/2 o ±√3",
      r"La suma de dos de esos tres números es nula solo", archivo="respuestas:intencion")
cubre(all((sp.im(sp.expand_complex(w**a_ + w**b_)) == 0) == (tuple(sorted((a_ % 3, b_ % 3))) in ((0, 0), (1, 2)))
          for a_ in range(1, 31) for b_ in range(1, 31)),
      "intención (2): ω^a + ω^b es real si y solo si los restos (r, s) de a y b entre 3 son (0, 0) o (1, 2) (a, b = 1..30)",
      r"\M{\omega^a + \omega^b \text{ es real} \iff", archivo="respuestas:intencion")
cubre(sp.expand(w**0 + w**0) == 2 and sp.expand(w + w**2) == -1 and 1 + 1 == 2,
      "intención (2): valores reales: con (0, 0), 1 + 1 = 2; con (1, 2), ω + ω² = −1",
      r"Valores: con $(0, 0)$, $1 + 1 = 2$", archivo="respuestas:intencion")
cubre(10 % 3 == 1 and 5 % 3 == 2 and sp.expand(w**10 + w**5) == -1 and sp.expand(w**10 + w**5) == sp.expand(wb**10 + wb**5)
      and F_ - 4 == 2 * w and F_ != sp.expand(wb**31 + wb**25 + 4) and E_ == sp.expand(wb**31 + wb**20 + 4) == 3,
      "intención: la propiedad del problema (restos 1 y 2 de 10 y 5): ω^10 + ω^5 = −1 es real y no depende de la solución; "
      "con restos 1 y 1, F − 4 = 2ω cambia con la solución, y E vale 3 con las dos",
      r"La propiedad que aprovecha el problema es que los restos de $10$ y $5$", archivo="respuestas:intencion")
V.ok(F_ != 3 and sp.expand(F_ - 4 - 2 * w) == 0 and 25 % 3 == 1 and sp.expand(w + w**2 + 4) == 3 and sp.expand(w + w + 4) != 3,
     "intención, «Si se obtuvo F = 3»: es ω + ω² + 4, que exige restos 1 y 2; 25 deja resto 1 y F = 4 + 2ω ≠ 3")
V.ok(all((sp.im(sp.expand_complex(w**a_ + w**b_)) != 0) for a_, b_ in ((31, 25), (10, 4), (22, 7), (16, 7)))
     and sp.im(sp.expand_complex(w**31 + w**20)) == 0,
     "intención: el contraejemplo no cumple la propiedad: restos iguales (31, 25), (10, 4), (22, 7), (16, 7) dan 2ω o 2ω², no reales; "
     "la pareja de la propiedad (31, 20), restos 1 y 2, sí da un real")
V.ok(not clave_de_algun_oficial(E_) and not clave_de_algun_oficial(F_) and coincide_con_alguna_clave([E_, F_]) is None
     and coincide_con_alguna_clave([E_]) is None and coincide_con_alguna_clave([F_]) is None,
     "intención: las respuestas E = 3 y F = 4 + 2ω no coinciden con la clave de ningún oficial")
V.fin()
