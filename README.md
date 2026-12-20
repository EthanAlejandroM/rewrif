# Rewrif

Aplicación web que reformatea documentos Word y PDF a normas **APA 7.ª edición**.

Sube un archivo `.docx` o `.pdf` y descarga un `.docx` con márgenes, fuente, interlineado,
sangrías, niveles de títulos, portada y lista de referencias en formato APA 7.
**Tu documento no se guarda**: se procesa y se borra al terminar.

> 🚧 **Estado:** Sprint 0 — planeación y diseño. Aún no hay una versión funcional.

## Características previstas (MVP)

- Subida de archivos `.docx` y `.pdf` (máx. 10 MB).
- Formato de página APA 7: márgenes de 2.54 cm, fuente, interlineado doble, sangría de primera línea, número de página.
- Detección y formato de títulos en los 5 niveles APA.
- Portada de estudiante generada desde un formulario.
- Lista de referencias en orden alfabético con sangría francesa.
- Descarga del resultado en `.docx` editable.

## Tecnologías

| Capa | Tecnología |
|---|---|
| Frontend | React + TypeScript + Vite + Tailwind CSS |
| Backend | Python 3.12+ + FastAPI |
| Documentos | python-docx, pdfplumber, defusedxml |
| Infraestructura | Docker, GitHub Actions |

Las razones de cada decisión están en [`docs/adr/`](docs/adr/).

## Documentación

- [Planeación y diseño (Sprint 0)](docs/planeacion/Rewrif_Planeacion_Sprint0.docx)
- [Arquitectura](docs/arquitectura.md)
- [Decisiones de arquitectura (ADR)](docs/adr/)
- [Política de seguridad](SECURITY.md)

## Hoja de ruta

| Sprint | Objetivo |
|---|---|
| S0 | Planeación y diseño |
| S1 | Fundaciones: estructura, Docker, CI |
| S2 | Subida segura de archivos |
| S3 | Núcleo APA para `.docx` |
| S4 | Títulos, portada y referencias |
| S5 | Soporte para PDF |
| S6 | Despliegue y endurecimiento de seguridad → v1.0.0 |
| S7 | Optimización con Rust (opcional) |
| Fase 2 | Corrección del contenido de las referencias |
| Fase 3 | Monetización: cuentas de usuario y planes de pago (modelo freemium) |

## Forma de trabajo

- **GitHub Flow:** `main` siempre estable; cada cambio en su rama y entra por Pull Request.
- **Conventional Commits:** `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`.
- **Versionado semántico:** `MAYOR.MENOR.PARCHE`.
- Los mensajes de commit se validan automáticamente con **pre-commit**.

Las reglas completas y cómo preparar tu entorno están en [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

Copyright (C) 2026 Ethan Alejandro

Rewrif es software libre: puedes redistribuirlo y modificarlo bajo los términos de la
[GNU Affero General Public License v3.0](LICENSE) publicada por la Free Software Foundation.

Si ofreces una versión de Rewrif (modificada o no) como servicio a través de una red,
debes poner su código fuente completo a disposición de sus usuarios bajo la misma licencia.
Los motivos de esta elección están en el [ADR-003](docs/adr/0003-licencia-agpl-y-modelo-freemium.md).
