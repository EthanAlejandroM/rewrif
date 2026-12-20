# ADR-003: Licencia AGPL-3.0 y modelo de negocio freemium

- **Estado:** Aceptada
- **Fecha:** 2026-12-17
- **Decisores:** Product Owner de Rewrif
- **Reemplaza:** la elección inicial de licencia MIT hecha al crear el repositorio

## Contexto

El repositorio se creó con licencia MIT, que permite a cualquiera copiar el código,
ofrecerlo como servicio propio y cobrar por él sin compartir sus cambios.

El objetivo del proyecto cambió: además de aprender, se quiere **generar ingresos** con un
modelo **freemium**: una versión gratuita con límites y planes de pago (mensual, anual
y posiblemente paquetes de créditos o un pase semestral).

Se quiere mantener el repositorio **público** por dos razones: las herramientas gratuitas
de GitHub para repositorios públicos (Actions sin límite de minutos, CodeQL, escaneo de
secretos) y el valor del proyecto como portafolio.

Casi no existe código todavía, así que cambiar la licencia ahora no tiene costo.

## Opciones consideradas

1. **Mantener MIT:** máxima libertad para terceros, incluido montar un servicio competidor
   cerrado con nuestro código.
2. **AGPL-3.0:** el código es libre, pero quien lo ofrezca como servicio en red, con o sin
   modificaciones, debe publicar el código fuente completo bajo la misma licencia.
3. **Repositorio privado, sin licencia abierta:** máxima protección, pero se pierden las
   herramientas gratuitas de seguridad y el valor como portafolio.

## Decisión

Licenciar Rewrif bajo la **GNU Affero General Public License v3.0 (AGPL-3.0)**.

El modelo freemium se implementará en una **Fase 3 (Monetización)**, después de lanzar el
MVP gratuito y comprobar que la gente lo usa.

## Justificación

- La AGPL cierra el "hueco del SaaS" de la GPL: obliga a publicar el código incluso
  cuando el software solo se usa a través de la web. Eso desanima a quien quiera copiar
  Rewrif para montar un servicio cerrado.
- Como **titular de los derechos de autor**, el autor puede cobrar por el servicio y
  ofrecer en el futuro licencias distintas (por ejemplo, módulos Pro privados).
- El repositorio sigue siendo público y conserva las herramientas gratuitas y el valor
  de portafolio.

## Consecuencias

- (+) Protección razonable frente a clones comerciales cerrados.
- (+) Se mantiene la libertad de relicenciar, mientras el autor sea el único titular.
- (−) **Obligación de la sección 13:** la aplicación web debe ofrecer a sus usuarios un
  enlace al código fuente (por ejemplo, "Código fuente" en el pie de página). Se agrega
  como requisito del MVP.
- (−) Si en el futuro otras personas contribuyen código, se necesitará un **acuerdo de
  contribución (CLA)** para conservar la libertad de relicenciar.
- (−) Las dependencias deben tener licencias **compatibles** con la AGPL-3.0. MIT, BSD
  y Apache-2.0 lo son. Se siguen prefiriendo dependencias permisivas, como pdfplumber
  en lugar de PyMuPDF, para no limitar opciones futuras de licenciamiento.
- (−) La AGPL no impide que alguien compita publicando su código. La ventaja competitiva
  sigue dependiendo de la calidad del servicio y de la marca.
- La monetización exigirá cuentas de usuario y una base de datos de usuarios y
  suscripciones (nunca de documentos). Eso modificará el ADR-002 cuando llegue la Fase 3.
- Los commits anteriores a este cambio siguen disponibles bajo MIT. Prácticamente no
  contienen código, así que el impacto es nulo.
