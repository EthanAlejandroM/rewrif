# Arquitectura de Rewrif

Estilo: **monolito modular** con **arquitectura en capas**. Un solo servicio backend,
dividido internamente en módulos con responsabilidades claras.

## Vista general

```mermaid
flowchart LR
    U([Usuario]) -->|HTTPS| FE[Frontend<br/>React + TypeScript]
    FE -->|POST /api/v1/documents/format| API[API<br/>FastAPI]
    API --> VAL[Validación<br/>tipo real, tamaño,<br/>zip bomb, XXE]
    VAL --> R{¿Tipo?}
    R -->|.docx| RD[Lector DOCX]
    R -->|.pdf| RP[Lector PDF]
    RD --> M[(Modelo intermedio<br/>del documento)]
    RP --> M
    M --> F[Formateador APA 7]
    F --> W[Escritor DOCX]
    W -->|.docx formateado| FE
```

GitHub dibuja este diagrama automáticamente porque está escrito en
[Mermaid](https://mermaid.js.org/).

## Flujo de una petición

1. **Subida:** el navegador envía el archivo al backend por HTTPS.
2. **Validación:** se comprueba el tipo real (magic bytes), el tamaño y la estructura; se
   bloquean zip bombs y entidades externas XML (XXE). Lo inválido se rechaza aquí.
3. **Lectura:** un lector de `.docx` o de `.pdf` extrae el contenido (patrón *Adapter*).
4. **Modelo intermedio:** el contenido se convierte a una estructura neutral
   (títulos, párrafos, referencias…), independiente de Word o PDF.
5. **Reglas APA 7:** el formateador aplica la especificación (patrón *Strategy*: mañana
   podría existir un formateador IEEE sin tocar el resto).
6. **Escritura:** se genera un `.docx` **nuevo** desde el modelo, de modo que nada del
   archivo original (macros, objetos incrustados) llega al resultado.
7. **Respuesta:** se devuelve el archivo y se borran los temporales.

## Estructura prevista del repositorio

```text
rewrif/
├── frontend/                 # React + TypeScript + Vite
├── backend/
│   ├── app/
│   │   ├── api/              # Endpoints HTTP
│   │   ├── core/             # Configuración, seguridad, límites
│   │   ├── validation/       # Validación de archivos subidos
│   │   ├── readers/          # docx_reader.py, pdf_reader.py
│   │   ├── model/            # Modelo intermedio del documento
│   │   ├── formatters/apa7/  # Reglas APA 7
│   │   └── writers/          # docx_writer.py
│   └── tests/                # pytest + documentos de prueba
├── docs/                     # Planeación, ADRs, diagramas
└── .github/                  # CI/CD, plantillas de Issues y PRs
```

Las carpetas `frontend/` y `backend/` se crean en el Sprint 1.
