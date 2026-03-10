from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import sqlite3
import os
import qrcode

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
QR_FOLDER = "qr_codes"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)


# ---------- DATABASE ----------

def init_db():

    conn = sqlite3.connect("projects.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS projects(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        roll TEXT,
        title TEXT,
        description TEXT,
        video TEXT,
        rating INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


init_db()


def get_db():
    return sqlite3.connect("projects.db")


# ---------- REGISTER PROJECT ----------

@app.route("/register", methods=["POST"])
def register():

    name = request.form["name"]
    roll = request.form["roll"]
    title = request.form["title"]
    description = request.form["description"]

    video = request.files["video"]

    filename = video.filename
    video_path = os.path.join(UPLOAD_FOLDER, filename)

    video.save(video_path)

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO projects(name,roll,title,description,video) VALUES(?,?,?,?,?)",
        (name, roll, title, description, filename),
    )

    project_id = cur.lastrowid
    conn.commit()
    conn.close()

    url = f"http://localhost:3000/project/{project_id}"

    qr_path = os.path.join(QR_FOLDER, f"project_{project_id}.png")

    img = qrcode.make(url)
    img.save(qr_path)

    return jsonify({
        "url": url,
        "qr": f"/qr/project_{project_id}.png"
    })


# ---------- GET SINGLE PROJECT ----------

@app.route("/project/<int:id>")
def get_project(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM projects WHERE id=?", (id,))
    row = cur.fetchone()

    conn.close()

    return jsonify({
        "id": row[0],
        "name": row[1],
        "roll": row[2],
        "title": row[3],
        "description": row[4],
        "video": row[5],
        "rating": row[6]
    })


# ---------- GET ALL PROJECTS ----------

@app.route("/projects")
def get_projects():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM projects")

    rows = cur.fetchall()

    projects=[]

    for r in rows:
        projects.append({
            "id":r[0],
            "name":r[1],
            "roll":r[2],
            "title":r[3],
            "description":r[4],
            "video":r[5],
            "rating":r[6]
        })

    return jsonify(projects)


# ---------- STREAM VIDEO ----------

@app.route("/video/<filename>")
def stream_video(filename):

    path = os.path.join(UPLOAD_FOLDER, filename)

    return send_file(path, mimetype="video/mp4")


# ---------- QR IMAGE ----------

@app.route("/qr/<filename>")
def get_qr(filename):
    return send_from_directory(QR_FOLDER, filename)


# ---------- RATE PROJECT ----------

@app.route("/rate/<int:id>", methods=["POST"])
def rate_project(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE projects SET rating = rating + 1 WHERE id=?",
        (id,)
    )

    conn.commit()

    return jsonify({"message": "rated"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)