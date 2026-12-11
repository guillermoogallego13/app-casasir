# Examen DevSecOps · Despliegue automatizado con GitHub Actions

**Alumno:** Guillermo Gallego López · 2º CFGS ASIR · IES Politécnico Jesús Marín
**Profesora:** Marisa · **Fecha:** 11 de diciembre de 2026

**Repositorio:** https://github.com/guillermoogallego13/app-casasir

Aplicación Flask CRUD (**Cibertools**, inventario de ciberherramientas con SQLite) desplegada en el VPS **sauron** (79.137.76.223) con Docker Compose y **Caddy** como proxy inverso con HTTPS automático. Todas las URLs para comprobarlo están en el [README](README.md); ninguna necesita identificación.

## Dominios y subdominios utilizados

Dominio **casasir.com**: todos los registros A apuntan al VPS **sauron** (79.137.76.223) y cada subdominio lleva su certificado de Let's Encrypt obtenido por Caddy.

| Dominio / subdominio | Qué sirve | Punto del examen |
|---|---|---|
| https://app.casasir.com | Aplicación web Cibertools (CRUD) | 10 |
| https://app.casasir.com/health | Health check que comprueba la etapa deploy | 10 |
| https://api.casasir.com | API REST del CRUD en JSON (`/herramientas`, `/categorias`, `/health`) | 3 y 5 |
| https://www.casasir.com | Redirección permanente (301) a app.casasir.com | 5 |
| ghcr.io/guillermoogallego13/app-casasir | Imagen Docker publicada en GHCR (etiquetas SHA y `latest`) | 10 |

## Herramientas de seguridad utilizadas

| Herramienta / medida | Para qué | Dónde |
|---|---|---|
| **ruff** | Linter de Python: errores y malas prácticas en el código (imports sin usar, variables no definidas, bugs típicos) | Etapa 1 (lint) |
| **hadolint** | Linter del Dockerfile: buenas prácticas de construcción de imágenes | Etapa 1 (lint) |
| **pytest** | Pruebas automáticas: la app hace lo que debe (incluye códigos 400/404 ante datos inválidos) | Etapa 2 (test) |
| **Trivy** (`aquasec/trivy:0.69.3`) | Escáner de vulnerabilidades (CVE) de la imagen publicada; el pipeline falla con cualquier CRITICAL | Etapa 4 (scan) |
| **Permisos mínimos** del `GITHUB_TOKEN` | `contents: read` global; `packages: write` solo en build y `packages: read` solo en scan | `ci-cd.yml` |
| **Secrets de GitHub** | Clave SSH privada (`SSH_KEY`), host y usuario fuera del código y ocultos en los logs | Etapa 5 (deploy) |
| **Clave SSH exclusiva** para el despliegue | Par de claves solo para GitHub Actions; la privada no se queda en el servidor | sauron (`authorized_keys` de guillermo) |
| **HTTPS con Let's Encrypt** | Caddy obtiene y renueva solo los certificados; HTTP redirige a HTTPS | `caddy/Caddyfile` |
| **Contenedor sin root** | La app corre con el usuario `cibertools`; el código es de root y no se puede modificar | `Dockerfile` |
| **Red interna de Docker** | La app no publica puertos: solo Caddy (80/443) llega a ella | `compose.yaml` |
| **Consultas SQL parametrizadas** | Evitan la inyección SQL | `app/__init__.py` |

Trivy se ejecuta desde su imagen oficial con versión fijada y no con `aquasecurity/trivy-action`, porque en marzo de 2026 se comprometieron 76 de las 77 etiquetas de esa action (CVE-2026-33634); la 0.69.3 es una de las versiones declaradas seguras.

---

## 1. Instalar y endurecer un VPS con Ansible

No realizado por falta de tiempo.

## 2. Imagen Docker propia sobre Debian con buenas prácticas

