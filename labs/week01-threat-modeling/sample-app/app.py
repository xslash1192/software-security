"""
Tiny sample web app for Week 1 threat modeling - SECURED VERSION.
"""
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import sqlite3, os

app = Flask(__name__)
DB = "notes.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    con.commit()
    con.close()

@app.route("/notes", methods=["GET", "POST"])
def notes():
    con = sqlite3.connect(DB)
    if request.method == "POST":
        # Safely parse JSON data even if headers or body are missing
        data = request.get_json(silent=True) or {}
        owner = data.get("owner", "anon")
        body = data.get("body", "")
        
        con.execute("INSERT INTO notes (owner, body) VALUES (?, ?)", (owner, body))
        
        # Fixed the bug where 'body' was a literal string instead of the variable
        log_message = f"{owner} added note: {body}"
        con.execute("INSERT INTO logs (content) VALUES (?)", (log_message,))
        con.commit()
        
    rows = con.execute("SELECT id, owner, body FROM notes").fetchall()
    con.close()
    return jsonify(rows)

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
        
    f = request.files["file"]
    if f.filename == '':
        return jsonify({"error": "No file selected"}), 400

    # FIX: Use secure_filename to strip path traversal characters (e.g., ../)
    filename = secure_filename(f.filename)
    if not filename:
        return jsonify({"error": "Invalid filename"}), 400

    f.save(os.path.join(UPLOAD_DIR, filename))
    return {"saved": filename}

@app.route("/files/<name>")
def files(name):
    safe_name = secure_filename(name)
    if not safe_name:
        return jsonify({"error": "Invalid filename"}), 400
    return send_from_directory(UPLOAD_DIR, safe_name)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)