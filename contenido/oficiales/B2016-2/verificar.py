"""Verificación de MEXT 2016 · Sección 2 (B2016-2).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola;
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
r, t, th, u, k, h = V.simbolos("r t theta u k h")
rp = sp.Symbol("rp", positive=True)   # r > 0 para las raíces de cuadrados
x, y, z = V.simbolos("x y z")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
s = sp.sqrt(r**2 - t**2)

# (1) Sección por x = t: región {(y, z): 0 <= z <= y, y^2 <= r^2 - t^2}
# Comprobación independiente: se integra en z y en y (y >= 0 forzado por 0 <= z <= y).
S_t = sp.integrate(sp.integrate(1, (z, 0, y)), (y, 0, s))
V.confirmar("solucion", "s", s)
V.confirmar("solucion", "S", S_t)
V.ok(sp.simplify(S_t - (r**2 - t**2) / 2) == 0 and sp.simplify(R(1, 2) * s * s - S_t) == 0,
     "(1): S(t) = ∫_0^s ∫_0^y dz dy = s²/2 = (r² - t²)/2 (triángulo rectángulo isósceles de catetos s)",
     en=[("solucion", r"\Ini{S(t)}{= \dfrac{1}{2}\,s \cdot s"),
         ("solucion", "La sección es el conjunto de los $(y, z)$")])
# la desigualdad implícita y >= 0: sin y >= 0 el intervalo de z es vacío
V.ok(all(not (0 <= zz <= yy) for yy in (-3, -1, -R(1, 10)) for zz in (-3, -1, 0, R(1, 2), 2)),
     "(1): con y < 0 no hay z que cumpla 0 <= z <= y (se prueba una malla de valores y < 0)",
     en=("solucion", "Los puntos de $\\mathrm{C}$ cumplen"))
V.ok(sp.simplify(r**2 - t**2) == s**2 and (r**2 - t**2).subs({r: 1, t: R(3, 5)}) == R(16, 25)
     and s.subs({r: 1, t: R(3, 5)}) == R(4, 5),
     "(1): s² = r² - t² (sin raíz); con r = 1 y t = 3/5 es s = 4/5 (figura)",
     en=("solucion", "En el plano $x = t$, con $-r \\le t \\le r$"))
V.ok(S_t.subs(t, r) == 0 and S_t.subs(t, -r) == 0,
     "(1): S(±r) = 0",
     en=("solucion", "Comprobación: $S(\\pm r) = 0$"))

# (2) Volumen por secciones
V_sec = sp.integrate(S_t, (t, -r, r))
V.confirmar("solucion", "V", V_sec)
V.ok(V_sec == 2 * r**3 / 3
     and sp.integrate(S_t, (t, 0, r)) * 2 == V_sec
     and sp.simplify(sp.integrate((r**2 - t**2) / 2, (t, -r, r)) - sp.integrate(r**2 - t**2, (t, 0, r))) == 0
     and sp.simplify(sp.integrate(r**2 - t**2, (t, 0, r)) - 2 * r**3 / 3) == 0,
     "(2): V = ∫_{-r}^{r} (r² - t²)/2 dt = ∫_0^r (r² - t²) dt = 2r³/3",
     en=[("solucion", r"\Ini{V}{= \int_{-r}^{r} \dfrac{1}{2}(r^2 - t^2)\,dt"),
         ("solucion", r"\Sig{= \left[r^2 t - \dfrac{t^3}{3}\right]_0^r")])
V.ok(sp.simplify(sp.integrate(r**2 - t**2, (t, 0, r)) - (r**3 - r**3 / 3)) == 0
     and sp.diff(r**2 * t - t**3 / 3, t) == r**2 - t**2,
     "(2): primitiva r² t - t³/3 de r² - t² (derivada comprobada)",
     en=("solucion", "primitiva respecto de $t$"))
V.ok(sp.simplify(S_t.subs(t, 0)) == r**2 / 2 and S_t.subs(t, r) == 0
     and all(0 <= float(S_t.subs({r: 1, t: tt})) <= 0.5 for tt in (-1, -R(1, 2), 0, R(3, 5), 1))
     and all(0 <= float(V_sec.subs(r, rr)) <= rr**3 for rr in (1, 2, 3)) and 2 * r * (r**2 / 2) == r**3,
     "(2): 0 <= S <= r²/2, intervalo de longitud 2r: 0 <= V <= r³ y 2r³/3 lo cumple",
     en=("solucion", "Comprobación: $0 \\le S(t) \\le"))
V.ok(sp.solve_univariate_inequality(x**2 <= rp**2, x, relational=False) == sp.Interval(-rp, rp)
     and sp.integrate(1, (x, -rp, rp)) == 2 * rp,
     "(2): x² <= r² da -r <= x <= r (intervalo de longitud 2r)",
     en=("solucion", "Como $x^2 \\le r^2$"))
V.ok(sp.simplify(sp.integrate(S_t, (t, -r, r)) - V_sec) == 0,
     "(2): V = ∫ S(t) dt",
     en=("solucion", r"\M{V = \int_{-r}^{r} S(t)\,dt}"))

# (3) a y b
a_arc = r * th
b_alt = r * sp.sin(th)
V.confirmar("solucion", "a", a_arc)
V.confirmar("solucion", "b", b_alt)
# arco: longitud = ∫_0^θ |(-r sin φ, r cos φ)| dφ
phi = sp.Symbol("phi", real=True)
long_arco = sp.integrate(sp.sqrt(sp.simplify((-rp * sp.sin(phi))**2 + (rp * sp.cos(phi))**2)), (phi, 0, th))
V.ok(sp.simplify(long_arco - rp * th) == 0,
     "(3): longitud del arco de la base de (r, 0, 0) a P = ∫_0^θ r dφ = rθ",
     en=("solucion", "Los puntos de la circunferencia de la base"))
V.ok(sp.simplify(b_alt - (r * sp.sin(th) - 0)) == 0 and all(float(sp.sin(q)) >= 0 for q in (0, 1, 2, 3, sp.pi)),
     "(3): b = (r sin θ) - 0 = r sin θ y sin θ >= 0 en [0, π]",
     en=("solucion", "Sobre $\\mathrm{P}$, el sólido llega hasta el plano"))

# (4) Área lateral por desarrollo: ∫ b da = ∫ r b(θ) dθ; se contrasta con la integral de superficie |r_θ × r_z|
rho, zz = V.simbolos("rho zz")
sup = sp.Matrix([rp * sp.cos(phi), rp * sp.sin(phi), zz])
rv = sup.diff(phi).cross(sup.diff(zz))
elem = sp.simplify(sp.sqrt(sp.simplify(rv.dot(rv))))
A_sup = sp.integrate(sp.integrate(rp, (zz, 0, rp * sp.sin(phi))), (phi, 0, sp.pi))
V.ok(sp.simplify(elem - rp) == 0 and sp.simplify(A_sup - 2 * rp**2) == 0,
     "(4): |r_φ × r_z| = r y ∬ r dz dφ = ∫_0^π r · r sin φ dφ = 2r² (integral de superficie independiente)",
     en=("solucion", "La cara lateral es la parte de"))
A_des = sp.integrate(r * sp.sin(phi / 1) * r, (phi, 0, sp.pi))
a_ = sp.Symbol("a_", real=True)
A_a = sp.integrate(r * sp.sin(a_ / r), (a_, 0, sp.pi * r))
V.confirmar("solucion", "A", A_a)
V.ok(sp.simplify(A_a - 2 * r**2) == 0 and sp.simplify(A_des - 2 * r**2) == 0
     and sp.simplify(A_a - sp.integrate(r * sp.sin(phi) * r, (phi, 0, sp.pi))) == 0,
     "(4): ∫_0^{πr} r sin(a/r) da = ∫_0^π r sin θ · r dθ = r² [-cos θ]_0^π = 2r² (cambio a = rθ)",
     en=[("solucion", r"\Ini{A}{= \int_0^{\pi r} b\,da}"),
         ("solucion", r"\Sig{= \int_0^{\pi} r\sin\theta \cdot r\,d\theta}"),
         ("solucion", r"\Sig{= r^2\bigl[-\cos\theta\bigr]_0^{\pi}")])
V.ok(2 < sp.N(sp.pi) and sp.simplify(A_a / (sp.pi * r**2)) == 2 / sp.pi,
     "(4): 2r² < πr² (el desarrollo cabe en el rectángulo πr × r)",
     en=("solucion", "Comprobación: $2r^2$ es una longitud al cuadrado"))

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
# Generalización: plano z = k y (k > 0)
S_k = sp.integrate(sp.integrate(1, (z, 0, k * y)), (y, 0, s))
V_k = sp.integrate(S_k, (t, -r, r))
A_k = sp.integrate(sp.integrate(rp, (zz, 0, k * rp * sp.sin(phi))), (phi, 0, sp.pi))
h_k = k * r
V.ok(sp.simplify(S_k - k * (r**2 - t**2) / 2) == 0 and sp.simplify(R(1, 2) * s * k * s - S_k) == 0,
     "Generalización: S(t) = (1/2) s · k s = k (r² - t²)/2",
     en=("solucion", r"La sección es el triángulo de vértices $(0, 0)$, $(s, 0)$ y $(s, k\,s)$"))
V.ok(sp.simplify(V_k - k * 2 * r**3 / 3) == 0,
     "Generalización: V = ∫ k (r² - t²)/2 dt = k · 2r³/3",
     en=("solucion", r"\Ini{V}{= \int_{-r}^{r} \dfrac{k}{2}(r^2 - t^2)\,dt"))
V.ok(sp.simplify(A_k - 2 * k * rp**2) == 0
     and sp.simplify(sp.integrate(rp * k * rp * sp.sin(phi), (phi, 0, sp.pi)) - 2 * k * rp**2) == 0,
     "Generalización: b = k r sin θ y A = ∫_0^π r · k r sin θ dθ = 2k r² (integral de superficie independiente)",
     en=("solucion", r"La altura sobre $\mathrm{P}$ es $b = k\,r\sin\theta$"))
# fórmulas de la cuña en función de h = k r: V = (2/3) r² h, A = 2 r h; el problema es h = r (k = 1)
V.ok(sp.simplify(V_k - R(2, 3) * r**2 * h_k) == 0 and sp.simplify(A_k.subs(rp, r) - 2 * r * h_k) == 0
     and sp.simplify(V_k.subs(k, 1) - 2 * r**3 / 3) == 0 and sp.simplify(A_k.subs({rp: r, k: 1}) - 2 * r**2) == 0
     and sp.simplify(sp.integrate(sp.integrate(1, (z, 0, k * y)), (y, 0, r)).subs(k, 1)) == r**2 / 2,
     "cuña: con h = k r, V = (2/3) r² h y A = 2 r h; el problema es h = r (k = 1)",
     en=[("solucion", r"Para la cuña de un semicilindro de radio $r$"),
         ("solucion", r"Aquí el plano $z = y$ alcanza $h = r$")])
# La altura h es la del plano sobre el punto (0, r): z = k y = k r
V.ok(sp.simplify((k * y).subs(y, r) - h_k) == 0,
     "cuña: la altura del plano z = k y sobre el punto (0, r, 0) es h = k r")

# La matemática detrás: cortar por planos y = u
V_y = sp.integrate(2 * u * sp.sqrt(rp**2 - u**2), (u, 0, rp))
prim = -R(2, 3) * (rp**2 - u**2) ** R(3, 2)
V.ok(sp.simplify(V_y - 2 * rp**3 / 3) == 0 and sp.simplify(sp.diff(prim, u) - 2 * u * sp.sqrt(rp**2 - u**2)) == 0
     and sp.simplify(prim.subs(u, rp) - prim.subs(u, 0) - 2 * rp**3 / 3) == 0,
     "Discusión: cortando por y = u, sección rectangular 2√(r² - u²) · u e ∫_0^r 2u√(r² - u²) du = 2r³/3 (= (2))",
     en=[("solucion", r"\Ini{V}{= \int_0^r 2u\sqrt{r^2 - u^2}\,du"),
         ("solucion", r"\Sig{= 0 + \dfrac{2}{3}\,r^3")])
# sección por y = u: x en [-√(r²-u²), √(r²-u²)], z en [0, u]  -> rectángulo de lados 2√(r²-u²) y u
sec_y = sp.integrate(sp.integrate(1, (z, 0, u)), (x, -sp.sqrt(rp**2 - u**2), sp.sqrt(rp**2 - u**2)))
V.ok(sp.simplify(sec_y - 2 * u * sp.sqrt(rp**2 - u**2)) == 0,
     "Discusión: sección por y = u es el rectángulo de lados 2√(r² - u²) y u")
# sección por z = u: segmento circular; su área no es polinómica (contiene arcsin)
seg = sp.integrate(sp.sqrt(rp**2 - x**2) - u, (x, -sp.sqrt(rp**2 - u**2), sp.sqrt(rp**2 - u**2)))
V.ok(seg.has(sp.asin) or seg.has(sp.atan) or seg.has(sp.acos),
     "Discusión: la sección por z = u es un segmento circular y su área contiene una función trigonométrica inversa")
base_recta = sp.Matrix([1, 0, 0])
lado_oblicuo = sp.Matrix([sp.sqrt(3)/2, 0, R(1, 2)])
V.ok(base_recta.norm() == lado_oblicuo.norm() == 1
     and base_recta.dot(lado_oblicuo) == sp.cos(sp.pi/6)
     and base_recta.cross(lado_oblicuo).norm() == R(1, 2),
     "pared oblicua: dos lados de longitud 1 a 30° producen un área de 1/2")

# el desarrollo: ds = r dθ y el factor r (Regla 2): sin el factor r el resultado sería 2 (no 2r²)
V.ok(sp.integrate(r * sp.sin(th) * 1, (th, 0, sp.pi)) == 2 * r != 2 * r**2,
     "Regla 2: sin el factor r de ds = r dθ se obtendría 2r, que no es un área")

# Método directo: con el plano z = y + r (no pasa por un diámetro) la fórmula de la cuña no se cumple
S_c = sp.integrate(sp.integrate(1, (z, 0, y + rp)), (y, -sp.sqrt(rp**2 - t**2), sp.sqrt(rp**2 - t**2)))
V_c = sp.integrate(S_c, (t, -rp, rp))
h_c = 2 * rp                      # altura máxima del plano z = y + r sobre la circunferencia
V.ok(sp.simplify(V_c - sp.pi * rp**3) == 0 and sp.simplify(V_c - R(2, 3) * rp**2 * h_c) != 0
     and not sp.simplify(S_c - (rp**2 - t**2) / 2 * 2) == 0,
     "Método general: con 0 <= z <= y + r la fórmula (2/3) r² h no se cumple (h = 2r) y la sección no es un triángulo")

# Trampa: sección falsa con y en [-s, s]
S_falsa = R(1, 2) * (2 * s) * s
V_falsa = sp.integrate(r**2 - t**2, (t, -r, r))
V.ok(sp.simplify(S_falsa - (r**2 - t**2)) == 0 and sp.simplify(V_falsa - R(4, 3) * r**3) == 0
     and sp.simplify(S_falsa - 2 * S_t) == 0,
     "Trampa: la sección falsa vale r² - t² (el doble de la correcta) y da V = 4r³/3")
V.ok(sp.simplify(S_t.subs(t, 0) - r**2 / 2) == 0 and sp.simplify(S_falsa.subs(t, 0) - r**2) == 0,
     "Trampa: en t = 0 la sección verdadera vale r²/2 (mitad del cuadrado [0, r]²) y la falsa r² (el cuadrado entero)")
# la sección en t = 0 está en el cuadrado [0, r]²: 0 <= z <= y <= r
V.ok(sp.integrate(sp.integrate(1, (z, 0, y)), (y, 0, r)) == r**2 / 2,
     "Trampa: área de {0 <= z <= y <= r} = r²/2")

# =============================================================================================
# 3. Prácticas (respuestas.tex y practica.tex)
# =============================================================================================
import numpy as np  # noqa: E402

rng = np.random.default_rng(2016)
N_MC = 1_500_000


def montecarlo(dentro, caja, valor=1.0):
    """Volumen por Monte Carlo (r = 1) de la región `dentro(x, y, z)` dentro de `caja` = [(a, b)] * 3."""
    (x0, x1), (y0, y1), (z0, z1) = caja
    px = rng.uniform(x0, x1, N_MC)
    py = rng.uniform(y0, y1, N_MC)
    pz = rng.uniform(z0, z1, N_MC)
    frac = dentro(px, py, pz).mean()
    return frac * (x1 - x0) * (y1 - y0) * (z1 - z0)


# Comprobación independiente de V (Monte Carlo con r = 1) del oficial y de las tres prácticas
mc_of = montecarlo(lambda X, Y, Z: (X**2 + Y**2 <= 1) & (Z >= 0) & (Z <= Y), [(-1, 1), (-1, 1), (0, 1)])
V.ok(abs(mc_of - 2 / 3) < 0.01,
     f"Monte Carlo (r = 1): V(C) = {mc_of:.4f} ≈ 2/3")

# ---- Gemela: 0 <= z <= x, radio 5; las secciones por y = t son isósceles.
radio_g = 5
cateto_g = sp.sqrt(radio_g**2 - t**2)
S_g = sp.integrate(sp.integrate(1, (z, 0, x)), (x, 0, cateto_g))
V_g = sp.integrate(S_g, (t, -radio_g, radio_g))
b_g = radio_g * sp.sin(th)
A_g = sp.integrate(sp.integrate(radio_g, (zz, 0, b_g)), (th, 0, sp.pi))
# Integración en el orden inverso: a cada x >= 0 corresponde una cuerda en y.
V_g_otro = sp.integrate(2*x*sp.sqrt(radio_g**2-x**2), (x, 0, radio_g))
for nombre, valor in {"S": S_g, "V": V_g, "b": b_g, "A": A_g}.items():
    V.confirmar("respuestas:gemela", nombre, valor)
V.ok(sp.simplify(S_g - (25-t**2)/2) == 0 and V_g == V_g_otro == R(250, 3)
     and sp.solveset(x >= 0, x, sp.S.Reals) == sp.Interval(0, sp.oo),
     "gemela: área (25−t²)/2 y volumen 250/3 por dos órdenes de integración",
     en=[("respuestas:gemela", r"(1) Para que $0\le z\le x$"),
         ("respuestas:gemela", "triángulo rectángulo isósceles de área"),
         ("respuestas:gemela", r"\dfrac{250}{3}")])
P_g = sp.Matrix([radio_g*sp.sin(th), -radio_g*sp.cos(th)])
V.ok(sp.trigsimp(P_g.dot(P_g)) == 25 and P_g[0] == 5*sp.sin(th)
     and sp.trigsimp(P_g.diff(th).norm()) == radio_g and A_g == 50,
     "gemela: altura 5 sen θ, rapidez de arco 5 y pared de área 50",
     en=[("respuestas:gemela", r"b=5\sin\theta"), ("respuestas:gemela", r"da=5\,d\theta"),
         ("respuestas:gemela", r"\Ini{A}{=\int_0^{5\pi} b\,da"),
         ("respuestas:gemela", r"\Sig{=25[-\cos\theta]_0^\pi=50}")])
# ---- Variación: 0 <= z <= y + r
S_v = sp.integrate(sp.integrate(1, (z, 0, y + rp)), (y, -sp.sqrt(rp**2 - t**2), sp.sqrt(rp**2 - t**2)))
V_v = sp.integrate(S_v, (t, -rp, rp))
A_v = sp.integrate(sp.integrate(rp, (zz, 0, rp * sp.sin(phi) + rp)), (phi, 0, 2 * sp.pi))
# volumen independiente en coordenadas cilíndricas: ∫∫ (ρ sin φ + r) ρ dρ dφ
rho_ = sp.Symbol("rho_", positive=True)
V_v_cil = sp.integrate(sp.integrate((rho_ * sp.sin(phi) + rp) * rho_, (rho_, 0, rp)), (phi, 0, 2 * sp.pi))
mc_v = montecarlo(lambda X, Y, Z: (X**2 + Y**2 <= 1) & (Z >= 0) & (Z <= Y + 1), [(-1, 1), (-1, 1), (0, 2)])
V.confirmar("respuestas:variacion", "S", S_v.subs(rp, r))
V.confirmar("respuestas:variacion", "V", V_v.subs(rp, r))
V.confirmar("respuestas:variacion", "A", A_v.subs(rp, r))
V.ok(sp.simplify(S_v - 2 * rp * sp.sqrt(rp**2 - t**2)) == 0 and sp.simplify(V_v - sp.pi * rp**3) == 0
     and sp.simplify(V_v_cil - sp.pi * rp**3) == 0 and abs(mc_v - float(sp.pi)) < 0.03
     and sp.simplify(A_v - 2 * sp.pi * rp**2) == 0
     and all(float((y + 1).subs(y, yy)) >= 0 for yy in np.linspace(-1, 1, 21)),
     f"variación: S = 2r√(r² - t²), V = π r³ (cilíndricas y Monte Carlo {mc_v:.4f}), A = 2π r²; y + r >= 0 en el círculo",
     en=[("respuestas:variacion", "(1) En el plano $x = t$, $-s \\le y \\le s$"),
         ("respuestas:variacion", "\\Ini{S(t)}{= \\int_{-s}^{s} (y + r)\\,dy"),
         ("respuestas:variacion", "\\Sig{= 2r\\,s = 2r\\sqrt{r^2 - t^2}}"),
         ("respuestas:variacion", "(2) Al sumar las secciones"),
         ("respuestas:variacion", "(3) La altura sobre $\\mathrm{P}"),
         ("respuestas:variacion", "\\Ini{A}{= \\int_0^{2\\pi} r \\cdot r(1 + \\sin\\theta)\\,d\\theta"),
         ("respuestas:variacion", "\\Sig{= r^2\\bigl((2\\pi - 1) - (0 - 1)\\bigr)"),
         ("respuestas:variacion", "Comprobación: $A = 2\\pi r \\cdot r$")])
V.ok(sp.integrate(sp.sqrt(rp**2 - t**2), (t, -rp, rp)) == sp.pi * rp**2 / 2,
     "variación: ∫_{-r}^{r} √(r² - t²) dt = π r²/2 (semidisco)")
V.ok(sp.simplify(R(2, 3) * rp**2 * (2 * rp) - V_v) != 0
     and sp.simplify(sp.integrate(rp * rp * (1 + sp.sin(phi)), (phi, 0, sp.pi)) - (sp.pi + 2) * rp**2) == 0
     and sp.simplify(sp.integrate(rp * rp * (1 + sp.sin(phi)), (phi, 0, sp.pi)) - A_v) != 0,
     "variación, Si se obtuvo: la cuña daría 4r³/3 ≠ π r³; integrar solo hasta π daría (π + 2) r² ≠ 2π r²")
# la variación NO usa un plano por un diámetro: el plano z = y + r vale r (no 0) en y = 0
V.ok((y + rp).subs(y, 0) == rp and (y + rp).subs(y, -rp) == 0,
     "variación: el plano z = y + r corta el plano z = 0 solo en y = -r (no pasa por un diámetro)")

# ---- Transferencia: bola con 0 <= z <= y
rho_s = sp.sqrt(r**2 - t**2)
S_k = sp.Rational(1, 2) * rho_s**2 * (sp.pi / 4)
V_kk = sp.integrate(S_k, (t, -r, r))
# independiente: coordenadas (x, ρ, φ) con y = ρ cos φ, z = ρ sin φ y 0 <= φ <= π/4
V_kk_pol = sp.integrate(sp.integrate(sp.integrate(rho_, (rho_, 0, sp.sqrt(rp**2 - x**2))), (phi, 0, sp.pi / 4)), (x, -rp, rp))
mc_k = montecarlo(lambda X, Y, Z: (X**2 + Y**2 + Z**2 <= 1) & (Z >= 0) & (Z <= Y), [(-1, 1), (0, 1), (0, 1)])
# cara en el plano z = y: puntos (x, w/√2, w/√2), con x² + w² <= r², w >= 0; el elemento de área es dx dw
w_ = sp.Symbol("w_", real=True)
A_cara = sp.integrate(sp.integrate(1, (w_, 0, sp.sqrt(rp**2 - x**2))), (x, -rp, rp))
elem_plano = sp.sqrt(sp.simplify(sum(c**2 for c in sp.Matrix([0, 1 / sp.sqrt(2), 1 / sp.sqrt(2)]))))
A_proy = sp.integrate(sp.integrate(1, (y, 0, sp.sqrt(rp**2 - x**2) / sp.sqrt(2))), (x, -rp, rp))
V.confirmar("respuestas:transferencia", "S", S_k.subs(t, t))
V.confirmar("respuestas:transferencia", "V", V_kk)
V.confirmar("respuestas:transferencia", "A", sp.pi * r**2 / 2)
V.ok(sp.simplify(S_k - sp.pi * (r**2 - t**2) / 8) == 0 and sp.simplify(V_kk - sp.pi * r**3 / 6) == 0
     and sp.simplify(V_kk_pol - sp.pi * rp**3 / 6) == 0 and abs(mc_k - float(sp.pi) / 6) < 0.01
     and sp.simplify(V_kk - R(1, 8) * R(4, 3) * sp.pi * r**3) == 0,
     f"transferencia: S = π(r² - t²)/8, V = π r³/6 = (1/8)(4/3 π r³) (coordenadas polares y Monte Carlo {mc_k:.4f})",
     en=[("respuestas:transferencia", "(1) En $x = t$ la bola es"),
         ("respuestas:transferencia", "\\Ini{S(t)}{= \\dfrac{1}{2}\\,\\rho^2\\varphi"),
         ("respuestas:transferencia", "(2) \\Ini{V}{= \\int_{-r}^{r} \\dfrac{\\pi}{8}(r^2 - t^2)\\,dt"),
         ("respuestas:transferencia", "Comprobación: $\\dfrac{1}{8}\\cdot\\dfrac{4}{3}\\,\\pi r^3")])
V.ok(sp.simplify(A_cara - sp.pi * rp**2 / 2) == 0 and sp.simplify(elem_plano - 1) == 0
     and sp.simplify(A_proy * sp.sqrt(2) - A_cara) == 0 and sp.simplify(A_proy - sp.pi * rp**2 / (2 * sp.sqrt(2))) == 0,
     "transferencia: la cara z = y es un semidisco de radio r (área π r²/2); su proyección en xy es π r²/(2√2) y √2 veces ella es el área",
     en=[("respuestas:transferencia", "(3) El plano $z = y$ contiene al origen"),
         ("respuestas:transferencia", "La cara de $K$ es la mitad de ese disco")])
V.ok(sp.simplify(sp.pi / 4 * (r**2 - t**2) - S_k) != 0 and sp.simplify(sp.pi / 4 * (r**2 - t**2) - 2 * S_k) == 0
     and sp.simplify(sp.pi * rp**2 / (2 * sp.sqrt(2)) - A_cara) != 0,
     "transferencia, Si se obtuvo: π/4 (r² - t²) es el doble de S; π r²/(2√2) es la proyección, no el área")
# Ninguna respuesta de práctica coincide con la clave del oficial ni con la de B2017-3 (cuya idea se cita)
claves_of = [(r**2 - t**2) / 2, 2 * r**3 / 3, r * th, r * sp.sin(th), 2 * r**2]
claves_b17 = [4 * (r**2 - t**2), R(16, 3) * r**3]
respuestas_prac = [S_g, V_g, b_g, A_g, S_v.subs(rp, r), V_v.subs(rp, r), A_v.subs(rp, r),
                   S_k, V_kk, sp.pi * r**2 / 2]
V.ok(all(sp.simplify(p - c) != 0 for p in respuestas_prac for c in claves_of + claves_b17),
     "ninguna respuesta de práctica coincide con la clave de este oficial ni con la de B2017-3")
V.ok(len(set(sp.srepr(sp.simplify(p)) for p in respuestas_prac)) == len(respuestas_prac),
     "las respuestas de las prácticas son todas distintas entre sí")

# =============================================================================================
# 4. Figuras y citas
# =============================================================================================
def _fig(nombre):
    return (Path(__file__).parent / "figuras" / f"{nombre}.tex").read_text(encoding="utf-8")


# figuras/solucion.tex: proyección oblicua (x, y, z) -> (x + 0.42 y, z + 0.26 y), r = 1, t = 1/2
def prj(px, py, pz):
    return (float(px + R(42, 100) * py), float(pz + R(26, 100) * py))


tt = R(1, 2)
ss = sp.sqrt(1 - tt**2)
p0, p1, p2 = prj(tt, 0, 0), prj(tt, ss, 0), prj(tt, ss, ss)
fs = _fig("solucion")
V.ok(abs(p0[0] - 0.5) < 1e-6 and abs(p1[0] - 0.863731) < 1e-6 and abs(p1[1] - 0.225167) < 1e-6
     and abs(p2[0] - 0.863731) < 1e-6 and abs(p2[1] - 1.091192) < 1e-6
     and all(c in fs for c in ("0.863731", "0.225167", "1.091192", "(0.5,0)")),
     "figura solucion: sección en x = 1/2 con s = √3/2: (0.5, 0), (0.863731, 0.225167), (0.863731, 1.091192) en proyección oblicua")
# la curva superior (cos θ, sin θ, sin θ) y el arco de la base: se comprueba que z = y sobre la curva superior
V.ok(all(abs(prj(math.cos(a), math.sin(a), math.sin(a))[0] - (math.cos(a) + 0.42 * math.sin(a))) < 1e-12
         and abs(prj(math.cos(a), math.sin(a), math.sin(a))[1] - 1.26 * math.sin(a)) < 1e-12
         and abs(prj(math.cos(a), math.sin(a), 0)[0] - (math.cos(a) + 0.42 * math.sin(a))) < 1e-12
         and abs(prj(math.cos(a), math.sin(a), 0)[1] - 0.26 * math.sin(a)) < 1e-12
         for a in (0.3, 1.0, 2.0))
     and "1.26*sin" in fs.replace(" ", "") and "0.26*sin" in fs.replace(" ", ""),
     "figura solucion: curva superior (cos θ + 0.42 sin θ, 1.26 sin θ) y arco de la base (…, 0.26 sin θ)")
# figuras/seccion.tex
fsec = _fig("seccion")
V.ok(s.subs({r: 1, t: R(3, 5)}) == R(4, 5)
     and all(c in fsec for c in ("(0.6,0) -- (0.6,0.8)", "(0,0) -- (0.8,0) -- (0.8,0.8)")),
     "figura seccion: r = 1, t = 3/5, s = 4/5; triángulo (0, 0), (s, 0), (s, s)")
# figuras/desarrollo.tex: r = 1, θ = π/3
fdes = _fig("desarrollo")
V.ok(abs(float(sp.cos(sp.pi / 3)) - 0.5) < 1e-9 and abs(float(sp.sin(sp.pi / 3)) - 0.866025) < 1e-6
     and abs(float(sp.pi / 3) - 1.047198) < 1e-6
     and all(c in fdes for c in ("(0.5,0.866025)", "(1.047198,0.866025)")),
     "figura desarrollo: r = 1, θ = π/3: P = (1/2, √3/2), a = π/3 = 1.047198 y b = sin(π/3) = 0.866025")

# Cita a B2017-3 (solo la idea): su clave se reproduce con secciones paralelas (el plano z = t da un cuadrado)
a17 = sp.sqrt(r**2 - t**2)
S17 = (2 * a17) ** 2
V17 = sp.integrate(sp.simplify(S17), (t, -r, r))
V.ok(sp.simplify(S17 - 4 * (r**2 - t**2)) == 0 and sp.simplify(V17 - R(16, 3) * r**3) == 0,
     "cita B2017-3: se resuelve cortando por planos paralelos e integrando el área de la sección (coincide con su clave)")

# Clave oficial (5 casillas)
V.clave([(r**2 - t**2) / 2, 2 * r**3 / 3, r"r\theta", r"r\sin\theta", 2 * r**2])

# Enunciado fiel (CSV conserva etiquetas (1)-(4) que van en \Inciso)
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(4) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 5 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 5,
     "enunciado y traducción: 5 casillas ① a ⑤ en el orden de la clave")

# =============================================================================================
# Combinada: cilindro cortado por la gráfica de 5|x|.
s_pos = sp.Symbol("s_pos", positive=True)
seccion_abs = sp.integrate(5*sp.Abs(x), (x, -s_pos, s_pos))
S_abs = sp.simplify(seccion_abs.subs(s_pos, sp.sqrt(r**2 - t**2)))
V.ok(sp.solve_univariate_inequality(x**2 <= s_pos**2, x, relational=False) == sp.Interval(-s_pos, s_pos)
     and S_abs.subs(t, r) == S_abs.subs(t, -r) == 0,
     "combinada: intervalo de corte, incluidas las secciones degeneradas en los extremos",
     en=("respuestas:combinada", "intersección con el cilindro"))
V.igual(seccion_abs, 10*sp.integrate(x, (x, 0, s_pos)),
        "combinada: se integra la altura no negativa a cada lado de cero",
        en=[("respuestas:combinada", "altura y simetría de la sección"),
            ("respuestas:combinada", r"\Sig{= 5s^2")])
W_abs = sp.integrate(S_abs, (t, -r, r))
W_transversal = 2*sp.integrate(2*sp.sqrt(rp**2 - x**2) * 5*x, (x, 0, rp))
V.ok(sp.simplify(W_transversal.subs(rp, r) - W_abs) == 0
     and W_abs == 10*(r**3 - r**3/3),
     "combinada: volumen por secciones en dos orientaciones",
     en=[("respuestas:combinada", "suma de secciones paralelas"),
         ("respuestas:combinada", "integrando par")])
V.confirmar("respuestas:combinada", "S", S_abs)
V.confirmar("respuestas:combinada", "W", W_abs)
resp_abs = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
V.ok(r"\Respuesta{$S(t) = 5(r^2 - t^2)$ y $V = \dfrac{20}{3}r^3$.}" in resp_abs
     and all(sp.simplify(p - c) != 0 for p in (S_abs, W_abs) for c in claves_of + claves_b17),
     "combinada: sección y volumen impresos comprobados frente a las claves de los problemas de secciones")

V.fin()
