# Lab 12 - Flask Exam Score Predictor

This is a simple Flask web application that uses the Linear Regression model trained in Lab 11.

## Dataset and Model

- Dataset: Student Performance Factors
- Cleaned dataset: student_performance_cleaned.csv
- Prediction target: Exam_Score
- Saved model: exam_score_model.pkl
- Saved feature names: model_features.pkl

## How It Works

The app loads the saved model with joblib, takes student details from a form, validates the input, converts category values into one-hot encoded features, and displays the predicted exam score.

## Test Results

- Valid Test 1: Predicted Exam Score 61.51
- Valid Test 2: Hours Studied 30, Attendance 95, Previous Score 90, Predicted Exam Score 68.16
- Invalid Test: Attendance 150 showed an error because attendance must be between 0 and 100.

## Run

Install the required packages:

py -m pip install -r requirements.txt

Run the app:

py app.py

Open this address in the browser:

http://127.0.0.1:5000
