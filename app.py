import sqlite3
import os
from flask import Flask, request, jsonify, g

# a small REST api for notes, backed by sqlite. full CRUD.
# pip install flask, then python app.py
# endpoints:
#   GET    /notes        list all
#   POST   /notes        make one  {"text": "..."}
#   GET    /notes/<id>   get one
#   PUT    /notes/<id>   update one
#   DELETE /notes/<id>   delete one

app = Flask(__name__)
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.db")


def db():
    # reuse one connection per request
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    conn = g.pop("db", None)
    if conn:
        conn.close()


def init():
    # make the table the first time
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS notes "
                 "(id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT)")
    conn.commit()
    conn.close()


@app.route("/notes", methods=["GET"])
def list_notes():
    rows = db().execute("SELECT * FROM notes").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/notes", methods=["POST"])
def add_note():
    text = request.json.get("text", "")
    cur = db().execute("INSERT INTO notes (text) VALUES (?)", (text,))
    db().commit()
    return jsonify({"id": cur.lastrowid, "text": text}), 201


@app.route("/notes/<int:nid>", methods=["GET"])
def get_note(nid):
    row = db().execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


@app.route("/notes/<int:nid>", methods=["PUT"])
def update_note(nid):
    text = request.json.get("text", "")
    db().execute("UPDATE notes SET text=? WHERE id=?", (text, nid))
    db().commit()
    return jsonify({"id": nid, "text": text})


@app.route("/notes/<int:nid>", methods=["DELETE"])
def delete_note(nid):
    db().execute("DELETE FROM notes WHERE id=?", (nid,))
    db().commit()
    return jsonify({"deleted": nid})


if __name__ == "__main__":
    init()
    app.run(debug=True)
