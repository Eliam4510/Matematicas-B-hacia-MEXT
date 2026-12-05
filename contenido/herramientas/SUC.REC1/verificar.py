"""Verificación de los cálculos y las prácticas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

r = sp.Symbol("r", nonzero=True)
k = sp.Symbol("k", integer=True, positive=True)
u, h = sp.symbols("u h")
V.igual((r*u + h)/r**(k-1) - u/r**(k-2), h/r**(k-1), "cambio de escala",
        en=("herramienta", r"\dfrac{a_k}{r^{k-1}}"))
for n in (1, 2, 7):
    b = sp.symbols(f"b:{n+1}")
    V.igual(sum(b[j]-b[j-1] for j in range(2, n+1)), b[n]-b[1], "cancelación telescópica",
            en=("herramienta", r"\sum_{k=2}^n(b_k-b_{k-1})") if n == 7 else None)
r2, r3 = sp.symbols("r_2 r_3", nonzero=True)
a1, h2, h3 = sp.symbols("a_1 h_2 h_3")
a2 = r2*a1 + h2
a3 = r3*a2 + h3
V.igual(a3/(r2*r3)-a2/r2, h3/(r2*r3),
        "coeficiente variable: dividir por el producto de factores acumulados")
V.igual(a3.subs(r2, 0), r3*h2+h3, "con factor nulo se pierde la dependencia de a₁")
V.igual((r2*a1+h2).subs(r2, 0), h2, "con coeficiente cero se lee directamente la aportación")
V.igual(a3.subs(r3, r).subs(r2, r)/r**2, a1+h2/r+h3/r**2,
        "el telescopaje recupera la escala a partir del término inicial",
        en=[("herramienta", r"b_n=a_1+\sum"), ("herramienta", "definición de $b_n$")])
p, q, g = sp.symbols("p q g", nonzero=True)
V.igual(sp.solve(p*u+q*a1-g, u)[0], (-q/p)*a1+g/p,
        "el multiplicador y el añadido salen de despejar el término actual")
c, s = sp.symbols("c s", nonzero=True)
V.igual(c*r**k/r**(k-1), c*r, "escalado de un añadido con la misma base")
V.igual((c*s**(k+1)/r**k)/(c*s**k/r**(k-1)), s/r,
        "razón de los incrementos con bases distintas")
V.fin()
