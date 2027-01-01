from flask import Flask, render_template_string, request
import joblib
import pandas as pd

app = Flask(__name__)

model = joblib.load("exam_score_model.pkl")
features = joblib.load("model_features.pkl")

numeric_fields = [
    ("Hours_Studied", "Hours Studied", 20),
    ("Attendance", "Attendance (%)", 80),
    ("Sleep_Hours", "Sleep Hours", 7),
    ("Previous_Scores", "Previous Score", 75),
    ("Tutoring_Sessions", "Tutoring Sessions", 1),
    ("Physical_Activity", "Physical Activity", 3),
]

category_fields = [
    ("Parental_Involvement", "Parental Involvement", ["Low", "Medium", "High"]),
    ("Access_to_Resources", "Access to Resources", ["Low", "Medium", "High"]),
    ("Extracurricular_Activities", "Extracurricular Activities", ["No", "Yes"]),
    ("Motivation_Level", "Motivation Level", ["Low", "Medium", "High"]),
    ("Internet_Access", "Internet Access", ["No", "Yes"]),
    ("Family_Income", "Family Income", ["Low", "Medium", "High"]),
    ("Teacher_Quality", "Teacher Quality", ["Low", "Medium", "High"]),
    ("School_Type", "School Type", ["Public", "Private"]),
    ("Peer_Influence", "Peer Influence", ["Negative", "Neutral", "Positive"]),
    ("Learning_Disabilities", "Learning Disabilities", ["No", "Yes"]),
    ("Parental_Education_Level", "Parental Education Level",
     ["High School", "College", "Postgraduate"]),
    ("Distance_from_Home", "Distance from Home", ["Near", "Moderate", "Far"]),
    ("Gender", "Gender", ["Female", "Male"]),
]

page = """
<!DOCTYPE html>
<html>
<head>
    <title>Exam Score Predictor</title>
    <style>
        body { font-family: Arial; max-width: 700px; margin: 30px auto; padding: 20px; }
        label { display: block; margin-top: 12px; font-weight: bold; }
        input, select { width: 100%; padding: 8px; margin-top: 4px; }
        button { margin-top: 20px; padding: 10px 20px; font-size: 16px; }
        .result { margin-top: 20px; padding: 15px; background: #e8f5e9; }
        .error { margin-top: 20px; padding: 15px; background: #ffebee; }
    </style>
</head>
<body>
    <h1>Exam Score Predictor</h1>
    <p>Enter student details to estimate the exam score.</p>

    <form method="post">
        {% for name, label, value in numeric_fields %}
            <label>{{ label }}</label>
            <input type="number" step="any" name="{{ name }}" value="{{ value }}">
        {% endfor %}

        {% for name, label, options in category_fields %}
            <label>{{ label }}</label>
            <select name="{{ name }}">
                {% for option in options %}
                    <option value="{{ option }}">{{ option }}</option>
                {% endfor %}
            </select>
        {% endfor %}

        <button type="submit">Predict</button>
    </form>

    {% if prediction is not none %}
        <div class="result">
            <h2>Predicted Exam Score: {{ prediction }}</h2>
            <p>This is a model estimate, not a guaranteed result.</p>
        </div>
    {% endif %}

    {% if error %}
        <div class="error"><strong>Error:</strong> {{ error }}</div>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    error = None

    if request.method == "POST":
        try:
            row = {feature: 0 for feature in features}

            for name, label, default in numeric_fields:
                value = request.form.get(name, "").strip()
                if value == "":
                    raise ValueError(f"{label} is required.")
                row[name] = float(value)

            if not 0 <= row["Attendance"] <= 100:
                raise ValueError("Attendance must be between 0 and 100.")
            if not 0 <= row["Previous_Scores"] <= 100:
                raise ValueError("Previous Score must be between 0 and 100.")
            if row["Hours_Studied"] < 0 or row["Sleep_Hours"] < 0:
                raise ValueError("Hours cannot be negative.")

            for name, label, options in category_fields:
                value = request.form.get(name, "")
                if value not in options:
                    raise ValueError(f"Please select a valid {label}.")
                column = f"{name}_{value}"
                if column in row:
                    row[column] = 1

            input_data = pd.DataFrame([row], columns=features)
            prediction = round(float(model.predict(input_data)[0]), 2)

        except ValueError as e:
            error = str(e)

    return render_template_string(
        page,
        numeric_fields=numeric_fields,
        category_fields=category_fields,
        prediction=prediction,
        error=error,
    )

if __name__ == "__main__":
    app.run(debug=True)