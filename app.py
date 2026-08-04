from flask import Flask, render_template, request, redirect, url_for, session
import joblib
import sqlite3
import csv
from flask import Response

from feature_extractor import extract_features
import database

app = Flask(__name__)
app.secret_key = "cybersentinel_secret_key"

# Load trained Machine Learning model
model = joblib.load("model/best_model.pkl")


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():
    return render_template("index.html")

# =========================
# ABOUT PAGE
# =========================
@app.route("/about")
def about():
    return render_template("about.html")

# =========================
# PREDICT URL
# =========================
@app.route("/predict", methods=["POST"])
def predict():

    url = request.form["url"]

    # Validate URL
    if url.strip() == "":
        return render_template(
            "index.html",
            error="Please enter a URL."
        )

    if not url.startswith(("http://", "https://")):
        return render_template(
            "index.html",
            error="URL must start with http:// or https://"
        )

    # Extract Features
    features = extract_features(url)

    # Predict
    prediction = model.predict([features])[0]

    probability = model.predict_proba([features])[0]

    confidence = round(max(probability) * 100, 2)

    if prediction == 1:
        result = "🚨 Phishing Website"
        color = "danger"
    else:
        result = "✅ Safe Website"
        color = "safe"

    # Save Scan History
    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scan_history(url,prediction,confidence)
        VALUES(?,?,?)
    """, (url, result, confidence))

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        url=url,
        prediction=result,
        confidence=confidence,
        color=color
    )

# =========================
# HISTORY PAGE
# =========================
@app.route("/history")
def history():

    if "admin" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "")

    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    if search:

        cursor.execute("""
            SELECT id,url,prediction,confidence,scan_time
            FROM scan_history
            WHERE url LIKE ?
            ORDER BY id DESC
        """, ('%' + search + '%',))

    else:

        cursor.execute("""
            SELECT id,url,prediction,confidence,scan_time
            FROM scan_history
            ORDER BY id DESC
        """)

    history = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        history=history,
        search=search
    )

# =========================
# DELETE SINGLE RECORD
# =========================
@app.route("/delete/<int:id>")
def delete_record(id):

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM scan_history WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("history"))

# =========================
# DELETE ALL HISTORY
# =========================
@app.route("/delete_all")
def delete_all():

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM scan_history")

    conn.commit()
    conn.close()

    return redirect(url_for("history"))

# =========================
# EXPORT HISTORY
# =========================
@app.route("/export")
def export():

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id,url,prediction,confidence,scan_time
        FROM scan_history
    """)

    rows = cursor.fetchall()

    conn.close()

    def generate():

        data = csv.writer(open("temp.csv","w",newline=""))

        yield "ID,URL,Prediction,Confidence,Time\n"

        for row in rows:
            yield f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]}\n"

    return Response(
        generate(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=CyberSentinel_History.csv"
        }
    )


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username != "" and password != "":
            session["admin"] = True
            session["username"] = username
            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Please enter both username and password."
        )

    return render_template("login.html")


# =========================
# DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("phishshield.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM scan_history")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM scan_history WHERE prediction LIKE '%Safe%'")
    safe = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM scan_history WHERE prediction LIKE '%Phishing%'")
    phishing = cursor.fetchone()[0]

    cursor.execute("""
        SELECT url,prediction,confidence,scan_time
        FROM scan_history
        ORDER BY id DESC
        LIMIT 5
    """)

    recent = cursor.fetchall()

    conn.close()

    if total == 0:
        rate = 0
    else:
        rate = round((safe / total) * 100, 2)

    return render_template(
        "dashboard.html",
        total=total,
        safe=safe,
        phishing=phishing,
        rate=rate,
        recent=recent,
        chart_safe=safe,
        chart_phishing=phishing
    )


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("login"))

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500

@app.route("/test500")
def test500():
    raise Exception("Testing 500 Error")

if __name__ == "__main__":
    app.run(debug=True)