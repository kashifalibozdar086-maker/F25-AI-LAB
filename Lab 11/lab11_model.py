import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

data = pd.read_csv("student_performance_cleaned.csv")

X = data.drop("Exam_Score", axis=1)
y = data["Exam_Score"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Training Data Shape:", X_train.shape)
print("Testing Data Shape:", X_test.shape)

model = LinearRegression()
model.fit(X_train, y_train)

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5
r2 = r2_score(y_test, predictions)

print("\nModel: Linear Regression")
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

print("\nFirst 5 Actual Scores:")
print(list(y_test[:5]))

print("\nFirst 5 Predicted Scores:")
print([round(value, 2) for value in predictions[:5]])

joblib.dump(model, "exam_score_model.pkl")
joblib.dump(list(X.columns), "model_features.pkl")

print("\nModel saved as exam_score_model.pkl")