"""Verificación de {NUMERO} · {CITA} ({ID}), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave, obligatoria; si la fila tiene «orden_libre», esas casillas se comparan sin orden);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. la práctica gemela (datos bien puestos, respuesta única y limpia), su solución y V.clave_ajena([...])
     con los valores de sus casillas, los mismos \\Valor de respuestas.tex (obligatoria: la respuesta no
     es la clave de ningún oficial ni de ninguna reconstrucción, tampoco la de esta);
  5. las coordenadas de las figuras y las citas a otros problemas.
resolucion_ciega.json lleva dos resoluciones independientes («resoluciones»), y las dos deben coincidir
con la clave. Si «supuestos» = sí, enunciado.tex lleva \\NotaReconstruccion.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")

# TODO 1. Solución de la reconstrucción
# V.confirmar("solucion", "m", ...)
# V.clave([...])

# TODO 2. Discusión, Trampa

# TODO 3. Práctica gemela y su respuesta
# V.clave_ajena([...])

# TODO 4. Figuras y citas

V.fin()
