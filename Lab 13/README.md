# Lab 13 - Titanic Survival Classification

This lab uses the Titanic training dataset to predict whether a passenger survived.

## Dataset

- File: train.csv
- Source: Kaggle Titanic - Machine Learning from Disaster
- Source link: https://www.kaggle.com/competitions/titanic/data
- Records: 891
- Target: Survived
- Input features: Pclass, Sex, Age, SibSp, Parch, Fare and Embarked

## Work Completed

- Loaded and inspected the Titanic dataset.
- Checked missing values and duplicate rows.
- Created survival distribution and feature relationship charts.
- Filled missing numeric values with the training median.
- Filled missing category values with the most common training value.
- Converted Sex and Embarked using one-hot encoding.
- Split the data into 712 training rows and 179 testing rows.
- Trained Logistic Regression, Decision Tree, Random Forest and SVM.
- Saved the best-performing complete pipeline.
- Built a Flask passenger survival checker.

## Model Results

| Model | Test Accuracy |
|---|---:|
| Decision Tree | 81.56% |
| Random Forest | 81.56% |
| SVM | 81.56% |
| Logistic Regression | 80.45% |

Decision Tree, Random Forest and SVM had the same highest accuracy.
The saved pipeline uses Decision Tree.

## Run the Model Code

Install the required packages:

py -m pip install -r requirements.txt

Run the training and comparison code:

py passenger_survival.py

## Run the Flask App

py passenger_app.py

Open this address in the browser:

http://127.0.0.1:5000

## Application Tests

- Valid Test 1: Class 3, Male, Age 30, Fare 10, Embarked S. Result: Survived.
- Valid Test 2: Class 1, Female, Age 25, Fare 80, Embarked C. Result: Survived.
- Invalid Test: Age was left empty and the app showed an error.

The prediction is a model estimate based on historical data, not a certain outcome.
