# ADR-001: Python con FastAPI como lenguaje del backend

- **Estado:** Aceptada
- **Fecha:** 2026-12-17
- **Decisores:** Product Owner de Rewrif

## Contexto

Rewrif recibe un documento Word (.docx) o PDF y devuelve un .docx con formato APA 7.
El backend debe:

1. Leer y **modificar** archivos .docx existentes, y extraer estructura (texto, tamaños de
   fuente, posiciones) de archivos PDF.
2. Ejecutarse en un **hosting gratuito**: poca memoria RAM y servidores que se "duermen"
   cuando no hay tráfico, por lo que el tiempo de arranque importa.
3. Permitir, en la Fase 2, analizar referencias bibliográficas escritas en texto libre
   (procesamiento de lenguaje natural, NLP).
4. Llegar pronto a un MVP, con un único desarrollador que está aprendiendo.

Se consideró Rust por su rendimiento y su seguridad de memoria.

## Opciones consideradas

| Lenguaje | Editar .docx | Extraer de PDF | RAM / arranque | NLP (Fase 2) | Curva |
|---|---|---|---|---|---|
| Python (FastAPI) | Bueno (python-docx) | Muy bueno (pdfplumber) | Ligero / rápido | Excelente | Baja |
| Java (Spring Boot) | Excelente (Apache POI) | Excelente (PDFBox) | Pesado / lento | Bueno | Media |
| C# (.NET) | Excelente (Open XML SDK) | Bueno (PdfPig) | Medio | Regular | Media |
| TypeScript (Node) | Débil: crea, no edita | Bueno (pdf.js) | Medio | Regular | Baja |
| Go | Débil: las mejores librerías son de pago | Limitado | Excelente | Débil | Media |
| Rust | Débil: crea, no edita | Básico | Excelente | Débil | Alta |

## Decisión

Usar **Python 3.12+ con FastAPI** para el backend del MVP.

Rust **no se descarta**: cuando el MVP funcione se medirá el rendimiento (profiling). Si un
módulo resulta ser un cuello de botella real, se reescribirá en Rust y se llamará desde
Python con PyO3/maturin (Sprint 7, opcional).

## Justificación

- Es la única opción bien calificada en los cuatro criterios a la vez.
- El tiempo que percibe el usuario lo dominan la red (subir y descargar) y el arranque del
  servidor gratuito, no la CPU: procesar un documento de 30 páginas toma milisegundos.
  Un lenguaje más rápido apenas cambiaría la experiencia (evitar la optimización prematura).
- El ecosistema de NLP de Python es el más completo, lo que facilita la Fase 2.
- FastAPI valida automáticamente las entradas con Pydantic (útil para la seguridad) y
  genera la documentación OpenAPI de la API.
- Java fue el competidor más fuerte (Apache POI es superior a python-docx), pero su consumo
  de memoria y su arranque lento penalizan en un hosting gratuito.

## Consecuencias

- (+) MVP alcanzable en menos sprints.
- (+) Bajo consumo de recursos en el plan gratuito.
- (+) Rust queda como una optimización justificada con datos, no con intuición.
- (−) python-docx tiene límites para algunas estructuras avanzadas de Word; si aparecen,
  se resolverán manipulando el XML del documento con defusedxml.
- (−) Python usa más memoria que Rust o Go: se vigilará contra los límites del hosting.
- (−) Python no detecta errores de tipos al compilar: se compensa con type hints y mypy en CI.
