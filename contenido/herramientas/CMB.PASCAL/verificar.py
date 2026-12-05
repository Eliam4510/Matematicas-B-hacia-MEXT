"""Verifica los bordes, la identidad de Pascal y el papel de las hipótesis."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, b = sp.symbols("a b", integer=True, positive=True)
coeficiente = sp.binomial(a + b, a)
vecinos = sp.binomial(a + b - 1, a - 1) + sp.binomial(a + b - 1, a)
pascal = sp.combsimp(coeficiente - vecinos) == 0

V.ok(sp.binomial(a, a) == sp.binomial(b, 0) == coeficiente.subs({a: 0, b: 0}) == 1,
     "la fórmula recupera ambos bordes para índices no negativos",
     en=("herramienta", r"\binom{a}{a}=\binom{b}{0}=1"))
V.ok(pascal,
     "la identidad de Pascal se cumple para índices positivos",
     en=("herramienta", r"\M{\binom{a+b}{a}"))
V.ok(pascal and (a - 1) + b == a + (b - 1) == a + b - 1,
     "las dos vecinas están en la diagonal anterior",
     en=("herramienta", r"Cada diagonal se determina"))
V.ok(pascal and coeficiente.subs(a, 0) == coeficiente.subs(b, 0) == 1,
     "la fórmula de la banda satisface la regla y los bordes")

borde_fila, borde_columna = sp.Integer(2), sp.Integer(3)
entrada = sp.binomial(2, 1)
V.ok(borde_fila + borde_columna != entrada,
     "contraejemplo: con T(1,0) = 2 y T(0,1) = 3, la suma interior vale 5 en vez de 2")
V.ok(sp.Integer(1) * 1 != entrada,
     "contraejemplo: con bordes unitarios y producto interior, la entrada vale 1 en vez de 2")

V.fin()
