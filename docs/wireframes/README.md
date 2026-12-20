# Wireframes de Rewrif

Bocetos de **baja fidelidad** de las 4 pantallas del MVP (issue #4, T-02). Cada archivo
muestra la versión de escritorio y la de celular. Los círculos rojos numerados remiten a
las notas de este documento.

> **Baja fidelidad** significa que solo definen **estructura, contenido y flujo**: qué hay
> en cada pantalla, en qué orden y qué hace. Colores, tipografía e iconos definitivos se
> deciden después, en el diseño visual. Por eso todo está en grises.

## Flujo entre pantallas

```mermaid
flowchart LR
    I[1. Inicio] -->|Formatear documento| P[2. Procesando]
    P -->|éxito| R[3. Resultado]
    P -->|archivo inválido o fallo| E[4. Error]
    P -->|Cancelar| I
    R -->|Formatear otro documento| I
    E -->|Intentar con otro archivo| I
```

Es una sola página (SPA): las pantallas son estados de la misma vista, no páginas
separadas. Así no se recarga nada y el archivo nunca viaja en la URL.

## 1. Inicio

![Wireframe de la pantalla de inicio](01-inicio.svg)

1. **Zona de subida.** En escritorio se puede arrastrar el archivo o usar el botón. En
   celular no se arrastra, así que el texto cambia a "Toca para elegir tu archivo". El
   botón es un `<input type="file">` real, accesible con teclado (HU-01). El navegador
   solo valida extensión y tamaño para dar aviso rápido; la validación real es del
   servidor (HU-02).
2. **Opciones.** Tipo de trabajo (HU-11) y fuente (HU-09). Los valores por defecto,
   Estudiante y Times New Roman 12, son los más comunes, así que la mayoría no tendrá
   que tocar nada.
3. **Datos de la portada (opcional y plegado).** Al abrirlo muestra título, autores,
   afiliación, curso, docente y fecha (HU-08). Va plegado para no asustar a quien solo
   quiere formatear rápido.
4. **Botón principal.** Desactivado hasta que haya un archivo elegido. Es el único botón
   oscuro de la pantalla, para que la acción principal sea obvia.
5. **Aviso de privacidad** siempre visible, junto al botón de enviar (HU-03).
6. **Enlace "Código fuente"** en el pie de página de todas las pantallas: lo exige la
   licencia AGPL-3.0 (RF-13, HU-15).

## 2. Procesando

![Wireframe de la pantalla de procesamiento](02-procesando.svg)

1. **Pasos visibles.** Validar, aplicar formato y generar. Mostrar en qué paso va reduce
   la sensación de espera. Para los lectores de pantalla, esta zona usa
   `aria-live="polite"`, que anuncia cada cambio de paso.
2. **Barra de progreso** con `role="progressbar"`.
3. **Aviso de "servidor despertando".** Solo aparece si la respuesta tarda más de unos
   5 segundos. Es la consecuencia del hosting gratuito, que apaga el servidor cuando nadie
   lo usa: explicarlo evita que el usuario crea que la página se colgó.
4. **Cancelar** aborta la petición y vuelve a Inicio.

## 3. Resultado

![Wireframe de la pantalla de resultado](03-resultado.svg)

1. **Descargar .docx.** Es la acción principal. El nombre del archivo es el original con
   `_APA7` (HU-05).
2. **Cambios aplicados.** Resumen de lo que hizo el sistema (HU-13), para que el usuario
   sepa qué revisar.
3. **Advertencia honesta.** Rewrif ajusta el formato, pero no corrige el contenido de las
   citas (eso llegará en la Fase 2). Prometer de más genera desconfianza.
4. **Confirmación de privacidad.** El archivo ya se borró del servidor.

## 4. Error

![Wireframe de la pantalla de error](04-error.svg)

1. **Causa concreta** en lenguaje simple, nunca un código técnico ni un "Error 500".
2. **Cómo solucionarlo.** Cada error trae al menos una acción que el usuario puede tomar.
3. **Volver a intentar** lleva a Inicio sin recargar la página.
4. **Variantes.** Todos los errores usan este mismo diseño con distinto texto. La tabla
   rosada es una nota de diseño, no parte de la interfaz.

## Decisiones de diseño

| Decisión | Motivo |
|---|---|
| **Mobile-first** | Muchos estudiantes usan el celular. Se diseña primero para la pantalla pequeña y luego se amplía. |
| **Una sola columna centrada** | Una tarea, un camino. Sin distracciones. |
| **Una sola acción principal por pantalla** | El botón oscuro siempre es "lo siguiente que debes hacer". |
| **Errores con solución** | Un error sin salida hace que el usuario abandone. |
| **Privacidad visible** | El usuario sube trabajos propios: la confianza es parte del producto. |

## Accesibilidad (WCAG 2.2 AA)

- Todo se puede usar **solo con el teclado**, con un foco visible en cada elemento.
- Contraste de texto de al menos **4.5:1**.
- Cada campo del formulario tiene su `<label>`.
- Los cambios de estado (progreso, errores) se anuncian a los lectores de pantalla.
- Ningún mensaje depende solo del color: los estados llevan icono y texto.
