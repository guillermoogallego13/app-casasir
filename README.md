# Cibertools · CasAsir

CRUD de ciberherramientas en Flask, desplegado en https://app.casasir.com con GitHub Actions
(lint → test → build → scan → deploy). Ver [entrega.md](entrega.md).

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -v
docker compose up -d --build
```
