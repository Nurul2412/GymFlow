from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

#load json
def load_data():
    with open("workouts.json", "r", encoding="utf-8") as f:
        return json.load(f)

# normalize input
def normalize(text):
    return text.strip().lower()


#home
@app.route("/")
def home():
    return render_template("index.html")


#get muscle groups
@app.route("/get_muscles", methods=["POST"])
def get_muscles():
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
    data = load_data()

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


@app.route("/get_workouts", methods=["POST"])
def get_workouts():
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
    app.run(debug=True)