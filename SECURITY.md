# Política de seguridad

## Versiones con soporte

Rewrif está en desarrollo (antes de la versión 1.0.0). Solo la rama `main` recibe
correcciones de seguridad.

## Cómo reportar una vulnerabilidad

**No abras un Issue público** para reportar una vulnerabilidad: cualquiera podría verla
y aprovecharla antes de que esté corregida.

Repórtala de forma privada desde la pestaña **Security → Report a vulnerability** de este
repositorio (GitHub Private Vulnerability Reporting).

Incluye, si es posible:

- Descripción del problema y su impacto.
- Pasos para reproducirlo (por ejemplo, un archivo de ejemplo **sin datos personales**).
- Versión o commit afectado.

## Qué puedes esperar

- Confirmación de recibido en un máximo de 7 días.
- Información sobre el avance de la corrección.
- Reconocimiento en las notas de la versión, si lo deseas.

## Alcance

Nos interesan especialmente:

- Archivos `.docx` o `.pdf` capaces de ejecutar código, leer archivos del servidor
  (XXE) o agotar sus recursos (zip bombs, documentos enormes).
- Fugas de documentos o datos de otros usuarios.
- Saltos de los límites de tamaño o de peticiones.

Fuera de alcance: ataques de denegación de servicio por volumen y ataques que requieran
acceso físico al equipo del usuario.

## Privacidad

Rewrif no guarda los documentos que procesa (ver
[ADR-002](docs/adr/0002-sin-base-de-datos-en-mvp.md)).
