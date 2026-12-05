"""
version_digital.py — Versión digital del libro: la de imprenta sin las páginas en blanco.

La versión de imprenta (salida/Matematicas_B_hacia_MEXT.pdf) lleva páginas en blanco
de paridad para que cada pieza empiece en recto al imprimir a doble cara.  En pantalla
sobran: esta versión las quita y conserva todo lo demás (marcadores, enlaces internos
y destinos).  Los folios impresos no cambian; las etiquetas de página del PDF repiten
el folio impreso, para que el visor muestre «903» en la página que dice 903 aunque
falten páginas antes.

Una página se quita solo si está registrada como blanca por la clase
(\\mx@pagBlanca en el .aux de la compilación) y además no tiene texto ni imágenes.
build.py --libro la genera al final; también se puede correr sola:

Uso:  python scripts/version_digital.py [pdf_imprenta] [aux]
      (por omisión salida/Matematicas_B_hacia_MEXT.pdf y salida/build/libro/libro.aux)
Genera salida/Matematicas_B_hacia_MEXT_digital.pdf
"""
import re
import sys
from pathlib import Path

import pymupdf

import comun as C

NOMBRE_DIGITAL = "Matematicas_B_hacia_MEXT_digital.pdf"


def blancas_registradas(aux):
    """{folio: motivo} de las páginas en blanco que la clase escribió en el .aux."""
    t = Path(aux).read_text(encoding="utf-8", errors="replace")
    return {int(m.group(1)): m.group(2) for m in re.finditer(r"\\mx@pagBlanca\{(\d+)\}\{([^}]*)\}", t)}


def etiquetas_de_folio(folios):
    """Reglas de etiquetas de página: un tramo nuevo cada vez que el folio salta."""
    reglas, previo = [], None
    for i, f in enumerate(folios):
        if previo is None or f != previo + 1:
            reglas.append({"startpage": i, "prefix": "", "style": "D", "firstpagenum": f})
        previo = f
    return reglas


def generar(pdf_imprenta, aux, destino=None):
    """Escribe la versión digital y devuelve (ruta, páginas quitadas, avisos)."""
    destino = Path(destino) if destino else C.SALIDA / NOMBRE_DIGITAL
    reg = blancas_registradas(aux)
    doc = pymupdf.open(pdf_imprenta)
    avisos, quitar = [], []
    for i, p in enumerate(doc):
        folio = i + 1                      # en el libro, folio = página física (folios 1…N)
        if folio not in reg:
            continue
        if p.get_text("text").strip() or p.get_images():
            avisos.append(f"p. {folio} registrada como blanca ({reg[folio]}) pero tiene contenido: se conserva")
            continue
        quitar.append(i)
    conservar = [i for i in range(doc.page_count) if i not in set(quitar)]
    folios = [i + 1 for i in conservar]
    doc.select(conservar)
    doc.set_page_labels(etiquetas_de_folio(folios))
    doc.save(destino, garbage=3, deflate=True)
    doc.close()
    return destino, [i + 1 for i in quitar], avisos


def main():
    args = sys.argv[1:]
    pdf = Path(args[0]) if args else C.SALIDA / "Matematicas_B_hacia_MEXT.pdf"
    aux = Path(args[1]) if len(args) > 1 else C.SALIDA / "build" / "libro" / "libro.aux"
    ruta, quitadas, avisos = generar(pdf, aux)
    for a in avisos:
        print(f"[AVISO] {a}")
    with pymupdf.open(ruta) as d:
        n = d.page_count
    print(f"[OK] versión digital: {n} páginas ({len(quitadas)} en blanco quitadas) · {ruta}")


if __name__ == "__main__":
    main()
