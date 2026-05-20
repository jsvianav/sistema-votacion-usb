"""
API REST del Sistema de Votación
Facultad de Ingeniería USB Cali - 2025
"""

import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ────────────────────────────────────────────
# Conexión a la base de datos
# ────────────────────────────────────────────

def get_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", 5432)),
        dbname=os.environ.get("POSTGRES_DB", "votacion"),
        user=os.environ.get("POSTGRES_USER", "admin"),
        password=os.environ.get("POSTGRES_PASSWORD", "secret123"),
    )


def wait_for_db(retries: int = 30, delay: float = 2.0) -> None:
    """Espera a que PostgreSQL esté listo antes de arrancar."""
    for attempt in range(1, retries + 1):
        try:
            conn = get_connection()
            conn.close()
            print(f"[DB] Conexión establecida en el intento {attempt}.")
            return
        except psycopg2.OperationalError:
            print(f"[DB] Esperando a PostgreSQL... intento {attempt}/{retries}")
            time.sleep(delay)
    raise RuntimeError("No se pudo conectar a la base de datos tras varios intentos.")


# ────────────────────────────────────────────
# Endpoints
# ────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    """Health check usado por Docker."""
    try:
        conn = get_connection()
        conn.close()
        return jsonify({"status": "ok"}), 200
    except Exception:
        return jsonify({"status": "db_unavailable"}), 503


@app.route("/candidatos", methods=["GET"])
def get_candidatos():
    """Devuelve la lista de candidatos (mascotas)."""
    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT id, nombre, emoji, descripcion FROM candidatos ORDER BY id")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([dict(r) for r in rows]), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/votar", methods=["POST"])
def votar():
    """
    Registra un voto.
    Body JSON: { "codigo": "str", "candidato_id": int }
    La restricción UNIQUE en votos.codigo garantiza un voto por estudiante.
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"exito": False, "mensaje": "El cuerpo de la petición debe ser JSON válido."}), 400

    codigo = str(payload.get("codigo", "")).strip()
    candidato_id = payload.get("candidato_id")

    # Validación de campos
    if not codigo:
        return jsonify({"exito": False, "mensaje": "El código de estudiante es requerido."}), 400
    if not candidato_id or not isinstance(candidato_id, int):
        return jsonify({"exito": False, "mensaje": "Debes seleccionar un candidato válido."}), 400

    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Verificar si el candidato existe
        cur.execute("SELECT id FROM candidatos WHERE id = %s", (candidato_id,))
        if not cur.fetchone():
            cur.close(); conn.close()
            return jsonify({"exito": False, "mensaje": "El candidato seleccionado no existe."}), 400

        # Verificar si el código ya votó (respuesta amigable antes del INSERT)
        cur.execute("SELECT codigo FROM votos WHERE codigo = %s", (codigo,))
        if cur.fetchone():
            cur.close(); conn.close()
            return jsonify({"exito": False, "mensaje": "Ya registraste tu voto anteriormente."}), 200

        # Registrar el voto
        cur.execute(
            "INSERT INTO votos (codigo, candidato_id) VALUES (%s, %s)",
            (codigo, candidato_id),
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"exito": True, "mensaje": "¡Voto registrado exitosamente!"}), 200

    except psycopg2.errors.UniqueViolation:
        # Condición de carrera: dos peticiones simultáneas con el mismo código
        return jsonify({"exito": False, "mensaje": "Ya registraste tu voto anteriormente."}), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/resultados", methods=["GET"])
def resultados():
    """Devuelve el conteo de votos agrupado por candidato, ordenado de mayor a menor."""
    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""
            SELECT
                c.id,
                c.nombre,
                c.emoji,
                COUNT(v.id) AS votos
            FROM candidatos c
            LEFT JOIN votos v ON c.id = v.candidato_id
            GROUP BY c.id, c.nombre, c.emoji
            ORDER BY votos DESC, c.id
        """)
        rows = cur.fetchall()
        total = sum(r["votos"] for r in rows)
        cur.close()
        conn.close()
        return jsonify({"candidatos": [dict(r) for r in rows], "total": total}), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ────────────────────────────────────────────
# Arranque
# ────────────────────────────────────────────

if __name__ == "__main__":
    wait_for_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
