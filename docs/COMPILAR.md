# Compilar y adaptar el libro

El libro se genera a partir de su código fuente en LaTeX. Esta página es para quien quiera compilarlo o crear su propia versión. La licencia permite modificarlo, siempre que la versión nueva siga siendo gratuita y se comparta con la misma licencia.

## Requisitos

- **LuaLaTeX y `latexmk`**, de MiKTeX o TeX Live.
- **Paquetes de LaTeX.** Además de los habituales, la clase usa `babel` (con español), `fontspec`, `unicode-math`, `tcolorbox` (con la opción `most`), `pgfplots`, `lua-ul`, `luacolor`, `microtype`, `fontawesome6`, `qrcode`, `ccicons`, `needspace` y `refcount`. MiKTeX los instala solo al compilar; con TeX Live hace falta una instalación completa o añadirlos a mano.
- **Fuentes** visibles para LuaTeX: XCharter (texto y matemáticas, con XCharter Math), Source Sans 3 y New Computer Modern (con su fuente matemática).
- **Python 3.12 o superior**, con `sympy`, `numpy` y `pymupdf`: `pip install sympy numpy pymupdf` (`mpmath` llega con `sympy`). Con Python 3.11 o anterior, `scripts/lint.py` y algunas comprobaciones no arrancan por un error de sintaxis.
- **git** (opcional). Sirve para imprimir el commit de la compilación en la portada interior; sin git, en su lugar aparece «sin git».

En Windows, los comandos se ejecutan desde Git Bash con `PYTHONIOENCODING=utf-8`. `latexmk` es un programa en Perl, y Git Bash ya incluye uno.

## Comandos

```bash
python scripts/build.py --libro                           # libro completo: edición de imprenta y digital
python scripts/build.py --semana 3                        # PDF de una semana
python scripts/build.py --item B2019-1-3                  # vista previa de una técnica o un problema, con su día y sus pistas y respuestas (PDF y PNG)
python contenido/oficiales/B2019-1-3/verificar.py         # comprobar un problema
python scripts/verificar_todo.py --semana 3 --estricto    # estado completo de una semana
python scripts/lint.py                                    # revisión del texto del contenido
python scripts/prueba_mutacion.py                         # prueba de las comprobaciones automáticas
```

Los PDF se generan en `salida/`, que no se versiona. La versión que se imprime en la portada interior sale del archivo `VERSION`, junto con la fecha y el commit de la compilación.

**Qué hace cada comando:**
- **`build.py --libro`** tarda entre 15 y 20 minutos. Antes de componer el libro compila, si hace falta, las semanas 1 a 3: la 3 alimenta las miniaturas de «Cómo está organizado este libro» (que se regeneran en `clase/comousar/`, así que git marca ese PDF como modificado) y los folios de cada semana dependen de los de la anterior.
- **`build.py --semana N`** compila antes las semanas anteriores si no conoce su último folio, porque los folios se encadenan. En un clon limpio, `--semana 3` compila también las semanas 1 y 2. Los folios se guardan en `salida/folios.json`.
- **`build.py --item ID`** compone esa técnica o ese problema (con su técnica, si es el primer problema de su sub-tema), con la cabecera de su día y sus pistas y respuestas. Si `salida/folios.json` trae el folio del día, la vista previa empieza ahí; si no (por ejemplo, en un clon limpio), empieza en el folio 25. `--folio N` fija otro folio de partida.
- **`verificar.py`** de cada problema o técnica debe terminar en `[OK]`. Cada repaso del día 7 tiene el suyo en `contenido/semanas/semana_NN/`.
- **`lint.py`** sin argumentos revisa los problemas oficiales, las técnicas, las semanas y los simulacros. Acepta también una carpeta o un archivo, por ejemplo `python scripts/lint.py contenido/oficiales/B2019-1-3`. La Parte 0 (formulario, introducción, «Cómo está organizado este libro» y símbolos) queda fuera, porque usa macros propias que este revisor no admite. El formulario se comprueba con `python contenido/preliminares/verificar_formulario.py`; las demás páginas de la Parte 0 no tienen comprobación automática de texto.
- **`prueba_mutacion.py`** tarda cerca de un minuto: introduce errores típicos a propósito en el problema de referencia, exige que las comprobaciones los detecten y deja el problema como estaba.

**Dos avisos:**
- **Portada:** la portada ilustrada no forma parte del repositorio. Sin ella, la compilación deja la página 1 en blanco.
- **Datos:** la carpeta `datos/` ya viene generada. `scripts/datos.py`, que la regenera, solo funciona con el corpus original de exámenes y las tablas de planificación de las que se generó, que no están en el repositorio.

Para preparar las carpetas de una semana nueva existe `python scripts/nuevo.py --semana N`. Las plantillas de cada elemento están en `plantillas/`.

## Estructura

```
contenido/
  herramientas/<COD>/    cada técnica: texto, comprobación y figuras
  oficiales/<ID>/        cada problema oficial: enunciado, solución, práctica, respuestas y comprobación
  semanas/semana_NN/     datos de cada semana y, en las semanas 1 a 7, el repaso del día 7
  simulacros/            simulacros del examen
  preliminares/          formulario, introducción, organización y símbolos
clase/                   la clase LaTeX del libro (mextlibro.cls y sus estilos)
datos/                   plan del libro y claves oficiales (generados)
scripts/                 compilación, comprobación y utilidades
docs/                    documentación e imágenes del README
```

**Identificadores:**
- Un problema oficial se escribe `B<año>-<sección>-<pregunta>`, por ejemplo `B2019-1-3`, o `B<año>-<problema largo>`, por ejemplo `B2012-2`.
- Una técnica se escribe `TEMA.NOMBRE`, por ejemplo `CAL.TANGEN`.

La pareja `CAL.TANGEN` y `B2019-1-3` es el ejemplo de referencia: muestra cómo se escribe todo lo demás.

## Más documentación

- [ESTANDAR.md](ESTANDAR.md): reglas de contenido, notación y composición;
- [VERIFICACION.md](VERIFICACION.md): cómo se comprueba el contenido y qué límites tiene.
