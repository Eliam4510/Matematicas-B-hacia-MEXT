# Cómo se revisó el libro

Un libro de preparación solo sirve si sus respuestas son correctas. Esta página describe qué garantiza el método de trabajo y cuáles son sus límites conocidos.

## Resumen

```mermaid
flowchart LR
    C["Problemas<br/>oficiales"] --> B["Resolución<br/>sin la clave"]
    B --> E["Redacción"]
    E --> V["Verificación simbólica<br/>y comparación<br/>con la clave"]
    V --> K{"Revisión<br/>independiente<br/>con poder de rechazo"}
    K -- rechaza --> E
    K -- aprueba --> X["Segunda revisión<br/>independiente"]
    X --> P["Revisión visual<br/>de páginas"]
    P --> Z["Compilación<br/>vigilada"]
    classDef nodo fill:#f3f0ea,stroke:#1b2d4e,color:#1b2d4e
    classDef fin fill:#1b2d4e,stroke:#1b2d4e,color:#ffffff
    class C,B,E,V,K,X,P nodo
    class Z fin
```

## Cómo se escribió

La redacción y la revisión se hicieron con asistencia de herramientas de inteligencia artificial, bajo la dirección y las decisiones del autor, siguiendo un estándar escrito con las reglas de contenido, notación y composición ([ESTANDAR.md](ESTANDAR.md)).

Como un asistente puede equivocarse y sonar seguro, el método no confía en ninguna redacción por sí sola. Cada número se comprueba con código, y cada técnica, cada problema y cada repaso los revisa un revisor distinto del que los redactó.

## Qué garantiza el método

### 1. Resolución independiente, sin la clave

Cada problema oficial se resuelve antes de redactarlo, sin ver la respuesta oficial. Después se compara con la clave, y si no coinciden se investiga hasta saber quién tiene razón.

Los siete problemas del examen de 2006 no tienen clave publicada. Sus respuestas salen de dos resoluciones independientes y de la verificación simbólica. Lo mismo vale para los problemas reconstruidos de la parte final (apartado 7).

### 2. Verificación simbólica y comparación con la clave

Cada técnica, cada problema oficial y cada repaso del día 7 tiene su propio programa de comprobación (`verificar.py`), escrito con la biblioteca de cálculo simbólico SymPy. Comprueba:
- que cada respuesta coincide con la clave oficial;
- que los números de la solución y de los ejercicios son correctos;
- que las reglas que el libro enuncia fallan donde el libro dice que fallan, con un contraejemplo.

Ninguna técnica, problema ni repaso se da por terminado mientras su comprobación no pase.

Para asegurar que estas comprobaciones de verdad detectan errores, `scripts/prueba_mutacion.py` introduce errores típicos a propósito en el problema de referencia y exige que se detecten todos.

Un revisor automático de texto (`scripts/lint.py`) revisa además la notación, la estructura de cada elemento y que las remisiones entre páginas no se escriban a mano. El formulario tiene su propio verificador (`contenido/preliminares/verificar_formulario.py`): comprueba de forma simbólica las igualdades y relaciones, y deja exentas las definiciones y los procedimientos, que no son fórmulas comprobables.

### 3. Revisión independiente, con poder de rechazo

Cada grupo de técnicas y problemas lo revisa un revisor distinto del que lo redactó, con poder de rechazo. Si rechaza algo, se corrige y se vuelve a revisar.

Se revisa:
- que las matemáticas sean correctas;
- que cada regla diga todas sus condiciones;
- que ningún ejercicio adelante la idea de un problema que viene después en el plan;
- que ninguna respuesta de práctica coincida con la de un problema oficial;
- la claridad de cada explicación.

### 4. Segunda revisión independiente

Las técnicas y los problemas oficiales de las semanas 1 a 8, y cada simulacro, pasaron además por una segunda revisión, hecha por un sistema ajeno a la redacción. En las semanas 5 a 8, esa revisión resolvió de nuevo sin la clave los 47 problemas oficiales y coincidió con ella en 46; el restante, cuya figura no tuvo a la vista, coincide también en una resolución independiente hecha con la figura. Cada observación se valoró por separado.

### 5. Revisión visual de páginas

Las páginas compuestas de cada semana se revisan a la vista, una por una: saltos de página, encabezados huérfanos, soluciones que deben quedar al dorso de su problema, figuras y fórmulas completas. Las excepciones están en los límites conocidos.

### 6. Compilación vigilada

El programa que compone el libro (`scripts/build.py`) se detiene si encuentra:
- errores de LaTeX;
- texto que se sale del margen;
- caracteres sin su símbolo;
- números de página duplicados o saltados;
- remisiones cuyo número de página no coincide con la página a la que llevan;
- un problema que no cabe en una sola vista de dos páginas, o una solución que quedaría a la vista junto a su problema;
- una parte final que no empieza en página impar justo después de lo anterior, o que no deja el libro terminado en página par.

Si la solución no queda justo al dorso del problema, avisa sin detenerse.

### 7. Las reconstrucciones: doble resolución y clave consensuada

