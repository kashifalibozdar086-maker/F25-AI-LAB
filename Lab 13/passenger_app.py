import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)
pipeline = joblib.load("best_survival_pipeline.pkl")

html_page = """
<!DOCTYPE html>
<html>
<head>
    <title>Titanic Passenger Checker</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef4f8;
            padding: 30px;
        }
        .card {
            max-width: 620px;
            margin: auto;
            background: white;
            padding: 28px;
            border-radius: 14px;
            box-shadow: 0 4px 18px rgba(0,0,0,0.12);
        }
        h1 { color: #123c5a; }
        label {
            display: block;
            font-weight: bold;
            margin-top: 15px;
        }
        input, select {
            width: 100%;
            padding: 10px;
            margin-top: 6px;
            box-sizing: border-box;
        }
        button {
            width: 100%;
            padding: 13px;
            margin-top: 22px;
            background: #146c94;
            color: white;
            border: 0;
            border-radius: 8px;
            font-size: 16px;
        }
        .result {
            margin-top: 22px;
            padding: 15px;
            background: #e8f6ee;
            border-radius: 9px;
        }
        .error {
            margin-top: 22px;
            padding: 15px;
            background: #fdecec;
            border-radius: 9px;
        }
    </style>
</head>
<body>
<div class="card">
    <h1>Titanic Passenger Checker</h1>
    <p>Enter passenger details to estimate the survival result.</p>

    <form method="post">
        <label>Passenger Class</label>
        <select name="Pclass">
            <option value="1">Class 1</option>
            <option value="2">Class 2</option>
            <option value="3" selected>Class 3</option>
        </select>

        <label>Sex</label>
        <select name="Sex">
            <option value="female">Female</option>
            <option value="male" selected>Male</option>
        </select>

        <label>Age</label>
        <input type="number" name="Age" value="30" step="any">

        <label>Siblings / Spouse on Board</label>
        <input type="number" name="SibSp" value="0">

        <label>Parents / Children on Board</label>
        <input type="number" name="Parch" value="0">

        <label>Ticket Fare</label>
        <input type="number" name="Fare" value="10" step="any">

        <label>Embarked Port</label>
        <select name="Embarked">
            <option value="S" selected>Southampton (S)</option>
            <option value="C">Cherbourg (C)</option>
            <option value="Q">Queenstown (Q)</option>
        </select>

        <button type="submit">Check Survival Estimate</button>
    </form>

    {% if result %}
    <div class="result">
        <h2>{{ result }}</h2>
        <p>This is a model estimate based on historical Titanic data, not a certain outcome.</p>
    </div>
    {% endif %}

    {% if error %}
    <div class="error">
        <strong>Error:</strong> {{ error }}
    </div>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    error = None

    if request.method == "POST":
        try:
            age_text = request.form.get("Age", "").strip()

            if age_text == "":
                raise ValueError("Age is required. Please enter the passenger age.")

            passenger = {
                "Pclass": int(request.form["Pclass"]),
                "Sex": request.form["Sex"],
                "Age": float(age_text),
                "SibSp": int(request.form["SibSp"]),
                "Parch": int(request.form["Parch"]),
                "Fare": float(request.form["Fare"]),
                "Embarked": request.form["Embarked"],
            }

            if passenger["Pclass"] not in [1, 2, 3]:
                raise ValueError("Passenger class must be 1, 2, or 3.")
            if passenger["Sex"] not in ["female", "male"]:
                raise ValueError("Please select Female or Male.")
            if passenger["Age"] < 0 or passenger["Age"] > 100:
                raise ValueError("Age must be between 0 and 100.")
            if passenger["SibSp"] < 0 or passenger["Parch"] < 0:
                raise ValueError("Family member counts cannot be negative.")
            if passenger["Fare"] < 0:
                raise ValueError("Ticket fare cannot be negative.")
            if passenger["Embarked"] not in ["S", "C", "Q"]:
                raise ValueError("Please select a valid embarked port.")

            prediction = pipeline.predict(pd.DataFrame([passenger]))[0]

            if prediction == 1:
                result = "Estimated Result: Survived"
            else:
                result = "Estimated Result: Did Not Survive"

        except ValueError as problem:
            error = str(problem)

    return render_template_string(html_page, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)