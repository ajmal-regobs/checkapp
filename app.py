import os
from flask import Flask, render_template, request, redirect, url_for
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

DATABASE_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
    f"@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT', '5432')}"
    f"/{os.getenv('POSTGRES_DATABASE')}"
)


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        conn.commit()


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.route("/")
def index():
    with get_conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT id, name, done FROM items ORDER BY id ASC")
        items = cur.fetchall()
    return render_template("index.html", items=items)


@app.route("/add", methods=["POST"])
def add():
    name = (request.form.get("name") or "").strip()
    if name:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("INSERT INTO items (name) VALUES (%s)", (name,))
            conn.commit()
    return redirect(url_for("index"))


@app.route("/toggle/<int:item_id>", methods=["POST"])
def toggle(item_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("UPDATE items SET done = NOT done WHERE id = %s", (item_id,))
        conn.commit()
    return redirect(url_for("index"))


@app.route("/remove/<int:item_id>", methods=["POST"])
def remove(item_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM items WHERE id = %s", (item_id,))
        conn.commit()
    return redirect(url_for("index"))


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")), debug=True)
