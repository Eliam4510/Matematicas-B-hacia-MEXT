"""Prueba de regresión de la verificación automática (scripts/verif.py y scripts/latexsym.py).

Siembra, de uno en uno, errores típicos en el ejemplo de oro (B2019-1-3) y exige que su verificar.py
los detecte; al final restaura los archivos y exige que vuelva a estar en verde. Ejecutarla después
de tocar verif.py o latexsym.py.

Uso:  python scripts/prueba_mutacion.py
"""
import os
import subprocess
import sys

import comun as C

C.consola_utf8()
ITEM = C.OFICIALES / "B2019-1-3"
SOL, RESP, VER = ITEM / "solucion.tex", ITEM / "respuestas.tex", ITEM / "verificar.py"

MUTACIONES = [
    (SOL, r"= \dfrac{8}{4} = 2}", r"= \dfrac{8}{4} = 3}", "cifra mal en la pendiente"),
    (SOL, r"\Valor{2}{$-1$}", r"\Valor{2}{$1$}", "respuesta impresa distinta de la clave"),
    (SOL, r"x^2 - 2x + 1 = (x - 1)^2", r"x^2 - 2x + 1 = (x + 1)^2", "factorización mal (identidad falsa)"),
    (SOL, r"\dfrac{27 - 0}{3} = 9", r"\dfrac{27 - 0}{3} = 8", "cifra mal en el ejemplo del teorema del valor medio"),
    (RESP, r"\M{f(5) = 25 - 30 + 8 = 3}", r"\M{f(5) = 25 - 30 + 8 = 4}", "cifra mal en una respuesta"),
    (RESP, r"\Sig{= -(x - 5)^2 + 9}", r"\Sig{= -(x - 5)^2 + 8}", "completar el cuadrado mal"),
    (SOL, r"% verif: m = 2; a = 1; y = 2*x - 1", r"% verif: m = 2; a = 2; y = 2*x - 1", "valor declarado falso"),
]


def correr():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(VER)], cwd=C.LIBRO, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def main():
    todas = True
    for ruta, antes, despues, que in MUTACIONES:
        original = ruta.read_text(encoding="utf-8")
        if antes not in original:
            print(f"[FALLA] {que}: el ejemplo de oro no contiene «{antes}»; actualizar la prueba")
            todas = False
            continue
        try:
            ruta.write_text(original.replace(antes, despues, 1), encoding="utf-8")
            p = correr()
            detectada = p.returncode != 0
            primera = next((ln for ln in p.stdout.splitlines() if ln.startswith("[FALLA]")), "")
            print(f"{'[OK]' if detectada else '[FALLA]'} {que}: {'detectada' if detectada else 'NO detectada'} · {primera[:100]}")
            todas &= detectada
        finally:
            ruta.write_text(original, encoding="utf-8")
    p = correr()
    print(f"{'[OK]' if p.returncode == 0 else '[FALLA]'} ejemplo de oro restaurado: {'verde' if p.returncode == 0 else 'ROJO'}")
    sys.exit(0 if todas and p.returncode == 0 else 1)


if __name__ == "__main__":
    main()
