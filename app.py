from flask import Flask, render_template, request, jsonify , session , redirect
import json
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"

#load json
def load_data():
    with open("workouts.json", "r", encoding="utf-8") as f:
        return json.load(f)

# normalize input
def normalize(text):
    return text.strip().lower()
def get_db():
    conn = sqlite3.connect("gymflow.db")
    conn.row_factory = sqlite3.Row
    # lets you access columns like user["username"] instead of index
    return conn

def init_db():
    conn = get_db()

    conn.execute(""" 
            CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password TEXT NOT NULL
                 )
                 """)
    conn.commit()
    conn.close()

# Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if not username or not password:
            return "Username and password are required."
        
        hashed_password = generate_password_hash(password)
        conn = get_db()
        try:
            # Insert new user into the database
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            #to check if the username already exists (unique constraint)
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists."
        
        conn.close()
        return redirect("/login")
    return render_template("signup.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Handle login form submission
    if request.method == 'POST':
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()

        # Fetch user from database
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"] # store unique user ID in session (backend)
            session["username"] = user["username"] # store username in session (display purposes)
            return redirect("/") #redirect to home after successful login
        
        else:
            return jsonify({"error": "Invalid username or password."})
    return render_template("login.html")

#Guest Login
@app.route("/guest")    
def guest_user():
    
   #Create temporary guest user session
   session["user_id"] = "guest"
   session["username"] = "Guest"
   session["is_guest"] = True
   return redirect ("/") #redirect to home after guest login

#logout 
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

#home (protected route)
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("index.html", username=session.get("username", "User"))


#get muscle groups
@app.route("/get_muscles", methods=["POST"])
def get_muscles():

    if "user_id" not in session:
        return jsonify({"error": "login required"})
    data = load_data()  # reload every time

    req = request.json
    day = normalize(req.get("day", ""))

    workout_day = data["days"].get(day)

    if not workout_day:
        return jsonify({"error": "Invalid day"})

    muscles = list(workout_day["muscle_groups"].keys())

    return jsonify({"muscles": muscles})



#get alternatives
@app.route("/get_alternatives", methods=["POST"])
def get_alternatives():
    if "user_id" not in session:
        return jsonify({"error": "login required"})
                        
    data = load_data()
    
    #req is reading the JSON data sent by client
    req = request.json

    day = normalize(req.get("day", ""))
    muscle = normalize(req.get("muscle", ""))
    workout_input = normalize(req.get("workout", ""))

    workout_day = data["days"].get(day)
    if not workout_day:
        return jsonify({"error": "Invalid day"})

    muscle_data = workout_day["muscle_groups"].get(muscle)
    if not muscle_data:
        return jsonify({"error": "Invalid muscle group"})

    # safe access (prevents crash if JSON typo)
    all_workouts = muscle_data.get("workouts", [])

    #exit
    if workout_input == "exit":
        return jsonify({"reset": True})

    #move
    if workout_input == "move":
        return jsonify({
            "move": True,
            "muscles": [
                m for m in workout_day["muscle_groups"].keys()
                if m != muscle  # remove current muscle
            ]
        })

    #find workout
    matched = None
    for w in all_workouts:
        if normalize(w.get("name", "")) == workout_input:
            matched = w
            break

    if not matched:
        return jsonify({"error": "Invalid workout. Try again."})

   # generate alternatives
    alternatives = [
        w for w in all_workouts
        if normalize(w.get("name", "")) != workout_input
    ]

    if not alternatives:
        return jsonify({
            "error": "No alternatives available.",
            "move": True,
            "muscles": [
                m for m in workout_day["muscle_groups"].keys()
                if m != muscle
            ]
        })

    return jsonify({"alternatives": alternatives})

#get workouts
@app.route("/get_workouts", methods=["POST"])
def get_workouts():
    if "user_id" not in session:
        return jsonify ({"error": "login required"})
    data = load_data()

    req = request.json
    day = normalize(req.get("day", ""))
    muscle = normalize(req.get("muscle", ""))

    workout_day = data["days"].get(day)
    if not workout_day:
        return jsonify({"error": "Invalid day"})

    muscle_data = workout_day["muscle_groups"].get(muscle)
    if not muscle_data:
        return jsonify({"error": "Invalid muscle group"})

    return jsonify({
        "workouts": muscle_data.get("workouts", [])
    })


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
