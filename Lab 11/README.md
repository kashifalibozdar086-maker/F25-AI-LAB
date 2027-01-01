# Lab 11 - Model Training and Evaluation

In this lab, I trained a machine learning model using the cleaned Student Performance Factors dataset from Lab 10.

## Dataset

- File: student_performance_cleaned.csv
- Prediction target: Exam_Score
- Task type: Regression
- Training rows: 5285
- Testing rows: 1322
- Input features: 27

## Model

- Model: Linear Regression
- Train-test split: 80% training and 20% testing
- Saved model: exam_score_model.pkl
- Saved feature names: model_features.pkl

## Results

- MAE: 0.45
- RMSE: 1.8
- R2 Score: 0.7696

## Run

Open the terminal in this folder and run:

py lab11_model.py
