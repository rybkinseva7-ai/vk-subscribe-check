from flask import Flask, request
import sqlite3

app = Flask(__name__)
CONFIRMATION_CODE = "e03e61a9"
SECRET = "4d65ae60"

def db():
    return sqlite3.connect("subs.db")

conn = db()
conn.execute("""
CREATE TABLE IF NOT EXISTS subscribers(
    user_id INTEGER PRIMARY KEY
)
""")
conn.commit()
conn.close()

@app.route("/", methods=["POST"])
def callback():
    data = request.json

    if data.get("type") == "confirmation":
        return CONFIRMATION_CODE

    if data.get("secret") != SECRET:
        return "forbidden"

    if data["type"] == "group_join":
        uid = data["object"]["user_id"]
        conn = db()
        conn.execute("INSERT OR REPLACE INTO subscribers(user_id) VALUES(?)", (uid,))
        conn.commit()
        conn.close()

    elif data["type"] == "group_leave":
        uid = data["object"]["user_id"]
        conn = db()
        conn.execute("DELETE FROM subscribers WHERE user_id=?", (uid,))
        conn.commit()
        conn.close()

    return "ok"

@app.route("/check/<int:user_id>")
def check(user_id):
    conn = db()
    row = conn.execute("SELECT user_id FROM subscribers WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return "1" if row else "0"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
