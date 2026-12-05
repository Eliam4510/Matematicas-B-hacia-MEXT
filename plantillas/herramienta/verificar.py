"""Verificación de la Herramienta «{NOMBRE}» ({COD}).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

# TODO resultado, demostración (renglones que no son identidades), figura

V.fin()
