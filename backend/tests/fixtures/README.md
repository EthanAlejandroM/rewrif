# Corpus de documentos de prueba

Documentos **ficticios** para comprobar que Rewrif acierta (issue #5, T-03). Las personas,
instituciones, estudios y DOI son inventados: no hay datos de nadie.

| Archivo | Para qué sirve |
|---|---|
| `docx/`, `pdf/` | Trabajos académicos de ejemplo, del caso fácil al difícil. |
| `seguridad/` | Archivos que Rewrif debe rechazar. Son inofensivos. |
| `esperado.json` | La respuesta correcta de cada documento (el **oráculo**). |
| `generar_corpus.py` | El programa que crea todo lo anterior. |

## Fichas

### Word

| Documento | Qué contiene | Qué debe hacer Rewrif | Historias |
|---|---|---|---|
| `01-ideal` | Márgenes, fuente, interlineado, títulos y referencias ya en APA 7. No lleva portada. | No estropear nada: el formato debe quedar igual. | HU-04, HU-06, HU-07 |
| `02-formato-desordenado` | Cuatro fuentes, márgenes desiguales, texto justificado, sangrías hechas con espacios o tabulador y líneas vacías como separación. | Unificar todo el formato y ordenar las referencias. | HU-04, HU-07 |
| `03-cinco-niveles` | Títulos de los 5 niveles, con los identificadores que usa Word en español (`Ttulo1`). | Reconocer los 10 títulos y su nivel. | HU-06 |
| `04-titulos-sin-estilos` | Títulos hechos a mano con negrita y tamaño. Dos párrafos en negrita que **no** son títulos. | Reconocer los 6 títulos sin caer en las dos trampas. | HU-06 |
| `05-referencias-desordenadas` | 12 referencias mezcladas y sin sangría, bajo el título "Bibliografía". | Ordenarlas y aplicar sangría francesa. | HU-07 |
| `06-tabla-imagen-lista` | Una tabla, una imagen y una lista con viñetas. | Conservarlas, aunque el MVP no les dé formato. | HU-04 |

### PDF

| Documento | Qué contiene | Qué debe hacer Rewrif | Historias |
|---|---|---|---|
| `07-simple` | Una columna, dos páginas, número de página al pie. | Extraer títulos, párrafos y referencias sin incluir el pie. | HU-10 |
| `08-dos-columnas` | Artículo a dos columnas con encabezado de revista. | Leer primero la columna izquierda y luego la derecha. | HU-10 |
| `09-escaneado` | Dos páginas que son imágenes, sin texto. | Rechazarlo y explicar por qué. | HU-10 |

### Seguridad (HU-02)

| Archivo | Qué simula | Por qué es inofensivo |
|---|---|---|
| `extension-falsa.docx` | Un ejecutable de Windows renombrado a `.docx`. | Solo tiene los dos primeros bytes de un `.exe`; el resto es texto. |
| `zip-bomb.docx` | Un archivo pequeño que se expande muchísimo. | De 44 KB pasa a unos 9 MB, no a varios GB. |
| `xxe.docx` | Un XML que intenta leer un archivo del servidor. | Apunta a un archivo que no existe. |
| `macros.docx` | Un `.docx` con macros escondidas. | Donde iría la macro solo hay una frase. |

El límite de compresión de la HU-02 debe rechazar `zip-bomb.docx` por su **proporción**
(unas 1000 veces en la pieza de relleno), porque su tamaño final no llega a ser peligroso.

La HU-02 también pide rechazar un archivo de 15 MB. Ese no se guarda aquí, porque haría
pesado el repositorio: la prueba lo creará en memoria.

## Casos incluidos a propósito en las referencias

- Una inicial con tilde (`Álvarez`) y una `Ñ`, que va entre la N y la O. Un orden
  alfabético ingenuo, por código de carácter, manda las dos al final.
- La misma autora con varios años, y con dos obras del mismo año (`2020a`, `2020b`).
- Una autora sola antes que la misma autora acompañada, aunque la segunda obra sea anterior.
- Un autor institucional, un apellido con partícula (`De la Cruz`) y una obra sin fecha
  (`s. f.`).

## Cómo leer `esperado.json`

- `resultado`: `formatear` o `rechazar`. Si se rechaza, `motivo` dice por qué.
- `titulos`: nivel y texto, en el orden del documento. No incluye el título de las
  referencias, que va aparte en `titulo_referencias`.
- `parrafos`: cantidad de párrafos del cuerpo, sin contar títulos, referencias, listas,
  tablas ni líneas vacías.
- `referencias_ordenadas`: las referencias en el orden correcto de APA 7.
- Algunos documentos tienen datos propios: `no_son_titulos`, `no_es_contenido`, `tablas`,
  `imagenes`, `lista`, `titulo_documento`, `ya_cumple_apa`, `codigo_http`.

## Regenerar el corpus

```bash
cd backend/tests/fixtures
python -m venv .venv
.venv/Scripts/activate        # En Linux o macOS: source .venv/bin/activate
pip install -r requirements-corpus.txt
python generar_corpus.py
```

No edites los documentos a mano: el cambio se perdería al regenerarlos. Modifica
`generar_corpus.py`. Si no cambiaste nada, los archivos salen idénticos y Git no muestra
diferencias.

## Reglas

- **Nunca agregues trabajos reales**, ni tuyos ni de otras personas: este repositorio es
  público.
- Si aparece un error con un documento real, reproduce el problema con contenido inventado
  y agrega ese caso aquí.
