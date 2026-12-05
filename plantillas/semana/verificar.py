"""Verificación del día 7 de la semana {N} (dia7.tex y respuestas_dia7.tex).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos de cada problema del mixto (bien puestos, respuesta única y limpia);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. que ningún problema del mixto dé la respuesta de un oficial (V.fila es la fila del día 7 en datos/dias.csv).
Modelo de estilo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

# TODO 1. Mixto: problema 1
# TODO 2. Mixto: problema 2
# TODO 3. Mixto: problema 3
# TODO 4. Mixto: problema 4

V.fin()
