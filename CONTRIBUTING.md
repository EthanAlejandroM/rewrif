# Guía de contribución

Reglas para trabajar en Rewrif. Aplican también al autor del proyecto: son lo que
mantiene el historial limpio y el código revisado.

## 1. Preparar el entorno (una sola vez por cada clon)

Los *hooks* de Git que validan los commits **no se descargan con el repositorio**:
hay que activarlos en cada equipo.

```powershell
pip install pre-commit
pre-commit install
```

`pre-commit install` activa dos hooks (configurados en `.pre-commit-config.yaml`):

- **pre-commit:** revisa los archivos antes de cada commit (espacios sobrantes, YAML
  válido, archivos pesados, llaves privadas, commits directos en `main`).
- **commit-msg:** revisa que el mensaje siga las reglas de la sección 3.

La primera ejecución descarga las herramientas y tarda un poco; después es instantánea.

Para revisar todos los archivos manualmente:

```powershell
pre-commit run --all-files
```

## 2. Ramas (GitHub Flow)

- `main` siempre está estable y desplegable. **Nunca se hace commit directo en `main`**
  (el hook `no-commit-to-branch` lo impide).
- Cada historia, corrección o tarea va en su propia rama, creada desde `main` actualizado:

| Prefijo | Uso | Ejemplo |
|---|---|---|
| `feat/` | Nueva funcionalidad | `feat/subida-archivos` |
| `fix/` | Corrección de un error | `fix/sangria-referencias` |
| `docs/` | Solo documentación | `docs/wireframes` |
| `chore/` | Configuración y mantenimiento | `chore/reglas-commits` |
| `test/` | Solo pruebas | `test/corpus-documentos` |
| `refactor/` | Mejora interna sin cambiar comportamiento | `refactor/modelo-intermedio` |
| `ci/` | Integración continua | `ci/pipeline-backend` |

- Nombres en minúsculas, con palabras separadas por guiones.
- Todo cambio entra a `main` mediante un **Pull Request**.

## 3. Mensajes de commit (Conventional Commits)

Formato:

```text
<tipo>(<alcance opcional>): <descripción>

<cuerpo opcional: qué cambia y por qué>

<pie opcional: Closes #12, BREAKING CHANGE: ...>
```

### Tipos permitidos

| Tipo | Cuándo usarlo | Efecto en la versión (SemVer) |
|---|---|---|
| `feat` | Nueva funcionalidad para el usuario | Sube MENOR (0.**1**.0 → 0.**2**.0) |
| `fix` | Corrección de un error | Sube PARCHE (0.1.**0** → 0.1.**1**) |
| `docs` | Solo documentación | — |
| `style` | Formato del código, sin cambiar lógica | — |
| `refactor` | Reestructurar código sin cambiar su comportamiento | — |
| `perf` | Mejora de rendimiento | Sube PARCHE |
| `test` | Agregar o corregir pruebas | — |
| `build` | Dependencias, Docker, empaquetado | — |
| `ci` | GitHub Actions y automatización | — |
| `chore` | Mantenimiento que no encaja en los anteriores | — |
| `revert` | Deshacer un commit anterior | Según lo revertido |

Un `!` después del tipo, o `BREAKING CHANGE:` en el pie, indica un cambio incompatible y
sube la versión MAYOR (**1**.0.0 → **2**.0.0).

### Alcances sugeridos

`backend`, `frontend`, `apa`, `upload`, `pdf`, `docx`, `security`, `docs`, `deps`.

### Reglas de redacción

1. El **tipo** va en inglés y en minúscula; la **descripción**, en español.
2. La descripción empieza en **minúscula**, en **infinitivo** y **sin punto final**:
   `agregar`, `corregir`, `validar`; no `agregado`, `Corrige` ni `corregí`.
3. Primera línea de **72 caracteres o menos**.
4. Un commit = **un cambio lógico**. Si necesitas un "y" para describirlo, probablemente
   son dos commits.
5. El cuerpo explica el **porqué**; el **qué** ya lo muestra el diff.

### Ejemplos

```text
feat(upload): validar magic bytes de archivos docx y pdf
fix(apa): aplicar sangría francesa en referencias de varias líneas
docs(adr): registrar decisión sobre almacenamiento temporal
test(docx): agregar corpus con títulos de cinco niveles
refactor(backend)!: renombrar el endpoint de formato a /v1/documents/format
```

Mensajes que el hook **rechaza**:

```text
cambios varios              → falta el tipo
Feat: subida de archivos    → el tipo debe ir en minúscula
feat: Subida de archivos    → la descripción debe empezar en minúscula
feature(upload): subida     → "feature" no es un tipo permitido
```

## 4. Pull Requests

1. Sube tu rama y abre un PR hacia `main`. La plantilla trae la *Definition of Done*.
2. El título del PR sigue el mismo formato que un commit, porque puede terminar siendo
   el mensaje del commit en `main`.
3. Enlaza la historia con `Closes #N`.
4. Revisa tu propio diff en **Files changed** antes de fusionar.
5. Después de fusionar, borra la rama y actualiza tu `main` local:

```powershell
git switch main
git pull
git branch -d nombre-de-la-rama
```

## 5. Seguridad

- **Nunca** subas secretos (contraseñas, tokens, llaves). Van en variables de entorno o
  en GitHub Secrets. El hook `detect-private-key` bloquea llaves privadas en cada commit,
  y desde el Sprint 1 el CI revisará cada Pull Request con `gitleaks` buscando tokens y
  contraseñas.
- **Nunca** subas documentos reales de usuarios. Los documentos de prueba van en
  `backend/tests/fixtures/` y no contienen datos personales.
- Para reportar vulnerabilidades, sigue [SECURITY.md](SECURITY.md).
