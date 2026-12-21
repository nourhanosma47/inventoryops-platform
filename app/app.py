import os

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME", "appdb"),
        user=os.getenv("DB_USER", "appuser"),
        password=os.getenv("DB_PASSWORD", "apppass"),
    )


def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS items ("
            "id SERIAL PRIMARY KEY, name TEXT NOT NULL)"
        )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/items")
def list_items():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, name FROM items")
        return jsonify([{"id": r[0], "name": r[1]} for r in cur.fetchall()])


@app.post("/items")
def add_item():
    name = request.get_json().get("name")
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO items (name) VALUES (%s) RETURNING id", (name,)
        )
        return jsonify(id=cur.fetchone()[0], name=name), 201


init_db()
