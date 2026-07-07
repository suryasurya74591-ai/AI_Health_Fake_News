from flask import Flask, render_template, request
from model import predict_news
import sqlite3

app = Flask(__name__)

# ---------- DATABASE INIT ----------
def init_db():
    conn = sqlite3.connect("hospital.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            problem TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()
# -----------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------- FAKE NEWS ----------
@app.route("/analyze", methods=["POST"])
def analyze():
    news = request.form.get("news", "")
    prediction = predict_news(news)

    if prediction == "fake":
        result = "⚠️ Risk Level: High - This may be Fake News!"
        css_class = "danger"
    else:
        result = "✅ This looks like Real Health Information."
        css_class = "success"

    return render_template("index.html",
                           news_result=result,
                           news_class=css_class)


# ---------- EMERGENCY ----------
@app.route("/emergency", methods=["POST"])
def emergency():
    symptom = request.form.get("symptom", "").lower()

    if "chest pian" in symptom:
        result = "🚨 Possible emergency! Call Ambulance: 108 immediately."
        css_class = "danger"
    elif "fever" in symptom:
        result = "🌡 Stay hydrated and consult doctor if fever persists."
        css_class = "success"
    else:
        result = "Please consult a medical professional."
        css_class = "success"

    return render_template("index.html",
                           emergency_result=result,
                           emergency_class=css_class)


# ---------- DOCTOR CONSULTATION ----------
@app.route("/consult", methods=["POST"])
def consult():
    name = request.form.get("name")
    phone = request.form.get("phone")
    problem = request.form.get("problem")

    if not name or not phone or not problem:
        return render_template("index.html",
                               consult_result="❌ Please fill all fields.")

    conn = sqlite3.connect("hospital.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO consultations (name, phone, problem) VALUES (?, ?, ?)",
        (name, phone, problem)
    )
    conn.commit()
    conn.close()

    return render_template("index.html",
                           consult_result=f"✅ Thank you {name}, we will contact you at {phone} soon!")
# ---------- ADMIN PANEL ----------
@app.route("/admin")
def admin():
    conn = sqlite3.connect("hospital.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM consultations")
    data = cursor.fetchall()
    conn.close()

    return render_template("admin.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)