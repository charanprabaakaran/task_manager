
import os
import sqlite3
from flask import Flask, request, jsonify, render_template
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

DB_PATH = os.getenv("DB_PATH", "tasks.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN DEFAULT 0
        );
    """)
    conn.commit()
    conn.close()

# Runs on module import so Gunicorn initializes the database table
init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    conn = get_db()
    rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id DESC;").fetchall()
    conn.close()
    tasks = [{"id": r["id"], "title": r["title"], "done": bool(r["done"])} for r in rows]
    return jsonify({"tasks": tasks})

@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    title = data.get("title", "")
    if not isinstance(title, str):
        return jsonify({"error": "Title must be a string"}), 400
    title = title.strip()
    if not title:
        return jsonify({"error": "Title required"}), 400
    conn = get_db()
    cur = conn.execute("INSERT INTO tasks (title) VALUES (?);", (title,))
    task_id = cur.lastrowid
    conn.commit()
    conn.close()
    return jsonify({"id": task_id, "title": title, "done": False}), 201

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
    conn.commit()
    conn.close()
    return jsonify({"deleted": task_id}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
