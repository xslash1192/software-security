import os
import sqlite3
import subprocess
import bcrypt
from flask import Flask, request

app = Flask(__name__)

# Secrets safely loaded from environment variables
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
DB_PASSWORD = os.getenv("DB_PASSWORD")

@app.route("/user")
def user():
    name = request.args.get("name", "")
    con = sqlite3.connect("app.db")
    # Parameterized query protects against SQL injection
    q = "SELECT * FROM users WHERE name = ?"
    return str(con.execute(q, (name,)).fetchall())

@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # Passing an argument list with shell=False (default) prevents OS command injection
    return subprocess.check_output(["ping", "-c", "1", host])

def store_password(pw):
    # Replaced weak MD5 with secure bcrypt hashing
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

if __name__ == "__main__":
    app.run(debug=False)