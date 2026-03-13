from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import random

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------------------
# Database setup
# ---------------------------

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------------------------
# Signup
# ---------------------------

@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("INSERT INTO users(username,password) VALUES(?,?)",(username,password))
    conn.commit()
    conn.close()

    return jsonify({"message":"Signup successful"})


# ---------------------------
# Login
# ---------------------------

@app.route("/login", methods=["POST"])
def login():

    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=? AND password=?",(username,password))
    user = c.fetchone()

    conn.close()

    if user:
        return jsonify({"status":"success"})
    else:
        return jsonify({"status":"fail"})


# ---------------------------
# Autism Prediction
# ---------------------------

def predict_autism(questionnaire_score):
    """
    Dummy prediction logic.
    Replace with ML model later.
    """

    if questionnaire_score > 15:
        return "Autism Likely", "High Risk"
    elif questionnaire_score > 8:
        return "Possible Autism", "Medium Risk"
    else:
        return "Low Probability", "Low Risk"


# ---------------------------
# Upload Video + Questionnaire
# ---------------------------

@app.route("/predict", methods=["POST"])
def predict():

    video = request.files["video"]
    q1 = int(request.form["q1"])
    q2 = int(request.form["q2"])
    q3 = int(request.form["q3"])
    q4 = int(request.form["q4"])
    q5 = int(request.form["q5"])

    score = q1 + q2 + q3 + q4 + q5

    video_path = os.path.join(UPLOAD_FOLDER, video.filename)
    video.save(video_path)

    prediction, risk = predict_autism(score)

    return jsonify({
        "prediction": prediction,
        "risk_level": risk,
        "score": score
    })


# ---------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
