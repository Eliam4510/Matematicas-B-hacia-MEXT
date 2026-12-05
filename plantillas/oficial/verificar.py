"""Verificación de {CITA} ({ID}).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de las figuras y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

# TODO 1. Solución del oficial
# V.confirmar("solucion", "m", ...)
# V.clave([...])

# TODO 2. Discusión, Trampa

# TODO 3. Prácticas y respuestas

# TODO 4. Figuras y citas

V.fin()