El MEXT no ha publicado los cuadernillos de 2021, 2022, 2026 y 2027. Los problemas de esos años que trae la parte final salen de reconstrucciones escritas de memoria por aspirantes, así que no tienen clave oficial. Cada uno se comprueba así:

- **Doble resolución independiente.** El enunciado, tal como se imprime en el libro, se resuelve dos veces por separado, sin ver ninguna clave. Las dos resoluciones quedan registradas en `resolucion_ciega.json`, cada una con un resolutor distinto, y tienen que coincidir en todas las casillas.
- **Clave consensuada.** La respuesta en la que coinciden es la clave del problema. Se guarda en `contenido/reconstrucciones/reconstrucciones.csv`, y el programa de comprobación la compara, casilla por casilla, con lo que calcula, con la respuesta impresa en la solución y con las dos resoluciones. Si una sola no coincide, la comprobación falla.
- **Enunciado exacto.** El enunciado impreso tiene que ser el que guarda el archivo de datos, palabra por palabra y fórmula por fórmula. Se comparan, en orden, las palabras y las cifras del texto y, dentro de las fórmulas, cada letra, cada cifra, cada función o constante escrita como comando (`\sin`, `\log`, `\ln`, `\pi`…) y cada signo (`+ − = < > ≤ ≥ ≠ ± ^ _ ( ) [ ] | / ,`, además de `'` y `!`); las casillas cuentan como tales. No cuenta la forma de escribir lo mismo: delimitadores de las fórmulas, espacios, tamaño de los paréntesis, `\dfrac` frente a `\frac` o llaves que encierran un solo elemento. Así, un signo cambiado, `\sin` en lugar de `\cos` o un `\pi` que falta hacen fallar la comprobación, que dice si la diferencia está en una fórmula o en el texto y dónde. Cuando la reconstrucción tenía una errata evidente o le faltaba una precisión, el archivo lo registra y el libro lo explica en una **nota de reconstrucción**; la comprobación falla si la nota falta o sobra.
- **Verificación simbólica,** igual que en un problema oficial: cada igualdad y cada desigualdad de la solución y de la práctica.
- **Claves ajenas.** La respuesta de cada práctica gemela no puede coincidir con la clave de ningún problema oficial ni de ninguna reconstrucción, tampoco la de su propio problema. La comprobación toma esa respuesta de lo que imprime el libro, no de una copia aparte.

`scripts/prueba_mutacion.py --reconstruccion` siembra errores a propósito en una reconstrucción (una sola resolución, una resolución distinta de la clave, la nota que falta, una palabra del enunciado cambiada, un signo cambiado, una función por otra o una constante quitada dentro de una fórmula del enunciado, entre otros) y exige que se detecten todos.

## Límites conocidos

Ningún proceso elimina todos los errores. Estos son los que se conocen:

- **Transcripción y claridad.** Un enunciado puede estar mal transcrito de una forma que ningún programa detecta. Una explicación puede ser correcta y aun así poco clara.
- **Prosa.** Las comprobaciones automáticas contrastan cuentas y reglas, no todas las frases. Una afirmación escrita en prosa que ningún programa contrasta depende solo de la revisión de lectura, que no es infalible.
- **Material sin clave oficial.** Los ejercicios nuevos y los simulacros son material original. Sus respuestas se apoyan en la verificación simbólica y en revisiones independientes, no en una clave oficial.
- **Reconstrucciones.** La doble resolución y la verificación simbólica garantizan que la respuesta es correcta para el enunciado reconstruido que imprime el libro. No pueden garantizar que ese enunciado sea el del examen: la redacción, algún dato o las casillas del original pueden haber sido otros, y con ellos también la respuesta.
- **Formulario.** Es lo que más se consulta. Su verificador propio comprueba las fórmulas, pero no ha tenido la segunda revisión independiente.
- **Lectura de conjunto.** La segunda revisión leyó como un todo solo las semanas 7 y 8 (en la 7, también su repaso del día 7). En las semanas 1 a 6 y en los simulacros revisó cada técnica, cada problema y cada simulacro por separado, sin una lectura de conjunto completa.
- **Ejercicios nuevos de las semanas 1 a 4.** Las prácticas de combinación, camino inverso y números con intención de esas semanas (153) no pasaron por la segunda revisión ni por la revisión visual página por página que sí tuvo el resto de esas semanas. Las aprobó la revisión independiente con poder de rechazo; unas 79 observaciones menores suyas no están aplicadas.
- **Detalles de composición.** Quedan algunos detalles tipográficos menores sin pulir, como algún renglón flojo o alguna casilla al comienzo de renglón.

## Reportar un error

Quien encuentre un error puede escribir a [carloseliamnc18@gmail.com](mailto:carloseliamnc18@gmail.com) o reportarlo en la [pestaña Issues](../../../issues) del repositorio. Las correcciones se publican en la siguiente versión.

Para compilar el libro o comprobar un problema por cuenta propia, véase [COMPILAR.md](COMPILAR.md).
