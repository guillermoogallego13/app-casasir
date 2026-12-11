# Examen DevSecOps · CI/CD con GitHub Actions

**Alumno:** Guillermo Gallego López · 2º CFGS ASIR · IES Politécnico Jesús Marín
**Profesora:** Marisa · **Fecha:** 11 de diciembre de 2026

Aplicación Flask CRUD (**Cibertools**, inventario de ciberherramientas con SQLite) desplegada en el VPS **sauron** (79.137.76.223) con Docker Compose y **Caddy** como proxy inverso con HTTPS automático en **https://app.casasir.com**. Cada cambio en `main` pasa por el workflow `.github/workflows/ci-cd.yml`:

**lint** (ruff + hadolint) → **test** (pytest) → **build** (imagen en GHCR con las etiquetas SHA y `latest`) → **scan** (Trivy, falla con CRITICAL) → **deploy** (SSH a sauron, `docker compose pull` + `up -d` y comprobación de `/health` con curl).

---

## 1. URL del repositorio y copia en Drive

- Repositorio: https://github.com/guillermoogallego13/app-casasir
- Copia de los materiales (workflow, capturas y este `entrega.md`): carpeta **examenes** del Drive.

## 2. Última ejecución en verde del workflow

- Ejecución #5 (commit `f05ae97`): https://github.com/guillermoogallego13/app-casasir/actions/runs/48773893669
- Historial completo: https://github.com/guillermoogallego13/app-casasir/actions

![Última ejecución en verde](docs/capturas/05-actions-verde-final.png)

## 3. Imagen en GHCR con la etiqueta del SHA

- Imagen: `ghcr.io/guillermoogallego13/app-casasir:f05ae971aea6ed09ffb85df3aac788d91f19a1b6`
- Paquete: https://github.com/guillermoogallego13/app-casasir/pkgs/container/app-casasir

![Imagen en GHCR con las etiquetas SHA y latest](docs/capturas/06-ghcr.png)

(La captura se hizo con la versión `0ce3612`; ahora `latest` y el SHA `f05ae97…` apuntan a la última imagen publicada, con el mismo formato de etiquetas.)

## 4. Prueba de despliegue

Cambio: **nombre y hora en el pie de página** (reloj en directo con la hora de Madrid). Se hace en `app/templates/base.html`, se sube a `main` y el pipeline lo lleva solo a producción.

**Antes** (versión `0ce3612`, pie sin hora):

![Aplicación antes del cambio](docs/capturas/01-app-antes.png)

**Después** (versión `f05ae97`, desplegada por el pipeline en https://app.casasir.com, con el reloj en el pie):

![Aplicación después del cambio](docs/capturas/02-app-despues.png)

## 5. Prueba de que el pipeline frena

Se provoca un fallo a propósito: un `import sys` sin usar en `wsgi.py`, que ruff detecta (`F401`), en la ejecución #2. El workflow se pone en rojo y las etapas siguientes, incluido **deploy**, no se ejecutan:

![Ejecución en rojo con deploy sin ejecutar](docs/capturas/03-actions-rojo.png)

Tras quitar el import (ejecución #3), el pipeline vuelve a verde y despliega:

![Ejecución del arreglo en verde](docs/capturas/04-actions-arreglo-verde.png)