Realizado (ejecución #6, commit `b7920f2`). El `Dockerfile` pasa de Alpine a **Debian trixie** (`python:3.13-slim-trixie`):

- **Dos etapas** (multi-stage): la primera instala las dependencias en `/install` y la final solo copia el resultado, sin restos de la instalación.
- **Usuario de sistema sin privilegios** `cibertools` (uid 10001, sin shell ni home). El código es propiedad de root, así que la app no puede modificarse a sí misma.
- Versiones fijadas en `requirements.txt`, pip sin caché, `.dockerignore` y etiquetas `LABEL` OCI.
- `HEALTHCHECK` con Python, sin instalar curl ni wget.
- Pasa **hadolint** (lint) y **Trivy** sin vulnerabilidades CRITICAL (scan).

![Ejecución #6 en verde con la imagen Debian, la API y los subdominios](docs/capturas/09-actions-ampliacion.png)

## 3. CRUD con doble factor y APIs en subdominios propios

Realizado en parte: **la API del CRUD publicada en su propio subdominio**. La autenticación de doble factor (TOTP con QR) y la API externa en otro subdominio no se han hecho por falta de tiempo.

La API REST en JSON está publicada en **https://api.casasir.com** (Caddy reescribe `/<ruta>` a `/api/<ruta>` de la app):

| Endpoint | Devuelve |
|---|---|
| `GET /` | Índice de endpoints y versión |
| `GET /herramientas` | Listado de herramientas |
| `GET /herramientas/<id>` | Una herramienta (404 si no existe) |
| `GET /categorias` | Categorías válidas |
| `GET /health` | Estado de la app |

Tiene 2 pruebas de pytest nuevas (7 en total).

![API en https://api.casasir.com/herramientas](docs/capturas/07-api.png)

## 4. Adminer y Portainer sin exponerlos de forma insegura

Realizado en parte: **Portainer**. Adminer no se ha hecho por falta de tiempo.

Portainer (contenedor `portainer` en sauron) **no publica ningún puerto a Internet**: solo es accesible desde la red interna de Docker. Para administrarlo se abre un **túnel SSH** desde el PC con el alias `sauron-guillermo` (usuario guillermo, autenticación por clave):

```
ssh -N -L 9000:172.21.0.6:9000 sauron-guillermo
```

- `-N`: no abre shell, solo el túnel.
- `-L 9000:172.21.0.6:9000`: el puerto 9000 del PC se reenvía, cifrado por SSH, al puerto 9000 del contenedor Portainer (IP interna obtenida con `docker inspect portainer`).

Con el túnel abierto se entra en **http://localhost:9000**. Sin acceso SSH a sauron no hay forma de llegar a Portainer.

![Portainer a través del túnel SSH en localhost:9000](docs/capturas/10-portainer-tunel.png)

## 5. Varios subdominios con Let's Encrypt mediante Caddy

Realizado. `caddy/Caddyfile` publica tres subdominios, y Caddy obtiene y renueva solo un certificado para cada uno:

- `app.casasir.com` → la aplicación web.
- `api.casasir.com` → la API (punto 3).
- `www.casasir.com` → redirección permanente (301) a `app.casasir.com`.

El Caddyfile se monta como carpeta (`./caddy:/etc/caddy`) y la etapa deploy ejecuta `caddy reload`, de modo que los cambios del Caddyfile también llegan solos a producción.

![Redirección 301 de www a app](docs/capturas/08-www-redireccion.png)

---

## 10. Despliegue de la aplicación Flask con GitHub Actions

Cada cambio en `main` pasa por el workflow [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml), con 5 etapas encadenadas con `needs` (si una falla, las siguientes no se ejecutan):

**lint** (ruff + hadolint) → **test** (pytest) → **build** (imagen en GHCR con las etiquetas SHA y `latest`) → **scan** (Trivy, falla con CRITICAL) → **deploy** (solo en main: SSH a sauron, `docker compose pull` + `up -d` y comprobación de `/health` con curl).

El workflow no contiene `continue-on-error`, `|| true` ni `exit-code: 0`: un pipeline en verde significa que todo ha pasado de verdad.

**Herramientas de detección de vulnerabilidades y errores del pipeline:**

- **ruff**: análisis estático del código Python (etapa lint).
- **hadolint**: análisis estático del Dockerfile (etapa lint).
- **pytest**: pruebas automáticas de la aplicación (etapa test).
- **Trivy**: escaneo de CVE de la imagen publicada en GHCR; el pipeline falla con cualquier vulnerabilidad CRITICAL (etapa scan).

### 10.1. URL del repositorio y copia en Drive

- Repositorio: https://github.com/guillermoogallego13/app-casasir
- Copia de los materiales (workflow, capturas y este `entrega.md`): carpeta **examenes** del Drive.

### 10.2. Última ejecución en verde del workflow

- Última ejecución, #6 (commit `b7920f2`): https://github.com/guillermoogallego13/app-casasir/actions/runs/48775652256
- Ejecución #5 (prueba de despliegue, commit `f05ae97`): https://github.com/guillermoogallego13/app-casasir/actions/runs/48773893669
- Historial completo: https://github.com/guillermoogallego13/app-casasir/actions

![Ejecución #5 en verde](docs/capturas/05-actions-verde-final.png)

### 10.3. Imagen en GHCR con la etiqueta del SHA

- Imagen: `ghcr.io/guillermoogallego13/app-casasir:b7920f2c6eee8698fe5a04b3543159956af966be`
- Paquete: https://github.com/guillermoogallego13/app-casasir/pkgs/container/app-casasir

![Imagen en GHCR con las etiquetas SHA y latest](docs/capturas/06-ghcr.png)

(La captura se hizo con la versión `0ce3612`; cada ejecución publica la imagen con su SHA y mueve `latest` a la última, con el mismo formato de etiquetas.)

### 10.4. Prueba de despliegue

Cambio: **nombre y hora en el pie de página** (reloj en directo con la hora de Madrid). Se hace en `app/templates/base.html`, se sube a `main` y el pipeline lo lleva solo a producción.

**Antes** (versión `0ce3612`, pie sin hora):

![Aplicación antes del cambio](docs/capturas/01-app-antes.png)

**Después** (versión `f05ae97`, desplegada por el pipeline en https://app.casasir.com, con el reloj en el pie):

![Aplicación después del cambio](docs/capturas/02-app-despues.png)

### 10.5. Prueba de que el pipeline frena

Se provoca un fallo a propósito: un `import sys` sin usar en `wsgi.py`, que ruff detecta (`F401`), en la ejecución #2. El workflow se pone en rojo y las etapas siguientes, incluido **deploy**, no se ejecutan:

![Ejecución en rojo con deploy sin ejecutar](docs/capturas/03-actions-rojo.png)

Tras quitar el import (ejecución #3), el pipeline vuelve a verde y despliega:

![Ejecución del arreglo en verde](docs/capturas/04-actions-arreglo-verde.png)
