from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secretkey"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="voting_db"
)
cursor = db.cursor()

# 🔹 WELCOME PAGE
@app.route("/")
def home():
    return render_template("welcome.html")

# 🔹 LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor.execute("SELECT * FROM voters WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()

        if user:
            session["voter_id"] = user[0]
            return redirect("/vote")
        else:
            return "Invalid login"

    return render_template("login.html")

# 🔹 REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            cursor.execute(
                "INSERT INTO voters (name,email,password) VALUES (%s,%s,%s)",
                (name, email, password)
            )
            db.commit()
            return redirect("/login")
        except:
            return "Email already exists!"

    return render_template("register.html")

# 🔹 VOTE
@app.route("/vote", methods=["GET", "POST"])
def vote():
    if "voter_id" not in session:
        return redirect("/login")

    voter_id = session["voter_id"]

    # Check if already voted
    cursor.execute("SELECT has_voted FROM voters WHERE voter_id=%s", (voter_id,))
    status = cursor.fetchone()[0]

    if status:
        return redirect("/result")

    if request.method == "POST":
        candidate_id = request.form["candidate"]

        cursor.execute(
            "INSERT INTO votes (voter_id, candidate_id) VALUES (%s,%s)",
            (voter_id, candidate_id)
        )
        cursor.execute(
            "UPDATE voters SET has_voted=TRUE WHERE voter_id=%s",
            (voter_id,)
        )
        cursor.execute(
            "UPDATE candidates SET vote_count = vote_count + 1 WHERE candidate_id=%s",
            (candidate_id,)
        )
        db.commit()

        return redirect("/result")

    cursor.execute("SELECT * FROM candidates")
    candidates = cursor.fetchall()

    return render_template("vote.html", candidates=candidates)

# 🔹 RESULT
@app.route("/result")
def result():
    cursor.execute("SELECT name, vote_count FROM candidates ORDER BY vote_count DESC")
    results = cursor.fetchall()
    return render_template("result.html", results=results)

# 🔹 LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# 🔹 RUN
if __name__ == "__main__":
    app.run(debug=True)