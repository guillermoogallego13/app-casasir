"""CasAsir Cibertools: CRUD de ciberherramientas en Flask + SQLite."""

import os
import sqlite3

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, url_for

CATEGORIAS = [
    "Reconocimiento",
    "Análisis de vulnerabilidades",
    "Explotación",
    "Contraseñas",
    "Redes",
    "Forense",
    "Defensa",
    "DevSecOps",
]

SEMILLA = [
    ("Nmap", "Reconocimiento", "Escáner de puertos y servicios de red."),
    ("Trivy", "DevSecOps", "Escáner de vulnerabilidades de imágenes y dependencias."),
    ("Wireshark", "Redes", "Analizador de tráfico de red."),
    ("Hashcat", "Contraseñas", "Recuperación de contraseñas por GPU."),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(g.db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db(db_path):
    con = sqlite3.connect(db_path)
    con.execute(
        """CREATE TABLE IF NOT EXISTS herramientas (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               nombre TEXT NOT NULL,
               categoria TEXT NOT NULL,
               descripcion TEXT NOT NULL DEFAULT ''
           )"""
    )
    if con.execute("SELECT COUNT(*) FROM herramientas").fetchone()[0] == 0:
        con.executemany(
            "INSERT INTO herramientas (nombre, categoria, descripcion) VALUES (?, ?, ?)", SEMILLA
        )
    con.commit()
    con.close()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "cambia-esta-clave"),
        DATABASE=os.environ.get("DATABASE", "/data/cibertools.db"),
        APP_VERSION=os.environ.get("APP_VERSION", "local"),
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(os.path.dirname(app.config["DATABASE"]) or ".", exist_ok=True)
    init_db(app.config["DATABASE"])

    @app.before_request
    def _abrir_db():
        g.db_path = app.config["DATABASE"]

    @app.teardown_appcontext
    def _cerrar_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.context_processor
    def _globales():
        return {"version": app.config["APP_VERSION"][:7], "categorias": CATEGORIAS}

    def _leer_formulario():
        nombre = request.form.get("nombre", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        if not nombre or categoria not in CATEGORIAS:
            return None
        return nombre, categoria, descripcion

    def _herramienta(hid):
        fila = get_db().execute("SELECT * FROM herramientas WHERE id = ?", (hid,)).fetchone()
        if fila is None:
            abort(404)
        return fila

    @app.get("/health")
    def health():
        get_db().execute("SELECT 1")
        return jsonify(status="ok", version=app.config["APP_VERSION"]), 200

    # --- API REST (publicada en https://api.casasir.com) -------------------
    @app.get("/api/")
    def api_index():
        return jsonify(
            servicio="Cibertools API",
            version=app.config["APP_VERSION"],
            endpoints=["/herramientas", "/herramientas/<id>", "/categorias", "/health"],
        )

    @app.get("/api/health")
    def api_health():
        return health()

    @app.get("/api/categorias")
    def api_categorias():
        return jsonify(CATEGORIAS)

    @app.get("/api/herramientas")
    def api_herramientas():
        filas = get_db().execute("SELECT * FROM herramientas ORDER BY nombre COLLATE NOCASE")
        return jsonify([dict(f) for f in filas])

    @app.get("/api/herramientas/<int:hid>")
    def api_herramienta(hid):
        return jsonify(dict(_herramienta(hid)))

    @app.get("/")
    def index():
        q = request.args.get("q", "").strip()
        sql = "SELECT * FROM herramientas"
        params = ()
        if q:
            sql += " WHERE nombre LIKE ? OR categoria LIKE ?"
            params = (f"%{q}%", f"%{q}%")
        filas = get_db().execute(sql + " ORDER BY nombre COLLATE NOCASE", params).fetchall()
        return render_template("index.html", herramientas=filas, q=q)

    @app.route("/nueva", methods=["GET", "POST"])
    def crear():
        if request.method == "POST":
            datos = _leer_formulario()
            if datos is None:
                flash("Nombre y categoría son obligatorios.", "error")
                return render_template("form.html", h=request.form, titulo="Nueva herramienta"), 400
            db = get_db()
            db.execute(
                "INSERT INTO herramientas (nombre, categoria, descripcion) VALUES (?, ?, ?)", datos
            )
            db.commit()
            flash(f"«{datos[0]}» añadida.", "ok")
            return redirect(url_for("index"))
        return render_template("form.html", h={}, titulo="Nueva herramienta")

    @app.route("/editar/<int:hid>", methods=["GET", "POST"])
    def editar(hid):
        h = _herramienta(hid)
        if request.method == "POST":
            datos = _leer_formulario()
            if datos is None:
                flash("Nombre y categoría son obligatorios.", "error")
                return render_template("form.html", h=request.form, titulo="Editar herramienta"), 400
            db = get_db()
            db.execute(
                "UPDATE herramientas SET nombre = ?, categoria = ?, descripcion = ? WHERE id = ?",
                (*datos, hid),
            )
            db.commit()
            flash(f"«{datos[0]}» actualizada.", "ok")
            return redirect(url_for("index"))
        return render_template("form.html", h=h, titulo="Editar herramienta")

    @app.post("/borrar/<int:hid>")
    def borrar(hid):
        h = _herramienta(hid)
        db = get_db()
        db.execute("DELETE FROM herramientas WHERE id = ?", (hid,))
        db.commit()
        flash(f"«{h['nombre']}» eliminada.", "ok")
        return redirect(url_for("index"))

    return app
