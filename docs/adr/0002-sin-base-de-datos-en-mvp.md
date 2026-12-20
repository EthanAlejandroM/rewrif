# ADR-002: Sin base de datos ni almacenamiento persistente en el MVP

- **Estado:** Aceptada
- **Fecha:** 2026-12-17
- **Decisores:** Product Owner de Rewrif

## Contexto

Los documentos que suben los usuarios pueden contener información personal o académica
sensible (nombres, trabajos sin publicar, datos de investigación). El MVP no tiene cuentas
de usuario ni historial. El presupuesto de infraestructura es $0.

## Opciones consideradas

1. Guardar los documentos originales y los resultados (por ejemplo, en un almacenamiento
   de objetos) para permitir descargas posteriores.
2. Guardar solo metadatos de uso en una base de datos.
3. **No guardar nada**: procesar cada documento durante la petición y borrarlo al terminar.

## Decisión

Opción 3. Cada documento se procesa en memoria o en un archivo temporal con nombre
aleatorio (UUID), y se borra en un bloque `finally` antes de terminar la petición, tanto si
el proceso sale bien como si falla. Los logs registran solo id de petición, tamaño, tipo,
duración y resultado, **nunca** el contenido ni el nombre original del archivo.

## Justificación

- **Privacidad por diseño y minimización de datos:** lo que no se guarda no se puede filtrar.
- Reduce la superficie de ataque: no hay base de datos que inyectar, respaldar ni proteger.
- Costo cero y menos componentes que operar.
- Facilita cumplir leyes de protección de datos personales.

## Consecuencias

- (+) Mayor seguridad y confianza del usuario ("tu documento no se guarda").
- (+) Arquitectura más simple: el servicio no guarda estado y puede reiniciarse sin perder nada.
- (−) El usuario debe descargar el resultado en el momento; no hay historial.
- (−) Las métricas de uso serán limitadas.
- Si en el futuro se agregan cuentas o historial, esta decisión se revisará en un nuevo ADR.
