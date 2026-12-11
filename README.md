# Cibertools · CasAsir

CRUD de ciberherramientas en Flask, desplegado en el VPS **sauron** (79.137.76.223) con Docker Compose y Caddy,
y automatizado con GitHub Actions (lint → test → build → scan → deploy). Ver [entrega.md](entrega.md).

## URLs para comprobar

**No hace falta identificarse en ninguna:** la aplicación y la API son públicas y no tienen login.

| Qué | URL |
|---|---|
| Aplicación web (CRUD) | https://app.casasir.com |
| Health check de la app | https://app.casasir.com/health |
| API REST: índice de endpoints | https://api.casasir.com/ |
| API: listado de herramientas | https://api.casasir.com/herramientas |
| API: una herramienta | https://api.casasir.com/herramientas/1 |
| API: categorías | https://api.casasir.com/categorias |
| API: health | https://api.casasir.com/health |
| Redirección www → app | https://www.casasir.com |
| Repositorio | https://github.com/guillermoogallego13/app-casasir |
| Ejecuciones del workflow (Actions) | https://github.com/guillermoogallego13/app-casasir/actions |
| Workflow | [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml) |
| Imagen en GHCR (etiquetas SHA y latest) | https://github.com/guillermoogallego13/app-casasir/pkgs/container/app-casasir |

Todos los subdominios llevan certificado de Let's Encrypt obtenido automáticamente por Caddy
([caddy/Caddyfile](caddy/Caddyfile)).

## Probar en local

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -v
docker compose up -d --build
```
